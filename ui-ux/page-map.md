---
status: draft
version: 1.0
updated: 2026-12-30
source: Giai đoạn 5 (UI/UX Page Map)
---

# Bản đồ Trang & Hành trình Người dùng (Page Map) — LexiStudio

> **Nguồn đối chiếu:** `PRODUCT.md`, `DESIGN.md`, `docs/requirements/user-stories.md` (`US-01` → `US-14`), `docs/architecture/rbac-matrix.md`, `docs/api-spec/api-spec.md`.
>
> **Bảo mật đường dẫn:** Toàn bộ route chi tiết tài nguyên riêng tư (`:songId`, `:sessionId`, `:id`) dùng **UUID** kết hợp kiểm tra `owner_id == current_user.id` tại `backend/api/` (không dùng ID số tuần tự dễ đoán).

---

## 1. Ứng dụng Desktop (`frontend/` — Tauri v2 + React 19)

| Mã | Tên trang | Đường dẫn (Route) | Guard (RBAC) | Layout | User Stories | API / IPC chính | Spec |
| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :---: |
| **D-01** | Đăng nhập & Đăng ký | `/auth` | Public *(redirect `/` nếu đã đăng nhập)* | Auth Centered | `US-01` | Firebase Email/Google Loopback, `POST /api/v1/auth/session` | *chưa viết* |
| **D-02** | Kho Dự án & Bài mẫu (Homepage) | `/` | `USER` *(hỗ trợ Offline)* | TopDeck + `max-w-7xl` | `US-03`, `US-04`, `US-13` | `GET/PUT/DELETE /api/v1/songs`, `PATCH /api/v1/songs/:id/archive`, `PUT /api/v1/songs/:id/bookmark`, `GET /api/v1/notifications`, IPC `start_transcription` | *chưa viết* |
| **D-03** | Lộ trình Học & Onboarding 5 bước | `/learning-path` | `USER` | TopDeck + `max-w-7xl` | `US-02` | `GET/PUT /api/v1/onboarding`, `GET /api/v1/practice/skill-profile` | *chưa viết* |
| **D-04** | Biên tập Piano Roll & Đóng góp | `/songs/:songId/piano-roll` | `USER (Own)` | TopDeck + Full-Viewport (`100vw`) | `US-05`, `US-06` | `GET/POST /api/v1/songs/:id/versions`, `POST /api/v1/songs/:id/submit`, `POST /api/v1/songs/:id/withdraw`, IPC Audio/MIDI | *chưa viết* |
| **D-05** | Phòng Luyện tập Thời gian thực | `/practice/:songId` | `USER` *(100% Offline)* | TopDeck + Full-Viewport (`100vw`) | `US-07`, `US-08`, `US-13` | `POST /api/v1/practice/sessions`, IPC `cpal`/`rustysynth`/`midir`/YIN + SQLite | *chưa viết* |
| **D-06** | Huấn luyện viên AI RAG & Micro-Drill | `/coach/:sessionId?` | `USER` *(có Fallback Offline)* | TopDeck + `max-w-7xl` | `US-09`, `US-10` | `GET /api/v1/practice/sessions`, `GET /api/v1/practice/skill-profile`, `POST /api/v1/rag/diagnose`, `POST /api/v1/rag/chat`, `PATCH /api/v1/rag/drills/:id/feedback` | *chưa viết* |
| **D-07** | Cài đặt Cá nhân, Thiết bị & Giao diện | `/settings` | `USER` | TopDeck + `max-w-4xl` | `US-01`, `US-02`, `US-03`, `US-13` | `GET/PATCH /api/v1/auth/me`, `ThemeColorPicker`, `VI/EN`, cấu hình MIDI/Mic & `BYO-API-Key` | *chưa viết* |

*(Ghi chú: Hộp thoại **Import Audio & Pre-Flight Gate** (`US-04`) và **Onboarding 5 bước** (`US-02`) có thể mở dạng Dialog ngay từ `D-02`/`D-03` mà không làm mất ngữ cảnh.)*

---

## 2. Ứng dụng Quản trị (`frontend-admin/` — React 19 Web Admin)

| Mã | Tên trang | Đường dẫn (Route) | Guard (RBAC) | Layout | User Stories | API chính | Spec |
| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :---: |
| **A-01** | Đăng nhập Quản trị | `/admin/login` | Public (`ADMIN`) | Auth Centered | `US-11` | `POST /api/v1/admin/auth/login` | *chưa viết* |
| **A-02** | Dashboard Chất lượng AI & Tổng quan | `/admin` | `ADMIN` | Sidebar 240px + Topbar | `US-12` | `GET /api/v1/admin/telemetry/dashboard`, `GET /api/v1/admin/notifications` | *chưa viết* |
| **A-03** | Quản lý Tài khoản Người dùng | `/admin/users` | `ADMIN` | Sidebar 240px + Topbar | `US-11`, `US-14` | `GET /api/v1/admin/users`, `PATCH /api/v1/admin/users/:id/status` | *chưa viết* |
| **A-04** | Kiểm duyệt & Kho Bài mẫu Công khai | `/admin/songs` | `ADMIN` | Sidebar 240px + Topbar | `US-11`, `US-14` | `GET/POST /api/v1/admin/songs`, `PATCH /api/v1/admin/songs/:id`, `PATCH /api/v1/admin/songs/:id/review` | *chưa viết* |
| **A-05** | Quản trị Kho Tri thức RAG & Cờ Báo sai | `/admin/rag` | `ADMIN` | Sidebar 240px + Topbar | `US-12`, `US-14` | `GET/POST /api/v1/admin/rag/docs`, `PATCH /api/v1/admin/rag/docs/:id/status`, `GET/PATCH /api/v1/admin/rag/flagged-drills` | *chưa viết* |
| **A-06** | Nhật ký Kiểm toán & Cấu hình Hệ thống | `/admin/audit-logs` | `ADMIN` | Sidebar 240px + Topbar | `US-14` | `GET /api/v1/admin/audit-logs`, `GET/PATCH /api/v1/admin/system-config` | *chưa viết* |

---

## 3. Sơ đồ Hành trình Người dùng (User Journeys)

### 3.1. Hành trình `USER` (Desktop App — `frontend/`)
```mermaid
flowchart LR
    AUTH["/auth\n(D-01 Đăng nhập Email/Google)"] --> ONB["/learning-path\n(D-03 Onboarding 5 bước & Lộ trình)"]
    AUTH --> HOME["/\n(D-02 Kho Dự án & Import Audio)"]
    HOME -->|"Import xong / Mở chỉnh sửa"| ROLL["/songs/:songId/piano-roll\n(D-04 Piano Roll & Gửi duyệt)"]
    HOME -->|"Tập tự do"| PRAC["/practice/:songId\n(D-05 Luyện tập 2 trục)"]
    ONB -->|"Tập theo chặng"| PRAC
    ROLL -->|"Chốt Verified -> Tập ngay"| PRAC
    PRAC -->|"Hoàn tất phiên tập"| COACH["/coach/:sessionId\n(D-06 RAG Coach & Micro-Drill)"]
    COACH -->|"Chạy Micro-Drill 1-click"| PRAC
    HOME <--> SET["/settings\n(D-07 Thiết bị, Theme, VI/EN)"]
```

### 3.2. Hành trình `ADMIN` (Web Admin — `frontend-admin/`)
```mermaid
flowchart LR
    LOGIN["/admin/login\n(A-01 Đăng nhập Admin)"] --> DASH["/admin\n(A-02 Dashboard AI Telemetry)"]
    DASH --> USERS["/admin/users\n(A-03 Quản lý USER)"]
    DASH --> SONGS["/admin/songs\n(A-04 Kiểm duyệt Bài mẫu)"]
    DASH --> RAG["/admin/rag\n(A-05 Kho RAG & Cờ Báo sai)"]
    DASH --> AUDIT["/admin/audit-logs\n(A-06 Audit Log & Cấu hình)"]
```

---

## 4. Kiểm tra Độ phủ User Stories (`US-01` → `US-14`)

- **Phủ đủ 14/14 User Stories:** `US-01` (`D-01`, `D-07`) · `US-02` (`D-03`, `D-07`) · `US-03` (`D-02`, `D-07`) · `US-04` (`D-02`) · `US-05` (`D-04`) · `US-06` (`D-04`) · `US-07` (`D-05`) · `US-08` (`D-05`) · `US-09` (`D-06`) · `US-10` (`D-06`) · `US-11` (`A-01`, `A-03`, `A-04`) · `US-12` (`A-02`, `A-05`) · `US-13` (`D-02`, `D-05`, `D-07`) · `US-14` (`A-03`, `A-04`, `A-05`, `A-06`).
- **Tổng số trang MVP:** **13 trang** (7 trang Desktop `D-01..D-07` + 6 trang Web Admin `A-01..A-06`).
