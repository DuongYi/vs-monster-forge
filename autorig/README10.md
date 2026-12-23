# VS AutoRig 1.0 · Unity Play Mode ngoại tuyến

Bộ thử tích hợp vào bản sao client Unity 6000.3.28f1 có Spine-Unity 4.2. Không thay Addressables, prefab phát hành hoặc luật sát thương. Rig 27, 28 và 32 đã có trong Builds/Rig10. Mỗi bản có chín animation. Trường skeleton.hash bắt buộc với SkeletonJson.cs của dự án.

## Dựng và chạy lại

- Ở thư mục engine, dùng thư viện trong requirements.txt, npm ci, Node 22, trình biên dịch C, ffmpeg. Chạy python3 bone10.py 27 demo/27 và lặp với 28, 32. Dùng python3 verify09.py demo để kiểm tra chuyển động. Mã gallery hỗ trợ bản 1.0.
- Chép nội dung unity10 vào một bản sao sạch của client game. Giữ client bên cạnh fights-break-sphere-be và database trong thư mục dự án. Chỉ chạy entry point trong bản sao riêng vì nó mở cảnh trống và tự thoát Unity. Nếu muốn thay bộ rig đi kèm, chạy python3 Builds/Rig10/export10.py /đường/dẫn/demo từ bản sao.
- Trong bản sao client chạy python3 Builds/Rig10/server.py rồi python3 Builds/Rig10/rain.py. Cần javac và java. Dữ liệu lấy từ database/remake_server_1412_2348.sql. Probe biên dịch các phương thức Java gốc được trích trực tiếp, thay dịch vụ bản đồ, mục tiêu, sát thương và đồng hồ bằng đối tượng thử. Không kết nối cơ sở dữ liệu hoặc tài khoản game.
- Chạy Unity với -batchmode -projectPath "$PWD" -buildTarget OSXUniversal -executeMethod RigReview10.Start -logFile /tmp/rig10.log. Cần GPU. Không thêm -quit hoặc -nographics. Chờ RIG10 DONE 1635. Chạy python3 Builds/Rig10/audit.py và python3 Builds/Rig10/video.py với Pillow, FFmpeg và Arial trên macOS.
- Mã thử gắn SkeletonAnimation vào bản sao prefab, vô hiệu hóa Animator và hành vi mạng, dựng lại kế hoạch bằng BossStoryCast.Plan và lấy mẫu Play Mode từng 20 ms. Bản ghi dùng camera Unity. Vùng kiểm tra, đồng hồ và HP là lớp chú thích hậu kỳ từ dữ liệu thử. Không dùng số HP để cân bằng game.
