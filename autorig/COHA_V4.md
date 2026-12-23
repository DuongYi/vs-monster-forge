# Cổ Hà V4 · duyệt chuyển động

Chạy trong thư mục autorig sau khi dựng Idle V4. Giữ nguyên thư mục coha-v4/56. Phần chuyển động dùng các lớp V4 và một số vùng hiệu ứng tĩnh của atlas coha-v3/56.

    python3 coha_full4.py
    python3 coha_full4_review.py
    python3 coha_full4_qa.py

Dữ liệu xuất tại ../workspace/autorig/coha-v4-full. Dùng đúng các trang rig.png, effects.png, repair.png và rest.png kèm rig.json, rig.atlas.txt. Không đưa world.json, ảnh WebP hoặc GIF vào bản game.

## Khi dựng thêm nhân vật

- So dáng nghỉ với ảnh chuẩn ở cùng kích thước. Khóa hướng đầu, tay đỡ, đai và cổ chân trước khi tạo chuyển động.
- Kiểm tra các vùng bị che ở góc gập lớn nhất. Vẽ thêm phần áo trong, vai, tóc, khớp gối, cổ tay theo từng góc. Tách riêng phần ngọn tóc và nếp vải khi gục.
- Dùng góc giày riêng cho tiếp đất, đạp mũi và đưa chân qua. Giữ đúng điểm chạm, thử hai vòng bước. Nếu thêm chạy, tạo lại góc tiếp đất và nhịp đạp cho chạy.
- Cổ Hà nhìn sang phải. Tay xa đỡ đỉnh đến khung 32 của Die. Gốc đỉnh cách gốc bàn tay 17 đơn vị ngang và 8 đơn vị dọc trong hệ tọa độ bàn tay.
- Kiểm tra chuyển tiếp gồng và tung ở cả xương, đỉnh mesh và độ mờ. Khi tích hợp phải kiểm tra riêng thời lượng cảnh báo, thời điểm sát thương và chuyển trạng thái trong Unity.
