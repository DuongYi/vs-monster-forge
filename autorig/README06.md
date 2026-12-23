Làm việc tại vs-monster-forge/autorig trong kho game-distribution. Áp dụng mặc định cho mọi quái làm lại bằng Spine.

## Quy tắc chuyển đổi

- Chỉ lấy thiết kế tĩnh để tách thân, chi, phụ kiện, hiệu ứng và các góc bộ phận thực sự cần. Lập danh sách lớp theo khớp và thứ tự che khuất. Vẽ bù phần bị che hoặc sai tỷ lệ. Không đóng gói ảnh toàn thân theo từng dáng, frame thừa, atlas FBF hoặc clip cũ. Giữ nguyên tài sản gốc trong game.
- Dựng lại mọi action trên rig. Chỉ giữ giao diện game cần như tên trạng thái, loop, sự kiện và thời điểm va chạm. Không nhập chuỗi pose, không phát lại action FBF, không tráo ảnh toàn thân. Nếu cần góc mới, chỉ thay lớp của bộ phận đó. Dọn key trùng và lớp không được dùng.
- Cố định camera, pivot và đường đất. Tách nhịp thở khỏi thời lượng FBF. Kiểm tra chân trụ trong không gian thế giới, vai và đùi, mối nối vòng lặp và gồng sang tung. Khi gục, chia pha mất thăng bằng, khuỵu, chống tay, thân đổ và đầu rơi trễ. Không xoay cả người như một khối.
- Render tại độ phân giải gấp đôi rồi thu nhỏ, giữ bảng màu cố định theo clip, dùng ảnh trung gian lossless. So sánh GIF với bản lossless và Ma Lang V3. Kiểm tra trong Unity trước khi tuyên bố đạt chất lượng runtime.

## Dựng lại ba mẫu 27, 28, 32

Dùng Python 3, Node 22, npm, trình biên dịch C và ffmpeg có WebP. Chọn thư mục đầu ra mới.

    python3 -m pip install -r requirements.txt
    npm ci
    for n in 27 28 32; do python3 bone06.py "$n" demo/$n; done
    python3 verify06.py demo
    python3 gallery.py demo
    python3 compare06.py demo ../workspace/autorig/wolf-v3/export/wolf

Lệnh cuối cần rig tham chiếu bên ngoài và Arial Bold trên macOS. Thư mục V3 chỉ phục vụ đối chiếu. Ba mẫu dùng năm lớp cơ thể và một texture hiệu ứng chung cho hai xương. Với boss mới, chuẩn bị profile khớp, lớp tĩnh, vị trí gốc và ánh xạ action riêng trước khi chạy. Không dùng standard.py làm lệnh dựng vì chế độ cũ có thể nạp FBF.
