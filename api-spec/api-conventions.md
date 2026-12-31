---
status: draft
version: 1.1
updated: 2026-12-29
source: /system-design (Phần 5) + /spec-review architecture
---

# Quy ước API (API Conventions) — LexiStudio

> Áp dụng cho toàn bộ REST endpoints của `backend/api/` (Rust Axum + SQLx) giao tiếp với `frontend/` (Desktop App) và `frontend-admin/` (Web Admin).

## 1. Base URL, Phiên bản & Đặt tên

- **Prefix:** `/api/v1` cho luồng người dùng (`USER`) và `/api/v1/admin` cho luồng quản trị (`ADMIN`).
- **Tài nguyên:** Danh từ số nhiều, `kebab-case` trên URL (ví dụ: `/api/v1/midi-versions`, `/api/v1/admin/audit-logs`).
- **Trường JSON & Enum:** Thống nhất **`snake_case`** chữ thường khớp 100% `docs/business/enum.md` và Rust `serde`.
- **Khóa chính & Idempotency (Offline Sync):** Mọi đối tượng tạo từ Desktop Offline (`songs`, `midi_versions`, `practice_sessions`) gửi kèm `id` dạng **UUID** sinh từ client.
  - Với `PUT /api/v1/songs/:id`: xử lý `UPSERT` theo `id`.
  - Với `POST /api/v1/practice/sessions`: xử lý `INSERT ... ON CONFLICT (id) DO NOTHING`; nếu UUID đã tồn tại (do đồng bộ lặp khi mạng chập chờn), trả về `200 OK` cùng bản ghi cũ và **tuyệt đối không cộng dồn lại** `skill_profiles.sample_count` hay mở khóa chặng lặp lại.
- **Phân trang, Lọc & Sắp xếp mặc định:** Mọi endpoint danh sách (`GET`) bắt buộc hỗ trợ `?page=1&page_size=20` (tối đa `page_size <= 100`), trả kèm `meta: { page, page_size, total }`, và hỗ trợ lọc/sắp xếp theo các khóa chính của từng tài nguyên (không trả danh sách vô hạn).
- Đảm bảo cơ chế lazy load, đảm bảo không có N+1 Query, số liệu tổng trả về nếu cần thì phải đúng và đủ

## 2. Xác thực & Ngôn ngữ

- **Route `USER` (`/api/v1/*`):** `Authorization: Bearer <firebase_id_token>` (Axum kiểm tra chữ ký JWKS RS256 của Firebase Auth và kiểm tra `users.status != 'locked'`).
- **Route `ADMIN` (`/api/v1/admin/*`):** `Authorization: Bearer <admin_jwt>` (cấp riêng bởi `POST /api/v1/admin/auth/login` với tài khoản seed Argon2id; tuyệt đối từ chối Firebase Token).
- **Ngôn ngữ (`VI/EN`):** Gửi header `Accept-Language: vi` hoặc `en` (dùng cho thông báo lỗi và ngôn ngữ phản hồi của AI Coach theo `BR-RAG-01`).

## 3. Khung Phản hồi Chuẩn (Response Envelope)

### Thành công (`200 OK`, `201 Created`)

```json
{
  "data": {},
  "meta": {
    "page": 1,
    "page_size": 20,
    "total": 42
  }
}
```

_(Trường `meta` chỉ bắt buộc với endpoint danh sách có phân trang; giới hạn `page_size <= 100`.)_

### Lỗi (`400`, `401`, `403`, `404`, `409`, `422`, `503`)

```json
{
  "error": {
    "code": "SONG_NOT_VERIFIED",
    "message": "Dự án cần có ít nhất một phiên bản MIDI Verified trước khi gửi đóng góp.",
    "details": {}
  }
}
```

## 4. Ý nghĩa Mã trạng thái HTTP Chuẩn

|      HTTP Status      | Khi nào dùng                                                                                                                                       |
| :-------------------: | :------------------------------------------------------------------------------------------------------------------------------------------------- |
| `200` / `201` / `204` | Thành công / Tạo mới thành công / Xóa thành công không có body                                                                                     |
|     `400` / `422`     | Sai định dạng JSON, vượt ngưỡng validate (BPM ngoài `40..220`, file `> 50MB`)                                                                      |
|         `401`         | Thiếu token, token hết hạn hoặc chữ ký JWKS/JWT không hợp lệ                                                                                       |
|         `403`         | Sai vai trò RBAC, không phải chủ sở hữu (`owner_id`), tài khoản `locked`, hoặc cố sửa/xóa `admin_audit_logs`                                       |
|         `404`         | Không tìm thấy tài nguyên (hoặc tài nguyên `private` của người khác)                                                                               |
|         `409`         | Chuyển trạng thái không hợp lệ theo máy trạng thái (`BR-MIR-07`, `BR-AUTH-03`) hoặc xóa cứng bài `private` đã có `practice_sessions` (`BR-ADM-01`) |
|         `429`         | Vượt ngưỡng Rate Limit (đăng nhập Admin, gọi RAG Coach hoặc REST chung — xem `non-functional-requirements.md`)                                     |
|         `503`         | Dịch vụ ngoài (Gemini API) lỗi/timeout khi không có Fallback                                                                                       |
