# TOKA · Mỗi quẻ, tám góc nhìn

Một tệp cho mỗi quẻ, cùng tên với [quẻ gốc](../../sources/original). Người đọc chưa chọn lĩnh vực dùng editorial như thường lệ. Khi chọn lĩnh vực, tra theo [khóa lĩnh vực](../../editorial/vi-v3.0/domains.json) và hiển thị title cùng interpretation. Đổi lĩnh vực giữ nguyên quẻ và các hào.

```js
const area = hex.editorial.lifeAreas?.[selectedKey]
const title = area?.title ?? hex.editorial.title
const text = area?.interpretation ?? hex.editorial.coreMeaning
const signals = hex.lineReadings.filter(line => changingPositions.includes(line.position))
```

[Thuần Càn](01-thuan-can.json) · [Đọc tám góc nhìn](../../workflow/vi-v3.0/01-thuan-can.md) · [Schema](../../editorial/vi-v3.0/output-schema.json) · [Tiến độ](../../workflow/vi-v3.0/progress.json)

Mỗi góc nhìn được viết trực tiếp từ nguồn. Khi bỏ editorial.lifeAreas, dữ liệu phải trùng hoàn toàn JSON gốc. Không có bản sao hào bên trong lĩnh vực. source.sha256 tiếp tục mô tả nguồn gốc. Sử dụng khi quẻ có trạng thái completed.

Quy trình trong [AGENTS.md v3](../../editorial/vi-v3.0/AGENTS.md). Từ gốc repo dùng python scripts/round_v3.py signal để kiểm tra. Điều phối dùng start, pause hoặc reset NN khi đã xác minh phiên cũ dừng. Mỗi push thay đổi tiến độ trên nhánh điều phối sẽ đánh thức relay.
