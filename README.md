# Day 16 · Đề B · Tìm tình huống hiếm từ mô tả - Nhóm Phí Minh Quân - 2A202603081

## Báo cáo thực nghiệm

**Tên nhóm:** `Phi Minh Quan-2A202603081`. **Tên thành viên:** Đinh Quang Thắng; Lê Văn Trung Tính; Nguyễn Văn Hùng; Phí Minh Quân; Thạch Trung Đức.

Trạng thái hiện tại: **đã hoàn thành phần thực nghiệm (completed)**. Báo cáo dùng kho 20 video và 600 frame đã tách. Phần đối chứng chính so baseline với phương pháp đề xuất hiện tại ở cùng cấu hình 30%; kết quả cấu hình 50% được lưu riêng trong mục lịch sử. Minh chứng chi tiết gồm đủ ba lượt và toàn bộ bộ đầu vào của từng lượt.

### Các tệp trong bài nộp

Bản thuyết minh ý tưởng nộp bài: [Y_TUONG.md](Y_TUONG.md).

| Tệp | Nội dung |
| --- | --- |
| `submission.json` | Giữ schema và track của bài; `evaluation_unit = clip`, `k = 5`, cấu hình bản cải tiến và cách đối chiếu bản ban đầu. |
| `data_manifest.csv` | Đủ 20 video, nguồn gốc từng mẫu, đường dẫn tại nguồn, SHA-256 của video, thông tin quyền sử dụng và mã nhóm cảnh. |
| `dataset/videos_pool/` | 5 video tai nạn và 15 video bình thường. |
| `dataset/frames_pool/` | 30 frame cho mỗi video, tổng cộng 600 ảnh JPEG. |
| `scripts/run_clip_experiment.py` | Mã nguồn đầy đủ để người chấm chạy thử baseline và phương pháp đề xuất với dữ liệu đi kèm. |
| `evidence/selected.csv` | Đủ 3 lượt, mỗi lượt 10 dòng Top 5 của hai phương pháp; cột reference dẫn tới danh sách 10 video, điểm và frame của từng lượt. |
| `evidence/verification_criteria.csv` | Tiêu chí quan sát va chạm/ngã đổ và loại trừ tình huống dễ nhầm. |
| `evidence/review_log.csv` | Nguồn nhãn từ hồ sơ xác minh trước và phân loại hai thư mục do nhóm xác nhận; không dùng điểm CLIP làm nhãn. |
| `evidence/error_analysis.csv` | Kết quả điểm cao nhưng xác minh sai nội dung và khác biệt phạm vi frame ở `acc_01`; không coi việc chưa đạt ngưỡng dừng là lỗi. |
| `evidence/contributions.csv` | Họ tên 5 thành viên theo mã M1–M5, đầu việc và đường dẫn sản phẩm. |
| `scripts/ket_qua_cac_lan_chay.txt` | Script tự nối kết quả mỗi lượt: mã lượt, thời điểm, bộ video, tham số, số frame, thời gian, Top 5 và xếp hạng đầy đủ; giữ nguyên mọi lượt cũ. |

### Vấn đề và nghiên cứu

- **Ngưỡng dừng tùy chỉnh:** τ là mức điểm do nhóm lựa chọn để tiết kiệm thời gian khi đã gặp frame đạt yêu cầu; các lượt đo dùng τ = 80%. Có thể tăng hoặc giảm τ theo mức điểm mong muốn và thời gian tìm kiếm. Clip chưa vượt τ vẫn được xếp hạng; không kết luận đúng/sai nội dung từ điều kiện dừng.

- **Tình huống cần tìm:** Tai nạn giao thông từ camera hành trình: phương tiện va chạm hoặc mất lái/ngã đổ xuống đường. Tình huống này thuộc nhóm **phương tiện bị tai nạn** trong `guideline.md`; đợt thực nghiệm không mở rộng sang động vật, hàng hóa rơi vãi hay các tình huống khác của guideline.
- **Đơn vị đánh giá:** `clip`, vì cần xem diễn biến để phân biệt tai nạn với phanh gấp, xe dừng hoặc kẹt xe. Ảnh frame là đầu vào của CLIP, còn kết quả đúng/sai được tính theo clip.
- **Giả thuyết so sánh:** Chọn một phần frame theo điểm CLIP có thể giảm số lần suy luận so với quét tuần tự. Cần đồng thời đo số frame, thời gian, precision@5 và các ca bỏ sót; không giả định trước rằng giảm frame vẫn tìm đủ mọi tai nạn.
- **Mô hình và điểm đánh giá:** Dùng `openai/clip-vit-base-patch32` với hai prompt giữ nguyên ở mọi phương pháp:

  ```text
  a dashcam photo of a traffic accident, car crash or vehicle collision
  a dashcam photo of normal smooth traffic driving on the road
  ```

  Điểm là softmax của prompt tai nạn trong hai prompt trên. Cách viết phần trăm trong báo cáo biểu thị điểm CLIP, chưa phải xác suất tai nạn được hiệu chỉnh.
- **Tài liệu tham khảo:** Radford et al. (2021), *Learning Transferable Visual Models From Natural Language Supervision* (CLIP) — https://arxiv.org/abs/2103.00020.
- **Tiêu chí quan sát:** `C1`: thấy va chạm vật lý hoặc phương tiện ngã đổ; `C2`: xác nhận không chỉ là ánh đèn, phanh gấp, xe đứng yên hay kẹt xe. Xem [evidence/verification_criteria.csv](evidence/verification_criteria.csv). Các quyết định `verified` của ba lượt được đối chiếu với [nhật ký xác minh và nhãn nhóm xác nhận](evidence/review_log.csv).

- **Thuật toán baseline — quét tuần tự:**
  1. Kiểm tra từ frame 1 đến frame 30, lưu điểm cao nhất và frame tương ứng.
  2. Gặp frame có điểm **vượt ngưỡng dừng τ** thì dừng tìm thêm frame. Mặc định τ = 80%; cờ `is_accident` là tên trường cũ ghi nhận đạt điều kiện dừng, không phải nhãn xác minh tai nạn.
  3. Sau 15 frame đầu, nếu điểm cao nhất dưới ngưỡng bỏ qua thì dừng; nếu không, tiếp tục quét. **Đợt ban đầu dùng ngưỡng 50%; đợt chạy cùng bản cải tiến dùng 30%.**
  4. Xếp hạng các clip theo điểm cao nhất đã tìm được và lấy Top 5.

- **Thuật toán đề xuất ban đầu — cây nhị phân với hàng đợi ưu tiên:**
  1. Bắt đầu ở frame giữa của đoạn `1–30`, tức frame **15**.
  2. Chia thành `1–15` và `16–30`, dùng frame giữa của từng nửa làm đại diện: lần đầu là **8 và 23**.
  3. Đưa cả hai đoạn vào hàng đợi ưu tiên `heapq` theo điểm đại diện. Mỗi lần lấy đoạn có điểm cao nhất đang chờ, rồi tiếp tục chia đôi và chấm các frame giữa của hai đoạn con. Đây là ưu tiên giữa các đoạn trong hàng đợi, không bắt buộc đi hết một nhánh trước.
  4. Khi đã xuống lá đầu tiên mà điểm cao nhất từng kiểm tra vẫn **<50%**, bỏ qua clip. Nếu chưa phải dừng sớm, tiếp tục xét hàng đợi. Gặp điểm **>80%** thì dừng ngay; frame đã chấm được lưu cache.
  5. Hạn chế cần cải tiến: không chấm ngay hai đầu clip; cơ chế cắt sớm có thể bỏ qua đoạn còn lại. Trong log, `acc_05` không vào Top 5 ở cả bộ 2 và bộ 3.

- **Thuật toán cải tiến — giữ frame điểm cao và chia đôi để chọn nhánh:**
  1. Kiểm tra frame 1 và 30; nếu chưa gặp điểm >80%, kiểm tra thêm frame 15 và 16. Gọi s(i) là điểm CLIP của frame i.
  2. So s(1), s(30), s(15), s(16). Nếu 1 hoặc 15 cao nhất thì ưu tiên 1–15; nếu 16 hoặc 30 cao nhất thì ưu tiên 16–30. Khi hai nửa bằng điểm, chọn nửa trái.
  3. Trong nửa được chọn, giữ frame có điểm cao nhất làm đại diện. Mỗi lần chia tiếp, kiểm tra thêm hai frame sát chỗ chia, so với frame đại diện đang giữ rồi chọn nửa chứa điểm cao nhất.
  4. Ví dụ, nếu frame 1 thắng lần chia đầu, xét đoạn 1–15 bằng cách chia thành 1–7 và 8–15. Giữ frame 1, kiểm tra thêm 7 và 8, rồi so s(1), s(7), s(8). Nếu 1 hoặc 7 cao nhất thì chọn 1–7; chỉ khi 8 cao nhất mới chọn 8–15.
  5. Nếu frame 8 thắng và đã chọn 8–15, giữ frame 8, kiểm tra thêm 11 và 12, rồi so s(8), s(11), s(12). Nếu 8 hoặc 11 cao nhất thì chọn 8–11; nếu 12 cao nhất thì chọn 12–15. Frame thắng được giữ làm đại diện cho lần chia tiếp; lặp lại đến khi còn một frame.
  6. Sau khi đi hết nhánh ưu tiên, quay lại nửa còn lại của lần chia đầu nếu điểm đại diện của nó ≥30% và chưa gặp điểm >80%. Quy tắc quay lại chỉ áp dụng ở lần chia đầu. Khi chuyển nhánh, dùng frame đại diện của chính nhánh đó.
  7. Nhánh ưu tiên đầu tiên vẫn được đi đến lá dù điểm đại diện dưới 30%. Đoạn có số frame lẻ chia phần nguyên cho nửa trái. Gặp điểm >80% thì dừng ngay; đúng 80% chưa dừng. Dùng lại điểm đã có trong cache.
  8. Giới hạn: điểm không đơn điệu; điểm biên thấp không bảo đảm bên trong đoạn không có đỉnh cao. Các đoạn được chọn phụ thuộc điểm thực tế, không phải một chuỗi vị trí cố định.

### Dữ liệu và quyền sử dụng

<a id="xac-minh-nhan"></a>
**Cơ sở nhãn xác minh:** Nhóm labday16 xác nhận đã xem từng clip khi phân loại vào hai thư mục accident (tai nạn) và normal (bình thường). Các nhãn này làm căn cứ đúng/sai cho kết quả tìm kiếm; nhật ký review_log.csv ghi rõ nguồn hồ sơ trước hoặc xác nhận của nhóm. Vượt ngưỡng dừng không tự quyết định nhãn.

| Nội dung | Thông tin thực tế |
| --- | --- |
| Dataset đang dùng | `dataset/videos_pool/` và `dataset/frames_pool/`, thay bốn thư mục ảnh cũ. Không dùng ảnh của dataset cũ để tính kết quả trong báo cáo này. |
| Nguồn video | 5 clip từ `6k5cqt/dada-dataset`, 15 clip từ `vijpandaturtle/roadscapes-video`, phiên bản `main` trên Hugging Face. Đường dẫn gốc cụ thể của từng video nằm trong manifest. |
| Số mẫu và nhãn | 20 clip: `acc_01` đến `acc_05` mang nhãn tai nạn; 15 clip `Sequence_*` mang nhãn bình thường. Mỗi clip có đúng 30 frame, tổng cộng 600 frame. |
| Thời lượng | Đã kiểm tra metadata: cả 20 clip dài **5,00 giây**, FPS nguồn 24 hoặc 30. Lấy 30 frame trải đều tương đương khoảng 6 frame/giây; không bảo đảm bắt được mọi sự kiện ngắn. |
| Nhóm cảnh | 20 mã `group_id` trong manifest; mỗi bộ chọn 10 clip có 10 mã nhóm khác nhau. Trong Top 5 của từng cách có 5 mã nhóm, `unknown = 0`. Các mã này không tự chứng minh tính độc lập thống kê của dữ liệu. |
| Chọn kho và tránh nhầm tập | Mặc định mỗi lượt chạy chọn ngẫu nhiên 10/20 clip, không cố định seed, dùng một bộ chung cho baseline và phương pháp đề xuất. Ba danh sách đã lưu chỉ dùng khi chọn --replay để đối chiếu số liệu báo cáo. Không huấn luyện lại mô hình; tất cả mẫu mang role = pool. |
| Mức độ trùng giữa các bộ | Ba bộ có clip trùng nhau, tổng cộng 19 clip khác nhau; không coi chúng là ba tập kiểm thử độc lập. |
| Quyền sử dụng | Metadata công khai của cả hai dataset ghi `CC-BY-NC-4.0`; manifest ghi `rights_status=allowed`, `approved_use=lab`, `share_allowed=yes` theo phạm vi giấy phép. SHA-256 được tính từ video đã đưa vào bài. |

- **Nguồn trực tiếp:** [DADA-2000 Processed Subset](https://huggingface.co/datasets/6k5cqt/dada-dataset), [Roadscapes Video Dataset](https://huggingface.co/datasets/vijpandaturtle/roadscapes-video).
- **Bảng minh chứng chính:** Dùng đủ ba lượt đã lưu. Mỗi lượt ghi rõ 10 video đầu vào và Top 5 hai phương pháp; selected.csv có 30 dòng. Manifest bao phủ cả 20 mẫu.

### Cài đặt và chạy lại

- **Môi trường và phiên bản thư viện:** Python 3.10, CPU, `torch==2.12.0+cpu`, `transformers==5.20.2`, `pillow==12.1.1`, `opencv-python`.
- **Đường dẫn mã nguồn:** [scripts/downloaded_video.py](scripts/downloaded_video.py), [scripts/extract_frames.py](scripts/extract_frames.py), [scripts/run_clip_experiment.py](scripts/run_clip_experiment.py). Mã nguồn giữ cả `run_initial_tree` và `run_proposed_tree`; baseline dùng ngưỡng phù hợp với đợt so sánh.
- **Chạy thử mã nguồn:** [scripts/run_clip_experiment.py](scripts/run_clip_experiment.py) là file đầy đủ, không cần nhập mã từ notebook. Có thể chạy từ thư mục gốc bài nộp:

  ```cmd
  python scripts/run_clip_experiment.py --help
  python scripts/run_clip_experiment.py
  ```

  Script tự tìm `dataset/frames_pool` theo vị trí bài nộp, nên vẫn nhận đúng dữ liệu khi gọi bằng đường dẫn đầy đủ từ thư mục khác. Mỗi lần chạy mặc định chọn ngẫu nhiên 10 video từ kho 20 video, không cố định seed; baseline và phương pháp đề xuất dùng chung bộ vừa chọn. Chỉ dùng --replay khi muốn đối chiếu một bộ đã lưu trong báo cáo. Dùng `--output` để chọn nơi xuất CSV nháp; mặc định là `selected_draft.csv` ở thư mục gốc bài nộp. CSV minh chứng trong evidence không bị ghi đè. Model CLIP dùng cache sẵn có nếu tìm thấy; lần đầu chưa có cache cần mạng để tải model hoặc chỉ định cache bằng `--model-dir`. Xem `--help` không yêu cầu nạp model hay thư viện ML.

- **Chuẩn bị thư viện nếu máy chưa có:**

  ```cmd
  python -m pip install opencv-python pillow==12.1.1 transformers==5.20.2
  python -m pip install torch==2.12.0 --index-url https://download.pytorch.org/whl/cpu
  ```

- **Chạy tại thư mục gốc của bài nộp**, nơi có `dataset/`, `submission.json` và `README.md`. Dataset đã được đặt sẵn; chỉ tải/tách lại khi cần:

  ```cmd
  python scripts/downloaded_video.py
  python scripts/extract_frames.py
  ```

- **Đối chiếu log cũ (tùy chọn): thuật toán ban đầu và baseline ngưỡng 50% trên bộ 3:**

  ```cmd
  python scripts/run_clip_experiment.py --replay 3 --method initial --model-dir ../clip_model
  ```

- **Đối chiếu log cũ (tùy chọn): thuật toán cải tiến và baseline ngưỡng 30% trên bộ 3:**

  ```cmd
  python scripts/run_clip_experiment.py --replay 3 --method improved --model-dir ../clip_model
  ```

- **Chạy bộ 1 hoặc 2:** Thay `--replay 3` bằng `--replay 1` hoặc `--replay 2`. `--frames-dir` mặc định là `dataset/frames_pool`; có thể truyền đường dẫn khác. `--model-dir` là thư mục cache CLIP; các lệnh trên dùng cache đã có ở thư mục cha. Nếu dùng cache khác, sửa giá trị này cho đúng. Khi đã có cache đầy đủ, có thể đặt `HF_HUB_OFFLINE=1` để chạy ngoại tuyến.
- **Điều chỉnh ngưỡng dừng khi chạy:** Thêm `--stop-threshold 0.85` để đặt điều kiện điểm >85%, hoặc `--stop-threshold 0.75` để đặt >75%. Mặc định là 0.8. Giá trị hợp lệ từ 0 đến 1; cùng tham số được dùng cho cả baseline và proposed. Đổi tham số có thể làm thay đổi thời gian và thứ hạng nên cần đo lại; các cấu hình khác chưa có số liệu trong bảng.

- **K và seed:** K = 5; không cố định seed khi chạy ngẫu nhiên. Mỗi lượt bốc lại 10 clip rồi dùng chung cho hai phương pháp. Các bảng trong báo cáo ghi ba lượt đã đo trước đó; --replay chỉ là tùy chọn để đối chiếu các lượt này.
- **Đầu ra tự động sau mỗi lượt:** selected_draft.csv giữ các lượt cũ và thêm 10 dòng mới, gồm run_id, toàn bộ 10 file đầu vào, điểm, frame và Top 5 hai phương pháp. Nhãn verified lấy theo hai thư mục mà nhóm đã phân loại; không lấy theo ngưỡng dừng. Dòng cũ chưa từng có mã lượt được giữ với run_id=legacy-before-run-ids, không tự bù bộ đầu vào thiếu. Script đồng thời nối toàn bộ kết quả vào scripts/ket_qua_cac_lan_chay.txt; các cột reference trỏ đúng khối log. Có thể đổi nơi lưu bằng --output và --log-file. File evidence/selected.csv là bộ minh chứng đã chuẩn bị từ ba lượt lưu, không bị script ghi đè.

<a id="doi-chung-va-ket-qua"></a>
### Đối chứng và kết quả

**Bảng đối chứng chính của báo cáo:** Baseline quét tuần tự và thuật toán đề xuất hiện tại cùng dùng ngưỡng bỏ qua **30%**, ngưỡng dừng **τ = 80%**, K = 5 và cùng danh sách video trong mỗi bộ. Toàn bộ số liệu chính dưới đây cùng một đợt đo; cũng là số liệu dùng trong Y_TUONG.md.

**Nguồn số liệu:** Các khối **CHẠY LẠI BỘ 1, 2, 3 VỚI THUẬT TOÁN MỚI** trong [nhật ký thực nghiệm](scripts/ket_qua_cac_lan_chay.txt). Kết quả thử nghiệm cấu hình 50% được đặt riêng ở cuối mục này.

**Khi chạy thử mã nguồn:** Lệnh mặc định chọn một bộ ngẫu nhiên mới, nên số frame, thời gian và Top 5 có thể khác bảng lưu trong báo cáo. Baseline và đề xuất luôn dùng chung bộ vừa chọn. Dùng --replay 1, 2 hoặc 3 khi cần đối chiếu đúng danh sách của một bộ đã lưu; thời gian vẫn có thể thay đổi theo tải máy.

#### 1. Các bộ dữ liệu đã dùng để đo

| Bộ đã lưu | Tổng clip | Clip tai nạn | Clip bình thường |
| --- | ---: | ---: | ---: |
| 1 | 10 | 0 | 10 |
| 2 | 10 | 3 | 7 |
| 3 | 10 | 4 | 6 |

Ba bộ có clip trùng nhau và bao phủ 19 clip khác nhau. Danh sách cụ thể nằm trong log và REPLAY_POOLS của mã nguồn. Cả ba lượt đều có bảng đầu vào và Top 5 riêng bên dưới; evidence/selected.csv có đủ 30 dòng.

#### 2. Thời gian và số frame: baseline so với đề xuất

| Bộ | Baseline: frame | Baseline: giây | Đề xuất: frame | Đề xuất: giây | Tăng tốc so với baseline cùng lượt |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 246 | 87,93 | 84 | 35,35 | 2,49 lần |
| 2 | 196 | 88,36 | 84 | 35,45 | 2,49 lần |
| 3 | 179 | 76,23 | 92 | 39,76 | 1,92 lần |
| Tổng | 621 | 252,52 | 260 | 110,56 | 2,28 lần |

**Kết quả chính:** Đề xuất dùng **260 frame so với 621 frame của baseline**, giảm **58,13%** số lần suy luận; tổng thời gian **110,56 giây so với 252,52 giây**, nhanh hơn khoảng **2,28 lần**. Mọi tỷ lệ trong đoạn này đều so đề xuất với baseline của cùng cấu hình 30%.

#### 3. Chất lượng Top 5 của cùng đợt đo

Precision@5 = số clip đúng trong Top 5 / 5. Recall@5 = số clip tai nạn trong Top 5 / tổng clip tai nạn trong bộ. Điểm đạt ngưỡng dừng chỉ điều khiển thời gian tìm kiếm; độ đúng vẫn theo xác minh nội dung.

| Bộ | Precision@5 baseline | Precision@5 đề xuất | Recall@5 baseline | Recall@5 đề xuất |
| --- | --- | --- | --- | --- |
| 1 | 0/5 (0%) | 0/5 (0%) | Không áp dụng | Không áp dụng |
| 2 | 3/5 (60%) | 3/5 (60%) | 3/3 | 3/3 |
| 3 | 4/5 (80%) | 4/5 (80%) | 4/4 | 4/4 |

Trong các bộ đã thử, đề xuất giữ cùng số clip đúng trong Top 5 như baseline. Mỗi lượt có 5 kết quả cho từng phương pháp, gồm 5 mã nhóm cảnh, unknown = 0. Nhãn xác minh lấy từ hồ sơ đã có và phân loại hai thư mục mà nhóm đã xác nhận; không suy ra từ điểm CLIP.

#### 4. Minh chứng đầy đủ theo từng lượt

[evidence/selected.csv](evidence/selected.csv) có **30 dòng = 3 lượt × 2 phương pháp × Top 5**. Bảng dùng đúng năm cột method, rank, sample_id, verified và reference.

**Cách đọc:** Đọc mã lượt luot-1, luot-2 hoặc luot-3 trong reference. Mỗi lượt có 5 hạng cho mỗi phương pháp. Mục README tương ứng liệt kê đủ 10 video. Bảng dưới cho biết toàn bộ bộ đầu vào, không chỉ các clip lọt Top 5.

**Nguồn số liệu:** Đây là ba lượt đối chứng 30%, τ = 80% đã lưu. Bộ đầu vào vốn được chọn ngẫu nhiên, sau đó giữ nguyên để baseline và đề xuất chạy trên cùng bộ. Các bảng thời gian bên dưới ghi số đo ban đầu. CSV nộp dẫn đến lần chạy đối chiếu mới nhất trên cùng ba bộ.

**Lần chạy đối chiếu trên ba bộ cũ**

| Bộ | Baseline (giây) | Đề xuất (giây) | Nhật ký |
|---|---:|---:|---|
| 1 | 95.06 | 35.00 | [Kết quả](scripts/ket_qua_cac_lan_chay.txt#L125) |
| 2 | 82.05 | 34.61 | [Kết quả](scripts/ket_qua_cac_lan_chay.txt#L165) |
| 3 | 73.58 | 37.49 | [Kết quả](scripts/ket_qua_cac_lan_chay.txt#L205) |

<a id="luot-1"></a>
##### Lượt 1 — luot-1

**Thời điểm ghi log:** 2026-11-30 15:43:26. **Bộ đầu vào:** 10 clip, gồm 0 tai nạn và 10 bình thường. Mã dòng nguồn bắt đầu tại [log dòng 28](scripts/ket_qua_cac_lan_chay.txt#L28).

**Toàn bộ 10 video đầu vào dùng chung cho hai phương pháp:**

| STT | File video | Nhãn nhóm đã phân loại | Nhóm cảnh |
| --- | --- | --- | --- |
| 1 | [Sequence_Day_17_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_17_clip1.mp4) | Bình thường | roadscapes-day-17 |
| 2 | [Sequence_Day_11_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_11_clip1.mp4) | Bình thường | roadscapes-day-11 |
| 3 | [Sequence_Day_12_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_12_clip1.mp4) | Bình thường | roadscapes-day-12 |
| 4 | [Sequence_Night_17_clip1.mp4](dataset/videos_pool/normal/Sequence_Night_17_clip1.mp4) | Bình thường | roadscapes-night-17 |
| 5 | [Sequence_Day_9_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_9_clip1.mp4) | Bình thường | roadscapes-day-9 |
| 6 | [Sequence_Night_16_clip1.mp4](dataset/videos_pool/normal/Sequence_Night_16_clip1.mp4) | Bình thường | roadscapes-night-16 |
| 7 | [Sequence_Night_8_clip1.mp4](dataset/videos_pool/normal/Sequence_Night_8_clip1.mp4) | Bình thường | roadscapes-night-8 |
| 8 | [Sequence_Day_15_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_15_clip1.mp4) | Bình thường | roadscapes-day-15 |
| 9 | [Sequence_Night_13_clip1.mp4](dataset/videos_pool/normal/Sequence_Night_13_clip1.mp4) | Bình thường | roadscapes-night-13 |
| 10 | [Sequence_Night_12_clip1.mp4](dataset/videos_pool/normal/Sequence_Night_12_clip1.mp4) | Bình thường | roadscapes-night-12 |

**Top 5 của từng phương pháp trên chính bộ này:**

| Hạng | Baseline: clip / frame | Điểm | Xác minh | Đề xuất: clip / frame | Điểm | Xác minh |
| --- | --- | ---: | --- | --- | ---: | --- |
| 1 | Sequence_Night_16_clip1 / [frame_26.jpg](dataset/frames_pool/normal/Sequence_Night_16_clip1/frame_26.jpg) | 90,74% | false | Sequence_Night_8_clip1 / [frame_30.jpg](dataset/frames_pool/normal/Sequence_Night_8_clip1/frame_30.jpg) | 92,23% | false |
| 2 | Sequence_Night_8_clip1 / [frame_25.jpg](dataset/frames_pool/normal/Sequence_Night_8_clip1/frame_25.jpg) | 88,63% | false | Sequence_Night_16_clip1 / [frame_30.jpg](dataset/frames_pool/normal/Sequence_Night_16_clip1/frame_30.jpg) | 87,84% | false |
| 3 | Sequence_Night_12_clip1 / [frame_06.jpg](dataset/frames_pool/normal/Sequence_Night_12_clip1/frame_06.jpg) | 67,21% | false | Sequence_Night_12_clip1 / [frame_30.jpg](dataset/frames_pool/normal/Sequence_Night_12_clip1/frame_30.jpg) | 59,05% | false |
| 4 | Sequence_Day_15_clip1 / [frame_07.jpg](dataset/frames_pool/normal/Sequence_Day_15_clip1/frame_07.jpg) | 50,92% | false | Sequence_Day_17_clip1 / [frame_25.jpg](dataset/frames_pool/normal/Sequence_Day_17_clip1/frame_25.jpg) | 45,96% | false |
| 5 | Sequence_Night_13_clip1 / [frame_17.jpg](dataset/frames_pool/normal/Sequence_Night_13_clip1/frame_17.jpg) | 48,57% | false | Sequence_Day_9_clip1 / [frame_30.jpg](dataset/frames_pool/normal/Sequence_Day_9_clip1/frame_30.jpg) | 40,62% | false |

**Đối chứng lượt 1:** Baseline 246 frame / 87,93 giây; đề xuất 84 frame / 35,35 giây; tăng tốc 2,49 lần. Precision@5: baseline 0/5, đề xuất 0/5. Có đúng 5 kết quả và 5 nhóm cảnh mỗi phương pháp, unknown = 0.

<a id="luot-2"></a>
##### Lượt 2 — luot-2

**Thời điểm ghi log:** 2026-11-30 15:45:30. **Bộ đầu vào:** 10 clip, gồm 3 tai nạn và 7 bình thường. Mã dòng nguồn bắt đầu tại [log dòng 44](scripts/ket_qua_cac_lan_chay.txt#L44).

**Toàn bộ 10 video đầu vào dùng chung cho hai phương pháp:**

| STT | File video | Nhãn nhóm đã phân loại | Nhóm cảnh |
| --- | --- | --- | --- |
| 1 | [acc_04.mp4](dataset/videos_pool/accident/acc_04.mp4) | Tai nạn | dada-004 |
| 2 | [acc_05.mp4](dataset/videos_pool/accident/acc_05.mp4) | Tai nạn | dada-005 |
| 3 | [acc_03.mp4](dataset/videos_pool/accident/acc_03.mp4) | Tai nạn | dada-003 |
| 4 | [Sequence_Night_8_clip1.mp4](dataset/videos_pool/normal/Sequence_Night_8_clip1.mp4) | Bình thường | roadscapes-night-8 |
| 5 | [Sequence_Day_17_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_17_clip1.mp4) | Bình thường | roadscapes-day-17 |
| 6 | [Sequence_Day_11_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_11_clip1.mp4) | Bình thường | roadscapes-day-11 |
| 7 | [Sequence_Day_fourteen_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_fourteen_clip1.mp4) | Bình thường | roadscapes-day-14 |
| 8 | [Sequence_Day_18_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_18_clip1.mp4) | Bình thường | roadscapes-day-18 |
| 9 | [Sequence_Day_13_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_13_clip1.mp4) | Bình thường | roadscapes-day-13 |
| 10 | [Sequence_Night_17_clip1.mp4](dataset/videos_pool/normal/Sequence_Night_17_clip1.mp4) | Bình thường | roadscapes-night-17 |

**Top 5 của từng phương pháp trên chính bộ này:**

| Hạng | Baseline: clip / frame | Điểm | Xác minh | Đề xuất: clip / frame | Điểm | Xác minh |
| --- | --- | ---: | --- | --- | ---: | --- |
| 1 | Sequence_Night_8_clip1 / [frame_25.jpg](dataset/frames_pool/normal/Sequence_Night_8_clip1/frame_25.jpg) | 88,63% | false | Sequence_Night_8_clip1 / [frame_30.jpg](dataset/frames_pool/normal/Sequence_Night_8_clip1/frame_30.jpg) | 92,23% | false |
| 2 | acc_03 / [frame_05.jpg](dataset/frames_pool/accident/acc_03/frame_05.jpg) | 85,79% | true | acc_03 / [frame_05.jpg](dataset/frames_pool/accident/acc_03/frame_05.jpg) | 85,79% | true |
| 3 | acc_04 / [frame_01.jpg](dataset/frames_pool/accident/acc_04/frame_01.jpg) | 80,24% | true | acc_04 / [frame_01.jpg](dataset/frames_pool/accident/acc_04/frame_01.jpg) | 80,24% | true |
| 4 | acc_05 / [frame_01.jpg](dataset/frames_pool/accident/acc_05/frame_01.jpg) | 72,61% | true | acc_05 / [frame_01.jpg](dataset/frames_pool/accident/acc_05/frame_01.jpg) | 72,61% | true |
| 5 | Sequence_Day_18_clip1 / [frame_02.jpg](dataset/frames_pool/normal/Sequence_Day_18_clip1/frame_02.jpg) | 63,60% | false | Sequence_Day_17_clip1 / [frame_25.jpg](dataset/frames_pool/normal/Sequence_Day_17_clip1/frame_25.jpg) | 45,96% | false |

**Đối chứng lượt 2:** Baseline 196 frame / 88,36 giây; đề xuất 84 frame / 35,45 giây; tăng tốc 2,49 lần. Precision@5: baseline 3/5, đề xuất 3/5. Có đúng 5 kết quả và 5 nhóm cảnh mỗi phương pháp, unknown = 0.

<a id="luot-3"></a>
##### Lượt 3 — luot-3

**Thời điểm ghi log:** 2026-11-30 15:47:26. **Bộ đầu vào:** 10 clip, gồm 4 tai nạn và 6 bình thường. Mã dòng nguồn bắt đầu tại [log dòng 60](scripts/ket_qua_cac_lan_chay.txt#L60).

**Toàn bộ 10 video đầu vào dùng chung cho hai phương pháp:**

| STT | File video | Nhãn nhóm đã phân loại | Nhóm cảnh |
| --- | --- | --- | --- |
| 1 | [acc_02.mp4](dataset/videos_pool/accident/acc_02.mp4) | Tai nạn | dada-002 |
| 2 | [acc_01.mp4](dataset/videos_pool/accident/acc_01.mp4) | Tai nạn | dada-001 |
| 3 | [acc_04.mp4](dataset/videos_pool/accident/acc_04.mp4) | Tai nạn | dada-004 |
| 4 | [acc_05.mp4](dataset/videos_pool/accident/acc_05.mp4) | Tai nạn | dada-005 |
| 5 | [Sequence_Day_13_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_13_clip1.mp4) | Bình thường | roadscapes-day-13 |
| 6 | [Sequence_Day_8_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_8_clip1.mp4) | Bình thường | roadscapes-day-8 |
| 7 | [Sequence_Day_11_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_11_clip1.mp4) | Bình thường | roadscapes-day-11 |
| 8 | [Sequence_Day_fourteen_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_fourteen_clip1.mp4) | Bình thường | roadscapes-day-14 |
| 9 | [Sequence_Day_17_clip1.mp4](dataset/videos_pool/normal/Sequence_Day_17_clip1.mp4) | Bình thường | roadscapes-day-17 |
| 10 | [Sequence_Night_16_clip1.mp4](dataset/videos_pool/normal/Sequence_Night_16_clip1.mp4) | Bình thường | roadscapes-night-16 |

**Top 5 của từng phương pháp trên chính bộ này:**

| Hạng | Baseline: clip / frame | Điểm | Xác minh | Đề xuất: clip / frame | Điểm | Xác minh |
| --- | --- | ---: | --- | --- | ---: | --- |
| 1 | Sequence_Night_16_clip1 / [frame_26.jpg](dataset/frames_pool/normal/Sequence_Night_16_clip1/frame_26.jpg) | 90,74% | false | Sequence_Night_16_clip1 / [frame_30.jpg](dataset/frames_pool/normal/Sequence_Night_16_clip1/frame_30.jpg) | 87,84% | false |
| 2 | acc_01 / [frame_02.jpg](dataset/frames_pool/accident/acc_01/frame_02.jpg) | 81,08% | true | acc_04 / [frame_01.jpg](dataset/frames_pool/accident/acc_04/frame_01.jpg) | 80,24% | true |
| 3 | acc_04 / [frame_01.jpg](dataset/frames_pool/accident/acc_04/frame_01.jpg) | 80,24% | true | acc_05 / [frame_01.jpg](dataset/frames_pool/accident/acc_05/frame_01.jpg) | 72,61% | true |
| 4 | acc_05 / [frame_01.jpg](dataset/frames_pool/accident/acc_05/frame_01.jpg) | 72,61% | true | acc_01 / [frame_23.jpg](dataset/frames_pool/accident/acc_01/frame_23.jpg) | 72,07% | true |
| 5 | acc_02 / [frame_08.jpg](dataset/frames_pool/accident/acc_02/frame_08.jpg) | 70,92% | true | acc_02 / [frame_08.jpg](dataset/frames_pool/accident/acc_02/frame_08.jpg) | 70,92% | true |

**Đối chứng lượt 3:** Baseline 179 frame / 76,23 giây; đề xuất 92 frame / 39,76 giây; tăng tốc 1,92 lần. Precision@5: baseline 4/5, đề xuất 4/5. Có đúng 5 kết quả và 5 nhóm cảnh mỗi phương pháp, unknown = 0.

Nhãn true/false là nhãn nội dung từ phân loại của nhóm, không phải trạng thái vượt ngưỡng dừng. Điểm giữa hai phương pháp có thể khác do kiểm tra các frame khác nhau; cột best_frame và các liên kết frame cho phép đối chiếu cụ thể.

#### 5. Lịch sử thử nghiệm: cấu hình bỏ qua 50%

**Phần lịch sử, tách khỏi bảng đối chứng chính:** Các số dưới đây thuộc thuật toán cây ưu tiên ban đầu và baseline bỏ qua ở mức 50%. Baseline của cấu hình này dùng ít frame hơn baseline 30% vì có thể bỏ qua clip sớm hơn. Vì vậy, các giá trị 201/166/164 không thay thế các giá trị 246/196/179 ở bảng chính.

| Bộ | Baseline 50%: frame / giây | Cây ưu tiên ban đầu 50%: frame / giây | Precision@5 baseline | Precision@5 cây ban đầu | Tăng tốc trong cấu hình 50% |
| --- | --- | --- | --- | --- | --- |
| 1 | 201 / 104,51 | 125 / 53,76 | 0/5 | 0/5 | 1,94 lần |
| 2 | 166 / 77,45 | 86 / 35,75 | 3/5 | 2/5 | 2,17 lần |
| 3 | 164 / 76,08 | 101 / 42,31 | 4/5 | 3/5 | 1,80 lần |

Đối chiếu lịch sử dùng các khối **LẦN CHẠY LÚC 14:24:25, 14:26:48, 14:29:28** trong [log](scripts/ket_qua_cac_lan_chay.txt). Phần thuyết minh ý tưởng và bảng minh chứng hiện tại lấy kết quả của đợt 30%, với cặp baseline–đề xuất tương ứng.

<a id="phan-tich-loi-va-buoc-tiep-theo"></a>
### Phân tích lỗi và bước tiếp theo

1. **Thuật toán ban đầu bỏ sót `acc_05` khỏi Top 5:** Xảy ra ở bộ 2 và bộ 3; precision@5 chỉ đạt 2/5 và 3/5. Cơ chế đại diện bằng frame giữa và cắt sớm dưới 50% là hạn chế của thiết kế; log ban đầu không lưu toàn bộ thứ tự frame để kết luận chi tiết mọi bước đã đi qua. Bản cải tiến kiểm tra frame 1 ngay từ đầu, tìm được **72,6122%** ở `acc_05` và đưa clip này vào Top 5 của cả hai bộ.
2. **Phạm vi frame được khảo sát ở `acc_01`:** Baseline gặp frame 2 với điểm **81,0849%**, phương pháp đề xuất tìm được **72,0729%** tại frame 23; clip vẫn có trong Top 5 của cả hai cách. Điều này phản ánh khác biệt về vị trí đã tìm và khả năng chạm điều kiện dừng, không phải kết luận clip bị phân loại sai. Thứ tự đã kiểm tra là:

   ```text
   1, 30, 15, 16, 22, 23, 26, 27, 24, 25, 7, 8, 11, 12, 9, 10
   ```

   Frame 2 không có trong danh sách. Việc loại nhánh con theo điểm biên có thể bỏ qua một đỉnh cao nằm bên trong đoạn.
3. **Điểm cao khác với xác minh nội dung:** `Sequence_Night_16_clip1` có `verified=false`, dù baseline chấm **90,7377%** và phương pháp đề xuất chấm **87,8400%** tại frame 30. Vượt τ chỉ cho phép dừng sớm theo cấu hình. Nhãn xác minh vẫn lấy từ nội dung clip; ánh sáng ban đêm là giả thuyết chưa được kiểm chứng.
4. **Không vượt τ vẫn được xếp hạng:** `acc_02` đạt **70,9186%**, `acc_05` đạt **72,6122%** và đều nằm trong Top 5 của bộ 3. Không đạt mức dừng 80% không phải lỗi phân loại; τ là tham số do nhóm chọn và có thể đổi theo mục đích tìm kiếm.
- **Bước tiếp theo:** Thử giữ lại các đoạn con bị loại để kiểm tra bổ sung, đo số frame tăng thêm và xem có tìm lại được frame 2 của `acc_01`. Đánh giá ngưỡng và bước xác minh chuỗi frame trên dữ liệu khác trước khi kết luận cải thiện. Ba bộ hiện tại có phần trùng nhau và kho chỉ có 20 clip, nên chưa thể suy rộng hiệu quả ra toàn bộ giao thông thực tế.

### Demo và đóng góp

- **Phân công theo M1–M5 (thứ tự danh sách thành viên):**
  - **Đinh Quang Thắng (`M1`):** Nguồn video công khai, quyền sử dụng và `data_manifest.csv`.
  - **Lê Văn Trung Tính (`M2`):** Tách 30 frame/clip và kiểm tra dữ liệu đầu vào.
  - **Nguyễn Văn Hùng (`M3`):** CLIP và baseline quét tuần tự.
  - **Phí Minh Quân (`M4`):** Thuật toán tìm kiếm và đo số frame/thời gian.
  - **Thạch Minh Vương (`M5`):** Xác minh Top 5 theo hồ sơ đã có, phân tích lỗi và báo cáo. Đợt chạy lại không bổ sung một lượt xem thủ công mới.
- **Sản phẩm và đường dẫn:** [evidence/contributions.csv](evidence/contributions.csv). Họ tên được cập nhật theo đúng thứ tự danh sách nhóm cung cấp.
- **Bước demo:** Đối chiếu thời gian, số frame và Top 5 của baseline với phương pháp đề xuất. Giải thích τ là ngưỡng dừng tùy chỉnh; có thể thử `--stop-threshold 0.85` để yêu cầu mức điểm cao hơn. Các số liệu đã ghi được đo tại 0.8; không dùng trạng thái đạt ngưỡng như nhãn xác minh.

### Checklist trước khi nộp

- [x] Giữ schema/track, điền protocol và đơn vị đánh giá `clip`.
- [x] Thay dataset cũ bằng đúng 20 video và 600 frame đã tách.
- [x] Manifest đủ 20 video, nguồn, quyền sử dụng, nhóm cảnh và checksum.
- [x] Trình bày baseline, thuật toán ban đầu và thuật toán cải tiến.
- [x] Hai phương pháp trong từng đợt dùng cùng kho, cùng K và cùng ngưỡng.
- [x] CSV minh chứng có đủ 3 lượt; mỗi lượt và phương pháp có 5 thứ hạng, bộ đầu vào rõ ràng và nhãn nhất quán.
- [x] Lưu số liệu có tử số/mẫu số, số nhóm cảnh và ví dụ sai.
- [x] Giữ nhật ký xác minh đã có, ghi rõ giới hạn và cách chạy lại.
- [X] Nhóm kiểm tra tên thành viên, link repo/notebook và quyền truy cập của người chấm trước khi gửi bài.
