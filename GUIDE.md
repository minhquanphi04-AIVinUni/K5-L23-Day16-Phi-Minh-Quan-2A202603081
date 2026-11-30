# Thuyết minh ý tưởng: Tìm clip tai nạn bằng CLIP với cách chọn frame theo nhánh ưu tiên

**Tên nhóm:** Phi Minh Quan-2A202603081  
**Tên thành viên:** 
| Thành viên | MSSV |
|---|---|---|
| Đinh Quang Thắng | 2A202603152 |
| Nguyễn Văn Hùng | 2A202603097 | 
| Thạch Trung Đức | 2A202603141 |
| Phí Minh Quân | 2A202603081 |
| Lê Văn Trung Tính | 2A202603145 |
### 1. Bài toán đặt ra

Tìm kiếm tình huống tai nạn trong video camera hành trình đòi hỏi xem nhiều khung hình để xác định thời điểm có va chạm hoặc phương tiện ngã đổ. Nếu đưa lần lượt mọi khung hình đã lấy mẫu qua mô hình, chi phí suy luận có thể lớn ngay cả khi các khung hình gần nhau chứa thông tin tương tự.

Nhóm đề xuất chọn frame theo điểm CLIP và dừng tìm kiếm trong một clip khi đã gặp frame đạt mức điểm yêu cầu. Thuật toán kiểm tra hai đầu, chia đôi đoạn và ưu tiên nhánh điểm cao để tiết kiệm thời gian. Điểm đã tìm được vẫn dùng để xếp hạng clip, đối chứng với cách quét tuần tự.

Tình huống cần tìm là **phương tiện va chạm hoặc mất lái/ngã đổ xuống đường**. Đơn vị đánh giá là **clip**, vì việc xác nhận tai nạn cần dựa vào nội dung và diễn biến của video.

### 2. Mục tiêu và giả thuyết

- **Mục tiêu về hiệu quả:** Giảm số lần gọi CLIP và thời gian xử lý so với baseline quét tuần tự.
- **Mục tiêu về kết quả:** Duy trì số clip đúng trong Top 5 trên cùng kho và cùng điều kiện đánh giá.
- **Giả thuyết:** Điểm của một số frame đại diện có thể giúp ưu tiên đoạn video đáng kiểm tra, nhờ đó tìm được các clip liên quan mà không luôn phải quét hết 30 frame vì hiện tại data thử nghiệm mỗi video chỉ 5 giây nên khi cắt thành 30 frame tầm 0.17 giây mà một vụ tai nạn thường khung cảnh diễn ra thường từ 1-2 giây nên việc chia 30 frame này sẽ chứa được hình ảnh nếu có tai nạn sảy ra. Tuy nhiên với bộ dữ liệu video khác thì việc cắt video cần được tính toán lại để đáp ứng được có hình ảnh tai nạn trong vài frame.
- **Điều kiện kiểm chứng:** Lợi ích về tốc độ phải được xem cùng precision@5, recall@5 và các ca bỏ sót. Điểm đại diện của một đoạn không được coi là bằng chứng chắc chắn về mọi frame bên trong đoạn đó.

**Ngưỡng dừng τ là tham số do nhóm lựa chọn, không phải kết luận về nội dung ảnh.** Trong các lượt đã đo, nhóm đặt τ = 80% và dừng khi s(i) > τ. Mục đích là tiết kiệm thời gian khi đã tìm được frame có mức điểm đáp ứng yêu cầu. Có thể tăng τ nếu muốn điều kiện điểm nghiêm hơn, hoặc giảm τ để dễ đạt điều kiện và dừng sớm hơn. 80% chưa được khẳng định là ngưỡng tối ưu.

Ngưỡng này chỉ điều khiển việc dừng tìm kiếm trong từng clip. Clip chưa đạt điều kiện dừng vẫn được lưu điểm và tham gia bảng xếp hạng. Độ đúng của kết quả được đối chiếu bằng nội dung và nhãn xác minh, không suy ra trực tiếp từ việc vượt τ.

### 3. Dữ liệu và mô hình sử dụng

| Nội dung | Thiết lập thực nghiệm |
| --- | --- |
| Kho video | 20 clip: 5 clip tai nạn và 15 clip bình thường |
| Thời lượng | Mỗi clip dài 5 giây |
| Lấy mẫu | 30 frame trải đều từ đầu đến cuối mỗi clip, tổng cộng 600 frame |
| Mô hình | CLIP, phiên bản openai/clip-vit-base-patch32 |
| Mô tả cần tìm | Tai nạn giao thông đối chiếu với giao thông bình thường |
| Đơn vị đánh giá | Clip |
| Số kết quả kiểm tra | K = 5 cho mỗi phương pháp |

Video được lấy từ DADA-2000 Processed Subset và Roadscapes Video Dataset. Đường dẫn nguồn, thông tin quyền sử dụng, checksum và mã nhóm cảnh của từng clip được ghi trong [data_manifest.csv](data_manifest.csv).

CLIP chấm từng frame với hai mô tả giữ nguyên cho cả baseline và phương pháp đề xuất:

    a dashcam photo of a traffic accident, car crash or vehicle collision
    a dashcam photo of normal smooth traffic driving on the road

Điểm của mô tả tai nạn được tính bằng softmax giữa hai mô tả trên. Khi được viết dưới dạng phần trăm, đây là **điểm CLIP**, chưa phải xác suất tai nạn đã được hiệu chỉnh. Không huấn luyện lại mô hình trong thực nghiệm này.

### 4. Phương pháp đối chứng: Baseline quét tuần tự

Baseline xử lý các frame theo thứ tự thời gian:

1. Kiểm tra frame 1, 2, 3, … đến frame 30.
2. Sau mỗi lần kiểm tra, lưu điểm cao nhất đã tìm được và frame tương ứng.
3. Nếu gặp điểm **s(i) > τ**, dừng tìm thêm frame của clip và ghi nhận đã đạt điều kiện dừng.
4. Sau 15 frame đầu, nếu điểm cao nhất **<30%**, bỏ qua phần còn lại; nếu không thì tiếp tục quét.
5. Xếp hạng các clip theo điểm cao nhất đã tìm được và lấy Top 5.

Baseline có cách thực hiện đơn giản, dễ theo dõi và là đối chứng để đo số frame, thời gian cùng chất lượng Top 5. Baseline có dừng sớm, vì vậy điểm cao nhất nó tìm được cũng chưa chắc là cực đại của toàn bộ 30 frame.

### 5. Ý tưởng đề xuất: Chia đôi theo điểm biên và ưu tiên nhánh điểm cao

#### 5.1. Nguyên tắc lựa chọn

Phương pháp thay đổi thứ tự chọn frame để suy luận, giữ nguyên CLIP và hai mô tả đầu vào như baseline.

Gọi s(i) là điểm CLIP của frame i. Quyết định rẽ nhánh dựa vào **điểm s(i)**, không dựa vào số thứ tự i. Trong đoạn đang xét, giữ frame có điểm cao hơn ở hai biên làm frame đại diện. Khi chia đôi đoạn, kiểm tra thêm hai frame sát chỗ chia rồi so điểm của hai frame này với frame đại diện đang giữ. Nửa chứa điểm cao nhất được chọn để tiếp tục.

Sau mỗi lần chọn nửa, frame thắng ở lần so điểm đó trở thành frame đại diện của đoạn mới. Nếu hai nửa bằng điểm thì ưu tiên nửa trái. Frame đại diện được giữ thuộc đoạn đang xét, không lấy frame của một đoạn khác làm đại diện.

Nhờ lưu điểm đã tính, một lần chia thường chỉ cần gọi CLIP cho hai vị trí mới sát chỗ chia; các vị trí đã có trong cache được dùng lại.

#### 5.2. Quy trình xử lý một clip gồm 30 frame

1. **Kiểm tra hai đầu:** Chấm frame 1 và 30. Gặp điểm vượt τ thì dừng tìm thêm frame ngay.
2. **Kiểm tra chỗ chia đầu tiên:** Nếu chưa dừng, chia thành 1–15 và 16–30, chấm thêm frame 15 và 16. So bốn điểm s(1), s(30), s(15), s(16).
3. **Chọn nửa ưu tiên:** Nếu điểm cao nhất thuộc frame 1 hoặc 15 thì chọn 1–15; nếu thuộc frame 16 hoặc 30 thì chọn 16–30. Nếu điểm đại diện hai nửa bằng nhau thì chọn nửa trái. Giữ frame có điểm cao nhất của nửa được chọn làm đại diện.
4. **Chia tiếp và so điểm:** Với đoạn đang xét, chia thành hai nửa, kiểm tra thêm hai frame sát chỗ chia và so với frame đại diện đang giữ. Chọn nửa chứa điểm cao nhất và giữ frame thắng làm đại diện cho lần tiếp theo.
5. **Tiếp tục đến lá:** Lặp lại bước 4 đến khi đoạn còn một frame. Nếu số frame của đoạn là lẻ, nửa trái nhận phần nguyên của một nửa số frame.
6. **Quay lại nửa còn lại ở lần chia đầu:** Sau khi hoàn thành nhánh ưu tiên, nếu chưa gặp điểm vượt τ và điểm đại diện của nửa còn lại ≥30%, tìm tiếp trong nửa đó. Khi chuyển sang nửa này, dùng frame đại diện của chính nó.
7. **Tổng hợp:** Lưu điểm cao nhất đã tìm được của clip, frame tương ứng và trạng thái đạt điều kiện dừng; xếp hạng các clip để lấy Top 5.

Quy tắc quay lại nửa còn lại chỉ áp dụng ở lần chia đầu, không áp dụng cho mọi nhánh con. Nhánh ưu tiên đầu tiên vẫn được đi đến lá dù điểm đại diện dưới 30%. Điều kiện dừng đang cài là s(i) > τ; với τ = 80%, điểm đúng 80% chưa kích hoạt dừng.

#### 5.3. Minh họa bằng các điều kiện so điểm

Xét trường hợp các frame đã kiểm tra chưa vượt τ, nên thuật toán tiếp tục tìm kiếm:

| Bước | Frame đang giữ | Frame kiểm tra thêm | So các điểm nào? | Điều kiện chọn nửa |
| --- | --- | --- | --- | --- |
| Chia 1–30 thành 1–15 và 16–30 | Đã có điểm của 1 và 30 | 15 và 16 | s(1), s(30), s(15), s(16) | 1 hoặc 15 cao nhất: chọn 1–15; 16 hoặc 30 cao nhất: chọn 16–30 |
| Giả sử frame 1 cao nhất và đã chọn 1–15 | 1 | 7 và 8 | s(1), s(7), s(8) | 1 hoặc 7 cao nhất: chọn 1–7; 8 cao nhất: chọn 8–15 |
| Chỉ khi frame 8 thắng bước trên và đã chọn 8–15 | 8 | 11 và 12 | s(8), s(11), s(12) | 8 hoặc 11 cao nhất: chọn 8–11; 12 cao nhất: chọn 12–15 |

Bảng thể hiện các quyết định phụ thuộc điểm thực tế. Nếu frame 1 tiếp tục cao nhất ở bước xét 1–15, thuật toán chọn 1–7 và tiếp tục chia trong đoạn đó; nó không chuyển sang 8–15.

Trong ví dụ trên, frame 15 đã có điểm không lớn hơn frame 1. Khi frame 8 thắng frame 1, frame 15 cũng không thể thắng frame 8, nên chỉ cần so s(8), s(11), s(12) ở lần chia kế tiếp. Nếu một trường hợp khác giữ frame 15 làm đại diện, các điểm cần so ở đoạn 1–15 sẽ là s(15), s(7), s(8). Các số 1 và 8 không phải những frame đại diện cố định cho mọi clip.

### 6. Thiết kế đối chứng và tiêu chí đánh giá

**Chế độ chạy thử mặc định:** Mỗi lần chạy, chương trình chọn ngẫu nhiên 10 video từ kho 20 video, không cố định seed, rồi dùng chính bộ đó cho cả baseline và phương pháp đề xuất. Ba bộ trong phần kết quả là dữ liệu của các lượt đã đo; tùy chọn --replay chỉ phục vụ đối chiếu số liệu đã lưu.

Nhóm chạy baseline và phương pháp đề xuất trên đúng ba bộ video đã chốt, mỗi bộ gồm 10 clip. Hai phương pháp trong mỗi bộ sử dụng:

- Cùng danh sách video và 30 frame của từng clip.
- Cùng model CLIP, cùng hai mô tả và cùng CPU.
- Cùng ngưỡng 30% cho điều kiện bỏ qua của mỗi phương pháp và cùng ngưỡng dừng τ = 80% trong cấu hình đã đo.
- Cùng K = 5 để đánh giá kết quả tìm kiếm.

Model được nạp và khởi động bằng một frame trước khi đo thời gian. Các phương pháp không chia sẻ cache điểm với nhau. Thời gian báo cáo không gồm nạp model và khởi động.

**Các chỉ số đánh giá:**

- **Số frame:** Số lần thực sự đưa frame qua CLIP.
- **Thời gian:** Thời gian xử lý của mỗi phương pháp trên cùng bộ.
- **Tăng tốc:** Thời gian baseline chia cho thời gian phương pháp đề xuất.
- **Precision@5:** Số clip đúng trong Top 5 chia cho 5.
- **Recall@5:** Số clip tai nạn có trong Top 5 chia cho tổng clip tai nạn của bộ.
- **Trạng thái đạt điều kiện dừng:** Ghi nhận đã gặp frame vượt τ; không dùng trạng thái này làm nhãn đúng/sai của clip.

Kết quả đúng/sai đối chiếu với nhãn hai thư mục accident và normal mà nhóm đã xác nhận phân loại, cùng hồ sơ xác minh đã có. Ngưỡng dừng không dùng để suy ra nhãn nội dung.

### 7. Kết quả so sánh trực tiếp với baseline

**Nguồn số liệu thống nhất:** Các bảng 7.1 và 7.2 dùng đúng đợt đối chứng 30%, τ = 80% trong phần kết quả chính của README. Các bảng này là kết quả đã lưu, không phải kết quả mặc định phải xuất hiện ở mọi lượt chạy ngẫu nhiên. Baseline và đề xuất được so theo cùng bộ và cùng lượt đo.

#### 7.1. Số frame và thời gian

| Bộ | Baseline: frame | Baseline: giây | Đề xuất: frame | Đề xuất: giây | Tăng tốc |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 246 | 87,93 | 84 | 35,35 | 2,49 lần |
| 2 | 196 | 88,36 | 84 | 35,45 | 2,49 lần |
| 3 | 179 | 76,23 | 92 | 39,76 | 1,92 lần |
| Tổng | 621 | 252,52 | 260 | 110,56 | 2,28 lần |

Phương pháp đề xuất sử dụng **260 frame thay vì 621 frame của baseline**, giảm **58,13%** số lần suy luận trên ba bộ đã thử. Tổng thời gian giảm từ **252,52 giây xuống 110,56 giây**, tương ứng mức tăng tốc khoảng **2,28 lần**.

#### 7.2. Chất lượng Top 5

| Bộ | Số clip tai nạn trong bộ | Precision@5 baseline | Precision@5 đề xuất | Recall@5 baseline | Recall@5 đề xuất |
| --- | ---: | --- | --- | --- | --- |
| 1 | 0 | 0/5 = 0% | 0/5 = 0% | Không áp dụng | Không áp dụng |
| 2 | 3 | 3/5 = 60% | 3/5 = 60% | 3/3 = 100% | 3/3 = 100% |
| 3 | 4 | 4/5 = 80% | 4/5 = 80% | 4/4 = 100% | 4/4 = 100% |

Trong các bộ đã thử, phương pháp đề xuất giữ được **số clip đúng trong Top 5 bằng baseline**, đồng thời cần ít frame và thời gian hơn. Điều này hỗ trợ giả thuyết tăng hiệu quả tìm kiếm trên kho thực nghiệm hiện tại.

Minh chứng bao gồm đủ ba lượt: mỗi lượt có danh sách 10 video đầu vào và Top 5 hai phương pháp trong phần chi tiết của [README](README.md#luot-1). [evidence/selected.csv](evidence/selected.csv) có 30 dòng, với cột reference dẫn tới bộ đầu vào, log chạy lại và frame tương ứng.

#### 7.3. Vai trò của ngưỡng dừng trong bảng xếp hạng

Trong cấu hình đã đo, τ = 80% là mức điểm nhóm chọn để cho phép dừng tìm kiếm sớm khi gặp frame đáp ứng yêu cầu. Đây là tham số vận hành, không phải ranh giới xác nhận một clip có hay không có tai nạn.

Clip chưa vượt τ vẫn được xếp hạng theo điểm cao nhất đã tìm được. Ví dụ, acc_05 có điểm 72,6122% vẫn nằm trong Top 5 của bộ 3. Không đạt điều kiện dừng không làm clip tự động trở thành kết quả sai hoặc bị loại khỏi bảng.

Vì vậy, phần đối chứng đánh giá số frame, thời gian và chất lượng Top 5. Số clip vượt τ chỉ ghi nhận việc đã gặp điều kiện dừng, không được dùng như chỉ số phân loại tai nạn.

### 8. Phạm vi tìm kiếm và chất lượng điểm

**Phạm vi frame được khảo sát.** Baseline gặp frame 2 của acc_01 với điểm 81,0849%, trong khi phương pháp đề xuất không kiểm tra frame này và tìm được điểm cao nhất 72,0729% tại frame 23. Clip vẫn nằm trong Top 5 của cả hai phương pháp. Trường hợp này cho thấy hai cách tìm có thể khảo sát các vị trí khác nhau và cho điểm đại diện khác nhau; không có bảo đảm rằng một frame vượt τ ở đoạn bị bỏ qua sẽ được tìm thấy.

Nếu mục đích yêu cầu tìm kỹ hơn trong từng clip, có thể tăng phần kiểm tra bổ sung cho các đoạn chưa xét và đo lại chi phí. Tăng riêng ngưỡng dừng cũng không đồng nghĩa với việc mọi đoạn đều được duyệt, vì thuật toán vẫn còn quy tắc chọn nhánh.

**Điểm chưa vượt τ vẫn có giá trị xếp hạng.** acc_02 đạt 70,9186% và acc_05 đạt 72,6122% ở cả hai phương pháp. Hai clip vẫn vào Top 5 của bộ 3. Đây là kết quả xếp hạng hợp lệ theo thiết kế, không phải lỗi vì chưa đạt ngưỡng dừng 80%.

**Điểm cao cần được đối chiếu với nội dung.** Sequence_Night_16_clip1 có nhãn bình thường nhưng được baseline chấm 90,7377% và phương pháp đề xuất chấm 87,8400%. Vượt τ cho phép dừng tính thêm frame theo cấu hình, nhưng không thay thế bước xác minh nội dung. Clip này có verified=false trong bảng minh chứng.

**Phạm vi thực nghiệm.** Ba bộ có phần trùng nhau và bao phủ 19/20 clip khác nhau của kho. Kết quả hiện tại thể hiện hiệu quả trên kho đã thử, chưa phải đánh giá trên ba tập kiểm thử độc lập.

### 9. Đóng góp của ý tưởng và khả năng điều chỉnh

Đóng góp của ý tưởng là tiết kiệm thời gian tìm kiếm bằng cách chọn thứ tự kiểm tra frame và dừng khi đã gặp frame đạt điều kiện điểm. Mô hình CLIP được giữ nguyên; bảng xếp hạng vẫn được lập từ điểm cao nhất đã tìm được của từng clip.

Người sử dụng có thể điều chỉnh mức yêu cầu bằng tham số τ. Mã nguồn hỗ trợ --stop-threshold, nhận giá trị từ 0 đến 1 và dùng chung cho baseline lẫn phương pháp đề xuất. Mặc định 0.8 tương ứng cấu hình đã đo; chẳng hạn, 0.85 đặt điều kiện dừng là điểm >85%.

- **Muốn mức điểm yêu cầu cao hơn:** Tăng τ; điều kiện dừng khó đạt hơn và có thể cần tìm lâu hơn.
- **Ưu tiên dừng sớm:** Giảm τ để chấp nhận dừng ở mức điểm thấp hơn, sau đó xem xét kết quả qua bảng xếp hạng.
- **Muốn khảo sát nhiều vị trí hơn:** Điều chỉnh thêm phạm vi hoặc ngân sách kiểm tra các đoạn; đây là thay đổi khác với việc chỉ đổi τ.

Mỗi cấu hình cần được đo lại thời gian, số frame và chất lượng Top 5. Các số liệu trong tài liệu này được đo tại τ = 80%; chưa có kết quả thực nghiệm cho các ngưỡng khác. Hướng tiếp theo là thử nhiều cấu hình và tìm mức đánh đổi phù hợp với mục đích sử dụng.

### 10. Kết luận

Nhóm labday16 đề xuất cách tìm kiếm bằng CLIP dựa trên việc chia đôi đoạn video, giữ frame điểm cao và ưu tiên nhánh có khả năng đáp ứng điều kiện tìm kiếm. Ngưỡng dừng τ giúp tiết kiệm thời gian khi đã gặp một frame có mức điểm đạt yêu cầu do nhóm hoặc người sử dụng lựa chọn.

Với cấu hình đã đo là τ = 80%, phương pháp đề xuất giảm 58,13% số frame cần suy luận so với baseline, đạt mức tăng tốc tổng thể khoảng 2,28 lần và giữ cùng số clip đúng trong Top 5 trên ba bộ đã chốt.

80% là tham số có thể điều chỉnh theo mức điểm yêu cầu và thời gian chấp nhận cho việc tìm kiếm. Kết quả cuối cùng vẫn được xem qua bảng xếp hạng và xác minh nội dung; việc vượt ngưỡng dừng không tự xác nhận có tai nạn.

### Tài liệu và minh chứng kèm theo

- [README: yêu cầu bài nộp và báo cáo thực nghiệm](README.md).
- [Manifest: nguồn, quyền sử dụng và checksum của dữ liệu](data_manifest.csv).
- [Mã nguồn thực nghiệm](scripts/run_clip_experiment.py).
- [Nhật ký chạy và số liệu đối chứng](scripts/ket_qua_cac_lan_chay.txt).
- [Danh sách Top 5 và kết quả xác minh](evidence/selected.csv).
- [Nhật ký xác minh](evidence/review_log.csv).
- [Phân tích lỗi](evidence/error_analysis.csv).
