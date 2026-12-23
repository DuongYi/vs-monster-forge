# VS AutoRig 0.6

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

## Lưu trữ các phiên bản cũ

# VS AutoRig 0.5 · BossStory

Dùng Python 3, Node 22, npm, trình biên dịch C và ffmpeg có WebP. Chạy trong thư mục autorig với đầu ra mới.

    python3 -m pip install -r requirements.txt
    npm ci
    for n in 27 28 32; do python3 bone05.py "$n" "demo/$n"; done
    python3 gallery.py demo
    python3 preview05.py demo

Lệnh cuối dùng phông Arial Bold trên macOS. Ba mẫu dùng lớp tĩnh assets05, hồ sơ khớp profiles và chuyển động tham chiếu dạng số. Dùng controller và metadata để đối chiếu tên, pivot, thời lượng và vòng lặp. Gói 0.5 chỉ kèm metadata của fixtures. Mỗi clip chỉ có tracks bones. Kiểm tra qa.json, chân trụ, đường viền, vai, đùi và đoạn nối gồng sang tung trong Review.html. Thử trong Unity trước khi đưa vào game. Với boss mới cần chuẩn bị lớp tĩnh, hiệu chỉnh profile và thêm ánh xạ trong bone05.py trước khi dựng. Vẽ bù lớp thiếu hoặc sai tỷ lệ.

Hướng dẫn dưới đây dành cho mã cũ trong kho đầy đủ.

# VS AutoRig 0.4 · BossStory

Dùng Python 3, Node 22, npm, trình biên dịch C và ffmpeg có WebP. Bộ mẫu nội bộ nằm trong fixtures. Các lệnh dưới chạy trong thư mục autorig với một thư mục đầu ra mới.

    python3 -m pip install -r requirements.txt
    npm ci
    python3 -m unittest test_detect test_motion03 test_standard
    python3 standard.py 27 demo/27
    python3 standard.py 28 demo/28
    python3 standard.py 32 demo/32
    python3 gallery.py demo

Mở demo/Review.html. GIF-04.zip chứa một GIF cho từng trạng thái. Spine-04.zip chứa từng rig riêng. Để rig.json, rig.atlas.txt, rig.png và casts.png cạnh nhau. actions.json lưu nguồn, vị trí pivot, PPU, thời gian, cách dựng và cờ lặp. qa.json ghi kết quả kiểm tra bằng Spine JS. Cần kiểm tra tiếp trong Unity, gắn trình điều khiển, chuyển trạng thái và đồng bộ logic trận đấu trước khi thay prefab.

## Thêm boss

Dùng python3 standard.py 33 demo/33 --source "/đường/dẫn/thư/mục BossStory". Thư mục cần controller chính, animation, PNG 500 × 500 nền trong, kèm meta. Khi không có profiles/33-v04.json, engine dò từ ảnh rồi xuất profile.json. Xem parts.png, Move.gif và các action. Nếu cần hiệu chỉnh, lưu hồ sơ đã sửa vào profiles/33-v04.json, giữ source là tên thư mục thực tế, dựng sang thư mục mới. Hồ sơ cũ phải tương ứng boss đã chọn. Ba boss mẫu ưu tiên đọc client trong dự án, dùng fixtures khi tách riêng.

Bộ đọc hỗ trợ controller YAML Unity đơn giản dùng clip sprite không có event, tốc độ dương, ảnh 1 là dáng đứng, 15 và 16 là dáng ngã. Kiểm tra các cặp S1 đến S4 theo controller. Không tự thêm S3 hoặc S4 khi controller không có. Bullet và Effect là controller khác. Từ chối tỷ lệ lớp thay thế ngoài khoảng 0,80–1,25 so với hình gốc, chi quá ngắn hoặc dài, sai điểm cuối và bàn chân lệch mặt đất quá 20 px. Đây là ngưỡng thử nghiệm của studio, không phải chuẩn Unity. Xử lý hình sai bằng vẽ lại lớp PNG riêng. Không kéo ảnh cho qua kiểm tra.

Idle và Move dùng rig phân chi. Hai đòn, các pha kỹ năng và Die dùng dáng FBF đúng mốc của clip gốc cùng lưới có xương phụ. Giữ hiệu ứng đã vẽ liền trong ảnh. Các GIF lặp để xem, cờ lặp trong game lấy từ actions.json. Bộ mẫu không mô phỏng sát thương, đạn hoặc AI.

## Công cụ bốn clip 0.3 để đối chiếu


Bản thử nghiệm dòng lệnh cho ảnh BossStory 500 × 500 RGBA có nền trong suốt. Thử trên macOS với Python 3, Node.js 22, npm, trình biên dịch C và FFmpeg. Chạy trong thư mục chứa engine.py.

    python3 -m pip install -r requirements.txt
    npm ci
    python3 engine.py profiles/27-v03.json test-27
    python3 engine.py profiles/28-v03.json test-28
    python3 engine.py profiles/32-v03.json test-32


Mỗi lần chạy cần thư mục kết quả mới. Mặc định đọc trực tiếp BossStory trong dự án. Khi giải nén riêng, ba hồ sơ dùng bản sao trong samples nếu thiếu nguồn dự án. Dùng --source "/đường/dẫn" để chọn bộ ảnh khác. Cài skill bằng cách sao chép thư mục monster-autorig vào ~/.codex/skills. Nếu di chuyển dự án, cho Codex biết đường dẫn chứa engine.py.

## Hồ sơ 0.3

Ba hồ sơ có hậu tố -v03 dùng mốc khớp đã rà lại từ kết quả tự động. Mỗi rig có hai xương hỗ trợ vai và hai xương hỗ trợ đùi. motion03.py tạo nhịp ngực, hông và điều chỉnh độ gập chân. Đòn tay có hai đoạn cố định chiều dài. Tư thế ngã dùng chuyển độ mờ giữa ảnh 15 và 16. Đế giày được kiểm tra theo vị trí cổ chân trong chu kỳ tại chỗ, chưa đo chuyển động trong scene Unity.

Ảnh thay thế dùng ô trong sprite sheet. cell chứa chỉ số ô từ 0 và tổng số cột. rect xác định vị trí đặt trên khung 500 px. tint giảm sáng chân xa. Boss 27 giữ tay gần đã vẽ ở 0.2, thêm cánh tay xa. Boss 28 dùng cùng hình đùi cho hai chân sau với tỷ lệ và sắc độ riêng. Boss 32 chỉ dùng boots.png cho hai giày ngắn hướng phải. Không dùng ô chân giáp dài bị loại trên sheet cũ.

Đưa thư mục PNG thay cho hồ sơ để dò một boss mới. Ví dụ

    python3 engine.py samples/27 test-auto --name "Tuyết Ma Vương"

## Tự động nhận diện và vẽ bù

Đầu vào là thư mục chứa 1.png, 15.png, 16.png hoặc một hồ sơ JSON. Dùng đường dẫn trực tiếp tới thư mục boss trong client để lấy ảnh mới nhất. Khi đưa thư mục, detect.py đo vùng tiếp đất trên kênh alpha, ghép mẫu cơ thể theo hộp bao, tìm tâm chi theo khoảng cách đến biên và chạy quy hoạch động tìm đường cắt dọc tay. Ba dải tiếp đất được coi là bốn chân với hai chân chồng nhau. Đây là quy tắc hình học cho dáng đứng giống mẫu 28 và 32. Cánh, áo choàng, bàn chân bị che hoặc hình nghiêng mạnh có thể làm sai kết quả. Có thể gợi ý --type biped hoặc --type quadruped. Kiểm tra parts.png và các lớp PNG.

Để vẽ bù, lưu một PNG trong suốt cho mỗi chi bên trong repairs/<mã>. Sao chép parts.json từ repairs/27 và đặt rect theo x, y, rộng, cao trên ảnh gốc. Engine cắt biên trong suốt và khớp ảnh với vùng này. front đưa chi lên trước thân. Chỉ dùng khóa leg1, leg2, arm3, arm4 hoặc leg1 đến leg4 tùy dáng. Chạy --repairs repairs/<mã> để thay lớp. Bỏ tùy chọn để dùng ảnh cắt gốc. Profile xuất có lưu tham chiếu bộ phận thay thế. Để dùng lại, giữ thư mục repairs đi kèm. Tạo ảnh bù là bước riêng do trợ lý hoặc họa sĩ thực hiện.

walk.gif lặp một chu kỳ và review.gif hiển thị đủ bốn động tác ở 50 fps. skeleton.gif hiển thị xương ở 25 fps. qa.json đo biên độ vị trí xương cổ chân lúc chống trong hệ tọa độ tại chỗ của boss hai chân. Phép đo này không đánh giá trượt trong cảnh Unity khi nhân vật tiến về trước.

## Chỉnh tay khi cần

Mở ảnh 1.png ở đúng kích thước. Sao chép JSON cùng kiểu và đổi name, source, các tâm xương body, các chuỗi chân legs và tay arms. Tọa độ pixel từ góc trên trái, trục y đi xuống. Mỗi chi có ba điểm từ gốc đến khớp giữa rồi bàn chân hoặc nắm tay. Bốn chân theo thứ tự sau gần, sau xa, trước gần, trước xa. Với hai chân dùng chân gần, chân xa, tay gần, tay xa. Đặt bốn đa giác cuts theo đúng thứ tự chi. Vùng dưới footBoundary mặc định 445 thuộc bàn chân. Chỉnh nếu áo hoặc tay thòng thấp. Giữ tên xương trong hồ sơ mẫu. strength thay đổi biên độ dịch chuyển sói. death chỉ hai số ảnh thay thế, lần lượt là tư thế ngã và nằm. Cần kiểm tra mắt và sửa mốc cho mỗi dáng mới.

## Dữ liệu và giới hạn

reference/wolf.* lưu bản chuẩn U Viêm Ma Lang V3. reference/motion.json lưu vị trí và góc thế giới lấy mẫu từ bản chuẩn bằng spine-core. Hồ sơ sói lấy chuyển động tương ứng theo tên xương. Khôi lỗi sử dụng quy luật chuyển trọng tâm riêng cho hai chân. Ba clip đầu dùng lưới có trọng số từ ảnh 1. Death chuyển sang hai hình FBF khóa ở 32% và 57% thời lượng. Không có VFX lửa của bản dựng video V3, sự kiện chiến đấu hoặc IK trực tiếp.

review.gif và poses.jpg được dựng từ rig.json, rig.png và rig.atlas.txt sau khi đọc lại bằng Spine JS 4.2. qa.json ghi số mẫu và sai số đỉnh giữa đầu và cuối vòng. Kiểm tra thêm các khớp bị che và dây giáp. Chưa xác minh trong Unity. Giữ từng bộ ba rig trong thư mục riêng để tránh đè tên. Tài nguyên mẫu chỉ dùng nội bộ dự án.
