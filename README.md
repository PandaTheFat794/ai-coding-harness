# AI Coding Harness

Bộ cấu hình AI coding harness cá nhân dùng cho Full-Stack Web, Embedded/IoT và Edge AI trên máy Windows 11 giới hạn tài nguyên (`16 GB RAM`, 1 ổ NVMe). Repo này đóng gói các file rule, workflow Tier 2–3, hệ thống router skill và script quản lý `git worktree` đang dùng với Google Antigravity (`agy`) và OpenAI Codex (`codex`) để gửi chuyên gia đọc và phản biện.

Nếu muốn đọc nhanh toàn bộ nội dung rule bằng tiếng Việt, xem [docs/rules-vi-summary.md](docs/rules-vi-summary.md).

## Bối cảnh và ràng buộc

- **Máy chạy:** Windows 11, PowerShell 5.1, `16 GB RAM`, 1 NVMe SSD. Các tác vụ nặng (Docker build, Playwright, full test suite) chạy tuần tự.
- **Lĩnh vực:** Full-Stack Web (React/Next/Vite, FastAPI/Node, SQL), Embedded/IoT (C/C++, giới hạn MCU, MQTT, timeout/brownout) và Edge AI (ONNX/PyTorch/YOLO, kiểm rò rỉ dữ liệu, đo latency thật).
- **Hai agent:** Antigravity (`agy`) và OpenAI Codex (`codex`). Mỗi agent giữ kho rule và skill độc lập nhưng dùng chung giao thức Dual-Agent Parallel Protocol khi được kích hoạt.
- **Ghi chú làm sạch dữ liệu:** Các đường dẫn thư mục người dùng (`C:\Users\<user>`) trong bản xuất đã đổi thành `~`. Repo không chứa API key, token hay email cá nhân. Các script trong `tooling/` là bản chụp để đọc và review.

## Bản đồ thư mục

| Đường dẫn | Dung lượng (measured) | Số dòng | Mục đích |
|---|---|---|---|
| `antigravity/GEMINI.md` | 7,062 B | 41 | Rule gốc luôn nạp của Antigravity (`agy`): tư duy, giao tiếp, giới hạn Win11, định tuyến UI/skill, an toàn Git, checklist Edge/IoT |
| `antigravity/FULLSTACK-AI-WORKFLOW.md` | 12,976 B | 91 | Vòng lặp 6 pha Tier 2–3, cổng phê duyệt, định tuyến UI pha 2b, ranh giới tự chủ và Dual-Agent Protocol (`agy` làm Lead) |
| `codex/AGENTS.md` | 5,089 B | 24 | Rule gốc luôn nạp của Codex: đồng bộ với `GEMINI.md`, bổ sung rule sandbox, kiểm kích thước staged blob và skill độc lập |
| `codex/FULLSTACK-AI-WORKFLOW.md` | 12,551 B | 92 | Workflow Tier 2–3 và Dual-Agent Protocol của Codex (`codex` làm Lead, gọi `agy -p`) |
| `tooling/peer_worktree.py` | 18,660 B | 555 | Script Python 3.12 stdlib quản lý vòng đời `git worktree` (`create`, `check`, `clean`) và gỡ Windows Junction an toàn |
| `tooling/lite_pool.py` | 16,956 B | 329 | Tạo chỉ mục `skills-lite` dạng router cho Antigravity từ `~/.agents/skills-full` (giữ core + router, mute skill trùng) |
| `tooling/rebuild_skills.py` | 10,837 B | 264 | Dựng lại và kiểm tra (`--check`) kho skill độc lập của Codex (`skills` + `skills-pool`, không dùng junction) |
| `tooling/skills-lite-manifest.json` | 7,759 B | 287 | Manifest sinh tự động ánh xạ core skill, nhóm router và skill bị mute |
| `lessons/eval-mini.md` | 1,555 B | 19 | Bộ 3 bài test cố định và thang 5 tiêu chí (`Propose → Probe → Compose`) khi sửa rule/skill |
| `lessons/harness.md` | 3,142 B | 28 | Bài học thực tế trên Win11 + Antigravity (quote PowerShell, gỡ NTFS junction, cắt gọn rule) |
| `lessons/iot-edge.md` | 766 B | 8 | Ghi chú môi trường Embedded/IoT/Edge AI |
| `lessons/fullstack-web.md` | 432 B | 5 | File giữ chỗ cho post-mortem lỗi Full-Stack ở các dự án thật tiếp theo |
| `docs/rules-vi-summary.md` | 31,652 B | 145 | Bản tóm tắt tiếng Việt của các rule và workflow đang có hiệu lực |

## Các quyết định thiết kế chính

1. **Giữ rule luôn nạp thật gọn:** Rule nạp ở mọi lượt được ép nhỏ (`GEMINI.md` 7,062 B, `AGENTS.md` 5,089 B). Quy trình nhiều pha được tách sang `FULLSTACK-AI-WORKFLOW.md` (chỉ đọc khi cần), còn các kiểm tra kỹ thuật lặp lại chuyển sang linter, typecheck, test và CI.
2. **Định tuyến skill theo nhu cầu (progressive disclosure):** Nạp toàn bộ kho skill làm phình token mỗi lượt. `lite_pool.py` nén `127` skill thành `16` mục hoạt động (`7` core + `9` router theo miền), giảm chỉ mục từ `39,295 B` (~`11,557 tok/request`) xuống `3,495 B` (~`1,028 tok/request`, tiết kiệm `91.1%`, đo từ `lite_pool.py`). Codex giữ cấu trúc độc lập tương đương (`7` core + `9` router, `103` routed + `8` muted).
3. **Vòng lặp 6 pha ưu tiên contract:** Việc Tier 2–3 đi theo `[1] Define → [2] Design (BE/Contract · UI) → [3] Plan & Bootstrap → [4] Build → [5] Verify (4 lớp) → [6] Review & Ship`. Trạng thái dự án gom về `SPEC.md` + `TODO.md` (`## Status` ≤15 dòng cho Tier 3; xem lịch sử qua `git log` thay cho nhiều file tiến độ rời).
4. **Chạy song song hai agent (`agy` ↔ `codex`, chỉ bật khi yêu cầu):** Lead chốt `SPEC.md`, contract chạy được và cài dependencies trước, sau đó gọi `peer_worktree.py create` để cô lập Peer Worker ở `<repo>-peer-<wave>` (nhánh `feat/peer-<wave>`):
   - Nối `node_modules` và `.venv` bằng Windows NTFS Junction (root + 1 cấp con, không tốn thêm dung lượng ổ đĩa).
   - Copy `.env.peer` sang `.env` để tách port và database test khi chạy song song.
   - Kiểm tra phạm vi `Touch:` bằng `peer_worktree.py check` trước khi merge tuần tự.
   - Gỡ toàn bộ junction bằng `os.rmdir` trước khi chạy `git worktree remove` trong `peer_worktree.py clean --delete-branch` để tránh xóa nhầm dependency của repo chính.
5. **Review chéo model và kiểm chứng tuần tự:** Không chạy song song build, Playwright hay full test suite trên máy `16 GB RAM`. Lead tự diff và merge nhánh của Worker tuần tự, dùng bước đọc diff chéo model như một lượt review độc lập.

## 5 câu hỏi mong chuyên gia nhận xét

1. **Mật độ tín hiệu của rule:** `GEMINI.md` (41 dòng, 7,062 B) và `AGENTS.md` (24 dòng, 5,089 B) có còn rule nào nên cắt bỏ hoặc chuyển sang hook/CI/template repo để model tuân thủ ổn định hơn không?
2. **Độ bền khi đổi model:** Cách viết chỉ thị, danh sách cấm và phân vai hai agent hiện tại có bị phụ thuộc vào thói quen của riêng một họ model hay một mức effort cụ thể không?
3. **Rủi ro của `git worktree` + NTFS Junction trên `16 GB RAM`:** Việc dùng chung `node_modules`/`.venv` qua Junction còn điểm mù nào gây rò rỉ trạng thái giữa `agy` và `codex` (ví dụ cache `.vite`/`.next`, bytecode, lockfile, SQLite WAL hoặc monorepo sâu 2+ cấp)?
4. **Chi phí tra cứu hai bước của router skill:** Mô hình `7` core + `9` router có hiệu quả hơn việc nạp trực tiếp ít skill nhưng đầy đủ hơn không, nhất là khi model chọn nhầm hoặc bỏ sót sub-skill?
5. **Lỗ hổng guardrails cho Full-Stack × IoT/Edge AI:** Những lỗi thực tế nào còn thiếu trong pha 2a/5/6 và `lessons/` (ví dụ structured logging/OpenTelemetry, backpressure MQTT/WebSocket, lưu trữ time-series DB, GitHub Actions CI, mặc định AuthN/AuthZ/RBAC)?
