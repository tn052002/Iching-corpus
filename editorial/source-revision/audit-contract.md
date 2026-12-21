# Audit contract

JSON UTF-8, object. Tên file audit là NN.json (ví dụ 01.json).

| Field | Contract |
|---|---|
| number, sourceFile | Số quẻ, basename của file JSON nguồn |
| witnesses | Array {id, title, layer, url, accessed}; layer: jing / zhuan / commentary; accessed là ngày/ghi chú truy cập thực tế |
| anchors | Array {id, witnessId, locator, gloss}; locator là đoạn/hào/tiết cụ thể, gloss là chứng cứ bằng nghĩa tiếng Việt; thêm short classical phrase khi giúp kiểm chứng |
| meaning | {nature, movement, timeAndPosition, limits, uncertainty}, mỗi trường là nội dung nghiên cứu độc lập |
| decisions | Array {path, decision, reason, anchorIds}; paths: editorial.title, editorial.naturalImage, editorial.symbolicInterpretation, editorial.coreMeaning, editorial.shadow, editorial.distilledWisdom; lineReadings.0.title và lineReadings.0.interpretation ... lineReadings.5.title và lineReadings.5.interpretation; thêm specialReading.title, specialReading.interpretation, specialReading.distilledWisdom nếu có. keep = văn bản không đổi; revise/rewrite = thay đổi; anchorIds là danh sách ID có thật, không rỗng. |
| lineChecks | Array {position, observation}, đúng thứ tự 1..6, ghi hàm ý riêng đã kiểm |
| reviews | {faithfulness, editorial}, mỗi trường tóm tắt phát hiện và cách xử lý thực tế |
| scenarios | Chính xác 4 mục {kind, main, changingPositions, emerging, observation}; kind static / main / changing-line / emerging. main và emerging là số quẻ, emerging=null nếu không biến. changingPositions là mảng vị trí từ 1 đến 6. observation giải thích cách phần văn vừa sửa được dùng và giới hạn. |
| acceptance | PASS_WORKER |

Ghi thêm các trường nghiên cứu nếu cần. Không chép nguyên văn dài từ bản dịch hiện đại. Không dùng ghi chú nguồn giả định như bằng chứng. Định dạng kiểm được bằng scripts/round_source.py; script không thay thế nhận định biên tập và duyệt của con người.

## Chứng cứ và truy xuất

- `accessed` ghi ngày và cách truy cập thực tế; không khai đọc trực tiếp chỉ từ snippet hoặc kết quả tìm kiếm. Nguồn qua hồ sơ coordinator phải được ghi rõ là gián tiếp và không thay thế witness trực tiếp cần thiết.
- `witnesses` phải bao phủ Kinh, Truyện và chú giải truyền thống đã kiểm chứng; `anchors` chỉ dẫn tới witness có thật và locator cụ thể. Giữ các dị giải/điểm bất định trong meaning. Mỗi quyết định truy tới anchor thực sự hỗ trợ nhận định.
- Nhật ký review và handoff ghi model/reasoning nếu xác minh được, hoặc ghi không thể xác minh. Đây là bằng chứng vận hành, không phải thay thế nghiệm thu nội dung. `PASS_WORKER` không đồng nghĩa owner đã duyệt.
