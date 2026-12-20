# Biên tập vi-v2.0

Kế thừa sáu nguyên tắc về giọng và phạm vi trong ../editorial-standard.md, tám tiêu chí G1–G8 trong ../quality-checklist.md. Dùng domain-definitions.md và output-schema.json tại thư mục này cho v2. Giữ tên và số quẻ nguyên bản, locale vi, source.editorialVersion 2.0. Câu hỏi nền chỉ dùng nội bộ. Mỗi bản gồm title, coreMeaning, shadow, distilledWisdom và sáu cặp title/interpretation. Không thêm luận tổng hợp AI, dự báo hoặc hào đặc biệt.

Viết mới từ nguồn. Dùng mẫu Càn, Khôn, Truân ở ../golden-references để đối chiếu giọng. Không sao chép hoặc đổi nhãn bản cũ. Nêu nguyên tắc trước, cho thấy một dấu hiệu người đọc nhận ra trong đời sống và hệ quả của nó. Hạn chế “có thể thử”, câu chỉ dẫn dài, các tiêu đề mở đầu giống nhau. Đọc từng hào như một thẻ độc lập. Ưu tiên tiêu đề 6–14 từ. Tránh chỉ dẫn bó hẹp trong một nghề, một món hàng hay một loại chuyến đi.

## Hai tiêu chí bổ sung

- G9 · Đối chiếu tám lĩnh vực theo từng hào, nhất là Công danh và Tiền tài, Tình duyên và Gia đạo, Mưu sự và Xuất hành. Khi đổi nhãn mà ý vẫn y nguyên, viết lại. Kiểm tra cả chủ đề mới như sức khỏe và học hành không bị biến thành lời khuyên tự phát triển chung.
- G10 · Giới hạn diễn giải. Quẻ không chẩn đoán, dự báo bệnh, gán nguyên nhân y khoa, hứa phục hồi, hướng dẫn dùng thuốc hay trì hoãn chăm sóc. Không chỉ dẫn đầu tư, báo lãi lỗ, phán đỗ trượt, duyên định sẵn, ngày giờ tốt xấu hay cam kết an toàn chuyến đi. Không khuyến khích ép buộc hoặc chịu đựng tổn hại.

Ghi bằng chứng G1–G10 trong log. Khi đạt, chốt bằng mười dòng riêng G1 PASS đến G10 PASS và dòng cuối PASS. Nếu còn lỗi, dùng quy trình fail. Mã chỉ kiểm tra cấu trúc và trùng nguyên văn. Worker chịu trách nhiệm độ trung thành và chất lượng.

## Đọc thành tiếng trước khi chốt G4

Dùng tám bản 01-thuan-can.json đã rà trong corpus/vi-v2.0 làm mốc về cách viết tiêu đề và thông điệp. Không dùng các cụm rút gọn như “năng lực có nền”, “nắm quyền hết”, “tạo đủ thế”. Viết rõ ai làm gì, vì sao điều ấy đáng để ý. Chẳng hạn, “Làm chỗ dựa để cả nhà cùng vững vàng” nói được cả trách nhiệm lẫn giới hạn của người gánh vác. Tránh đồng loạt mở tám đoạn bằng tên lĩnh vực, tránh khẩu hiệu và các câu đối lập lặp đi lặp lại. Dùng lời Việt tự nhiên, không cắt mất từ để đạt độ dài gợi ý.
