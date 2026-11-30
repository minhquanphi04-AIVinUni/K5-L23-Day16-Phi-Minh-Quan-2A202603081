import json
import os
import shutil
import urllib.request

ACCIDENT_DATASET = "6k5cqt/dada-dataset"
NORMAL_DATASET = "vijpandaturtle/roadscapes-video"

NUM_ACCIDENT = 5
NUM_NORMAL = 15

OUT_DIR = os.path.join("dataset", "videos_pool")
ACCIDENT_DIR = os.path.join(OUT_DIR, "accident")
NORMAL_DIR = os.path.join(OUT_DIR, "normal")


def fetch_file_list(dataset_id):
    api_url = f"https://huggingface.co/api/datasets/{dataset_id}"
    req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return [item["rfilename"] for item in data.get("siblings", [])]


def download_file(dataset_id, remote_path, local_path):
    if os.path.exists(local_path):
        print(f"[Bỏ qua - đã có] {local_path}")
        return
    url = f"https://huggingface.co/datasets/{dataset_id}/resolve/main/{remote_path}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    print(f"[Đang tải] {remote_path} -> {local_path}")
    with urllib.request.urlopen(req, timeout=60) as resp, open(local_path, "wb") as f:
        shutil.copyfileobj(resp, f)


def pick_diverse_normal_clips(files, limit):
    mp4s = sorted(f for f in files if f.endswith(".mp4"))
    picked = []
    seen_folders = set()
    # Ưu tiên mỗi cảnh (thư mục) lấy 1 clip để đa dạng góc quay
    for f in mp4s:
        folder = os.path.dirname(f)
        if folder not in seen_folders:
            seen_folders.add(folder)
            picked.append(f)
            if len(picked) == limit:
                return picked
    # Nếu ít hơn limit thư mục thì lấy bổ sung thêm
    for f in mp4s:
        if f not in picked:
            picked.append(f)
            if len(picked) == limit:
                return picked
    return picked


def main():
    os.makedirs(ACCIDENT_DIR, exist_ok=True)
    os.makedirs(NORMAL_DIR, exist_ok=True)

    print("Đang lấy danh sách video tai nạn...")
    acc_all = fetch_file_list(ACCIDENT_DATASET)
    acc_files = sorted(f for f in acc_all if f.endswith("/gt.mp4"))[:NUM_ACCIDENT]

    print("Đang lấy danh sách video bình thường...")
    norm_all = fetch_file_list(NORMAL_DATASET)
    norm_files = pick_diverse_normal_clips(norm_all, NUM_NORMAL)

    print(f"Chuẩn bị tải {len(acc_files)} video tai nạn và {len(norm_files)} video bình thường.\n")

    for i, remote in enumerate(acc_files, 1):
        # Vì file gốc đều tên gt.mp4 nên đổi tên thành acc_01.mp4, acc_02.mp4...
        local_name = f"acc_{i:02d}.mp4"
        download_file(ACCIDENT_DATASET, remote, os.path.join(ACCIDENT_DIR, local_name))

    for remote in norm_files:
        local_name = os.path.basename(remote)
        download_file(NORMAL_DATASET, remote, os.path.join(NORMAL_DIR, local_name))

    print("\nHoàn tất! Thư mục video:")
    print(f"- Tai nạn ({len(acc_files)}): {os.path.abspath(ACCIDENT_DIR)}")
    print(f"- Bình thường ({len(norm_files)}): {os.path.abspath(NORMAL_DIR)}")


if __name__ == "__main__":
    main()