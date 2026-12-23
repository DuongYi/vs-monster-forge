# VS AutoRig 0.8

Bản duyệt chuyển động thuần xương cho Lang Vương Đầu Đàn và Khôi Lỗi Hộ Viện. Dùng Python 3, Node 22, npm, cc và ffmpeg có hỗ trợ WebP.

    python3 -m pip install -r requirements.txt
    npm ci
    for n in 28 32; do python3 bone08.py "$n" demo/$n; done
    python3 verify08.py demo
    python3 preview08.py demo
    python3 gallery.py demo

Mỗi boss có chín clip. Không trộn ảnh FBF. Mẫu 28 dùng jaw08.py với xương jaw con của head, hàm dưới vẽ riêng, khoang miệng có hai cạnh theo hai xương và nanh trên dùng lại vùng atlas đầu. Góc mở gắn với Attack_1 và S1_Tung. Mẫu 32 dùng fall08.py điều khiển hông, vai và tứ chi, sau đó ground07.py giải vị trí tiếp đất. Xem khung cuối Die và kiểm tra độ cứng thân giáp. Với mẫu mới cần đặt lại tâm xoay và các vùng UV theo thiết kế riêng.

GIF duyệt chạy 50 hình/giây, có giữ khung cuối giữa các lượt. GIF trong thư mục từng boss không thêm khoảng nghỉ. Khi gắn vào Unity, kiểm tra riêng hitbox lúc khép hàm và vị trí điểm gốc lúc gục.
