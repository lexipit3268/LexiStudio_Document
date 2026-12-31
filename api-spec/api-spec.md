---
status: draft
version: 1.1
updated: 2026-12-29
source: /system-design (Phần 5) + /spec-review architecture
---

# Đặc tả Khung API (API Spec Overview) — LexiStudio

> Danh sách **39 endpoint** tổng quan suy ra trực tiếp từ 6 module REST trong `docs/architecture/system-architecture.md`, `docs/architecture/rbac-matrix.md` và 14 User Stories. Mọi endpoint `GET` danh sách đều phân trang (`page`, `page_size <= 100`); mọi lỗi chuẩn tuân thủ `api-conventions.md` (`400/422`, `401`, `403`, `404`, `409`, `429`). Chi tiết request/response body sẽ được bổ sung từng module qua `/backend-module`.

## Mục lục Module
1. [Module `auth`](#1-module-auth)
2. [Module `onboarding`](#2-module-onboarding)
3. [Module `songs`](#3-module-songs)
4. [Module `practice`](#4-module-practice)
5. [Module `rag_coach`](#5-module-rag_coach)
6. [Module `admin_audit`](#6-module-admin_audit)

---

## 1. Module `auth`

| Method & Path | Vai trò | Mục đích | Quy tắc (`BR`) & Story |
| :--- | :---: | :--- | :--- |
| `POST /api/v1/auth/session` | `USER` | Xác thực Firebase ID Token (Email/Google), upsert `users`, kiểm tra `locked` | `BR-AUTH-01`, `BR-AUTH-02` · `US-01` |
| `GET /api/v1/auth/me` | `USER` | Lấy hồ sơ hiện tại & `preferred_lang` | `BR-AUTH-02` · `US-01`, `US-03` |
| `PATCH /api/v1/auth/me` | `USER` | Cập nhật tên hiển thị, ngôn ngữ `VI/EN` | `US-03` |
| `POST /api/v1/admin/auth/login` | Public (`ADMIN`) | Đăng nhập Web Admin (Argon2id + cấp Admin JWT) | `BR-AUTH-01`, `BR-AUTH-02` · `US-11` |
| `POST /api/v1/admin/auth/refresh` | `ADMIN` | Làm mới Access Token từ `refresh_tokens` | `BR-AUTH-02` · `US-11` |
| `POST /api/v1/admin/auth/logout` | `ADMIN` | Đăng xuất Web Admin & thu hồi `refresh_tokens` (`is_revoked = true`) | `BR-AUTH-02` · `US-11` |
| `GET /api/v1/admin/users` | `ADMIN` | Danh sách & tìm kiếm tài khoản `USER` (phân trang, lọc `status`) | `US-11` |
| `PATCH /api/v1/admin/users/:id/status` | `ADMIN` | Khóa / mở khóa `USER` (rút bài `pending_review` + ghi Audit Log) | `BR-AUTH-02`, `BR-AUTH-03`, `BR-ADM-02` · `US-11`, `US-14` |

## 2. Module `onboarding`

| Method & Path | Vai trò | Mục đích | Quy tắc (`BR`) & Story |
| :--- | :---: | :--- | :--- |
| `GET /api/v1/onboarding` | `USER` | Lấy hồ sơ Onboarding & danh sách `learning_path_steps` hiện tại | `BR-ONB-01`, `BR-ONB-02` · `US-02` |
| `PUT /api/v1/onboarding` | `USER` | Lưu/cập nhật khảo sát 5 bước → khởi tạo `SkillProfile` & sinh Lộ trình từ bài `approved` | `BR-ONB-01`, `BR-ONB-02` · `US-02` |

## 3. Module `songs`

| Method & Path | Vai trò | Mục đích | Quy tắc (`BR`) & Story |
| :--- | :---: | :--- | :--- |
| `GET /api/v1/songs` | `USER` | Liệt kê dự án cá nhân (`Own`) + Kho bài mẫu công khai (`approved`), lọc yêu thích | `BR-MIR-05` · `US-03` |
| `PUT /api/v1/songs/:id` | `USER` | Đồng bộ (idempotent upsert) metadata dự án MIDI nhẹ (không chứa audio) | `BR-MIR-05` · `US-03`, `US-05` |
| `DELETE /api/v1/songs/:id` | `USER` | Xóa cứng dự án `private` cá nhân chưa đóng góp & chưa có `practice_sessions` (trả `409` nếu đã tập) | `BR-ADM-01` · `US-03` |
| `PATCH /api/v1/songs/:id/archive` | `USER` | Ẩn mềm (`is_active = false`) dự án `private` đã từng có phiên tập | `BR-ADM-01` · `US-03` |
| `POST /api/v1/songs/:id/versions` | `USER` | Lưu `MidiVersion` mới (chốt `Verified` + Active Learning diff) | `BR-MIR-06` · `US-05` |
| `GET /api/v1/songs/:id/versions` | `USER` | Lấy lịch sử phiên bản MIDI của dự án mình | `BR-MIR-06` · `US-05` |
| `POST /api/v1/songs/:id/submit` | `USER` | Đóng băng snapshot `Verified` & gửi đóng góp (`private/rejected → pending_review`) | `BR-MIR-07` · `US-06` |
| `POST /api/v1/songs/:id/withdraw` | `USER` | Tự rút bài đang chờ duyệt (`pending_review → private`) | `BR-MIR-07` · `US-06` |
| `PUT /api/v1/songs/:id/bookmark` | `USER` | Bật / tắt đánh dấu yêu thích (`user_bookmarks`) | `US-03` |
| `POST /api/v1/songs/:id/transcription-jobs` | `USER` | Đồng bộ log job AI Sidecar (Pre-Flight status, Peak VRAM, duration) | `BR-MIR-04` · `US-04` |
| `GET /api/v1/admin/songs` | `ADMIN` | Danh sách bài chờ duyệt (`pending_review`) & Kho bài mẫu (phân trang, lọc `approval_status`) | `US-11` |
| `POST /api/v1/admin/songs` | `ADMIN` | Tạo mới bài mẫu công khai (*Public Domain*, `approved`) + ghi Audit Log (`song_created`) | `BR-ADM-02` · `US-11`, `US-14` |
| `PATCH /api/v1/admin/songs/:id` | `ADMIN` | Chỉnh sửa metadata bài mẫu (độ khó, BPM, giọng) + ghi Audit Log (`song_updated`) | `BR-ADM-02` · `US-11`, `US-14` |
| `PATCH /api/v1/admin/songs/:id/review` | `ADMIN` | Duyệt (`approved`), từ chối (`rejected` + lý do), ẩn mềm (`archived`) hoặc khôi phục (`approved`) + Audit Log + tạo `notifications` | `BR-MIR-07`, `BR-ADM-01`, `BR-ADM-02` · `US-11`, `US-14` |

## 4. Module `practice`

| Method & Path | Vai trò | Mục đích | Quy tắc (`BR`) & Story |
| :--- | :---: | :--- | :--- |
| `POST /api/v1/practice/sessions` | `USER` | Đồng bộ nguyên tử `PracticeSession` + `NoteErrorLog` 2 trục + `SkillProfile` + mở khóa chặng `≥ 75%` | `BR-PRAC-02`, `BR-PRAC-04`, `BR-ONB-03` · `US-08`, `US-02` |
| `GET /api/v1/practice/sessions` | `USER` | Lịch sử phiên tập & bản đồ lỗi gần nhất của người dùng | `US-08`, `US-09` |
| `GET /api/v1/practice/skill-profile` | `USER` | Lấy Hồ sơ kỹ năng động 4 trục (`rhythm`, `fingering`, `chord_transition`, `voicing`) | `BR-PRAC-04` · `US-09` |

## 5. Module `rag_coach`

| Method & Path | Vai trò | Mục đích | Quy tắc (`BR`) & Story |
| :--- | :---: | :--- | :--- |
| `POST /api/v1/rag/diagnose` | `USER` | Chẩn đoán Data-Grounded RAG từ `session_id` + sinh `MicroDrill` (4 Guardrails + `Accept-Language`) | `BR-RAG-01..03`, `BR-RAG-05` · `US-09` |
| `POST /api/v1/rag/chat` | `USER` | Hỏi đáp AI Coach theo ngữ cảnh bài hát kèm Abstention (`< 0.65`) | `BR-RAG-01` · `US-10` |
| `PATCH /api/v1/rag/drills/:id/feedback` | `USER` | Đánh dấu hoàn thành drill hoặc gắn cờ `flagged_invalid` báo Admin | `BR-RAG-04` · `US-09` |
| `GET /api/v1/admin/rag/docs` | `ADMIN` | Danh sách tài liệu nhạc lý RAG (`draft` / `verified` / `deprecated`) | `US-12` |
| `POST /api/v1/admin/rag/docs` | `ADMIN` | Tải lên, chia chunk & tạo embedding `VECTOR(768)` (trạng thái `draft`) + Audit Log | `BR-RAG-01`, `BR-ADM-02` · `US-12`, `US-14` |
| `PATCH /api/v1/admin/rag/docs/:id/status` | `ADMIN` | Duyệt (`verified`) hoặc ẩn mềm (`deprecated`) tài liệu RAG + Audit Log | `BR-RAG-01`, `BR-ADM-01`, `BR-ADM-02` · `US-12`, `US-14` |
| `GET /api/v1/admin/rag/flagged-drills` | `ADMIN` | Danh sách Micro-Drill bị người dùng gắn cờ `flagged_invalid` (phân trang, lọc đã/chưa xử lý) | `BR-RAG-04` · `US-12` |
| `PATCH /api/v1/admin/rag/flagged-drills/:id` | `ADMIN` | Xử lý cờ báo gợi ý sai (`resolved_by`, `resolved_at`, `resolution_note`) + Audit Log (`flagged_drill_resolved`) | `BR-RAG-04`, `BR-ADM-02` · `US-12`, `US-14` |

## 6. Module `admin_audit`

| Method & Path | Vai trò | Mục đích | Quy tắc (`BR`) & Story |
| :--- | :---: | :--- | :--- |
| `GET /api/v1/admin/audit-logs` | `ADMIN` | Tra cứu & lọc nhật ký kiểm toán quản trị (`append-only`, cấm `PUT/PATCH/DELETE`, phân trang) | `BR-ADM-02` · `US-14` |
| `GET /api/v1/admin/system-config` | `ADMIN` | Đọc danh sách tham số cấu hình hệ thống (`system_configs`) | `BR-ADM-02` · `US-14` |
| `PATCH /api/v1/admin/system-config` | `ADMIN` | Cập nhật tham số cấu hình hệ thống + ghi Audit Log (`system_config_updated`) | `BR-ADM-02` · `US-14` |
| `GET /api/v1/notifications` | `USER` | Danh sách thông báo server-side (`contribution_reviewed`) có phân trang | `BR-MIR-07` · `US-11` |
| `PATCH /api/v1/notifications/:id/read` | `USER` | Đánh dấu đã đọc thông báo của chính mình (`Own`) | `US-11` |
| `GET /api/v1/admin/notifications` | `ADMIN` | Danh sách thông báo cần duyệt (`admin_review_needed`) có phân trang | `BR-MIR-07`, `BR-RAG-04` · `US-06`, `US-12` |
| `GET /api/v1/admin/telemetry/dashboard` | `ADMIN` | Thống kê chất lượng AI (`Edit Rate`, tỷ lệ `Abstention` từ cả `diagnose` & `chat`, cải thiện điểm) | `US-12` |
