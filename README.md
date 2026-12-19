# TOKA · Iching corpus

Một quẻ mỗi phiên, sáu bản tiếng Việt, 64 quẻ, mỗi quẻ tối đa một lượt đầu và ba lần làm lại. Nguồn nằm riêng với nội dung xuất bản. Xem [AGENTS.md](AGENTS.md) để biết cách viết và bàn giao.

## Khởi động

Repo công khai. Chỉ đưa nội dung đã được phép công khai lên GitHub. Các nhánh và draft PR cũng công khai.

1. Trên nhánh editorial/run, đặt 64 file NN-slug.json vào sources/original và bảng Markdown vào sources/64-reflection-questions.md. Mỗi dòng có dạng `| **01 · Càn** | Câu hỏi? |`. Các thư mục golden-references chờ mẫu được duyệt.
2. Dùng Python 3.11+, chạy `python -m pip install jsonschema==4.23.0` và `python -m unittest discover -s tests -v`. Kiểm tra riêng tên quẻ và câu hỏi trước khi bật. Xác nhận đăng ký webhook nhận bình luận bot trên đúng PR.
3. Chạy `python scripts/round.py start`. Xem diff, commit nguồn và progress rồi push lên editorial/run. Thay đổi progress kích hoạt relay. Không merge PR trong khi chạy.

## Giao thức

Worker ghi trạng thái qua Git push bằng tài khoản GitHub được cấp quyền. Actions kiểm tra dữ liệu, đối chiếu đầu nhánh, rồi gửi bình luận PR. Không chạy mô hình trong Actions. Không dùng token tự động của workflow để push kết quả worker.

| Tình trạng | Hành động |
|---|---|
| Tắt hoặc đang biên tập | TOKA_WAIT chỉ trong job summary |
| Có việc | TOKA_EDITORIAL_NEXT hex=NN sha=HEAD |
| Worker hoàn tất | Commit TOKA_EDITORIAL_ROUND_DONE hex=NN. Relay tự tìm quẻ kế tiếp |
| Cần làm lại | TOKA_EDITORIAL_REWORK hex=NN retry=1..3 sha=HEAD. Phiên mới làm lại cùng quẻ |
| Vẫn lỗi sau lần làm lại thứ 3 | TOKA_EDITORIAL_BLOCKED hex=NN sha=HEAD. Dừng chuỗi |
| Đủ 64 và kiểm tra lại đạt | TOKA_DOMAIN_CORPUS_DONE total=64 sha=HEAD |

## Làm lại

Worker ghi nhận kết quả bằng `finish NN` hoặc `fail NN` sau mỗi claim. Một lần fail hợp lệ chuyển sang rework với số lượt tăng thêm một. Lỗi ở lượt 3 chuyển sang blocked. Mỗi lần fail phải có log kết thúc bằng FAIL attempt=K theo số lượt hiện tại. Chỉ bản đạt mới ghi vào corpus. Chi tiết trong AGENTS.md. Tín hiệu lặp, pause, claim treo và chạy lại Actions không tăng bộ đếm. Reset phiên đang chạy giữ nguyên lượt. Chỉ reset một quẻ blocked sau khi người điều phối xử lý nguyên nhân, thao tác này mở lại ngân sách từ đầu.

## Khôi phục

Chạy các lệnh dưới đây với python scripts/round.py rồi commit và push thay đổi trạng thái. Chỉ người điều phối được dùng start, pause và reset.

- signal chỉ đọc, hiển thị trạng thái hiện tại.
- pause tắt relay. start mở lại sau khi xác thực. Nếu đã có claim, kiểm tra người đang làm trước khi can thiệp.
- reset NN chỉ sau khi đã sửa lỗi hoặc xác minh phiên cũ ngừng chạy. Xem lại log và bản nháp trước khi cho nhận lại.
- Nếu mất bình luận, chạy Actions → TOKA editorial relay → Run workflow trên editorial/run. Dispatch chủ động gửi lại. SHA và claim loại bỏ kết quả trùng.
- Nếu kiểm tra thất bại, xem log Actions, sửa nguyên nhân rồi dispatch. Không có cron tự thử lại. PR đóng hoặc sai nhánh sẽ không có tín hiệu.
