---
name: monster-autorig
description: Chuyển quái, NPC và boss FBF của game-distribution sang Spine 4.2 bằng VS AutoRig 1.0, tách và vẽ bù bộ phận, sửa chuyển động, xuất GIF xương và thành phẩm, kiểm kê hoặc tích hợp prefab Unity.
---

Làm việc trong `vs-monster-forge/autorig`. Phân biệt bản thử, bản duyệt và bản đang chạy trong `fights-break-sphere-client`.

## Chốt đối tượng và phạm vi

- Ghi đường dẫn prefab, khóa Addressables, GUID SkeletonDataAsset, controller, hình duyệt, phiên bản từng action và nguồn. Phân biệt Monster với Boss/BossStory, kể cả khi trùng số. Tên nhân vật hay ID riêng lẻ không đủ phân biệt. Lâm Tu Nhai 42 và 52 là hai prefab. Kiểm tra cả những nơi dùng chung atlas, rig hoặc controller trước khi sửa.
- Mặc định chỉ sửa phần do AutoRig dựng trong yêu cầu. Spine nguyên bản, kể cả 14 quái nhập từ mùa 3, giữ nguyên trừ khi được yêu cầu đích danh. Một nhánh có thể chứa cả Spine cũ lẫn FBF cần chuyển. Ghi riêng các phát hiện ngoài phạm vi.
- Khi kiểm kê, từ thư mục game-distribution chạy `python3 ~/.codex/skills/monster-autorig/scripts/inventory.py . > /tmp/autorig.csv`. Script chỉ đọc, kiểm tra liên kết prefab SkeletonMecanim → AutoRig10/Skeleton.asset → rig_json.txt và đối chiếu kế hoạch cũ nếu có. Đợt 0 là nhóm thử nghiệm. Rà các dòng ? và lỗi trước khi kết luận. Đếm một lần theo bộ rig gắn prefab, tách số nhân vật, biến thể, clip và Spine nhập sẵn. Không suy ra toàn game hết FBF từ báo cáo này.

## Dựng và duyệt

1. Đọc [Tạo hình và tách khớp](references/rig.md) khi thiết kế, sửa art hoặc rig. Giữ ảnh gốc và tài sản FBF để đối chiếu. Chỉ lấy thiết kế tĩnh, bộ phận và góc thực sự cần. Vẽ lại mảnh sai tỷ lệ hoặc cụt ở nguồn. Nhờ trợ lý vẽ bù khi phù hợp, đối chiếu lại đúng lớp và hướng. Không đưa frame toàn thân, chuỗi pose, atlas hay clip FBF vào rig.
2. Dựng Idle cạnh ảnh duyệt cùng tỷ lệ và đường đất, sau đó Move. Kiểm tra hình ở kích thước game trước khi nhân ra nhiều action. Nếu người dùng muốn duyệt theo giai đoạn, dừng đúng mốc. Giữ nguyên phần đã duyệt khi sửa riêng action, ví dụ Hổ Gia Move V3.
3. Đọc [Chuyển động và kiểm thử](references/motion.md) khi làm action, VFX, GIF, kiểm tra timing hoặc tích hợp. Dựng từ xương độc lập. Lấy danh sách trạng thái, vòng lặp và sự kiện từ controller thực. Không mặc định 9 action. Gồng và tung có thể là hai clip của một chiêu.
4. Xuất bản sạch và bản có xương ở 1× từ cùng mẫu thời gian. Ghi lỗi còn lại, bằng chứng và giới hạn thử nghiệm. Chỉ đưa vào client chính khi người dùng yêu cầu. Phân biệt đã chép tệp, đã chạy Unity và đã kiểm tra trong trận.
