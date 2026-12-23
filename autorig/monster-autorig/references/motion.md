# Chuyển động và kiểm thử

## Nhịp và tiếp đất

- Đối chiếu Ma Lang V3 về độ ổn định đầu và độ trễ bờm, tai, đuôi. Dùng xương hàm cho cắn và gầm. Với thú bốn chân, phân pha chân theo dáng đi, vai và đùi truyền trọng lượng. Với rắn như Vẫn Lạc Tâm Viêm V8, dùng chuỗi thân, kiểm tra độ phủ ở khúc cong lớn nhất và nhịp uốn truyền dần xuống đuôi. Giữ đúng giải phẫu đã duyệt.
- Move của người mặc định đi bộ. Dáng thẳng, chân trụ gần duỗi, tránh nhón cả bước, gối khom liên tục, hai chân cùng bay hoặc đầu lắc theo từng khớp. Với rig tại chỗ, cộng vận tốc di chuyển vào tọa độ chân trước khi đo độ trượt. Nếu chưa có vận tốc, chỉ so sánh sải và thời gian chống hai bên. Khi đánh, giữ chân trụ tới lúc thật sự chuyển trọng tâm.
- Lấy mẫu ma trận xương sau IK, trọng số mesh và physics. Đo độ dài đoạn, tốc độ và bước nhảy giữa khung, so chiều cao đế thật với đường đất. Không suy vị trí đế từ pivot hay mép chữ nhật trong suốt. Chạy nhiều vòng liên tục để tách độ trễ physics khỏi lỗi nối vòng. Kiểm tra cả Idle ↔ Move, đánh → Idle và gồng → tung theo thời gian blend của controller. Nếu blend bằng 0, so hai khung liền kề ở điểm đổi. So cả vũ khí để phát hiện đao đảo phía khi dừng hoặc quét xuống dưới đế khi đi.

## Đòn đánh và FX

- Tắt FX và nhìn bóng dáng để phân biệt từng chiêu. Dựng lấy đà, chuyển trọng tâm, tiếp xúc, theo đà và thu thế. Đánh thường gọn, skill có hướng, biên độ, nhịp và thế kết riêng. Chùy nặng có quán tính, có thể vác vai lúc nghỉ theo concept. Kiếm có đường chém rõ, trượng xoay quanh điểm nắm. Kiểm tra điểm nắm thứ hai khi dùng hai tay và thời điểm buông tay.
- Với cung, khóa tay giữ cung, nối dây tới ngón kéo và đuôi tên, nhả cùng thời điểm rời dây. Với xích, neo mắt đầu vào tay, giữ khoảng cách từng mắt tới móc, cho đoạn xa trễ theo lực và chùng sau va chạm. Đo sai số theo kích thước rig, không bê hằng số của nhân vật khác.
- Boss lớn có thể có hào quang nhẹ quanh thân. Làm FX riêng theo đòn, theo nguyên tố và pha gồng, tung, tan. Dùng lớp tĩnh, xương và alpha slot fx_ cho AutoRig 1.0. Không che khớp, điểm chạm hoặc vùng cảnh báo. So với bullet và effect prefab để tránh phát đạn hai lần. Kiểm tra bật và tắt FX, cả khi bị ngắt chiêu.

## Die theo loại

- Người mất thăng bằng, khuỵu gối, chống tay hoặc buông vũ khí, đổ thân rồi đầu chạm trễ. Đổi nét mặt, trải áo choàng và gấu theo mặt đất. Kiểm tra tóc không rơi khỏi đầu, tay chân không xuyên thân. Chốt tư thế nằm hẳn, có nhịp lắng và giữ cuối. Tránh xoay nguyên thân hoặc bật về Idle.
- Thú hạ vai, gập chân, sườn chạm đất, đầu và đuôi theo sau. Khôi lỗi mất lực từng khớp, có thể rời mảnh theo chất liệu. Linh thể và lửa tàn dần theo lớp. Thể bay cần quỹ đạo rơi và nhịp tiếp đất. Kiểm tra thời điểm game ẩn prefab để pha cuối còn nhìn thấy.

## Thời lượng, review và Unity

- Đối chiếu thời lượng JSON, AnimationClip, tốc độ state, tham số tốc độ, prefab và kế hoạch cast. Chỉ tính clip thực sự được gọi. Khi sửa timing, đồng bộ key xương, slot, draw order, biến dạng mesh, sự kiện và FX. Giữ mốc chạm đòn. Không lấy thời lượng từ frame FBF thừa hoặc áp thời lượng của một đợt cho mọi boss.
- Xem bone10.py, verify09.py, lineup09.py và gallery.py cho quy trình ban đầu. Với bản sau chọn đúng bộ kiểm tra theo nguồn, như verify7motion.py, verify_revised789.py hoặc verify_fix1013.py. Đọc giả định về dữ liệu cũ, file đầu ra và đường dẫn trước khi chạy. Một số kiểm tra chỉ đúng trước tích hợp. Xác nhận các action ngoài phạm vi vẫn như bản duyệt.
- Cố định camera, pivot, zoom và đường đất suốt clip. Render 2× rồi thu nhỏ từ ảnh lossless, dùng bảng màu cố định mỗi GIF. Xử lý UV xoay, atlas nhiều trang, chiều rộng và cao riêng, PMA theo từng trang, tint và additive. So lại với ảnh lossless trước khi kết luận rung do rig. Dùng xương thực cùng thời điểm với bản sạch. Ưu tiên 50 fps, mỗi khung 20 ms, làm tròn tổng thời lượng thay vì lặp khung cuối. Đọc lại GIF kiểm tra số khung, thời lượng và cắt hình. Bản tổng hợp Move có ít nhất hai vòng. Ghi rõ đoạn Idle nối thêm và vòng lặp chỉ để review.
- Đọc README10.md trước khi tích hợp thử trong bản sao. Kiểm tra skeleton.hash, phiên bản Spine, rig.json, rig.atlas.txt và từng trang PNG. Kiểm tra GUID, prefab, SkeletonDataAsset, material, controller, loop, tên state, sự kiện, scale, flip và Addressables trong Unity. Đối chiếu từng tệp đã duyệt với đích sau khi chép, bảo toàn .meta và thay đổi không liên quan.
- Khi thử chiến đấu, đối chiếu FB BossStory trong backend và SQL đang dùng. Kiểm tra mục tiêu khi chốt đòn, tâm vùng tròn hoặc chiều rộng toàn dải, thử trong, sát biên và ngoài biên. Tách triệu hồi, đòn đặc trưng và sát thương trực tiếp. Ghi riêng hết cảnh báo, tiếp xúc, tick xử lý và gói trừ HP. Phân biệt phát lại ngoại tuyến với độ trễ thực. Khi quay Play Mode, có bản sạch và bản kèm đồng hồ, vùng đánh. Không thay bản phát hành để thử.
