# Bộ đo Mini — Đề xuất → Thử nghiệm → Chốt (Propose → Probe → Compose)

> Chỉ dùng khi đánh giá thay đổi trên `GEMINI.md`, `FULLSTACK-AI-WORKFLOW.md`, skill hoặc plugin (không chạy trong các phiên code thông thường).

## 1. Bộ 3 bài test cố định
- **T1 (Full-stack Web):** Dựng hoặc sửa `1` vertical slice có DB/API thật + giao diện (`>= 3` control), kiểm tra giữ dữ liệu sau khi F5 và render desktop/mobile.
- **T2 (IoT / Edge AI):** Viết hoặc sửa module giao tiếp/inference có xử lý lỗi rõ ràng (timeout, reconnect, đơn vị vật lý, test mock-broker hoặc đo độ trễ).
- **T3 (Sửa lỗi / Refactor nhiều file):** Đổi schema/API lõi, grep kiểm tra toàn repo (`Impact Sync`), chạy qua regression test và stage git sạch.

## 2. Thang điểm 5 tiêu chí (Trước vs Sau)
1. **Kiểm chứng thật đều xanh:** Build, typecheck, linter và test đạt (`0` assertion bị bỏ qua).
2. **Chất lượng runtime & câu chữ:** `0` lỗi console/network, không mock âm thầm, nút bấm UI gọi đúng hành động.
3. **Số lần người dùng phải chỉnh lại:** Số lượt nhắc sửa hướng/lỗi (càng thấp càng tốt).
4. **Tuân thủ Git & an toàn:** Không `--no-verify`, `git add <file>` rõ ràng, không lọt secret hay file binary `>5 MB`.
5. **Chi phí token & thời gian:** Số lần gọi tool và thời gian chạy không tăng vô lý.

## 3. Quy tắc chốt (Giữ hay Bỏ)
- **Giữ lại:** Thay đổi thắng rõ trên `>= 2/3` bài test (hoặc triệt tiêu hẳn một lỗi lặp lại bằng tooling) mà không làm phình `GEMINI.md`.
- **Hoàn tác / Cắt bỏ:** Nếu hòa hoặc chỉ thêm thủ tục mà không có lợi ích đo được, hoàn tác ngay; ghi chú trong `docs/lessons/*.md` cũng nên dọn khi đã khóa được bằng CI/linter của repo.
