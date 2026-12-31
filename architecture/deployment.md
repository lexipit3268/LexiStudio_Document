---
status: draft
version: 1.0
updated: 2026-12-29
source: /spec-review architecture
---

# Triển khai, Môi trường & Migration (Deployment) — LexiStudio

> Áp dụng cho `backend/api/` (Rust Axum + PostgreSQL/`pgvector`), `frontend/` (Tauri v2 Desktop), `frontend-admin/` (Web Admin) và `backend/ai-sidecar/` (Python 3.11 + `uv`).

---

## 1. Phân tách Môi trường (`dev`, `test`, `demo-prod`)

| Môi trường | Cơ sở dữ liệu PostgreSQL | SQLite Desktop | Firebase / Gemini | Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| **`dev`** | `lexistudio_dev` (local PostgreSQL trên Windows) | `%LOCALAPPDATA%/LexiStudio-Dev/local.db` | Firebase Dev Project + Gemini Free Tier / BYO-Key | Dùng để phát triển hằng ngày |
| **`test`** | `lexistudio_test` (DB tách riêng hoàn toàn) | SQLite `:memory:` hoặc temp dir | Mock JWKS & Mock Gemini HTTP server | Dùng cho `cargo test --workspace` & CI; không đụng dữ liệu `dev` |
| **`demo-prod`** | `lexistudio_prod` (DB riêng hoặc VPS demo bảo vệ) | `%LOCALAPPDATA%/LexiStudio/local.db` | Firebase Prod + Gemini API Key riêng | Bản đóng gói trình diễn bảo vệ Luận văn |

> **Quy tắc quản lý dung lượng ổ đĩa (Windows):** Đặt `CARGO_HOME`, `TORCH_HOME`, `HF_HOME`, `PNPM_HOME` và môi trường `.venv` của `uv` trên phân vùng **`D:`** để không làm đầy ổ `C:`.

---

## 2. Biến Môi trường Chuẩn (`.env.example` — tuyệt đối không chứa bí mật thật)

### 2.1. Backend API (`backend/api/.env.example`)
| Biến | Bắt buộc | Mô tả |
| :--- | :---: | :--- |
| `APP_ENV` | Có | `dev` \| `test` \| `prod` |
| `SERVER_HOST` / `SERVER_PORT` | Có | Địa chỉ bind Axum (mặc định `127.0.0.1:8080`) |
| `DATABASE_URL` | Có | Chuỗi kết nối PostgreSQL (`postgres://user:pass@localhost:5432/lexistudio_dev`) |
| `FIREBASE_PROJECT_ID` | Có | ID dự án Firebase để kiểm tra `aud`/`iss` của JWKS RS256 |
| `ADMIN_JWT_SECRET` | Có | Khóa ký HS256/RS256 riêng cho phiên `ADMIN` (tối thiểu 32 byte ngẫu nhiên) |
| `ADMIN_JWT_ACCESS_TTL_SEC` | Có | Thời hạn Access Token Admin (mặc định `900` giây = 15 phút) |
| `ADMIN_JWT_REFRESH_TTL_DAYS` | Có | Thời hạn Refresh Token Admin (mặc định `7` ngày) |
| `ADMIN_SEED_EMAIL` / `ADMIN_SEED_PASSWORD` | Chỉ lúc seed | Tài khoản quản trị gốc khởi tạo lần đầu (hash Argon2id) |
| `GEMINI_API_KEY` | Tùy chọn | Khóa mặc định phía server cho `gemini-2.5-flash` & `text-embedding-004` (có thể ghi đè bằng BYO-Key) |
| `CORS_ALLOWED_ORIGINS` | Có | Origin được phép (`http://localhost:5173`, `tauri://localhost`, Web Admin URL) |

### 2.2. Frontend Desktop & Web Admin (`frontend/.env.example`, `frontend-admin/.env.example`)
- `VITE_API_BASE_URL`: URL gốc của `backend/api` (ví dụ `http://127.0.0.1:8080/api/v1`).
- `VITE_FIREBASE_API_KEY`, `VITE_FIREBASE_AUTH_DOMAIN`, `VITE_FIREBASE_PROJECT_ID`: Cấu hình Firebase công khai cho luồng đăng nhập `USER` trên Desktop.

---

## 3. Quy trình Migration & Khôi phục (`sqlx migrate`)

- **Công cụ:** Chỉ sử dụng `sqlx-cli` (`sqlx migrate run`), chia 2 thư mục độc lập:
  - `backend/api/migrations/postgres/` — cho PostgreSQL Server.
  - `desktop-infra/migrations/sqlite/` — nhúng sẵn qua `sqlx::migrate!()` và tự chạy khi Desktop App khởi động.
- **Quyền chạy:** Chỉ `ADMIN` / người vận hành chạy migration trên môi trường `demo-prod` trước khi khởi động binary `backend/api` mới; cấm sửa tay bảng trực tiếp qua GUI.
- **Khôi phục (Rollback):**
  1. Trước khi chạy migration trên `demo-prod`, sao lưu nhanh bằng `pg_dump -Fc` ra file backup cục bộ.
  2. Mọi migration phá vỡ hoặc đổi cấu trúc đều kèm file `.down.sql` tương ứng (`sqlx migrate revert`) hoặc khôi phục từ bản `pg_dump`.
- **Chế độ biên dịch offline:** Duy trì `.sqlx/` (`cargo sqlx prepare --workspace`) để `SQLX_OFFLINE=true cargo check` chạy được mà không cần DB sống lúc build CI.
