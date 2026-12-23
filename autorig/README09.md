# VS AutoRig 0.9

Dựng ba boss từ lớp tĩnh và xương Spine 4.2. Dùng Python 3, Node 22, npm, cc và ffmpeg có WebP. GIF ghép dùng Arial Bold trên macOS.

    python3 -m pip install -r requirements.txt
    npm ci
    for n in 27 28 32; do python3 bone09.py "$n" demo/$n; done
    python3 verify09.py demo
    python3 lineup09.py demo
    python3 gallery.py demo

Trong mỗi thư mục boss, rig.json, rig.png và rig.atlas.txt là dữ liệu Spine. Không đưa các GIF hoặc thư mục WebP vào game. Các đòn dùng hình tĩnh tạo bằng fxart09.py, ghép atlas trong effects09.py. Chỉ dùng xương và độ mờ slot fx_ để chuyển động. Không có chuỗi ảnh thay dáng. Hiệu ứng bám theo điểm ra đòn, vỡ ra hoặc lan đi khi tiếp xúc. Dùng góc mở hàm và pose ngã từ 0.8.

| Boss | Attack_1 | Attack_2 | S1 | S2 |
| --- | --- | --- | --- | --- |
| 27 | Ba vệt vuốt băng | Lưỡi băng quét | Gai băng từ mặt đất | Ấn tuyết xoay |
| 28 | Dấu nanh khép | Ba vệt vuốt ngọc | Sóng âm | Vệt lao và vòng tiếp đất |
| 32 | Tia lửa va đập | Vòng cung đấm móc | Tia năng lượng từ lõi | Nắm đấm bánh răng và vết nứt đất |

Duyệt ở 50 hình/giây. Mỗi clip gồng lặp riêng, cuối pha gồng khớp với đầu pha tung. GIF ghép có giữ khung cuối giữa các lượt, GIF riêng theo thời lượng clip làm tròn đến 20 ms. Camera 0,88 chỉ ảnh hưởng bản duyệt. Kiểm tra event sát thương, hitbox và chuyển trạng thái trong Unity trước khi phát hành.
