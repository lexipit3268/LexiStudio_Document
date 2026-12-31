---
status: draft
version: 1.1
updated: 2026-12-29
source: /system-design (Phần 6) + /spec-review architecture
---

# Yêu cầu Phi chức năng (Non-Functional Requirements) — LexiStudio

> Mọi con số dưới đây là mục tiêu thiết kế & tiêu chí đo thực nghiệm (benchmark) cho Luận văn Tốt nghiệp căn cứ từ `PRODUCT.md` và `STACK.md`.

## 1. Hiệu năng & Tài nguyên (Performance & Resource Budgets)

| Hạng mục | Chỉ tiêu mục tiêu | Cách đo kiểm chứng |
| :--- | :--- | :--- |
| **Độ trễ Audio/MIDI Realtime (Pha 2)** | `< 20 ms` (WASAPI Shared + `midir` + `rustysynth`) | Đo timestamp từ `NoteOn` đến audio output callback |
| **Tốc độ khung hình Giao diện** | `60 fps` ổn định trên Piano Roll & Falling Notes (`<canvas>`) | Chrome DevTools Performance / frame-time `< 16.6 ms` |
| **Tiêu thụ RAM (Pha 2 — Luyện tập)** | `< 700 MB` tổng toàn bộ Desktop App | Windows Task Manager / Process Memory Profiler |
| **Tiêu thụ VRAM (Pha 1 → Pha 2)** | Pha 1 không tràn `4 GB VRAM` (`HTDemucs segment ≤ 7.8s`); Pha 2 = **`0 MB VRAM`** sau khi `ai-sidecar` `exit(0)` | `nvidia-smi` trước, trong và sau khi chạy Import Audio |
| **Thời gian phản hồi API CRUD** | `p95 < 300 ms` cho các endpoint REST thông thường | Benchmark trên `backend/api` (Axum + PostgreSQL) |
| **Thời gian chờ RAG Coach (Gemini API)** | Timeout cứng `12 s`; vượt ngưỡng tự chuyển **Fallback cục bộ (`BR-RAG-05`)** | Integration test mô phỏng timeout / mất mạng |

## 2. Độ tin cậy & Khả năng Chạy Ngoại tuyến (Reliability & Offline-First)

- **Hoạt động Offline 100% ở Pha Luyện tập:** Mất kết nối mạng hoặc lỗi server không làm gián đoạn quá trình luyện đàn, chấm điểm 2 trục hay lưu kết quả; mọi bản ghi lưu nguyên tử vào SQLite cục bộ và đồng bộ idempotent qua `sync_queue` khi có mạng lại (`BR-PRAC-04`).
- **Fail-Safe AI:** Khi file audio không có Piano hoặc chỉ có giọng hát, *Audio Pre-Flight Gate* phát hiện trước và gợi ý chế độ phù hợp; khi AI Sidecar bị hủy hoặc lỗi, tiến trình con bị kill sạch và dọn file tạm (`BR-MIR-03`, `BR-MIR-04`).

## 3. Bảo mật & Quyền riêng tư (Security & Privacy)

- **Local-First Audio Privacy:** File `.mp3`/`.wav` cá nhân tuyệt đối không rời khỏi máy người dùng (`BR-MIR-05`).
- **Xác thực tách biệt:** `USER` dùng Firebase ID Token (JWKS RS256, OAuth qua trình duyệt mặc định + loopback); `ADMIN` dùng tài khoản seed Argon2id + JWT riêng.
- **Toàn vẹn kiểm toán:** Bảng `admin_audit_logs` chỉ cho phép ghi thêm (`append-only`), không có API chỉnh sửa hay xóa (`BR-ADM-02`).
- **Truyền tải & Bí mật:** HTTPS/TLS cho mọi kết nối server; khóa bí mật lưu qua `.env` (không commit vào Git).
- **Giới hạn tần suất (Rate Limiting — trả `429 Too Many Requests` khi vượt ngưỡng):**

| Nhóm endpoint | Ngưỡng giới hạn | Khóa tính |
| :--- | :---: | :--- |
| `POST /api/v1/admin/auth/login` | `5 req / phút` | Theo địa chỉ IP |
| `POST /api/v1/rag/diagnose`, `POST /api/v1/rag/chat` | `20 req / phút` | Theo `user_id` |
| Các endpoint REST CRUD chung (`/api/v1/*`) | `120 req / phút` | Theo `user_id` / IP |

## 4. Khả năng sử dụng & Đa ngôn ngữ (Usability & i18n)

- Hỗ trợ chuyển đổi tức thì song ngữ **Tiếng Việt / Tiếng Anh (`VI/EN`)** không mất trạng thái phiên tập.
- Hỗ trợ luyện tập không cần thiết bị MIDI rời thông qua **Bàn phím máy tính (`FL Key` & `Scale Lock`)** và **Micro YIN**.
- Giao diện 2 chế độ **Matte Ceramic (Light)** & **Satin Anodized Charcoal (Dark)** với màu chủ đạo tùy chỉnh tự cân bằng độ tương phản chữ (`--sk-accent-ink`).

## 5. Bảo trì & Kiểm thử (Maintainability & Testability)

- Dùng chung 1 crate `shared-core` giữa Desktop và Backend để tránh lệch thuật toán & enum.
- Bộ kiểm thử tự động bao phủ 14 User Stories: `cargo test --workspace` (dùng DB `lexistudio_test` riêng), `Vitest` & `Playwright CLI`.
- Bộ đánh giá thực nghiệm luận văn: `F1-Score` & `Edit Rate` (chuyển âm), `Faithfulness` / `Context Recall` / `Abstention Accuracy` (RAG trên tập 30–50 tình huống chuẩn).
