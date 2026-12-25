# Ghi chép thực tế — Rule, Skill & Môi trường Windows/Shell

> Chỉ đọc khi chỉnh sửa rule/skill/workflow hoặc gỡ lỗi tooling trên Windows + Antigravity. Mỗi mục tối đa 3 dòng (`Hiện tượng` → `Cách xử lý` → `Kiểm chứng`).

## 1. PowerShell 5.1 làm mất dấu nháy trong `python -c`
- **Hiện tượng:** Chạy `python -c "..."` có dấu nháy lồng nhau hoặc đường dẫn Windows thường lỗi `SyntaxError` trên PowerShell 5.1.
- **Cách xử lý:** Đẩy đoạn Python nhiều dòng qua here-string nháy đơn: `@' ... '@ | python -`.
- **Kiểm chứng:** Chạy ổn trên đường dẫn có ký tự Unicode (`C:\Dự_án`) và `$` (`$Recycle.Bin`) mà không lỗi escape.

## 2. Gỡ NTFS Junction an toàn trong `skills-full` / `skills-lite`
- **Hiện tượng:** Dùng `shutil.rmtree` trên Windows junction dễ báo `still exists` hoặc có rủi ro xóa nhầm nội dung thư mục gốc nếu không kiểm tra thuộc tính reparse point.
- **Cách xử lý:** Kiểm tra `GetFileAttributesW(path) & 0x400` trước; nếu là junction thì gỡ bằng `os.rmdir(path)` để không chạm vào repo gốc.
- **Kiểm chứng:** Gỡ sạch `32` junction và `318` thư mục thường (`105` skill hợp lệ còn nguyên, `missing_keep=[]` trong `lite_pool.py`).

## 3. Cắt gọn rule toàn cục (Rules-as-Code)
- **Hiện tượng:** Nhồi các nhắc nhở trường hợp biên vào `GEMINI.md` làm nặng mọi phiên làm việc và loãng các quy tắc chính.
- **Cách xử lý:** Khóa các kiểm tra kỹ thuật lặp lại bằng typecheck/linter/pre-commit/CI của từng repo hoặc ghi gọn 3 dòng vào `docs/lessons/<domain>.md`; kiểm chứng thay đổi rule bằng `eval-mini.md`.
- **Kiểm chứng:** Giữ `GEMINI.md` gọn (`40` dòng) mà không cần cài thêm framework ngoài.

## 4. Rút gọn lại mô tả `impeccable/SKILL.md` sau khi cập nhật bản gốc
- **Hiện tượng:** Bản gốc `impeccable/SKILL.md` có mô tả dài `466 B` ghi `"PRIMARY for Web Apps, Dashboards..."`, xung đột với định tuyến trong `GEMINI.md` (dùng `design-taste-frontend` 2.6 trước cho landing/app/dashboard mới) và tốn thêm ~`79 tok/request`.
- **Cách xử lý:** Sau mỗi lần cập nhật `impeccable`, rút gọn trường `description:` trong `~/.agents/skills-full/impeccable/SKILL.md`, rồi chạy lại `python scripts/lite_pool.py` (giữ nguyên `fe-gate` `Stop` hook trong `~/.gemini/config/hooks.json`).
- **Kiểm chứng:** Index `skills-lite` giảm từ `3,666 B` (~`1,078 tok/request`) xuống `3,395 B` (~`999 tok/request`, tiết kiệm `91.1%`); lưu ý `look.mjs` nhận `--kind dashboard` còn `gate.mjs` chỉ nhận `tech|software|gaming|product|place|service`.
