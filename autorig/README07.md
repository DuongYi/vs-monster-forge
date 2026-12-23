# VS AutoRig 0.7

Dựng chuyển động từ lớp tĩnh cho 27, 28 và 32. Bản duyệt không phát VFX. Idle và Move giữ nhịp của 0.6 Fix. Các đòn có pha lấy đà, tiếp xúc, giữ lực và thu về trong strikes07.py. Ground07 tính độ dịch ngang cuối từ đường bao và tính điểm tựa từ vùng có bề rộng, bỏ qua chi tiết mảnh. Kiểm tra lại chiều rộng tiếp xúc nếu đổi kích thước nhân vật.

Cần Python 3, npm, Node, cc, ffmpeg và Arial Bold trên macOS cho GIF tổng hợp.

    npm ci
    python3 -m pip install -r requirements.txt
    for n in 27 28 32; do python3 bone07.py "$n" demo/$n; done
    python3 verify06.py demo
    python3 gallery.py demo
    python3 lineup07.py demo

Các GIF ghép phát 50 hình/giây và nghỉ ở cuối mỗi lượt. Dùng GIF riêng hoặc Review.html để kiểm tra từng clip. Kiểm tra hitbox, thời điểm sát thương và chuyển trạng thái trong Unity trước khi thay thế tài sản đang chạy.
