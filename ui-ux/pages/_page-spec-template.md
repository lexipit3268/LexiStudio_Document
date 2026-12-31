---
status: draft
version: 1.0
updated: 2026-12-30
page_id: "D-XX / A-XX"
route: "/..."
guard: "USER | ADMIN | Public"
stories: ["US-XX"]
---

# Spec Trang: <Tên trang>

## 1. Mục đích & Phạm vi
- **Vai trò được phép:** `USER` / `ADMIN` (khớp `docs/architecture/rbac-matrix.md`).
- **User Stories liên quan:** `US-XX`.
- **Mục tiêu người dùng:** Mô tả ngắn trong 1–2 câu.

## 2. Thành phần & Bố cục (theo `DESIGN.md`)
- **Layout:** TopDeck + `max-w-7xl` / Full-Viewport / Sidebar 240px + Topbar.
- **Vùng chính:** Liệt kê các khối UI, dùng component `shadcn` (`@base-ui/react`) và bề mặt Skeuomorphic tương ứng.

## 3. Nút, Biểu tượng & Hành động
| Nút / Hành động | Icon (`lucide-react` / `morphicons`) | Điều kiện hiển thị | Endpoint / IPC | Xác nhận & Chống bấm đúp |
| :--- | :--- | :--- | :--- | :--- |
| ... | ... | ... | ... | ... |

## 4. Trạng thái Giao diện
- **Đang tải (Loading):** Skeleton đồng bộ bo góc `DESIGN.md`.
- **Rỗng (Empty):** Thông điệp rõ + 1 nút hành động chính.
- **Lỗi (Error):** Banner/card lỗi + nút *Thử lại*.
- **Không đủ quyền (403):** Chặn hiển thị / điều hướng an toàn.
- **Ngoại tuyến (Offline):** Hành vi dự phòng (nếu thuộc Desktop App).

## 5. Validate, Mã lỗi & Thông báo
- **Ràng buộc Form:** Khớp 100% body của `docs/api-spec/api-spec.md`.
- **Ánh xạ mã lỗi HTTP (`400/422`, `401`, `403`, `404`, `409`, `429`):** Thông báo song ngữ `VI/EN` qua `react-i18next` + `Toast`.

## 6. Responsive & Khả năng Truy cập (Accessibility)
- Điểm ngắt kiểm tra (`1024×680` Desktop / `768px`, `1280px` Web Admin).
- Điều hướng bàn phím (`Tab`, `Enter`, `Esc`), `focus-visible`, `reducedMotion="user"`.

## 7. Tiêu chí Nghiệm thu (truy về Gherkin)
- [ ] Kịch bản 1 (`US-XX`)
- [ ] Kịch bản 2 (`US-XX`)
