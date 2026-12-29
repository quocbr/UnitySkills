# Unity Skills Workbench

Workbench sử dụng UnitySkills **3.5.2** của Besty.

Dự án Unity 6 cung cấp **một skill duy nhất, `$unity-skills`**, kết hợp hướng dẫn chính thức của Unity, các mẫu Unity 6.3 của Nice Wolf Studio và công cụ thao tác trực tiếp trong Editor của Besty. [Danh mục quy trình hợp nhất](unity-skills/references/workflows.md) bao gồm review C#, gameplay, Input System, ECS/DOTS, UI, CLI, vật lý, đồ họa, multiplayer, XR và các nhóm tác vụ khác.

## Bắt đầu

1. Trong Unity Hub, chọn **Add project from disk** và mở thư mục này với Unity **6000.3.8f1**. Unity Package Manager sẽ nạp Besty từ mã nguồn trong dự án. Lần mở đầu có thể cần mạng để tải các package phụ thuộc từ registry của Unity.
2. Từ thư mục gốc, chạy lệnh sau với Python 3, rồi mở lại workspace trong Codex để nạp skills.

   ```powershell
   python scripts/install_skills.py --agent codex
   ```

   Dùng `--agent claude-code` cho Claude Code. Nếu đã cài bản tách rời, thêm `--migrate` để sao lưu các bản nhận diện được ra ngoài thư mục agent quét và thay bằng skill hợp nhất. Python client của Besty chỉ dùng thư viện chuẩn của Python 3, không cần cài thêm `requests`.
3. Trong Unity, mở **Window > UnitySkills**, bật máy chủ và ghi lại cổng hiện trong bảng điều khiển. Ví dụ, nếu cổng là `8090`, kiểm tra bằng lệnh sau.

   ```powershell
   curl.exe http://localhost:8090/health
   ```

   Dùng đúng cổng của dự án nếu đang mở nhiều Editor. Khi yêu cầu agent ghi vào Editor, Besty kiểm tra instance đích và áp dụng chế độ quyền trong bảng UnitySkills.

UnitySkills dùng tiếng Việt mặc định khi chưa có tùy chọn ngôn ngữ đã lưu. Nếu đang dùng ngôn ngữ khác, mở **Settings > Pinned languages**, chọn **Vietnamese**, rồi bấm **VI** ở chân cửa sổ. Tên kỹ thuật Unity, tên tab như **AI Config**, và tên skill trong API giữ nguyên để dễ đối chiếu với Editor và tài liệu.

Thử yêu cầu trong Codex bằng `$unity-skills kiểm tra UI Toolkit của scene đang mở và đề xuất nơi gắn UIDocument cho HUD`. Skill sẽ dùng cùng một quy trình để xem cấu trúc UI, truy vấn Editor khi cần và kiểm tra cấu hình hiện có.

Trong Workbench, **Window > UnitySkills > AI Config** cũng đọc mẫu hợp nhất tại `unity-skills/`. Khi chuyển từ bản cũ, dùng script với `--migrate` để sao lưu trước khi cài.

## Dùng với một dự án Unity khác

Trong Unity của dự án đích, chọn **Package Manager → + → Install package from Git URL** và dán URL sau.

```text
https://github.com/quocbr/UnitySkills.git?path=/upstream/besty-unity-skills/SkillsForUnity#main
```

Mở **Window → UnitySkills → AI Config → Codex**, chọn **Cài đặt (Project)** hoặc **Cài đặt (Global)**. Gói đi kèm đúng mẫu `$unity-skills` hợp nhất và giao diện tiếng Việt. Bật **Khởi động Server** khi cần làm việc trực tiếp với Editor. Nếu đã cài skill hợp nhất ở chế độ Global, mở project trong Codex để sử dụng.

Cập nhật bằng cách dán lại cùng URL vào **Install package from Git URL**. Nếu đã tải repo về máy, có thể chọn **Install package from disk** và trỏ đến [package.json](upstream/besty-unity-skills/SkillsForUnity/package.json).

Sau khi cập nhật gói, dùng **AI Config → Cập nhật (Project)** hoặc **Cập nhật (Global)** cho agent đang dùng để nhận nội dung skill mới. Khi cài từ workspace bằng Python, thêm `--migrate` để sao lưu bản Workbench cũ trước khi thay thế.

Từ 3.5, UnitySkills gộp 873 tên skill cũ thành 71 skill, phần lớn gọi kèm `action`. Ví dụ, `package_search` nay là `package:search`. Sau khi nâng cấp từ 3.0.0, mở **Window → UnitySkills → Skills** để kiểm tra lại Allowlist và các skill đã tắt. Nếu script của bạn gọi API bằng tên cũ, hãy đổi sang tên mới. [Ghi chú phát hành v3.5.2](https://github.com/Besty0728/Unity-Skills/releases/tag/v3.5.2)

Nếu nâng cấp từ bản trước 3.0, lịch sử Workflow cũ được chuyển sang `Library/UnitySkills/workflow_legacy/` và tự xóa sau 14 ngày.

### Tự gọi skill khi viết hoặc review C# trong Claude Code

Sau khi cài hoặc cập nhật skill cho **Claude Code** trong **AI Config**, mở **⚙ Cài đặt → Công cụ AI → Thêm hướng dẫn vào tệp chỉ dẫn của agent**. Với bản cài Project, Workbench thêm hướng dẫn vào `CLAUDE.md` ở gốc dự án. Mở lại Claude Code từ thư mục dự án để nạp hướng dẫn.

Thử gửi `Review JourneyPanel.cs, tìm nguyên nhân nút Use không chạy. Chỉ đọc.` mà không gõ `/unity-skills`. Hướng dẫn ưu tiên `unity-skills` cho tác vụ liên quan đến API, hành vi hoặc công cụ Unity. Khi chưa có hướng dẫn phù hợp, agent có thể dùng skill khác hoặc tiếp tục bằng quy trình coding và review thông thường. Xem lượt gọi skill trong phiên để kiểm tra.

## Bật hoặc tắt skill

Trong **Window → UnitySkills → Skills**, bạn có thể bật hoặc tắt theo ba cấp:

- **Nhóm:** ô chọn cạnh tiêu đề nhóm.
- **Skill:** ô chọn cạnh tên skill, ví dụ `gameobject`.
- **Action:** mở skill rồi dùng ô chọn cạnh từng action, ví dụ `gameobject:delete`.

Lựa chọn được lưu riêng cho từng project. Khi bật lại một nhóm hoặc skill, trạng thái riêng của các mục bên trong vẫn được giữ.

Mục đã tắt bị ẩn khỏi danh mục API và bị chặn nếu agent gọi theo tên. Chế độ quyền của UnitySkills vẫn áp dụng cho các mục đang bật.

## Mã nguồn và giấy phép

| Thành phần | Bản nguồn đã ghim | Giấy phép |
| --- | --- | --- |
| [Skills chính thức](upstream/unity-technologies-skills/skills) | [`e1193de`](https://github.com/Unity-Technologies/skills/tree/e1193de643289528359b5a59369f51e9ec9e2db5) | [Unity Companion License](upstream/unity-technologies-skills/LICENSE.md) |
| [Gói Besty và Python client](upstream/besty-unity-skills/SkillsForUnity) | [`8cd5fb2`](https://github.com/Besty0728/Unity-Skills/tree/8cd5fb28a5ae850a403aa7cb214b68b0fa129cfd), v3.5.2 | [MIT](upstream/besty-unity-skills/LICENSE) |
| [Hướng dẫn Nice Wolf Studio](unity-skills/references/nice-wolf-studio) | [`a149d3e`](https://github.com/Nice-Wolf-Studio/unity-claude-skills/tree/a149d3e995420432f52b0899092daa4b069f441f) | [MIT](upstream/nice-wolf-studio-unity-claude-skills/LICENSE) |
| [Hướng dẫn gamedev và bộ kiểm tra `.meta`/GUID](upstream/gamedev-agent-skills/SOURCE.md) | [`2edd54a`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/2edd54a2af7234030770e862b155057df79988be), v3.1.0 | [Apache-2.0](upstream/gamedev-agent-skills/LICENSE), [NOTICE](upstream/gamedev-agent-skills/NOTICE) |

Mẫu `unity-skills/` giữ thông báo bản quyền và giấy phép của cả bốn nguồn. Danh mục quy trình mở hướng dẫn theo tác vụ, gồm game feel, camera, UI/UX, âm thanh và các chủ đề Unity khác. Bộ kiểm tra `.meta`/GUID của awesome-gamedev-agent-skills là công cụ chỉ đọc cho lúc sửa asset ngoài Editor. Phần Unity Ops được tích hợp ở mức hướng dẫn chẩn đoán CLI, còn quyền thực thi tiếp tục do Workbench và agent kiểm soát. Unity Companion License áp dụng cho phần của Unity Technologies khi dùng với dự án phụ thuộc Unity. [Điều khoản Unity Companion License](https://unity.com/legal/licenses/unity-companion-license).
