# TOKA · Quick Sign tiếng Việt v2.0

Chọn một trong [tám khóa lĩnh vực](../../editorial/vi-v2.0/domains.json) rồi đọc file cùng tên với quẻ trong [nguồn](../../sources/original). Ví dụ `cong-danh/01-thuan-can.json`. Mỗi file chứa thông điệp, mặt trái, lời đúc kết và sáu tín hiệu theo thứ tự hào. Bản v1 ở [vi](../vi) giữ nguyên.

- [Tiến độ](../../workflow/vi-v2.0/progress.json) · [Bàn giao](../../workflow/vi-v2.0/handoff.md) · [Đánh giá](../../workflow/vi-v2.0/review-log)
- [Cấu trúc JSON](../../editorial/vi-v2.0/output-schema.json) · [Phạm vi](../../editorial/vi-v2.0/domain-definitions.md) · [Quy chuẩn](../../editorial/vi-v2.0/standard.md)

Chỉ dùng quẻ có trạng thái completed. Mục tiêu 64 × 8 = 512 JSON, 3.072 hào. Chạy python scripts/round_v2.py signal từ gốc repo để kiểm tra hàng đợi. Điều phối dùng start, pause, reset NN theo cơ chế của bản trước, chỉ trên nhánh editorial/vi-v2.0. Mỗi tín hiệu TOKA_V2_EDITORIAL_NEXT hoặc TOKA_V2_EDITORIAL_REWORK mở một phiên riêng.
