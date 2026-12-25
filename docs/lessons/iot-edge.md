# Ghi chép thực tế — Embedded / IoT / Edge AI

> Chỉ đọc khi làm việc với Embedded, IoT hoặc Edge AI. Chỉ ghi các bẫy phần cứng/tooling thực tế chưa có trong `GEMINI.md` hoặc CI (tối đa 3 dòng mỗi mục: `Hiện tượng` → `Cách xử lý` → `Kiểm chứng`; đánh dấu `[LOCKED-BY-TOOL]` hoặc xóa khi đã khóa bằng test/CI).

## 1. Giới hạn tài nguyên máy & phân tích AST C/C++
- **Hiện tượng:** Chạy song song Docker, Playwright và build nặng dễ làm cạn RAM trên máy có cấu hình hạn chế; công cụ phân tích AST/Graphify dễ nhận nhầm file header `.h` của C/C++.
- **Cách xử lý:** Cài `fastapi`/`pydantic`/`onnx`/`ruff`/`pyright` trong `.venv` riêng của dự án, chạy tuần tự các tác vụ nặng và cấu hình grammar `.graphifyrc` khi quét repo C/C++.
- **Kiểm chứng:** `pip show` xác nhận `.venv` tách biệt; các lượt build/test tuần tự hoàn tất không gặp lỗi tràn RAM (OOM).
