# TOKA — Source Revision v1.0

## Mục tiêu và phạm vi

Khôi phục nền nghĩa 64 quẻ theo Chu Dịch, đủ 384 hào và Dụng Cửu/Dụng Lục khi có. Đây là biên tập bản diễn giải tiếng Việt, không sửa nguyên văn lịch sử. Mỗi phiên một quẻ theo thứ tự Văn Vương. Pilot 01 Thuần Càn, sau khi PASS phải PAUSE để chủ dự án duyệt thủ công. Chỉ chủ dự án được resume, sửa tiêu chuẩn hoặc chấp nhận bản golden. Không đụng corpus theo lĩnh vực, reflection questions, sources/original, các worker cũ. Không thêm lifeAreas.

## Mô hình và mức suy luận

- Cấu hình thực thi do owner yêu cầu: **GPT-6.2**, reasoning effort **high**. Ưu tiên thực thi toàn bộ một round bằng cấu hình này nếu runtime hỗ trợ lựa chọn model và reasoning effort.
- Chỉ dẫn này không tự thay đổi model hoặc reasoning effort của nền tảng. Nếu runtime không cho phép lựa chọn hoặc xác minh cấu hình, ghi rõ giới hạn đó trong handoff; không tự nhận đã chạy GPT-6.2/high khi chưa có bằng chứng.
- Dù cấu hình runtime có được xác minh hay không, thực hiện nghiên cứu, phân tích từng hào, kiểm chứng chứng cứ và hai vòng review với độ sâu suy luận cao; không rút gọn hoặc bỏ bước để đổi lấy tốc độ.

## Nhận việc và an toàn

- Chỉ nhận comment mới của github-actions[bot] trên draft PR cùng repo tn052002/Iching-corpus từ editorial/source-revision vào main, đúng toàn bộ mẫu `^TOKA_SOURCE_(NEXT hex=[0-9]{2}|REWORK hex=[0-9]{2} retry=[1-3]) sha=[0-9a-f]{40}$`. Bỏ qua sự kiện khác, comment sửa, SHA cũ, trùng lặp, PR đóng. Không tự gửi NEXT/REWORK.
- Đọc HEAD, progress, handoff, lệnh `python3 scripts/round_source.py signal` phải khớp tín hiệu lưu trong comment (không gồm SHA). Nếu paused, blocked, completed, in_progress, hoặc sai quẻ/lượt, dừng ngay.
- Chạy `python3 scripts/round_source.py claim NN`, commit chỉ progress và push CAS từ SHA tín hiệu. Nếu dùng connector, create_tree từ HEAD, create_commit cha duy nhất HEAD, update_ref với expected_sha và force=false. Chỉ thực hiện khi claim thành công. Nếu thiếu checkout, dùng API đọc files và tái tạo trạng thái theo đúng máy trạng thái; CI là gate bắt buộc, tuyệt đối không tuyên bố đã chạy lệnh nếu chưa chạy. Ưu tiên chạy script thật. Không force, rebase, reset claim, chỉnh rules/tests hoặc ghi main.
- Đọc lại SHA claim trước mọi ghi; handoff nguyên tử với review, output, progress. Nếu mất quyền, báo lỗi và dừng; không tiêu hao lượt editorial vì lỗi hạ tầng.
- NEXT bắt đầu attempt=0. REWORK mở lại đúng quẻ, attempt=reworks (1–3), đọc mọi lịch sử review và nháp trước. Tự làm mới nghiên cứu và sửa tận gốc. Sau ba lượt rework thất bại thì BLOCKED; không bỏ qua quẻ. Không tự reset hoặc resume.

## Quy trình tám bước bắt buộc

1. **Source Study.** Đọc đúng quái từ, toàn bộ sáu hào theo thứ tự sơ đến thượng, Dụng Cửu/Lục nếu có. Đối chiếu Thoán, Đại Tượng, Tiểu Tượng, Văn Ngôn (Càn/Khôn) và ít nhất một nhà chú giải truyền thống đáng tin cậy (Vương Bật, Khổng Dĩnh Đạt, Trình Di, Chu Hy hoặc nguồn lịch sử khác). Lưu URL cụ thể, tên văn bản, mục/đoạn, ngày truy cập, diễn giải chứng cứ, và phân tầng jing (kinh), zhuan (truyện), commentary (chú giải sau). Nguồn đã đọc thực tế mới được khai là witness; ghi rõ nếu dùng hồ sơ nghiên cứu do coordinator kiểm chứng ở pilot. Không dùng AI memory như nguồn. Nếu không truy cập được nguồn thiết yếu, báo blocker/rework có căn cứ. Không dùng corpus vi hoặc v2/v3 làm căn cứ nguồn. Reflection question chỉ kiểm tra độ hữu dụng sau nghiên cứu, không quyết định nghĩa cổ.
2. **Meaning Extraction.** Trước viết, lập bản phân tích nature (bản chất), movement (cơ chế vận động của quẻ), timeAndPosition (thời/vị và bố cục hào), limits (điều kiện, giới hạn, cát/hung/hối/lận/vô cữu), uncertainty (dị giải/điểm không thể khẳng định). Chú ý quan hệ hào/chính ứng/trung chính khi có chứng cứ; không mặc định sáu hào là sáu bước tiến triển tuyến tính. Không gán mọi quẻ cùng thông điệp tự phát triển.
3. **Corpus Audit.** So từng trường và từng hào trong sources/original/NN-*.json. Mỗi trường biên tập phải có quyết định keep/revise/rewrite, lý do cụ thể, anchorIds. Phân biệt nghĩa văn bản, lớp truyền thống và ứng dụng hiện đại; nêu lỗi lệch ý hoặc thiếu ý, không sửa chỉ vì thích văn khác.
4. **Editorial Revision.** Copy nguyên cấu trúc và dữ liệu bất biến vào sources/revised/NN-*.json. Chỉ sửa editorial.title, naturalImage, symbolicInterpretation, coreMeaning, shadow, distilledWisdom; lineReadings[i].title/interpretation; specialReading.title/interpretation/distilledWisdom nếu đã có. Giữ lines, số/tên quẻ, artwork, source và specialReading.type. source.file/sha256 vẫn là provenance bản nhập ban đầu, audit mới chỉ dẫn nghiên cứu mới. Natural image diễn đạt sát Đại Tượng; symbolicInterpretation làm rõ hình tượng; core nói bản chất/động lực/điều kiện chính; shadow cảnh báo lệch hoặc giới hạn thật sự; distilledWisdom kết tinh nghĩa, không slogan. Hào phải trung thành ảnh tượng, tình thế, hàm ý xử sự, điều kiện và hệ quả gốc. Giữ nguyên trường đã đạt. Tiếng Việt trực diện, có thẩm quyền, dễ hiểu, hàm súc. Không lặp ý cuối đoạn, coaching sáo rỗng, tiên đoán chắc chắn, phán quyết chữa bệnh/đầu tư. Không bắt buộc giọng ra lệnh hoặc đồng nhất độ dài.
5. **Faithfulness Review.** Đối chiếu mỗi câu luận với chứng cứ, kiểm tra sáu hào độc lập, bảo toàn các chỗ khác biệt và điều kiện. Chứng minh không tự thêm nhận định trái văn bản. Ghi phát hiện, chỉnh sửa thật sự.
6. **Editorial Review.** Đọc như người dùng TOKA. Loại diễn giải chung chung, văn thừa, câu kết rời rạc, các hào trùng nhau. Kiểm tra core/shadow/wisdom bổ sung nhau, title có nghĩa. Ghi phát hiện và sửa. Dùng bản duyệt mới khi có; pilot không phải golden cho đến khi owner duyệt.
7. **Scenario Validation.** Kiểm thử bốn vai: quẻ tĩnh (chỉ thông điệp quẻ; không tự thêm hào biến/quẻ biến); quẻ chính có biến (core đứng độc lập); một hào biến (hào là tín hiệu độc lập, không biến thành phán đoán tổng thể); quẻ xuất hiện ở vị trí quẻ biến (góc nhìn xu hướng, không cam kết kết cục). Tính quẻ biến bằng đảo bit các vị trí hào từ dưới lên, tra hexagram-index.json. Ghi quan sát cụ thể và sáu lineChecks. Với Càn/Khôn kiểm tra thêm Dụng Cửu/Lục trong review log, không trình bày như hào thứ bảy. Không sinh AI synthesis, không sáng tác lĩnh vực.
8. **Acceptance.** Chỉ PASS khi nghiên cứu có chứng cứ, đủ quyết định, đủ hào/biệt từ, hai review và scenario thật, không đổi dữ liệu bất biến, chạy validator và tests đạt. PASS_WORKER chỉ là đề nghị bản biên tập chờ owner duyệt ở pilot; không tự tuyên bố người dùng đã duyệt.

## Đầu ra và điều phối

- sources/revised/NN-*.json: quẻ hoàn chỉnh, tên file khớp nguồn.
- workflow/source-revision/audits/NN.json: theo audit-contract.md. Mọi trường biên tập có quyết định và chứng cứ. Ghi các nguồn truy cập thực tế.
- workflow/source-revision/review-log/NN.md: tóm tắt nghiên cứu, audit dễ đọc, sửa đổi, hai lượt review, kiểm thử, kết luận. Giữ lịch sử lần trước; kết thúc bằng dòng duy nhất PASS hoặc FAIL attempt=K. Handoff cập nhật số quẻ, lượt, SHA claim, kết quả, next action.
- Run `python3 -m unittest discover -s tests -p 'test_round_source.py'`, `python3 scripts/round_source.py finish NN` nếu đạt. Nếu lỗi biên tập/validation chưa khắc phục sau lượt này, lưu bản nháp vào workflow/source-revision/drafts/NN/attempt-K/, chuyển bản chưa đạt ra khỏi sources/revised, giữ review log, chạy `python3 scripts/round_source.py fail NN` đúng một lần. Commit atomically output (hoặc nháp), audit, review log, handoff, progress; push có expected_sha=sha claim. Verify HEAD và CI. Chỉ gửi thông báo kết quả, không tự đánh thức worker.
- Mỗi lần wake đúng một quẻ; Actions quyết định tín hiệu tiếp theo dựa trên checkpoint. Pilot có pauseAfter=1, finish tự ghi enabled=false, không phát NEXT. Chỉ owner có thể approve và chạy start trên branch; muốn sửa bản đã PASS cần quy trình manual review riêng, không tự lật trạng thái.

