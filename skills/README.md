# Hệ thống Router Skill theo miền (Progressive Disclosure)

Thư mục này chứa `9` router skill nhẹ được sinh tự động từ [manifest.json](manifest.json) bằng script [scripts/lite_pool.py](../scripts/lite_pool.py), theo chuẩn cấu trúc Agent Skills (`skills/<domain>/SKILL.md`).

Thay vì nạp thẳng mô tả của hơn `120` skill vào mọi lượt hỏi (~`39,295 B` / ~`11,557 tok/request`), agent chỉ nhìn thấy `9` router theo miền cùng `3` core skill (`design-taste-frontend`, `impeccable`, `systematic-debugging`, giảm hơn `91%` index nạp mỗi lượt). Khi gặp đúng tác vụ, agent mới đọc đúng `1` file `SKILL.md` con cần dùng.

## Danh sách 9 Router trong repo

| Router | Nhóm skill bên trong |
|---|---|
| `agents-meta` | MCP server, tối ưu context, memory system, prompt caching |
| `arch-devops` | Thiết kế API, security review, Docker, Cloud Run, production audit |
| `docs-data` | PDF/PPTX/XLSX, slide (`frontend-slides`, `pptx`), `humanizer`, nghiên cứu, i18n |
| `ecc-workflow` | Lập kế hoạch & review (`17` skill): `brainstorming`, `writing-plans`, `karpathy-guidelines`, `code-review`, PR/CI, refactor kiến trúc, `/teach` |
| `embedded-iot` | Edge AI (ONNX/TensorRT/OpenVINO/ESP32), C++17/20, Windows desktop |
| `ml-ai` | Python/FastAPI patterns, PyTorch, data pipeline |
| `pool-misc` | Tiện ích lẻ: content-hash cache, `edge-tts`, `ffmpeg` |
| `stack-web-js` | FE/BE Web & DB (`24` skill): React/Next/Vite/Nest, Postgres/Prisma/MySQL/Redis, `web-design-guidelines`, `accessibility`, GSAP/Motion |
| `testing-qa` | Kiểm thử & QA (`9` skill): `tdd-workflow`, `verification-loop`, Playwright E2E, click-path audit, phủ test, eval harness |

## Nguồn các bộ skill gốc (không copy lại vào repo)

Để tránh làm phình repo và giữ rõ bản quyền tác giả gốc, `3` core skill và các skill FE/BE con được tham chiếu trong [manifest.json](manifest.json) không copy nguyên thư mục vào đây. Bạn có thể kéo trực tiếp từ nguồn gốc rồi chạy `python scripts/lite_pool.py --source <thư_mục_skill> --out <thư_mục_lite>`:

- `brainstorming`, `systematic-debugging`, `tdd-workflow`, `writing-plans` — [obra/superpowers](https://github.com/obra/superpowers)
- `verification-loop`, `react-patterns`, `backend-patterns`, `postgres-patterns`, `api-design`, `security-review`, `code-review` — [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code)
- `karpathy-guidelines` — [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills)
- `impeccable` — [pbakaus/impeccable](https://github.com/pbakaus/impeccable)
