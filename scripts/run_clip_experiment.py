import argparse
import csv
import datetime
import json
import heapq
import os
import random
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent if SCRIPT_DIR.name in {"scripts", "evidence"} else SCRIPT_DIR
FRAMES_DIR = str(PROJECT_DIR / "dataset" / "frames_pool")
MODEL_NAME = "openai/clip-vit-base-patch32"
_cache_candidates = [PROJECT_DIR / "clip_model", PROJECT_DIR.parent / "clip_model", PROJECT_DIR.parent.parent / "clip_model"]
LOCAL_MODEL_DIR = str(next((path for path in _cache_candidates if (path / "models--openai--clip-vit-base-patch32" / "snapshots").is_dir()), _cache_candidates[0]))

SAMPLE_SIZE = 10      # Chọn ngẫu nhiên 10 video trong 20 video
TOP_K = 5             # Top K video xuất ra bằng chứng nộp bài
LOG_FILE = PROJECT_DIR / "scripts" / "ket_qua_cac_lan_chay.txt"

ACCIDENT_THRESHOLD = 0.80   # Ngưỡng dừng tìm kiếm mặc định; tên biến cũ được giữ để tương thích
INITIAL_SKIP_THRESHOLD = 0.50
SKIP_THRESHOLD = 0.30       # Nhánh còn lại tại gốc >= 30% thì tìm sau

PROMPTS = [
    "a dashcam photo of a traffic accident, car crash or vehicle collision",
    "a dashcam photo of normal smooth traffic driving on the road",
]


# Giữ nguyên danh sách video của 3 lần thử đã ghi nhận.
REPLAY_POOLS = {
    1: [
        'Sequence_Day_17_clip1',
        'Sequence_Day_11_clip1',
        'Sequence_Day_12_clip1',
        'Sequence_Night_17_clip1',
        'Sequence_Day_9_clip1',
        'Sequence_Night_16_clip1',
        'Sequence_Night_8_clip1',
        'Sequence_Day_15_clip1',
        'Sequence_Night_13_clip1',
        'Sequence_Night_12_clip1',
    ],
    2: [
        'acc_04',
        'acc_05',
        'acc_03',
        'Sequence_Night_8_clip1',
        'Sequence_Day_17_clip1',
        'Sequence_Day_11_clip1',
        'Sequence_Day_fourteen_clip1',
        'Sequence_Day_18_clip1',
        'Sequence_Day_13_clip1',
        'Sequence_Night_17_clip1',
    ],
    3: [
        'acc_02',
        'acc_01',
        'acc_04',
        'acc_05',
        'Sequence_Day_13_clip1',
        'Sequence_Day_8_clip1',
        'Sequence_Day_11_clip1',
        'Sequence_Day_fourteen_clip1',
        'Sequence_Day_17_clip1',
        'Sequence_Night_16_clip1',
    ],
}


def load_clip():
    try:
        import torch
        from transformers import CLIPModel, CLIPProcessor
    except ImportError as error:
        raise RuntimeError("Thiếu thư viện CLIP. Xem phần cài đặt trong README.md: torch, transformers và pillow.") from error
    os.makedirs(LOCAL_MODEL_DIR, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Đang nạp CLIP từ '{LOCAL_MODEL_DIR}' (thiết bị: {device})...")
    model = CLIPModel.from_pretrained(MODEL_NAME, cache_dir=LOCAL_MODEL_DIR).to(device)
    processor = CLIPProcessor.from_pretrained(MODEL_NAME, cache_dir=LOCAL_MODEL_DIR)
    model.eval()
    return model, processor, device


def score_frame(image_path, model, processor, device):
    import torch
    from PIL import Image
    image = Image.open(image_path).convert("RGB")
    inputs = processor(text=PROMPTS, images=image, return_tensors="pt", padding=True).to(device)
    with torch.no_grad():
        outputs = model(**inputs)
        probs = outputs.logits_per_image.softmax(dim=1)
    return float(probs[0][0].item())


def load_random_pool():
    all_videos = []
    for label in ["accident", "normal"]:
        sub = os.path.join(FRAMES_DIR, label)
        if not os.path.exists(sub):
            continue
        for vid_name in sorted(os.listdir(sub)):
            vid_dir = os.path.join(sub, vid_name)
            if not os.path.isdir(vid_dir):
                continue
            frames = sorted(
                os.path.join(vid_dir, f)
                for f in os.listdir(vid_dir)
                if f.lower().endswith(".jpg")
            )
            if frames:
                all_videos.append({
                    "sample_id": vid_name,
                    "folder_label": label,
                    "frames": frames,
                })

    if len(all_videos) <= SAMPLE_SIZE:
        return all_videos
    return random.sample(all_videos, SAMPLE_SIZE)


def load_replay_pool(run_number):
    """Đọc đúng 10 video của bộ cũ; báo lỗi nếu thiếu video hoặc không đủ 30 frame."""
    pool = []
    for sample_id in REPLAY_POOLS[run_number]:
        label = "accident" if sample_id.startswith("acc_") else "normal"
        folder = os.path.join(FRAMES_DIR, label, sample_id)
        if not os.path.isdir(folder):
            raise FileNotFoundError(f"Thiếu thư mục frame: {folder}")
        frames = sorted(
            os.path.join(folder, name)
            for name in os.listdir(folder)
            if name.lower().endswith(".jpg")
        )
        if len(frames) != 30:
            raise ValueError(f"{sample_id}: cần 30 frame, hiện có {len(frames)}")
        pool.append({"sample_id": sample_id, "folder_label": label, "frames": frames})
    return pool


def run_baseline_sequential(pool, model, processor, device, skip_threshold=SKIP_THRESHOLD):
    """Cách 1: Quét tuần tự. Sau 15 ảnh đầu dưới ngưỡng bỏ qua thì dừng; dừng khi điểm vượt ngưỡng tìm kiếm đã chọn."""
    results = []
    total_checked = 0
    t0 = time.perf_counter()

    for item in pool:
        frames = item["frames"]
        best_score = -1.0
        best_frame = ""
        is_accident = False
        status_note = "Đã kiểm tra hết 30 frame"

        for i, fpath in enumerate(frames):
            s = score_frame(fpath, model, processor, device)
            total_checked += 1

            if s > best_score:
                best_score = s
                best_frame = os.path.basename(fpath)

            if s > ACCIDENT_THRESHOLD:
                is_accident = True
                status_note = f"Dừng tại frame {i+1} (>{ACCIDENT_THRESHOLD:.1%})"
                break

            # Sau 15 ảnh đầu, dừng nếu điểm cao nhất dưới ngưỡng của đợt thử
            if i == 14 and best_score < skip_threshold:
                status_note = f"Bỏ qua sau 15 ảnh (<{skip_threshold:.0%})"
                break

        results.append({
            "sample_id": item["sample_id"],
            "folder_label": item["folder_label"],
            "score": best_score,
            "best_frame": best_frame,
            "reached_stop_threshold": is_accident,
            "is_accident": is_accident,  # Trường cũ: đạt điều kiện dừng, không phải nhãn xác minh
            "note": status_note,
        })

    elapsed = time.perf_counter() - t0
    results.sort(key=lambda x: x["score"], reverse=True)
    return results, elapsed, total_checked


def run_initial_tree(pool, model, processor, device):
    """Cách 2: Cây nhị phân ưu tiên nhánh điểm cao. Hết 1 nhánh < 50% thì bỏ; dừng khi điểm vượt ngưỡng đã chọn."""
    results = []
    total_checked = 0
    t0 = time.perf_counter()

    for item in pool:
        frames = item["frames"]
        cache = {}
        best_score = -1.0
        best_frame = ""
        is_accident = False
        status_note = "Đã duyệt hết cây"

        def get_score(idx):
            nonlocal total_checked, best_score, best_frame
            if idx not in cache:
                s = score_frame(frames[idx], model, processor, device)
                cache[idx] = s
                total_checked += 1
                if s > best_score:
                    best_score = s
                    best_frame = os.path.basename(frames[idx])
            return cache[idx]

        # Hàng đợi ưu tiên: (-điểm_đại_diện, thứ_tự, low, high)
        counter = 0
        pq = []
        root_mid = (0 + len(frames) - 1) // 2
        root_score = get_score(root_mid)

        if root_score > ACCIDENT_THRESHOLD:
            is_accident = True
            status_note = f"Chốt ngay tại gốc (>{ACCIDENT_THRESHOLD:.1%})"
        else:
            heapq.heappush(pq, (-root_score, counter, 0, len(frames) - 1))
            reached_first_leaf = False

            while pq:
                _, _, low, high = heapq.heappop(pq)

                if low == high:
                    s = get_score(low)
                    reached_first_leaf = True
                    if s > ACCIDENT_THRESHOLD:
                        is_accident = True
                        status_note = f"Chốt tại lá {low+1} (>{ACCIDENT_THRESHOLD:.1%})"
                        break
                    # Hết một nhánh xuống tới lá mà vẫn < 50% thì bỏ qua video
                    if best_score < INITIAL_SKIP_THRESHOLD:
                        status_note = "Bỏ qua sau một nhánh (<50%)"
                        break
                    continue

                mid = (low + high) // 2
                left_rep = (low + mid) // 2
                right_rep = (mid + 1 + high) // 2

                left_s = get_score(left_rep)
                if left_s > ACCIDENT_THRESHOLD:
                    is_accident = True
                    status_note = f"Chốt nhánh trái, frame {left_rep+1} (>{ACCIDENT_THRESHOLD:.1%})"
                    break

                right_s = get_score(right_rep)
                if right_s > ACCIDENT_THRESHOLD:
                    is_accident = True
                    status_note = f"Chốt nhánh phải, frame {right_rep+1} (>{ACCIDENT_THRESHOLD:.1%})"
                    break

                counter += 1
                heapq.heappush(pq, (-left_s, counter, low, mid))
                counter += 1
                heapq.heappush(pq, (-right_s, counter, mid + 1, high))

                # Nếu đã từng xuống tới lá của nhánh đầu tiên mà < 50% thì dừng
                if reached_first_leaf and best_score < INITIAL_SKIP_THRESHOLD:
                    status_note = "Bỏ qua sau nhánh đầu (<50%)"
                    break

        results.append({
            "sample_id": item["sample_id"],
            "folder_label": item["folder_label"],
            "score": best_score,
            "best_frame": best_frame,
            "reached_stop_threshold": is_accident,
            "is_accident": is_accident,  # Trường cũ: đạt điều kiện dừng, không phải nhãn xác minh
            "note": status_note,
        })

    elapsed = time.perf_counter() - t0
    results.sort(key=lambda x: x["score"], reverse=True)
    return results, elapsed, total_checked

def run_proposed_tree(pool, model, processor, device):
    """Chia đôi theo hai mép mỗi nửa, đi hết nhánh điểm cao hơn trước.
    Nhánh còn lại tại gốc được tìm sau nếu điểm đại diện >= 30%."""
    results = []
    total_checked = 0
    t0 = time.perf_counter()

    for item in pool:
        frames = item["frames"]
        cache = {}
        best_score = -1.0
        best_frame = ""
        is_accident = False
        status_note = "Đã duyệt hết nhánh được chọn"

        def get_score(idx):
            nonlocal total_checked, best_score, best_frame
            if idx not in cache:
                s = score_frame(frames[idx], model, processor, device)
                cache[idx] = s
                total_checked += 1
                if s > best_score:
                    best_score = s
                    best_frame = os.path.basename(frames[idx])
            return cache[idx]

        def check_frame(idx):
            nonlocal is_accident, status_note
            s = get_score(idx)
            if s > ACCIDENT_THRESHOLD:
                is_accident = True
                status_note = f"Chốt tại frame {idx+1} (>{ACCIDENT_THRESHOLD:.1%})"
            return s

        def split_branches(low, high):
            # Nửa trái nhận floor(n / 2) frame: 1-15 -> 1-7 và 8-15.
            mid = low + (high - low + 1) // 2 - 1
            check_frame(mid)
            if is_accident:
                return []
            check_frame(mid + 1)
            if is_accident:
                return []

            # Hai mép low/high đã được kiểm ở lần chia trước.
            # Ví dụ 8-15: so max(8, 11) với max(12, 15).
            branches = [
                (max(cache[low], cache[mid]), low, mid),
                (max(cache[mid + 1], cache[high]), mid + 1, high),
            ]
            branches.sort(key=lambda branch: branch[0], reverse=True)
            return branches

        def search_branch_to_leaf(low, high):
            """Mỗi lần chia, chọn nửa chứa frame có điểm cao nhất."""
            while low < high:
                branches = split_branches(low, high)
                if is_accident:
                    return True
                _, low, high = branches[0]
            check_frame(low)
            return is_accident

        # Bước 0: Luôn kiểm 2 mép đầu-cuối trước (frame_01 và frame_30) để không bị hụt
        n = len(frames)
        check_frame(0)
        if not is_accident:
            check_frame(n - 1)

        # Với 30 frame, kiểm thêm 15 và 16, so max(1, 15) với max(16, 30).
        if not is_accident and n > 1:
            branches = split_branches(0, n - 1)
            if not is_accident:
                _, lo, hi = branches[0]
                search_branch_to_leaf(lo, hi)
                searched_branches = 1

                # Hoàn tất nhánh cao nhất trước, rồi mới quay lại nhánh kia.
                other_score, lo, hi = branches[1]
                if not is_accident and other_score >= SKIP_THRESHOLD:
                    search_branch_to_leaf(lo, hi)
                    searched_branches = 2
                if not is_accident:
                    status_note = f"Đã duyệt {searched_branches} nhánh cao tới lá"

        results.append({
            "sample_id": item["sample_id"],
            "folder_label": item["folder_label"],
            "score": best_score,
            "best_frame": best_frame,
            "reached_stop_threshold": is_accident,
            "is_accident": is_accident,  # Trường cũ: đạt điều kiện dừng, không phải nhãn xác minh
            "note": status_note,
        })

    elapsed = time.perf_counter() - t0
    results.sort(key=lambda x: x["score"], reverse=True)
    return results, elapsed, total_checked


def print_summary(title, results):
    reached = lambda row: row.get("reached_stop_threshold", row.get("is_accident", False))
    reached_count = sum(1 for row in results if reached(row))
    print(f"\n=== {title} (Đạt điều kiện dừng s > {ACCIDENT_THRESHOLD:.1%}: {reached_count}/{len(results)} video) ===")
    for rank, r in enumerate(results, 1):
        flag = "ĐẠT NGƯỠNG" if reached(r) else "CHƯA ĐẠT"
        print(
            f"#{rank:<2} {r['sample_id']:<24} | {flag} | điểm={r['score']:.4f} "
            f"| {r['best_frame']} | {r['note']} | nhãn dữ liệu={r['folder_label']}"
        )


def save_draft_csv(base_res, prop_res, k, out_file="selected_draft.csv",
                   reference="README.md", *, run_id=None, pool=None):
    """Giữ các lượt cũ; mỗi lượt thêm Top K hai phương pháp và đầy đủ bộ đầu vào."""
    path = Path(out_file)
    fields = ["run_id", "method", "rank", "sample_id", "score", "best_frame",
              "dataset_label", "verified", "pool_files", "reference"]
    previous = []
    if path.exists() and path.stat().st_size:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not {"method", "rank", "sample_id", "verified", "reference"}.issubset(reader.fieldnames or []):
                raise ValueError(f"CSV hiện có không đúng mẫu; giữ nguyên file: {path}")
            fields += [name for name in reader.fieldnames if name not in fields]
            previous = list(reader)
        if any(None in row for row in previous):
            raise ValueError(f"CSV hiện có có dòng lỗi; giữ nguyên file: {path}")
        for row in previous:
            # Dòng cũ được giữ; không tự suy đoán bộ đầu vào hoặc điểm chưa từng lưu.
            if not row.get("run_id"):
                row["run_id"] = "legacy-before-run-ids"
    run_id = run_id or datetime.datetime.now().astimezone().strftime("%Y%m%d-%H%M%S-%f")
    pool = pool if pool is not None else base_res
    pool_files = "; ".join(
        f"dataset/videos_pool/{item['folder_label']}/{item['sample_id']}.mp4"
        for item in pool
    )
    added = []
    for method, results in (("baseline", base_res), ("proposed", prop_res)):
        for rank, row in enumerate(results[:k], 1):
            added.append({
                "run_id": run_id, "method": method, "rank": rank,
                "sample_id": row["sample_id"], "score": f"{row['score']:.6f}",
                "best_frame": row["best_frame"], "dataset_label": row["folder_label"],
                "verified": str(row["folder_label"] == "accident").lower() if row["folder_label"] in {"accident", "normal"} else "TODO_CHECK",
                "pool_files": pool_files, "reference": reference,
            })
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(previous)
        writer.writerows(added)
    print(f"\nĐã thêm lượt {run_id}: {len(added)} dòng Top {k} vào '{path}'; giữ {len(previous)} dòng cũ.")


def append_run_log(pool, base_res, base_time, base_frames, prop_res, prop_time, prop_frames, k,
                   *, method="improved", replay=None, stop_threshold=None, skip_threshold=None,
                   device=None, log_file=None):
    """Tự nối kết quả thật của lượt vừa chạy; không ghi đè các lượt trước."""
    path = Path(log_file) if log_file else Path(LOG_FILE)
    now = datetime.datetime.now().astimezone()
    run_id = now.strftime("%Y%m%d-%H%M%S-%f")
    stop = ACCIDENT_THRESHOLD if stop_threshold is None else stop_threshold
    skip = SKIP_THRESHOLD if skip_threshold is None else skip_threshold
    accidents = [item["sample_id"] for item in pool if item["folder_label"] == "accident"]
    normals = [item["sample_id"] for item in pool if item["folder_label"] == "normal"]
    mode = f"Đối chiếu bộ đã lưu {replay}" if replay else "Ngẫu nhiên, không cố định seed"
    speedup = base_time / prop_time if prop_time > 0 else None
    speed_text = f"{speedup:.2f} lần" if speedup is not None else "Không áp dụng"
    top = lambda rows: [(row["sample_id"], row["folder_label"], round(row["score"], 4)) for row in rows[:k]]
    record = {
        "run_id": run_id,
        "completed_at": now.isoformat(timespec="microseconds"),
        "mode": "replay" if replay else "random",
        "replay": replay,
        "method": method,
        "model": MODEL_NAME,
        "device": str(device),
        "stop_threshold": stop,
        "skip_threshold": skip,
        "k": k,
        "pool": [{"sample_id": item["sample_id"], "folder_label": item["folder_label"], "frame_count": len(item["frames"])} for item in pool],
        "baseline": {"checked_frames": base_frames, "elapsed_seconds": base_time, "results": base_res},
        "proposed": {"checked_frames": prop_frames, "elapsed_seconds": prop_time, "results": prop_res},
        "speedup": speedup,
    }
    lines = [
        f"=== LƯỢT CHẠY TỰ ĐỘNG {run_id} ===",
        f"Thời điểm hoàn tất: {now.isoformat(timespec='seconds')}",
        f"Chế độ: {mode}; phương pháp đề xuất: {method}",
        f"Cấu hình: ngưỡng dừng s > {stop:.1%}; mức bỏ qua {skip:.0%}; K={k}; thiết bị={device}",
        f"{len(pool)} video dùng chung ({len(accidents)} nhãn tai nạn, {len(normals)} nhãn bình thường):",
        f"  - Tai nạn: {accidents}",
        f"  - Bình thường: {normals}",
        f"Baseline: {base_frames} frame | {base_time:.2f}s | Top{k} = {top(base_res)}",
        f"Proposed: {prop_frames} frame | {prop_time:.2f}s | Top{k} = {top(prop_res)}",
        f"Tăng tốc (Baseline / Proposed): {speed_text}",
        "Thời gian trên không gồm nạp model và khởi động. Vượt ngưỡng chỉ cho phép dừng tìm sớm, không phải nhãn xác minh.",
    ]
    for title, results in (("BASELINE", base_res), ("ĐỀ XUẤT", prop_res)):
        lines += ["", f"Xếp hạng đầy đủ: {title}", "Hạng | Mã video | Nhãn dữ liệu | Điểm | Frame tốt nhất đã tìm | Đạt điều kiện dừng"]
        for rank, row in enumerate(results, 1):
            reached = row.get("reached_stop_threshold", row.get("is_accident", False))
            lines.append(f"{rank} | {row['sample_id']} | {row['folder_label']} | {row['score']:.4f} | {row['best_frame']} | {'Có' if reached else 'Chưa'}")
    lines += ["", "RUN_RESULT " + json.dumps(record, ensure_ascii=False)]
    previous = path.read_bytes() if path.exists() else b""
    separator = "" if not previous else ("\n" if previous.endswith(b"\n") else "\n\n")
    start_line = len(previous.splitlines()) + 2 if previous else 1
    with path.open("a", encoding="utf-8", newline="") as handle:
        handle.write(separator + "\n".join(lines) + "\n")
    print(f"\nĐã nối kết quả lượt {run_id} vào '{path}'. Các lượt trước được giữ nguyên.")
    return run_id, path, start_line


def main():
    global FRAMES_DIR, LOCAL_MODEL_DIR, ACCIDENT_THRESHOLD
    parser = argparse.ArgumentParser(description="Mặc định chọn ngẫu nhiên 10 video, không cố định seed; baseline và phương pháp đề xuất chạy trên cùng bộ video.")
    parser.add_argument("--replay", type=int, choices=(1, 2, 3), help="Tùy chọn đối chiếu số liệu cũ: dùng lại bộ 1, 2 hoặc 3; bỏ tùy chọn này để chạy bộ ngẫu nhiên")
    parser.add_argument("--method", choices=("initial", "improved"), default="improved", help="initial: cây ưu tiên cũ (50%%); improved: chia đôi theo điểm biên (30%%)")
    parser.add_argument("--frames-dir", default=FRAMES_DIR, help="Thư mục chứa accident/ và normal/ đã tách frame")
    parser.add_argument("--model-dir", default=LOCAL_MODEL_DIR, help="Thư mục cache CLIP")
    parser.add_argument("--stop-threshold", type=float, default=ACCIDENT_THRESHOLD, help="Ngưỡng dừng trong [0, 1]; dừng khi điểm lớn hơn ngưỡng, mặc định 0.8")
    parser.add_argument("--output", default=str(PROJECT_DIR / "selected_draft.csv"), help="Đường dẫn CSV nháp; mặc định ở thư mục gốc bài nộp")
    parser.add_argument("--log-file", default=str(LOG_FILE), help="File nhật ký được nối thêm sau mỗi lượt; giữ mọi kết quả cũ")
    args = parser.parse_args()
    if not 0.0 <= args.stop_threshold <= 1.0:
        parser.error("--stop-threshold phải nằm trong [0, 1]")
    ACCIDENT_THRESHOLD = args.stop_threshold
    FRAMES_DIR = args.frames_dir
    LOCAL_MODEL_DIR = args.model_dir
    skip_threshold = INITIAL_SKIP_THRESHOLD if args.method == "initial" else SKIP_THRESHOLD
    pool = load_replay_pool(args.replay) if args.replay else load_random_pool()
    if not pool:
        print(f"Không tìm thấy ảnh trong '{FRAMES_DIR}'.")
        return

    if args.replay:
        print(f"Chạy lại bộ {args.replay}: {len(pool)} video, giữ nguyên danh sách cũ.")
    else:
        print(f"Đã chọn ngẫu nhiên {len(pool)} video (không cố định seed):")
    print([x["sample_id"] for x in pool])
    print(f"Ngưỡng dừng tìm kiếm: s > {ACCIDENT_THRESHOLD:.1%}. Kết quả vẫn được xếp hạng theo điểm.")

    model, processor, device = load_clip()
    # Khởi động bằng 1 ảnh
    _ = score_frame(pool[0]["frames"][0], model, processor, device)

    print("\nĐang chạy Cách 1 (Tuần tự)...")
    base_res, base_time, base_frames = run_baseline_sequential(pool, model, processor, device, skip_threshold=skip_threshold)

    print(f"Đang chạy Cách 2 ({args.method}; ngưỡng bỏ qua {skip_threshold:.0%})...")
    proposed_function = run_initial_tree if args.method == "initial" else run_proposed_tree
    prop_res, prop_time, prop_frames = proposed_function(pool, model, processor, device)

    if args.replay:
        print(f"\n=== KẾT QUẢ ĐỐI CHIẾU BỘ ĐÃ LƯU {args.replay} ===")
    else:
        print("\n=== KẾT QUẢ LƯỢT NGẪU NHIÊN HIỆN TẠI ===")
        print("Bảng trong README là kết quả các lượt đã lưu; lượt ngẫu nhiên hiện tại có thể dùng bộ video khác.")
    print(f"Cấu hình cùng lượt: mức bỏ qua {skip_threshold:.0%}; dừng khi điểm > {ACCIDENT_THRESHOLD:.1%}.")

    print_summary("CÁCH 1: BASELINE (TUẦN TỰ)", base_res)
    print_summary(f"CÁCH 2: PROPOSED ({args.method.upper()})", prop_res)

    print("\n=== SO SÁNH TỐC ĐỘ ===")
    print(f"Baseline : {base_frames} ảnh đã kiểm | {base_time:.2f} giây")
    print(f"Proposed : {prop_frames} ảnh đã kiểm | {prop_time:.2f} giây")
    if prop_time > 0:
        print(f"Tỷ lệ tốc độ (Baseline / Proposed): {base_time / prop_time:.2f}x")

    run_id, log_path, start_line = append_run_log(
        pool, base_res, base_time, base_frames, prop_res, prop_time, prop_frames, TOP_K,
        method=args.method, replay=args.replay, stop_threshold=ACCIDENT_THRESHOLD,
        skip_threshold=skip_threshold, device=device, log_file=args.log_file,
    )
    try:
        reference = os.path.relpath(log_path.resolve(), Path(args.output).resolve().parent).replace("\\", "/")
    except ValueError:
        reference = log_path.resolve().as_posix()
    save_draft_csv(base_res, prop_res, TOP_K, out_file=args.output, reference=f"{reference}#L{start_line}", run_id=run_id, pool=pool)
    print(f"CSV lưu các lượt theo run_id; lượt vừa thêm: {run_id}. Xem file nhật ký để đọc toàn bộ kết quả.")


if __name__ == "__main__":
    main()