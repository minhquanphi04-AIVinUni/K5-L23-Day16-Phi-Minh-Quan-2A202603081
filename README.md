# Day 16 · Đề B · Tìm tình huống hiếm từ mô tả

Biến mô tả tình huống thành tiêu chí để kiểm từng kết quả tìm kiếm. So sánh hai cách tìm trên cùng kho. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề B. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Viết tình huống trong `protocol.scenario` và cách xác nhận một kết quả đúng trong `protocol.verification_rule`. Chọn `image` hoặc `clip` cho `evaluation_unit`. Dùng clip nếu tiêu chí đòi bằng chứng theo thời gian.
- Điền `evidence/selected.csv` với `method=baseline` cho cách tìm đơn giản và `method=proposed` cho cách của nhóm. Dùng cùng kho và cùng `K` (số kết quả cần kiểm mỗi cách). Đánh `rank` từ 1 đến `K` cho mỗi cách.
- Kiểm thủ công từng kết quả. Điền `verified=true` nếu đúng tình huống và `false` nếu đã kiểm và kết quả sai. Một mẫu xuất hiện ở cả hai danh sách dùng cùng kết quả xác minh.
- Tính **precision@K = số kết quả đúng trong K kết quả đầu ÷ K**. Ghi tử số, mẫu số, số nhóm cảnh và một ví dụ sai. Nếu chưa xác minh đủ K, nộp các dòng đã kiểm và ghi rõ phần còn thiếu.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "B",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "clip",
    "baseline": {
      "name": "Lọc theo metadata",
      "seed": null
    },
    "proposed": {
      "name": "Tìm theo mô tả",
      "seed": null
    },
    "split_rule": "Chốt kho clip trước khi tìm.",
    "verification_rule": "Xem từng clip và xác minh người đi bộ di chuyển từ bên này sang bên kia đường.",
    "k": 2,
    "scenario": "Một người đi bộ băng qua đường."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
clip-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,clip-02,false,README.md
baseline,2,clip-03,true,README.md
proposed,1,clip-01,true,README.md
proposed,2,clip-03,true,README.md
```

Kết quả ví dụ: precision@2 của đối chứng là **1/2 (50%)** và của cách nhóm đề xuất là **2/2 (100%)**.

## Khung báo cáo nộp bài

Trạng thái hiện tại: **chưa thực hiện thử nghiệm**. Các bảng minh chứng chỉ có tiêu đề; chưa có kết quả tìm kiếm hoặc xác minh thủ công. Giữ `submission.json` ở trạng thái `draft` trong khi chuẩn bị.

### Danh sách tệp và cách điền

| Tệp | Nội dung cần điền |
| --- | --- |
| `submission.json` | Mã nhóm, kho dữ liệu, đơn vị `image` hoặc `clip`, hai phương pháp, seed, quy tắc chia tập, tiêu chí xác minh, K và tình huống. |
| `data_manifest.csv` | Một dòng cho mỗi mẫu; ghi nguồn, quyền sử dụng, vai trò và nhóm cảnh. |
| `evidence/selected.csv` | K kết quả mỗi phương pháp; giữ nguyên năm cột của đề. |
| `evidence/verification_criteria.csv` | Bảng hỗ trợ: tách mô tả tình huống thành từng tiêu chí quan sát, bằng chứng cần có và điều kiện đạt/không đạt. |
| `evidence/review_log.csv` | Bảng hỗ trợ: ghi người kiểm, ngày kiểm, quyết định và bằng chứng cho từng mẫu đã xem. |
| `evidence/error_analysis.csv` | Bảng hỗ trợ: mô tả ca sai, nguyên nhân dự kiến và bước kiểm chứng tiếp. |
| `evidence/contributions.csv` | Bảng hỗ trợ: ghi công việc và sản phẩm thực tế của từng thành viên. |

Bốn bảng hỗ trợ được thêm để tổ chức bài làm, không phải yêu cầu định dạng bổ sung của đề. Lưu CSV bằng UTF-8; nếu nội dung có dấu phẩy hoặc xuống dòng, đặt nội dung trong dấu ngoặc kép. Dùng ngày dạng `YYYY-MM-DD`.

Chỉ ghi `verified=true` hoặc `verified=false` sau khi kiểm thủ công. Mẫu chưa kiểm không được xem là `false`. Mẫu xuất hiện ở cả hai phương pháp phải dùng cùng quyết định xác minh. `reference` cần dẫn đến bằng chứng cụ thể, ví dụ tệp, mốc thời gian trong clip hoặc mục báo cáo. Không đưa dữ liệu ví dụ ở phần trên vào kết quả thật.

### Vấn đề và nghiên cứu

[Nêu phạm vi, giả thuyết, ít nhất một tài liệu kỹ thuật đáng tin cậy đã đọc và lý do chọn phương pháp.]

- Tình huống cần tìm: [chưa chọn].
- Đơn vị đánh giá (`image` hoặc `clip`): [chưa chọn].
- Giả thuyết so sánh: [chưa xác định].
- Đối chứng và phương pháp đề xuất: [chưa xác định].
- Tài liệu đã đọc, đường dẫn và nội dung áp dụng: [chưa ghi nhận].
- Tiêu chí quan sát: điền `evidence/verification_criteria.csv` và tóm tắt trong `protocol.verification_rule`.

### Dữ liệu và quyền sử dụng

[Nêu lý do chọn dữ liệu, cách chia tập, số mẫu hoặc số cảnh và những giới hạn. Ghi quyền của dữ liệu, nhãn và mô hình nếu dùng. Nếu tự thu dữ liệu, mô tả cách xin đồng ý, bảo vệ người tham gia và giới hạn quyền xem. Ghi rõ nguồn nếu dùng dữ liệu diễn cảnh hoặc mô phỏng.]

| Nội dung | Thông tin thực tế |
| --- | --- |
| Nguồn và phiên bản kho | Chưa chọn |
| Số mẫu / số nhóm cảnh | Chưa thống kê |
| Quy tắc chia tập và tránh trùng nhóm | Chưa xác định |
| Quyền dùng dữ liệu, nhãn, mô hình | Chưa kiểm tra |
| Phạm vi được chia sẻ | Chưa xác định |

Ghi từng mẫu trong `data_manifest.csv`. Chốt cùng một kho ứng viên cho cả hai phương pháp trước khi so sánh.

### Cài đặt và chạy lại

[Ghi phiên bản thư viện, lệnh hoặc thứ tự ô notebook, cấu hình và một bước có thể chạy lại khi demo.]

- Môi trường và phiên bản thư viện: [chưa cài đặt].
- Đường dẫn mã nguồn hoặc notebook: [chưa có].
- Cách chuẩn bị dữ liệu: [chưa thực hiện].
- Lệnh chạy đối chứng: [chưa có].
- Lệnh chạy phương pháp đề xuất: [chưa có].
- K và seed của mỗi phương pháp: [chưa chốt; cập nhật đồng thời trong `submission.json`].
- Bước chạy lại khi demo: [chưa thực hiện].

### Đối chứng và kết quả

[Nêu đối chứng, điều kiện so sánh, bảng kết quả, đơn vị đếm và đường dẫn tới bằng chứng. Ghi tử số và mẫu số với các tỷ lệ.]

| Phương pháp | K | Số đã kiểm | Số đúng | precision@K | Số nhóm cảnh trong top-K |
| --- | --- | --- | --- | --- | --- |
| baseline | Chưa chốt | Chưa có | Chưa có | Chưa tính | Chưa thống kê |
| proposed | Chưa chốt | Chưa có | Chưa có | Chưa tính | Chưa thống kê |

Khi đã kiểm đủ K, ghi `số đúng / K` kèm tỷ lệ phần trăm. Nếu chưa kiểm đủ, ghi số đã kiểm và phần còn thiếu; chưa kết luận precision@K cuối cùng. Đếm nhóm cảnh theo `group_id` của manifest và ghi riêng số mẫu có nhóm `unknown`.

Danh sách kết quả: `evidence/selected.csv`. Nhật ký xác minh: `evidence/review_log.csv`.

### Phân tích lỗi và bước tiếp theo

[Mô tả ít nhất một ca sai hoặc một giới hạn của phương pháp. Nêu cách xử lý hoặc cách kiểm chứng tiếp.]

Chưa có ca sai được quan sát vì chưa chạy thử nghiệm. Sau khi kiểm kết quả, điền `evidence/error_analysis.csv`; phân biệt nguyên nhân đã xác nhận và giả thuyết cần kiểm chứng.

### Demo và đóng góp

[Ghi mỗi thành viên làm gì, bước đã demo và lời giải thích một ca sai. Nếu có thử thách bổ sung, dẫn tới phần minh chứng.]

Chưa ghi nhận demo hoặc đóng góp của thành viên. Điền công việc thực tế trong `evidence/contributions.csv`.

### Checklist trước khi nộp

- [ ] Điền mã nhóm và toàn bộ cấu hình thử nghiệm trong `submission.json`.
- [ ] Chọn cùng kho, cùng đơn vị đánh giá và cùng K cho hai phương pháp.
- [ ] Hoàn thiện nguồn, quyền sử dụng và nhóm cảnh trong manifest.
- [ ] Chạy hai phương pháp và ghi thứ hạng kết quả.
- [ ] Kiểm thủ công các mẫu, lưu quyết định cùng bằng chứng.
- [ ] Tính tỷ lệ kèm tử số/mẫu số và thống kê nhóm cảnh.
- [ ] Viết phân tích lỗi hoặc giới hạn, tài liệu đã đọc và hướng chạy lại.
- [ ] Ghi demo và đóng góp thực tế của từng thành viên.
- [ ] Đổi trạng thái sang `completed` hoặc `partial` phù hợp với phần đã làm.
- [ ] Kiểm tra người chấm có quyền truy cập repo và các bằng chứng liên kết.
