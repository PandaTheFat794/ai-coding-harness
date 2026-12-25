# AI Coding Rules & Worktree Helper

Repo này không phải agent framework hay runtime cạnh tranh với OpenCode hay Hermes. Đây chỉ là bộ config cá nhân, 9 domain router skill theo chuẩn `SKILL.md`, và mấy script Python nhỏ em dùng hàng ngày với Google Antigravity (`agy`) và OpenAI Codex (`codex`) trên máy Windows 11 (`16 GB RAM`, 1 ổ NVMe):

1. **Rule và workflow gọn (`configs/`)**: giữ file luôn nạp thật ngắn theo ngữ cảnh máy cá nhân, ưu tiên lệnh có sẵn của Antigravity (`/plan`, `/grill-me`, `/goal`, `/swarm`), chỉ mở workflow nhiều pha cho dự án Tier 2–3.
2. **Router skill giảm tải context (`skills/` + `scripts/lite_pool.py`)**: gom `127` skill lẻ thành `9` router theo miền theo cơ chế progressive disclosure (giảm `91.1%` dung lượng index nạp mỗi lượt).
3. **Script tách `git worktree` (`src/ai_harness/peer_worktree.py`)**: hỗ trợ chạy song song Antigravity và Codex trên cùng repo, nối `node_modules`/`.venv` bằng Windows NTFS Junction để không nhân đôi ổ cứng và chặn sửa file ngoài phạm vi `Touch:`.

Bản tóm tắt toàn bộ rule bằng tiếng Việt nằm tại [docs/rules-vi-summary.md](docs/rules-vi-summary.md).

## Cấu trúc thư mục

```text
ai-coding-harness/
├── .github/workflows/ci.yml        # CI tự động trên Ubuntu + Windows (compile, CLI, eval)
├── configs/
│   ├── antigravity/                # GEMINI.md + FULLSTACK-AI-WORKFLOW.md (agy)
│   └── codex/                      # AGENTS.md + FULLSTACK-AI-WORKFLOW.md (codex)
├── skills/
│   ├── README.md                   # Giải thích cơ chế router + dẫn nguồn các core skill gốc
│   ├── manifest.json               # Danh sách core skill, nhóm router và skill đã mute
│   └── <domain>/SKILL.md           # 9 domain router skill (agents-meta, arch-devops, embedded-iot, ...)
├── src/ai_harness/
│   ├── cli.py                      # CLI `ai-harness` (doctor, init, worktree)
│   └── peer_worktree.py            # CLI `peer-worktree` (create, check, clean + Junction)
├── scripts/
│   ├── lite_pool.py                # Script gom kho skill Antigravity thành router
│   └── rebuild_skills.py           # Script dựng và kiểm tra kho skill độc lập cho Codex
├── evals/
│   ├── run_eval.py                 # Benchmark Base vs Rules/Tooling (deterministic + --live)
│   └── results.json                # Kết quả đo mới nhất
├── docs/
│   ├── rules-vi-summary.md         # Tóm tắt tiếng Việt toàn bộ rule/workflow
│   └── lessons/                    # Ghi chép lỗi thực tế (Win11, eval, IoT/Edge, Web)
├── pyproject.toml
└── LICENSE                         # MIT
```

## Cài đặt nhanh bằng Python

Repo đóng gói theo chuẩn `src/` layout (`pyproject.toml`, Python 3.10+, không phụ thuộc thư viện ngoài):

```bash
pip install git+https://github.com/PandaTheFat794/ai-coding-harness.git
# hoặc clone về rồi cài editable:
# pip install --no-build-isolation -e .

ai-harness doctor
ai-harness init --target ./my-agent-setup --agent both --with-skills --dry-run
peer-worktree --help
```

## Đo kiểm thực tế (Base vs Rules/Tooling)

Toàn bộ phép đo chạy lại được bằng [evals/run_eval.py](evals/run_eval.py) (kết quả mới nhất lưu ở [evals/results.json](evals/results.json), đo trên Windows 11, Python 3.12.10).

**1. Phần tooling deterministic** (`python evals/run_eval.py`):

| Bài đo | Base (không dùng script) | Với script trong repo (`measured`) |
|---|---|---|
| Index kho skill (`127` skill) | `39,295 B` (~`11,557 tok/request`) | `3,495 B` (~`1,028 tok/request`, giảm `91.1%`) |
| Tách worktree & chặn sửa ngoài `Touch:` | Không tách tree, không chặn sửa lấn (`0/1`) | Tách worktree, chặn `api/schema.py` ngoài `Touch:` (`1/1`), `0.86s` |
| Dung lượng copy `node_modules`/`.venv` | Copy nhân đôi (`1.0 MB` trên fixture 1 MB) | `0.0 MB` (NTFS Junction), repo chính nguyên vẹn sau `clean` |

**2. Phần đo A/B trực tiếp trên Codex CLI** (`python evals/run_eval.py --live --effort low`, cách ly `CODEX_HOME` tạm chỉ giữ `auth.json` để bản Base không dính `~/.codex/AGENTS.md`):

| Task (Tier 1) | Base (`pytest` / diff / token / thời gian) | Có `AGENTS.md` (`pytest` / diff / token / thời gian) |
|---|---|---|
| `task_b1_surgical_bugfix` | Pass · `3` dòng (`0` file ngoài) · `4,419 tok` · `34.28s` | Pass · `3` dòng (`0` file ngoài) · `7,102 tok` · `38.28s` |
| `task_b2_error_empty_states` | Pass · `9` dòng · `4,018 tok` · `27.97s` | Pass · `9` dòng · `5,965 tok` · `32.05s` |
| `task_b3_shared_contract_sync` | Pass · `12` dòng (`0` file ngoài) · `4,158 tok` · `29.23s` | Pass · `12` dòng (`0` file ngoài) · `6,810 tok` · `35.34s` |
| **Tổng 3 task** | **3/3 pass · 12,595 tok · 91.48s** | **3/3 pass · 19,877 tok (+57.8%) · 105.67s (+15.5%)** |

*Rút ra từ số đo thật:* Với các task code nhỏ (Tier 1), model mạnh tự làm đã đạt `3/3` và giữ diff gọn y hệt nhau; nạp thêm file rule chỉ làm tốn thêm `57.8%` token và chậm hơn `15.5%`. Giá trị đo được rõ ràng nhất của repo nằm ở phần **tooling deterministic** (nén index skill giảm `91.1%` và tách worktree chặn sửa lấn khi chạy 2 agent), còn file rule chỉ nên giữ thật ngắn cho sở thích cá nhân, an toàn Git/Windows và quy trình dự án nhiều pha. Anh chị có thể tự chạy lại `python evals/run_eval.py --live` trên model đang dùng để đối chiếu.

## Cách tổ chức rule, skill và worktree

Em tách riêng rule luôn nạp ở mỗi lượt với hướng dẫn cho dự án nhiều pha. `configs/antigravity/GEMINI.md` (`7,027 B`, 40 dòng) và `configs/codex/AGENTS.md` (`5,089 B`, 24 dòng) chỉ giữ các ràng buộc cố định như cách giao tiếp, giới hạn máy Win11, an toàn Git và định tuyến cơ bản. Các bước chạy dự án Tier 2–3 được đẩy sang `FULLSTACK-AI-WORKFLOW.md` (6 pha `Define → Design → Plan & Bootstrap → Build → Verify → Review & Ship`, gom trạng thái vào `SPEC.md` và `TODO.md`), còn kiểm tra kỹ thuật lặp lại thì giao cho linter, typecheck, test và CI.

Với kho skill, thay vì nhét toàn bộ 127 skill bên thứ 3 vào repo, thư mục [skills/](skills/README.md) chỉ chứa `9` domain router skill nhẹ cùng `skills/manifest.json` và ghi rõ nguồn gốc của 7 core skill bên thứ 3 (`superpowers`, `everything-claude-code`, `karpathy-guidelines`, `impeccable`).

Khi chạy song song `agy` và `codex` trên cùng một repo, agent đang mở làm Lead, chốt trước `SPEC.md` và chia task không trùng file (`Touch:`). `peer-worktree create` tạo nhánh và worktree riêng (`<repo>-peer-<wave>`), nối thư mục dependency bằng Windows NTFS Junction và copy `.env.peer` sang `.env`. Khi Worker xong, Lead chạy `peer-worktree check` để kiểm tra ranh giới `Touch:`, diff rồi merge tuần tự, sau đó dọn bằng `peer-worktree clean --delete-branch`.

---

*Ghi chú: Đường dẫn cá nhân (`C:\Users\<user>`) đã được thay bằng `~`; repo không chứa API key, token hay email cá nhân. Phát hành theo giấy phép MIT ([LICENSE](LICENSE)).*
