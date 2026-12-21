# TOKA — Source worker runbook v1.1

## 1. Control PR và event

- Chỉ thực thi cho repository `tn052002/Iching-corpus` (ID 1503059764), draft PR #4 mở, chưa merge, head cùng repo `editorial/source-revision` → `main`. Xác minh tên, ID, PR, head/base và HEAD SHA bằng GitHub connector/API; webhook chỉ là wake-up.
- Chỉ nhận event `issue_comment` action `created` trên đúng PR. Đọc comment thật theo comment_id trên PR; xác minh github-actions[bot] là tác giả và comment không phải inline/review/edited. Toàn bộ body phải khớp chính xác:
  `^TOKA_SOURCE_(NEXT hex=[0-9]{2}|REWORK hex=[0-9]{2} retry=[1-3]) sha=[0-9a-f]{40}$`
- SHA trong body phải là HEAD hiện tại đã xác minh. Không nhận stale, duplicate, nonmatching, closed PR hoặc sự kiện khác; bỏ qua im lặng. Không tự phát tín hiệu.
- Đọc tất cả tài liệu bắt buộc tại cùng SHA theo AGENTS.md. Chạy `python3 scripts/round_source.py signal` và so khớp đúng phần body trước `sha=`. Kiểm tra enabled, quẻ, status, reworks và pauseAfter. Chỉ NEXT khi pending/reworks=0; REWORK khi rework đúng retry=1–3. Không claim nếu paused, blocked, completed, in_progress hoặc sai thứ tự. Không tự chọn quẻ khác.

## 2. Claim và cách thực thi an toàn

- `python3 scripts/round_source.py claim NN`, NN lấy từ tín hiệu hợp lệ. Commit chỉ progress với message `TOKA_SOURCE_CLAIM hex=NN`; push CAS từ đúng SHA tín hiệu. Chỉ nghiên cứu/biên tập sau claim thành công; ghi nhớ SHA claim.
- Với connector: create_tree từ tree của SHA cha, create_commit với một cha duy nhất là SHA đã đọc, update_ref với expected_sha và force=false. Với checkout: fast-forward push từ đúng SHA cha hoặc CAS tương đương. Không force, rebase, retry mù, reset, bỏ qua claim, sửa rules/tests hoặc ghi main.
- Nếu shell checkout không có, dùng GitHub connector đọc đúng phiên bản files, tái tạo tối thiểu trạng thái theo máy trạng thái và dựng đủ file cần cho validator/test thật trên local nếu có thể. Đừng tuyên bố đã chạy lệnh khi chưa chạy. CI relay là gate bắt buộc; CI không thay thế bằng chứng biên tập.
- Đọc lại PR HEAD và progress để xác minh vẫn giữ claim trước mọi ghi kết quả. Nếu HEAD đổi, queue bị pause, claim mất hoặc push CAS thất bại, báo lỗi và dừng; không tự retry hoặc trừ lượt editorial. Lỗi hạ tầng không phải thất bại biên tập.

## 3. Round và rework

- Thực hiện trọn tám bước trong editorial-standard.md và language-guide.md (bao gồm L1–L5) cho một quẻ; không thực hiện nhiều quẻ/lĩnh vực. NEXT attempt=0. REWORK attempt=reworks (1–3); đọc tất cả lịch sử review, handoff và nháp attempt trước nếu có; nghiên cứu mới, sửa tận gốc, soát cả phần từng đạt; nếu owner phản hồi giọng văn, rà toàn bộ các trường hiển thị chứ không chỉ thay vài thuật ngữ. Nếu thiếu nháp, vẫn viết lại từ nguồn.
- Nếu owner cho phép rerun một quẻ đã PASS, chỉ nhận khi checkpoint mới đã được owner thiết lập và relay phát signal hợp lệ. Đọc yêu cầu cụ thể trong handoff, giữ bản PASS trước trong lịch sử và append review log; không tự mở lại quẻ đã hoàn thành.

## 4. Đầu ra, kiểm chứng và kết thúc

- `sources/revised/NN-*.json`: quẻ hoàn chỉnh, tên file khớp nguồn; cấu trúc bất biến.
- `workflow/source-revision/audits/NN.json`: theo audit-contract.md.
- `workflow/source-revision/review-log/NN.md`: nghiên cứu, audit dễ đọc, sửa đổi, hai lượt review, Language Acceptance Gate L1–L5 với bằng chứng và tối thiểu ba ví dụ trước/sau, scenario, kết luận, lệnh và kết quả kiểm chứng thực tế, model/reasoning xác minh được hoặc không. Nối tiếp lịch sử cũ; dòng cuối duy nhất `PASS` hoặc `FAIL attempt=K`.
- `workflow/source-revision/handoff.md`: quẻ, attempt, signal SHA, claim SHA, kết quả, runtime/preflight giới hạn, evidence, next action.
- Chạy `python3 -m unittest discover -s tests -p 'test_round_source.py'`. Nếu đạt đủ editorial, L1–L5 và validator, chạy `python3 scripts/round_source.py finish NN`. Nếu lỗi biên tập/validation chưa khắc phục, chuyển bản nháp chưa đạt ra khỏi sources/revised vào `workflow/source-revision/drafts/NN/attempt-K/`, giữ lịch sử audit/review có căn cứ, kết log `FAIL attempt=K`, rồi chạy `python3 scripts/round_source.py fail NN` đúng một lần. Máy trạng thái tự chọn REWORK hoặc BLOCKED sau tối đa ba rework. Không tự bỏ quẻ.
- Chạy `python3 scripts/round_source.py signal` để xác nhận trạng thái cuối. Commit atomically output hoặc nháp, audit, log, handoff và progress; message theo finish/fail; CAS từ SHA claim. Verify HEAD và CI relay. Báo kết quả, commit, stage, bằng chứng và giới hạn, rồi dừng. Không tự đánh thức worker.

## 5. Owner control và relay

- Relay `.github/workflows/source-revision.yml` chạy test và phát chính tín hiệu của state machine. Worker không chỉnh sửa relay, trigger hoặc tạo automation mới.
- `pauseAfter` do owner quản lý. Pilot 01 đã PASS và owner đã duyệt hướng biên tập, cấp quyền chạy liên tục 02–64 theo v1.1. Queue không có pauseAfter trong đợt này; chỉ owner có quyền đặt gate mới. Khi PASS, tiếp tục qua relay, không chờ phê duyệt từng quẻ. Khi đủ 64 quẻ, relay phát TOKA_SOURCE_DONE và worker dừng; nếu BLOCKED hoặc lỗi hạ tầng, không bỏ qua quẻ hay tự reset. Lịch sử pilot 01 tự pause vẫn được giữ.
- Chỉ owner được pause, approve, resume, mở lại bản PASS hoặc sửa hợp đồng. Owner pause khi đang chạy có thể khóa enabled=false và đổi HEAD bằng CAS để thu hồi lease cũ, **giữ trạng thái claim và lịch sử**, không tự tiêu hao attempt. Khi paused, worker không được hoàn tất trên HEAD mới. Sau khi xác nhận phiên cũ đã kết thúc, owner quyết định recovery/reset claim hoặc mở round mới theo máy trạng thái; không tự reset/resume, không lật completed sang pending nếu không có owner authorization rõ ràng.
- Bản PASS_WORKER chỉ là đề nghị; không merge, không tự đánh dấu golden. Sau owner review, owner có thể quyết định chạy `start` hoặc thiết lập checkpoint rerun rõ phạm vi, với pauseAfter thích hợp.
