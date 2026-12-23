# Tạo hình và tách khớp

## Quy tắc bắt buộc khi tách rig hai chân, kể cả thú nhân

- Chuẩn tô màu và lên bóng là Cổ Hà V4.2 (autorig/coha_original.png). Giữ nét viền nâu mảnh, sáng tối thành mảng chuyển nhẹ, ánh kim vừa ở mép. Gom lông thành cụm như tóc Cổ Hà. Không tả sợi lông, cơ bắp hay vật liệu kiểu hiện thực. Đối chiếu ở kích thước game trước và sau tách.
- Dùng dáng tĩnh gốc trong client làm mốc cho mặt, vai, thân, hướng chân và vũ khí. Phân loại theo giải phẫu nhìn thấy. Hổ, sói và ưng Mộ Lan đều đứng hai chân.
- Không dùng lại khuôn 9 mảnh của wave5/wave6 làm rig hoàn chỉnh. Sheet nguồn chỉ là nguyên liệu. Tách theo khớp và vùng khuất, vẽ bù đầu nối trước khi ráp. Không kéo giãn ảnh bị cụt để lấp khe.
- Mỗi tay có vai, khuỷu, cổ tay và bàn tay điều khiển riêng. Neo cán vào lòng bàn tay. Tách ngón cầm, dây cung, mũi tên, vuốt theo chức năng. Tách chuỗi cánh, đuôi, tóc, áo choàng nếu có, cho ngọn trễ hơn gốc.
- Tách vạt sau, hai chân, vạt bên và vạt trước theo thứ tự sâu. Khóa đai vào hông. Mỗi chân có đùi, cẳng, bàn riêng, góc tiếp gót, đặt phẳng, đạp mũi vẽ riêng. Dùng IK giữ chiều dài xương, kiểm tra đế và tránh nhún eo kép.
- Trước khi xuất review, kiểm tra ảnh ráp so với gốc, khung chéo chân và gập khớp cực đại, gồng, chạm đòn, gục và nằm. Sửa phần lỗi tại nguồn. Với đợt 7 chạy bộ kiểm thử đúng phiên bản trước khi đóng gói. Xem cả bản sạch và xương tại 1×. Không coi kiểm tra cấu trúc là duyệt mỹ thuật.

## Đi bộ của quái và NPC hình người

- Luôn vẽ lại cả hai chân cho Move theo trang phục nhân vật. Dùng góc nghiêng theo hướng đi, đùi, cẳng và giày riêng, vẽ kín đầu khớp bị che. Không cắt ngang chân đứng dạng rồi xoay để giả bước đi.
- Neo đùi vào hông, giải IK hai đoạn giữ chiều dài xương. Khóa đế chân trụ theo vận tốc đi, nhấc gót, co gối, đưa chân qua và đặt gót. Kiểm tra cả hai chân ở pha giao nhau, mép tà áo, mặt đất và điểm nối vòng tại 1×. Giữ dáng bay cho linh thể không chân.

## Đối chiếu Spine người trong client

- Trước khi dựng nhân vật hai chân, chọn SpineNam hoặc SpineNu cùng loại vũ khí trong fights-break-sphere-client/Assets/Character. Dùng prince_reference.mjs với đường dẫn bỏ đuôi .json để lấy mẫu xương Idle, chay và danhthuong_1. Đối chiếu thời lượng, quỹ đạo hông, nhịp chân trụ, co chân sau, góc thân và tay cầm vũ khí theo tỷ lệ của nhân vật. Xem riêng clip chết nếu có. Giữ mốc sát thương của boss.
- Xuất GIF 1× có khớp thực từ Spine và thành phẩm, cho Move lặp ít nhất hai vòng trong bản tổng hợp. Kiểm tra vạt áo che chân, đế giày, tóc, vũ khí rời tay và pha nằm yên khi chết.

## Hướng hình nhân vật 2D phẳng trong game-distribution

- Trước khi gắn xương, kiểm tra trên cùng một dáng chuẩn theo hướng đã duyệt của mặt, cổ áo, vai gần và xa, khóa đai, vạt áo và mũi giày. Soi cả ảnh atlas và UV. Đổi hướng di chuyển bằng lật cả rig. Không để thân nhìn thẳng khi đầu đã xoay ngang.
- Vẽ kín cổ dưới hàm và mép vai bị khuất. Đặt khớp cổ giữa ngực và đầu. Neo đai ở eo, phân trọng số xuống vạt. Kiểm tra cùng tỷ lệ khi đứng, chạy, đánh và quỳ trước khi áp dụng hàng loạt.

## Kiểm tra độ giống ảnh duyệt trước khi làm tiếp action

- Giữ ảnh duyệt ở độ phân giải gốc. Ưu tiên dùng UV trực tiếp từ ảnh cho mặt, bàn tay, trang sức và hoa văn. Chỉ vẽ bù vùng khuất hoặc góc mới. Không dùng cả nhân vật làm một attachment.
- Đánh dấu hông, vai, khuỷu, cổ tay, đầu ngón, điểm nắm và trục vũ khí trên từng nhân vật. Không chép chiều dài và góc tay của nhân vật khác. Tách điểm xoay cổ tay khỏi điểm nắm. Góc bàn tay phải trừ góc nghỉ đã có trên ảnh. Kiểm tra cả ngón cái và lòng bàn tay.
- Ghi thứ tự lớp theo tư thế. Vòng nanh phải nổi trên ngực, nằm dưới hàm, tránh vẽ trùng dây hoặc che mất hạt. So sánh trang sức khi cúi, đánh và ngã. Khi kéo cung, đo khoảng cách dây đến đầu ngón.
- Đặt ảnh duyệt và Idle cạnh nhau tại cùng tỉ lệ, cùng đường đất. Đo sai số từng mốc. Kiểm tra cả hướng và hình dáng bằng mắt, vì chiều dài xương đúng vẫn có thể cho hình sai. Đánh giá riêng các khung cực trị ở tốc độ thật.
- Khi bảo trì riêng bản đợt 7 V2, xem wave7_compare.py và verify_wave7_v2.py. Sai số mốc cổ tay trong bản này dùng riêng cho khung 448×385 và tỷ lệ tham chiếu của bộ này. Ghi nhận khác biệt còn lại, không suy ra toàn bộ tạo hình đạt chỉ từ một chỉ số.

## Mốc đối chiếu theo lỗi

- Thiếu Chủ Huyết Tông V8.7 dùng để soi tỷ lệ đầu, thân và đường gấu. Vẽ các vạt riêng, nối liên tục viền đỏ vàng ở dáng nghỉ, thêm lớp lót sau chân. Khi bước, gấu nhường đầu gối và trở về có trễ. Tránh khe rỗng, hai vạt cao thấp vô cớ hoặc chân lòi trên áo.
- Cổ Hà V4.2 dùng để soi tóc, eo và bàn tay đỡ đỉnh. Giữ vị trí đáy đỉnh trên lòng bàn tay, hướng ngón và tay gần xa theo ảnh. Hắc Minh Vệ và Thú Nhân V3.2 dùng để soi cổ giày ôm cẳng và điểm xoay mắt cá.
- Lâm Tu Nhai V6 dùng để soi vai, trục đứng, tóc và độ dài kiếm. Đối chiếu thêm NPC và boss đúng phiên bản. Giữ tóc gắn da đầu, tránh lộ đường cắt quanh mũi, miệng, cổ khi đổi góc. Dùng mắt nhắm và miệng riêng lúc chết nếu cần.
- Kiểm tra thứ tự vẽ tại từng pha. Tay xa co về sau thân, tay gần cùng vũ khí ở lớp hợp với điểm nắm. Dùng thay đổi draw order ở lúc qua thân nếu cần. Không ép một thứ tự lớp cho cả clip. Thử tắt riêng áo, tóc, VFX để lộ khớp và vùng vẽ bù.
