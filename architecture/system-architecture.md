---
status: draft
version: 1.2
updated: 2026-12-29
source: /system-design + /spec-review architecture
---

# Kiến trúc Hệ thống (System Architecture) — LexiStudio

> **Nguồn căn cứ:** `PRODUCT.md`, `STACK.md`, `docs/business/business-rules.md`, `docs/business/enum.md`, `docs/architecture/rbac-matrix.md`, `docs/requirements/user-stories.md`, `docs/dev-logs/adr/0001..0004`.
>
> **Quy ước đặt tên crate / tầng:** Không dùng tiền tố `lexi-*`. Dùng tên mô tả trực tiếp chức năng: **`shared-core`** (domain, MIDI, chấm điểm 2 trục, Micro-Drill) và **`desktop-infra`** (Audio/MIDI/Mic, SQLite cục bộ, Sidecar runner).

---

## 1. Sơ đồ Container Tổng thể (Hybrid Local-First)

```mermaid
flowchart TB
    subgraph UserPC["Máy Người dùng (Windows / Desktop — Local-First)"]
        UI["frontend/ (Tauri v2 + React 19 + shadcn Base UI + Canvas 60fps + i18n)"]
        RUST["shared-core + desktop-infra (Rust)\ncpal · rustysynth (.sf3) · midir · YIN · 2-Axis Grading"]
        SQLITE[("SQLite cục bộ (sqlx)\nOffline Cache & Sync Queue")]
        SIDECAR["backend/ai-sidecar/ (Python 3.11 + uv)\nHTDemucs v4 (7.8s) · Basic Pitch ONNX · Pre-Flight Gate\n(Max 1 job -> exit(0) trả 0 MB VRAM)"]
        FS[("Local Storage\n.mp3/.wav · stems · .sf3")]

        UI <-->|"Tauri IPC & Channel"| RUST
        RUST --> SQLITE
        RUST -->|"Spawn / JSON-lines"| SIDECAR
        RUST --> FS
        SIDECAR --> FS
    end

    subgraph Cloud["Máy chủ Ứng dụng & Quản trị (Lightweight Server)"]
        ADMIN["frontend-admin/ (React 19 Web Admin)"]
        API["backend/api/ (Rust Axum + Tokio + SQLx)\nDùng chung shared-core"]
        PG[("PostgreSQL 16/17 + pgvector\nVECTOR(768) + Admin Audit Log")]

        ADMIN <-->|"HTTPS REST + Admin JWT"| API
        API --> PG
    end

    FIREBASE["Firebase Auth\n(Email · Google OAuth · Reset PW)"]
    GEMINI["Gemini API\n(gemini-2.5-flash · text-embedding-004)"]

    UI <-->|"System Browser + Loopback OAuth"| FIREBASE
    RUST <-->|"HTTPS REST + Firebase ID Token\n(Chỉ MIDI nhẹ, Telemetry, RAG)"| API
    API -->|"JWKS Verify"| FIREBASE
    API -->|"reqwest + JSON Schema"| GEMINI
```

---

## 2. Phân tầng Kỹ thuật & Ranh giới

### 2.1. Backend API (`backend/api/` — Rust Axum + SQLx)
Chia 3 tầng nghiêm ngặt theo từng module nghiệp vụ:
1. **`routes/handlers` (Presentation):** Nhận HTTP request, giải mã JWT/Firebase Token qua Middleware RBAC, validate đầu vào, map kết quả sang `{ data, meta }` hoặc `{ error: { code, message, details } }`.
2. **`services` (Application / Domain):** Thực thi quy tắc nghiệp vụ `BR-*`, gọi thuật toán dùng chung trong `shared-core`, điều phối `sqlx::Transaction` cho các thao tác nhiều bảng.
3. **`repositories` (Data Access):** Truy vấn PostgreSQL/`pgvector` bằng `sqlx` (`query_as` / `SQLX_OFFLINE=true`), không chứa logic nghiệp vụ.

### 2.2. Desktop Host (`frontend/` + `shared-core` + `desktop-infra`)
- **Pha 1 (Batch AI):** `desktop-infra` chạy `backend/ai-sidecar/` (tối đa 1 job) → đọc tiến độ JSON-lines qua `stdout` → khi kết thúc/hủy thì đảm bảo tiến trình thoát trả `0 MB VRAM`.
- **Pha 2 (Realtime `< 20 ms`):** Luồng audio `cpal` + `rustysynth` dùng `ringbuf` lock-free; sự kiện phím (`midir` / Keyboard / Micro YIN) và Playhead đẩy lên React Canvas qua **Tauri Channel**; lưu kết quả luyện tập nguyên tử vào **SQLite cục bộ** trước khi xếp hàng đồng bộ lên `backend/api/`.

---

## 3. Danh sách Module & Quyền Sở hữu Dữ liệu

*(Không có phụ thuộc vòng; các module hạ tầng `admin_audit`, `local_engine` được gọi một chiều.)*

| Module | Vị trí | Trách nhiệm chính | Bảng sở hữu | Module khác gọi | Mã BR & US |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`auth`** | `backend/api` | Xác thực Firebase JWKS (`USER`), đăng nhập/đăng xuất `ADMIN` (Argon2id + JWT), RBAC Guard, khóa/mở khóa tài khoản | `users`, `refresh_tokens` | `admin_audit`, `songs` *(rút bài chờ duyệt khi khóa)* | `BR-AUTH-01..03` · `US-01`, `US-11` |
| **`onboarding`** | `backend/api` | Lưu khảo sát 5 bước, khởi tạo/cập nhật Lộ trình học từ bài mẫu `approved`, đánh dấu hoàn thành chặng (`≥ 75%`) | `onboarding_profiles`, `learning_path_steps` | `songs` *(đọc bài `approved`)* | `BR-ONB-01..03` · `US-02` |
| **`songs`** | `backend/api` | Quản lý dự án MIDI nhẹ (xóa cứng chưa tập / ẩn mềm đã tập), Kho bài mẫu công khai (Admin tạo/sửa/duyệt/ẩn/khôi phục), Bookmarks, lịch sử `MidiVersion` (Active Learning diff + `total_bars`) | `songs`, `midi_versions`, `user_bookmarks`, `transcription_jobs` | `admin_audit` *(Audit Log & `notifications`)* | `BR-MIR-05..07`, `BR-ADM-01` · `US-03`, `US-05`, `US-06`, `US-11` |
| **`practice`** | `backend/api` | Tiếp nhận đồng bộ idempotent phiên tập & lỗi chi tiết 2 trục (`Onset + Hold Duration`), lazy-init/cập nhật nguyên tử `SkillProfile` (theo `onboarding_profiles.level`) & mở khóa chặng | `practice_sessions`, `note_error_logs`, `skill_profiles` | `onboarding` *(đọc `level`, cập nhật chặng)* | `BR-PRAC-01..04`, `BR-ONB-03` · `US-07`, `US-08` |
| **`rag_coach`** | `backend/api` | Quản trị kho tài liệu nhạc lý `pgvector` `VECTOR(768)` (`draft → verified → deprecated`), Hybrid Search + 4 lớp chống ảo giác, gọi Gemini API sinh `MicroDrill` & hỏi đáp, tiếp nhận & xử lý cờ `flagged_invalid` | `rag_knowledge_docs`, `micro_drills` | `practice` *(đọc `note_error_logs`, `skill_profiles`)*, `songs` *(kiểm tra `midi_versions.total_bars`)*, `admin_audit` *(Audit Log & `notifications`)* | `BR-RAG-01..05`, `BR-ADM-01` · `US-09`, `US-10`, `US-12` |
| **`admin_audit`** | `backend/api` | Ghi nhật ký kiểm toán quản trị `append-only` trong cùng transaction nghiệp vụ; quản lý `system_configs`, `notifications` server-side; thống kê Dashboard chất lượng AI (`Edit Rate`, `Abstention`) | `admin_audit_logs`, `ai_telemetry_logs`, `system_configs`, `notifications` | *(không gọi ngược — module lá)* | `BR-ADM-02` · `US-12`, `US-14` |
| **`local_engine`** | `shared-core`, `desktop-infra`, `backend/ai-sidecar` | Chạy Audio/MIDI Realtime, chấm điểm 2 trục, chạy hàng đợi 1 job AI Sidecar + Pre-Flight Gate, Fallback RAG offline, lưu SQLite + Sync Queue, nhắc giờ tập OS | SQLite local (`local_projects`, `local_sessions`, `sync_queue`) | Gọi REST tới `backend/api` khi online | `BR-MIR-01..04`, `BR-PRAC-01..04`, `BR-RAG-05` · `US-04`, `US-07`, `US-08`, `US-13` |

---

## 4. Luồng Chính (4 Sequence Diagrams)

### Luồng 1: Import Audio → Pre-Flight Gate → Chuyển âm & Tự hủy trả `0 MB VRAM` (`BR-MIR-01..04`)

```mermaid
sequenceDiagram
    actor User
    participant UI as frontend/ (React)
    participant Infra as desktop-infra (Rust)
    participant Sidecar as backend/ai-sidecar (Python)
    participant SQLite as SQLite cục bộ

    User->>UI: Chọn file .mp3/.wav & bấm Import
    UI->>Infra: invoke("start_transcription", file_path, target)
    Infra->>Infra: Kiểm tra <= 50MB, <= 15p & hàng đợi max 1 job (BR-MIR-01, 02)
    Infra->>Sidecar: Spawn process (JSON-lines stdout)
    Sidecar->>Sidecar: HTDemucs v4 (segment <= 7.8s) tách stems
    Sidecar->>Sidecar: Audio Pre-Flight Gate (librosa RMS + HPR)
    Sidecar-->>Infra: {"stage":"preflight","status":"vocal_only"|"piano_rich"|"low_pitch_confidence"}
    Infra-->>UI: Tauri Channel (Cảnh báo Pre-Flight nếu vocal_only/low_pitch)
    Sidecar->>Sidecar: Basic Pitch ONNX + dò BPM/Key/Chords -> xuất draft.mid
    Sidecar->>Sidecar: torch.cuda.empty_cache() & sys.exit(0) (0 MB VRAM)
    Sidecar-->>Infra: {"stage":"completed","midi_path":"draft.mid"}
    Infra->>SQLite: Lưu local_projects + v1 AI Draft (UUID)
    Infra-->>UI: Mở Piano Roll Editor & Toast hoàn tất
```

### Luồng 2: Luyện tập Play-Along 2 trục → Lưu SQLite Offline → Đồng bộ & Mở khóa Chặng (`BR-PRAC-02, 04`, `BR-ONB-03`)

```mermaid
sequenceDiagram
    actor User
    participant UI as frontend/ (Canvas 60fps)
    participant Core as shared-core + desktop-infra
    participant SQLite as SQLite cục bộ
    participant API as backend/api (Axum)
    participant PG as PostgreSQL

    User->>Core: Bấm/nhả phím (MIDI / Keyboard / Mic YIN)
    Core->>Core: Chấm Trục 1 (NoteOn: Perfect/Early/Late/Miss) & Trục 2 (NoteOff: Early Release/Overhold)
    Core-->>UI: Tauri Channel (Audio feedback + Live Grading)
    User->>UI: Kết thúc phiên tập
    UI->>Core: invoke("finish_practice_session")
    Core->>SQLite: Transaction cục bộ: lưu local_sessions + errors + sync_queue
    alt Đang có mạng (Online)
        Core->>API: POST /api/v1/practice/sessions (Firebase Bearer Token)
        API->>PG: BEGIN Transaction (INSERT session + errors + UPSERT skill_profiles)
        opt Độ chính xác >= 75% (BR-ONB-03)
            API->>PG: UPDATE learning_path_steps (current -> completed, mở chặng kế)
        end
        API->>PG: COMMIT
        API-->>Core: 201 Created (Session + Updated SkillProfile)
        Core->>SQLite: Đánh dấu sync_queue = synced
    else Ngoại tuyến (Offline)
        Core-->>UI: Giữ kết quả cục bộ & hiển thị trạng thái chờ đồng bộ
    end
```

### Luồng 3: RAG Coach (`pgvector` + 4 Guardrails + Gemini API + Fallback Offline) → Micro-Drill 1-Click (`BR-RAG-01..05`)

```mermaid
sequenceDiagram
    actor User
    participant UI as frontend/ (AI Coach)
    participant API as backend/api (rag_coach)
    participant PG as PostgreSQL + pgvector
    participant Gemini as Gemini API

    User->>UI: Mở chẩn đoán sau buổi tập (hoặc gửi câu hỏi)
    alt Mất mạng (Offline)
        UI->>UI: Fallback cục bộ (BR-RAG-05): Bản đồ lỗi + Micro-Drill 70%
    else Online
        UI->>API: POST /api/v1/rag/diagnose (session_id, ui_lang: vi|en)
        API->>PG: Đọc note_error_logs + skill_profiles (Truth Priority)
        API->>Gemini: text-embedding-004 -> VECTOR(768)
        API->>PG: Hybrid Search (status='verified' AND is_active=true, cosine)
        alt Top cosine < 0.65 hoặc Gemini lỗi/timeout
            API-->>UI: Abstention / Fallback tất định (Micro-Drill 70%, cited_doc_ids=[])
        else Top cosine >= 0.65
            API->>Gemini: gemini-2.5-flash (JSON Schema + ui_lang + chunks)
            API->>API: Rule Validator (1 <= start_bar <= end_bar <= total_bars, cited_doc_ids hợp lệ)
            API->>PG: Lưu micro_drills
            API-->>UI: Diagnosis + Cited Docs + Micro-Drill Config
        end
    end
    User->>UI: Bấm "Chạy Micro-Drill" (1-click)
    UI->>UI: Chuyển sang trang Luyện tập cài sẵn Loop A-B, Speed 70%, Hand Focus
```

### Luồng 4: Đăng nhập Google OAuth trên Desktop & Admin Quản trị ghi Audit Log (`BR-AUTH-01..02`, `BR-ADM-02`)

```mermaid
sequenceDiagram
    actor User
    participant Desktop as frontend/ (Tauri)
    participant Browser as Trình duyệt mặc định
    participant Firebase as Firebase Auth
    actor Admin
    participant API as backend/api (Axum)
    participant PG as PostgreSQL

    Note over User,Firebase: 1. Google OAuth trên Tauri Desktop (Loopback)
    User->>Desktop: Bấm "Đăng nhập bằng Google"
    Desktop->>Desktop: Mở loopback server 127.0.0.1:<port>
    Desktop->>Browser: tauri-plugin-opener mở Google OAuth URL
    Browser->>Firebase: Xác thực Google -> redirect 127.0.0.1:<port>/callback
    Desktop->>API: POST /api/v1/auth/session (Firebase ID Token)
    API->>Firebase: Kiểm tra chữ ký JWKS RS256
    API->>PG: Upsert users (role='USER', auth_provider='google') & check status != 'locked'
    API-->>Desktop: 200 OK (User Profile)

    Note over Admin,PG: 2. Admin khóa tài khoản hoặc duyệt bài (Append-only Audit Log)
    Admin->>API: PATCH /api/v1/admin/users/:id/status (Admin JWT, status='locked', reason)
    API->>PG: BEGIN Transaction
    API->>PG: Kiểm tra không phải ADMIN cuối cùng (BR-AUTH-03)
    API->>PG: UPDATE users SET status='locked' & rút bài pending_review -> private
    API->>PG: INSERT admin_audit_logs (before_state, after_state, reason, ip)
    API->>PG: COMMIT
    API-->>Admin: 200 OK
```

---

## 5. Xác thực & Phân quyền

- **`USER` (Desktop App):** Đăng nhập Email/Mật khẩu hoặc Google OAuth (trình duyệt mặc định qua `tauri-plugin-opener` + loopback `127.0.0.1`) với **Firebase Auth** → gửi `Authorization: Bearer <firebase_id_token>` lên Axum → Middleware kiểm tra chữ ký JWKS RS256, ánh xạ `users.id` và chặn ngay `403` nếu `status = locked`.
- **`ADMIN` (Web Admin):** Đăng nhập qua `POST /api/v1/admin/auth/login` (Argon2id verify với tài khoản seed) → cấp Admin JWT riêng biệt (Access + Refresh Token lưu `refresh_tokens`); không chấp nhận Firebase/Google Token cho các route `/api/v1/admin/*`.

## 6. Chiến lược Giao dịch (Transactions)

Các thao tác nhiều bảng bắt buộc bọc trong `sqlx::Transaction`:
1. **Lưu phiên tập (`BR-PRAC-04`):** `INSERT practice_sessions ON CONFLICT (id) DO NOTHING` (nếu đã tồn tại UUID do sync lặp thì trả về bản ghi cũ, **không** cộng dồn lại `skill_profiles`) + bulk `INSERT note_error_logs` + `UPSERT skill_profiles` + kiểm tra cập nhật `learning_path_steps` (`current → completed`).
2. **Mọi thao tác quản trị (`BR-ADM-02`):** Cập nhật bảng đích (`users`, `songs`, `rag_knowledge_docs`, `micro_drills`, `system_configs`) + tạo `notifications` (nếu có) + `INSERT admin_audit_logs` trong cùng transaction (lỗi ghi audit log thì rollback thao tác quản trị).
3. **Khóa tài khoản `USER` (`BR-AUTH-02`):** `UPDATE users SET status='locked'` + thu hồi `refresh_tokens` + `UPDATE songs SET approval_status='private' WHERE owner_id=$1 AND approval_status='pending_review'` + `INSERT admin_audit_logs`.

## 7. Tích hợp Dịch vụ Ngoài & Phương án khi Lỗi

| Dịch vụ ngoài | Mục đích | Phương án khi lỗi / timeout / mất mạng |
| :--- | :--- | :--- |
| **Firebase Auth** | Đăng nhập Email/Google & đặt lại mật khẩu | Desktop App dùng phiên đã cache cục bộ để vẫn mở được chế độ luyện tập offline (`BR-PRAC-04`); thao tác sync/online báo lỗi mạng rõ ràng và tự thử lại khi online. |
| **Gemini API** | Embedding (`text-embedding-004`) & sinh chẩn đoán RAG (`gemini-2.5-flash`) | Timeout 12s; nếu lỗi/hết quota Free Tier/mất mạng → trả **Fallback tất định cục bộ (`BR-RAG-05`)**: Bản đồ lỗi + Micro-Drill `70%` đúng ô nhịp sai nhiều nhất; cho phép đổi nhanh `BYO-API-Key` trong Settings. |
| **Python AI Sidecar** | Tách stem `HTDemucs` + `Basic Pitch ONNX` + Pre-Flight Gate | Nếu thiếu GPU CUDA → tự động fallback sang CPU; nếu crash hoặc người dùng hủy → `desktop-infra` kill process, dọn file tạm, đánh dấu `failed`/`cancelled` và bảo đảm VRAM = `0 MB`. |

## 8. Chưa chốt

- Kiến trúc này đang được soạn khi các tài liệu Giai đoạn 1 (`PRODUCT.md`, `business-rules.md`, `enum.md`, `rbac-matrix.md`, `user-stories.md`) và Giai đoạn 2 (`STACK.md`, `ADR-0001..0004`) vẫn đang ở trạng thái `draft` / `proposed`.
