## Quy tắc bắt buộc khi tách rig hai chân, kể cả thú nhân

- Chuẩn tô màu và lên bóng là Cổ Hà V4.2 (autorig/coha_original.png). Giữ nét viền nâu mảnh, sáng tối thành mảng chuyển nhẹ, ánh kim vừa ở mép. Gom lông thành cụm như tóc Cổ Hà. Không tả sợi lông, cơ bắp hay vật liệu kiểu hiện thực. Đối chiếu ở kích thước game trước và sau tách.
- Dùng dáng tĩnh gốc trong client làm mốc cho mặt, vai, thân, hướng chân và vũ khí. Phân loại theo giải phẫu nhìn thấy. Hổ, sói và ưng Mộ Lan đều đứng hai chân.
- Không dùng lại khuôn 9 mảnh của wave5/wave6 làm rig hoàn chỉnh. Sheet nguồn chỉ là nguyên liệu. Tách theo khớp và vùng khuất, vẽ bù đầu nối trước khi ráp. Không kéo giãn ảnh bị cụt để lấp khe.
- Mỗi tay có vai, khuỷu, cổ tay và bàn tay điều khiển riêng. Neo cán vào lòng bàn tay. Tách ngón cầm, dây cung, mũi tên, vuốt theo chức năng. Tách chuỗi cánh, đuôi, tóc, áo choàng nếu có, cho ngọn trễ hơn gốc.
- Tách vạt sau, hai chân, vạt bên và vạt trước theo thứ tự sâu. Khóa đai vào hông. Mỗi chân có đùi, cẳng, bàn riêng, góc tiếp gót, đặt phẳng, đạp mũi vẽ riêng. Dùng IK giữ chiều dài xương, kiểm tra đế và tránh nhún eo kép.
- Trước khi xuất review, kiểm tra ảnh ráp so với gốc, khung chéo chân và gập khớp cực đại, gồng, chạm đòn, gục và nằm. Sửa phần lỗi tại nguồn. Với đợt 7 chạy bộ kiểm thử đúng phiên bản trước khi đóng gói. Xem cả bản sạch và xương tại 1×. Không coi kiểm tra cấu trúc là duyệt mỹ thuật.

## Kiểm tra độ giống ảnh duyệt trước khi làm tiếp action

- Giữ ảnh duyệt ở độ phân giải gốc. Ưu tiên dùng UV trực tiếp từ ảnh cho mặt, bàn tay, trang sức và hoa văn. Chỉ vẽ bù vùng khuất hoặc góc mới. Không dùng cả nhân vật làm một attachment.
- Đánh dấu hông, vai, khuỷu, cổ tay, đầu ngón, điểm nắm và trục vũ khí trên từng nhân vật. Không chép chiều dài và góc tay của nhân vật khác. Tách điểm xoay cổ tay khỏi điểm nắm. Góc bàn tay phải trừ góc nghỉ đã có trên ảnh. Kiểm tra cả ngón cái và lòng bàn tay.
- Ghi thứ tự lớp theo tư thế. Vòng nanh phải nổi trên ngực, nằm dưới hàm, tránh vẽ trùng dây hoặc che mất hạt. So sánh trang sức khi cúi, đánh và ngã. Khi kéo cung, đo khoảng cách dây đến đầu ngón.
- Đặt ảnh duyệt và Idle cạnh nhau tại cùng tỉ lệ, cùng đường đất. Đo sai số từng mốc. Kiểm tra cả hướng và hình dáng bằng mắt, vì chiều dài xương đúng vẫn có thể cho hình sai. Đánh giá riêng các khung cực trị ở tốc độ thật.
- Đợt 7 V2 chạy wave7_compare.py và verify_wave7_v2.py. Sai số mốc cổ tay trong bản này dùng riêng cho khung 448×385 và tỷ lệ tham chiếu của bộ này. Ghi nhận khác biệt còn lại, không suy ra toàn bộ tạo hình đạt chỉ từ một chỉ số.
