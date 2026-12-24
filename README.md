# AI Coding Harness

Repo này gom lại bộ rule, workflow và mấy script nhỏ mình đang dùng hàng ngày với Google Antigravity (`agy`) và OpenAI Codex (`codex`) để gửi các anh chị có kinh nghiệm xem và nhận xét giúp. Mình làm chủ yếu quanh ba mảng là Full-Stack Web, Embedded/IoT và Edge AI, trên một máy Windows 11 có `16 GB RAM` và 1 ổ NVMe. Do máy không dư tài nguyên nên nhiều quy tắc trong này đi theo hướng chạy tuần tự, giữ prompt gọn và tránh mở nhiều tác vụ nặng cùng lúc.

Nếu muốn đọc nhanh phần tóm tắt toàn bộ rule bằng tiếng Việt trước khi mở từng file gốc, có thể xem tại [docs/rules-vi-summary.md](docs/rules-vi-summary.md).

## Cách tổ chức hiện tại

Mình tách riêng rule luôn nạp ở mỗi lượt với hướng dẫn cho các dự án nhiều pha. Khi nhồi quá nhiều quy trình vào file gốc, prompt vừa tốn token vừa dễ loãng các nguyên tắc quan trọng. Vì vậy `GEMINI.md` (`7,062 B`, 41 dòng) và `AGENTS.md` (`5,089 B`, 24 dòng) chỉ giữ những ràng buộc cố định như cách giao tiếp, giới hạn máy Win11, an toàn Git và định tuyến cơ bản. Các bước chạy dự án từ Tier 2–3 được đẩy sang `FULLSTACK-AI-WORKFLOW.md` để agent chỉ đọc khi thực sự cần, còn những kiểm tra kỹ thuật lặp lại thì giao cho linter, typecheck, test và CI.

Với kho skill, trước đây nạp thẳng `127` skill làm phần index tốn khoảng `39,295 B` (~`11,557 tok/request`). Mình viết [tooling/lite_pool.py](tooling/lite_pool.py) để gom lại thành `16` mục hoạt động gồm `7` core skill và `9` router theo từng miền, kéo phần index xuống còn `3,495 B` (~`1,028 tok/request`, giảm `91.1%` đo từ script). Bên Codex cũng giữ cấu trúc tương đương nhưng dùng kho độc lập không junction (`7` core + `9` router, `103` routed + `8` muted), kiểm toàn vẹn bằng [tooling/rebuild_skills.py](tooling/rebuild_skills.py).

Khi làm dự án lớn (Tier 2–3), quy trình đi theo 6 pha `Define → Design (BE/Contract · UI) → Plan & Bootstrap → Build → Verify (4 lớp) → Review & Ship`. Trước mình từng để nhiều file theo dõi tiến độ nhưng khá rối khi chuyển phiên, nên hiện tại gom toàn bộ trạng thái dự án về hai file là `SPEC.md` và `TODO.md` (giữ mục `## Status` tối đa 15 dòng cho Tier 3, còn lịch sử thì xem qua `git log`).

Khi cần đẩy tiến độ bằng cách chạy song song `agy` và `codex` trên cùng một repo, agent đang mở sẽ làm Lead, chốt trước `SPEC.md`, contract chạy được và cài xong dependencies rồi mới chia task không trùng file (`Touch:`). Để hai agent không ghi đè lẫn nhau mà vẫn không nhân đôi `node_modules` hay `.venv`, mình viết [tooling/peer_worktree.py](tooling/peer_worktree.py) để tự tạo `git worktree` riêng (`<repo>-peer-<wave>`, nhánh `feat/peer-<wave>`), nối thư mục dependency qua Windows NTFS Junction (ở root và sâu 1 cấp con) và copy `.env.peer` sang `.env` để tách port với DB test. Khi Worker làm xong, Lead chạy `peer_worktree.py check` để chắc chắn không sửa lấn file ngoài `Touch:`, tự diff rồi merge tuần tự, sau đó dọn bằng `peer_worktree.py clean --delete-branch` (gỡ junction bằng `os.rmdir` trước khi xóa worktree để không ảnh hưởng repo chính). Các bước nặng như build toàn bộ hay chạy Playwright chỉ chạy tuần tự ở phía Lead cho an toàn với `16 GB RAM`.

## Các file trong repo

| Đường dẫn | Dung lượng (measured) | Số dòng | Nội dung chính |
|---|---|---|---|
| `antigravity/GEMINI.md` | 7,062 B | 41 | Rule gốc luôn nạp của Antigravity (`agy`) |
| `antigravity/FULLSTACK-AI-WORKFLOW.md` | 12,976 B | 91 | Workflow 6 pha Tier 2–3 và Dual-Agent Protocol (`agy` làm Lead) |
| `codex/AGENTS.md` | 5,089 B | 24 | Rule gốc luôn nạp của Codex (`codex`) |
| `codex/FULLSTACK-AI-WORKFLOW.md` | 12,551 B | 92 | Workflow 6 pha Tier 2–3 và Dual-Agent Protocol (`codex` làm Lead, gọi `agy -p`) |
| `tooling/peer_worktree.py` | 18,660 B | 555 | Script Python 3.12 stdlib tạo, kiểm tra `Touch:` và dọn `git worktree` + Junction |
| `tooling/lite_pool.py` | 16,956 B | 329 | Script gom kho skill Antigravity từ `skills-full` sang `skills-lite` dạng router |
| `tooling/rebuild_skills.py` | 10,837 B | 264 | Script dựng và kiểm tra (`--check`) kho skill độc lập của Codex |
| `tooling/skills-lite-manifest.json` | 7,759 B | 287 | Manifest liệt kê core skill, nhóm router và các skill đã mute |
| `lessons/eval-mini.md` | 1,555 B | 19 | Bộ 3 bài test nhỏ và 5 tiêu chí đối chiếu trước khi giữ lại thay đổi rule/skill |
| `lessons/harness.md` | 3,142 B | 28 | Ghi chép lỗi thực tế trên Win11 và Antigravity (quote PowerShell, junction, cắt gọn rule) |
| `lessons/iot-edge.md` | 766 B | 8 | Ghi chú riêng cho môi trường Embedded/IoT và Edge AI |
| `lessons/fullstack-web.md` | 432 B | 5 | File giữ chỗ để ghi lại post-mortem lỗi Full-Stack ở các dự án thật sắp tới |
| `docs/rules-vi-summary.md` | 31,652 B | 145 | Bản tóm tắt tiếng Việt của các file rule và workflow |

## Mấy điểm mình chưa chắc, nhờ mọi người góp ý

1. `GEMINI.md` (41 dòng) và `AGENTS.md` (24 dòng) hiện tại có chỗ nào vẫn thừa, hoặc có quy tắc nào ghi bằng chữ thì model hay bỏ qua nên chuyển thẳng sang hook, CI hay template dự án không?
2. Cách viết rule và phân vai hai agent như vậy khi đổi sang các model khác (hoặc đổi mức reasoning effort) có dễ bị lệch thói quen không?
3. Việc dùng chung `node_modules` và `.venv` qua NTFS Junction giữa hai worktree trên máy `16 GB RAM` có rủi ro rò rỉ state nào dễ gặp ngoài thực tế (như cache `.vite`/`.next`, bytecode, lockfile, SQLite WAL hoặc monorepo lồng sâu từ 2 cấp trở lên)?
4. Chia `7` core + `9` router giúp giảm nhiều token index, nhưng đánh đổi bằng bước tra cứu 2 tầng. Theo kinh nghiệm thực tế thì kiểu này có ổn hơn việc chọn lọc ít skill hơn rồi nạp thẳng không?
5. Với hướng làm Full-Stack kết hợp IoT và Edge AI, các pha kiểm tra hiện tại còn thiếu guardrail quan trọng nào cho môi trường production (ví dụ structured logging/OpenTelemetry, backpressure MQTT/WebSocket, retention cho time-series DB, GitHub Actions CI hay mặc định AuthN/AuthZ/RBAC)?

---

*Ghi chú: Trước khi đẩy lên đây, các đường dẫn thư mục cá nhân (`C:\Users\<user>`) đã được thay bằng `~` và repo không chứa API key, token hay email cá nhân. Ba script trong `tooling/` là bản chụp để đọc và góp ý nên nếu chạy trực tiếp cần đổi lại đường dẫn gốc theo `Path.home()`.*
