import os
import cv2

INPUT_DIR = os.path.join("dataset", "videos_pool")
OUTPUT_DIR = os.path.join("dataset", "frames_pool")
NUM_FRAMES = 30


def extract_30_frames(video_path, out_folder):
    os.makedirs(out_folder, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[Lỗi] Không mở được video: {video_path}")
        return

    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        # Đếm thủ công nếu metadata không có tổng số frame
        total = 0
        while True:
            ret, _ = cap.read()
            if not ret:
                break
            total += 1
        cap.release()
        cap = cv2.VideoCapture(video_path)

    if total == 0:
        print(f"[Lỗi] Video rỗng: {video_path}")
        cap.release()
        return

    # Tính 30 vị trí frame trải đều từ đầu đến cuối video
    if total == 1:
        target_indices = [0] * NUM_FRAMES
    else:
        target_indices = [
            int(i * (total - 1) / (NUM_FRAMES - 1)) for i in range(NUM_FRAMES)
        ]

    # Đếm số lần cần lưu tại mỗi vị trí (phòng trường hợp video < 30 frame)
    need_at = {}
    for idx in target_indices:
        need_at[idx] = need_at.get(idx, 0) + 1

    saved = 0
    frame_idx = 0
    last_frame = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        last_frame = frame
        count = need_at.get(frame_idx, 0)
        for _ in range(count):
            saved += 1
            out_path = os.path.join(out_folder, f"frame_{saved:02d}.jpg")
            cv2.imwrite(out_path, frame)
        frame_idx += 1

    # Nếu video bị thiếu vài frame ở cuối so với metadata thì bù bằng frame cuối
    while saved < NUM_FRAMES and last_frame is not None:
        saved += 1
        out_path = os.path.join(out_folder, f"frame_{saved:02d}.jpg")
        cv2.imwrite(out_path, last_frame)

    cap.release()
    print(f"[Xong] {video_path} -> {saved} frame tại {out_folder}")


def main():
    for label in ["accident", "normal"]:
        in_sub = os.path.join(INPUT_DIR, label)
        if not os.path.exists(in_sub):
            continue
        for fname in sorted(os.listdir(in_sub)):
            if not fname.lower().endswith(".mp4"):
                continue
            video_path = os.path.join(in_sub, fname)
            video_name = os.path.splitext(fname)[0]
            out_folder = os.path.join(OUTPUT_DIR, label, video_name)
            extract_30_frames(video_path, out_folder)

    print(f"\nHoàn tất! Tất cả frame đã lưu trong: {os.path.abspath(OUTPUT_DIR)}")


if __name__ == "__main__":
    main()