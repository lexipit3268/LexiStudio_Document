---
status: active
version: 2.0
updated: 2027-01-01
supersedes: docs/context_lexistudio_v1.md
---

# CONTEXT.md — MASTER SPECIFICATION: LEXISTUDIO (v2.0 — Hướng 2+ Chốt Phạm vi)

> **Tài liệu Tổng quan Kiến trúc & Phạm vi (v2.0)** cho Luận văn Tốt nghiệp ngành Kỹ thuật phần mềm (*Khoa Công nghệ phần mềm, Trường CNTT&TT, Đại học Cần Thơ*).
>
> **Tên đề tài (Tiếng Việt):** *Xây dựng hệ thống hỗ trợ luyện tập nhạc cụ ứng dụng AI chuyển đổi âm thanh sang MIDI và tư vấn cá nhân hóa dựa trên RAG.*
>
> **Tên đề tài (Tiếng Anh):** *Building an Instrument Practice Support System Applying AI Audio-to-MIDI Transcription and RAG-Based Personalized Coaching.*
>
> **Thay đổi trọng tâm so với `v1.1`:**
> 1. **Chốt định vị Hướng 2+ (*Practice & Corrective Coaching*):** Tập trung vào hỗ trợ luyện tập thực hành và sửa lỗi kỹ thuật trên **Falling Notes (Piano Roll)** — không tự nhận thay thế khóa học nhạc lý hàn lâm từ con số 0 và **loại bỏ hiển thị Sheet nhạc khuông cổ điển** khỏi phạm vi MVP.
> 2. **Không gian luyện tập theo từng bài (*Practice Workspace*) & nhiều bài luyện dở song song:** Lộ trình gợi ý không khóa cứng quyền mở bài; Trang chủ chia 2 khu vực (**Đang luyện dở** & **Đề xuất theo 5 tham số** gồm độ khó, kỹ năng yếu, gu nhạc, độ tương thích số phím `required_keys`, thời lượng/BPM).
> 3. **AI Coach 2 giai đoạn (*Pre-Practice* & *Post-Practice*):** Bổ sung luồng **Pre-Practice Plan** (phân tích tĩnh cấu trúc MIDI trong Rust `shared-core` + `onboarding_profile` + RAG) khi người dùng bấm *"Hướng dẫn tập bài này"* trước khi đánh thử.
> 4. **Hỗ trợ minh bạch kích thước thiết bị (`25 / 37 / 49 / 61 / 88` phím):** Tự động trích xuất `min_midi_note`, `max_midi_note`, `required_keys` từ MIDI để gắn nhãn trên thẻ bài (giữ nguyên hiển thị đầy đủ bàn phím cuộn trên UI vì nhiều thiết bị mini có `Octave +/-`).
> 5. **Đồng bộ kiến trúc & CSDL thực tế:** Khớp 100% với **17 bảng PostgreSQL + `pgvector`** và **3 bảng SQLite Offline** (`docs/database/database-design.md`), `Rust Axum + SQLx`, `Firebase Auth / JWKS`, `Admin Audit Log (append-only)`, và `Python 3.11 (uv) AI Sidecar`.

---

## 1. Tổng quan & Phạm vi Sản phẩm (Overview & Scope)

### 1.1. Bản chất sản phẩm & Quy trình nghiệp vụ khép kín
**LexiStudio** giải quyết bài toán thực tế của người tự học Piano/Keyboard: muốn luyện tập bài hát yêu thích từ file `.mp3`/`.wav` hoặc luyện tập có định hướng trên kho bài chuẩn nhưng thiếu công cụ hợp nhất (tách stem, chuyển MIDI, biên tập nốt, luyện tập chấm điểm chi tiết) và không có người chỉ ra nguyên nhân kỹ thuật đằng sau lỗi sai.

Hệ thống vận hành theo **vòng đời nghiệp vụ khép kín** quanh mô hình **Mỗi bài hát là một Không gian luyện tập độc lập (*Practice Workspace*)**:
0. **Khởi tạo Hồ sơ & Đề xuất Trang chủ (5-Step Onboarding & 5-Factor Ranking):** Người dùng khảo sát nhanh 5 nhóm câu hỏi: *(1) Trình độ (`zero` mới làm quen / `basic` / `intermediate`)*, *(2) Mục tiêu (`favorite_songs`, `accompaniment`, `technique_building`, `theory_improv`, `classical`)*, *(3) Loại nhạc cụ & số phím (`key_count`: `25 / 37 / 49 / 61 / 88`)*, *(4) Cách kết nối (`usb_midi` / `bt_midi` / `mic_yin` / `pc_keyboard`)*, *(5) Thói quen (`daily_minutes`), nhóm tuổi & gu nhạc (`music_taste`)*. Hệ thống khởi tạo `SkillProfile` ban đầu và hiển thị Trang chủ gồm **Đang luyện dở** (duy trì nhiều bài song song) và **Đề xuất cho bạn** xếp hạng từ kho `approved` theo 5 tham số trọng số minh bạch (`BR-ONB-01`).
1. **Chuẩn hóa, Trích xuất Metadata & Biên tập Học liệu (MIR + Pre-Flight Gate):** Người dùng nạp file `.mp3`/`.wav`/`.ogg`/`.flac` (`≤ 50 MB`, `≤ 15 phút`) → `ai-sidecar` chạy cục bộ (tối đa 1 job tuần tự) tách stem (`HTDemucs v4`, `segment ≤ 7.8s`) → **Audio Pre-Flight Gate** (`librosa` RMS + HPR) phân loại `piano_rich` / `vocal_only` / `low_pitch_confidence` → `Basic Pitch ONNX` xuất `draft.mid` và tự `exit(0)` trả `0 MB VRAM`. Rust `shared-core` tự trích xuất metadata (`min_midi_note`, `max_midi_note`, `required_keys`, `detected_bpm`, `detected_key`, `duration_ms`, `total_bars`) và gợi ý `difficulty`, `primary_skill`. Người dùng sửa nốt trên **Piano Roll**, chốt bản `Verified` (`midi_versions`), xuất `.mid` hoặc gửi đóng góp lên thư viện chung chờ `ADMIN` duyệt chốt metadata (`genre`, `difficulty`, `primary_skill`).
2. **Luyện tập thời gian thực & Chấm điểm 2 trục (Practice Engine):** Luyện tập 100% offline trên giao diện **Falling Notes (Piano Roll) + lưới ô nhịp + nhãn tên nốt** (60fps, hiển thị đầy đủ bàn phím cuộn kèm nhãn `required_keys`), âm thanh **Salamander Grand Piano `.sf3`** qua `rustysynth` + `cpal`, hỗ trợ 3 nguồn đầu vào thống nhất (**USB/BT MIDI**, **Bàn phím máy tính FL Key / Scale Lock**, **Microphone YIN đơn âm**) và 3 chế độ:
   - **`demo`:** Nghe mẫu kèm sáng phím Falling Notes để làm quen giai điệu (không chấm lỗi).
   - **`wait`:** Playhead dừng chờ bấm đúng phím để tập chậm từng nốt.
   - **`play_along`:** Chấm điểm **2 trục** — *Trục 1 (`NoteOn`)*: `perfect` (`≤ ±45 ms`), `early`/`late` (`45–110 ms`), `wrong_note`, `miss` (`> +110 ms`); *Trục 2 (`NoteOff` cho nốt `≥ 450 ms`, tính Sustain Pedal `CC64`)*: `early_release` (`hold_ratio < 0.65`), `overhold` (`> +250 ms`).
3. **Huấn luyện viên AI RAG 2 giai đoạn & Micro-Drill (Closed-Loop Coaching):**
   - **Trước khi đàn (*Pre-Practice Plan* — `BR-RAG-06`):** Khi người dùng chưa đánh thử mà bấm *"Hướng dẫn tập bài này"*, Rust `shared-core` chạy **Phân tích tĩnh cấu trúc MIDI (*Static MIDI Analysis*)** (BPM, tổng ô nhịp, quãng phím, phân tách 2 tay, cụm ô nhịp khó *Hotspot Bars*) kết hợp `onboarding_profile` + `rag_knowledge_docs` (`verified`) để đề xuất kế hoạch làm quen bài theo tham số chuẩn (`demo` → `wait` tách tay chậm → cảnh báo ô nhịp khó) kèm `MicroDrill` khởi đầu (`session_id = NULL`).
   - **Sau khi đàn (*Post-Practice Diagnosis*):** Tổng hợp `note_error_logs` + `skill_profiles` + `pgvector` (`VECTOR(768)`, `cosine ≥ 0.65`) → chẩn đoán kỹ thuật có trích dẫn `cited_doc_ids` và tự sinh `MicroDrill` 1-click (cài sẵn `start_bar..end_bar`, `target_tempo_ratio`, `hand_focus`). Có **Fallback tất định cục bộ** khi mất mạng hoặc LLM timeout (`BR-RAG-05`).
4. **Quản trị Hệ thống, Kiểm duyệt & Kiểm toán (Web Admin):** Quản lý tài khoản `USER` (`active`/`locked`), kiểm duyệt kho bài mẫu công khai (`pending_review → approved / rejected / archived`) và chốt metadata (`difficulty`, `primary_skill`, `genre`), quản trị & kiểm duyệt kho tri thức RAG (`draft → verified → deprecated`), xem Dashboard chất lượng AI (*Edit Rate*, *Abstention Rate*) và tra cứu **Admin Audit Log (`append-only`)**.

### 1.2. Phạm vi triển khai (In-Scope vs. Out-of-Scope)
- **Trong phạm vi MVP (In-Scope):**
  - Desktop App Local-First (`frontend/`: `Tauri v2` + `React 19` + `TypeScript` + `Rust` + `SQLite` offline + `Dual-Material Skeuomorphic UI`, song ngữ `VI/EN`).
  - AI Sidecar cục bộ (`backend/ai-sidecar/`: `Python 3.11` + `uv` + `HTDemucs v4` + `Basic Pitch ONNX` + `librosa` Pre-Flight Gate).
  - Backend API mỏng (`backend/api/`: `Rust Axum` + `SQLx` + `PostgreSQL 16/17` + `pgvector` + `Firebase Auth JWKS` + `Gemini API`).
  - Web Admin độc lập (`frontend-admin/`: `React 19` + `TypeScript`).
  - Bộ bài tập mẫu chuẩn `25 phím (C3–C5)` và Public Domain đã kiểm duyệt (`approved`) phục vụ kiểm thử và demo chính xác trên MIDI mini 25 phím.
- **Ngoài phạm vi MVP (Out-of-Scope — Hướng phát triển):**
  - **Không** hiển thị bản nhạc khuông cổ điển (*Standard Staff Sheet Music*), không auto-engrave raw MIDI từ AI sang Sheet nhạc và không làm nhận dạng ảnh Sheet nhạc (*OMR*).
  - **Không** xây dựng hệ thống LMS / khóa học video dạy nhạc lý hàn lâm từ con số 0.
  - **Không** làm thanh toán trực tuyến (*Billing / Subscription*), ứng dụng di động native (iOS/Android), chat thời gian thực giữa người dùng, tái tổng hợp sóng âm đa âm kiểu Melodyne DNA, chấm hợp âm đa âm qua Microphone, Guitar Tab hay plugin VST3.

---

## 2. Kiến trúc Hệ thống & Phân tầng (Hybrid Local-First)

| Thành phần | Công nghệ chính | Trách nhiệm cốt lõi |
| :--- | :--- | :--- |
| **`shared-core`** *(Rust Crate)* | Thuần Rust | MIDI Parser/Writer, **Static MIDI Analysis** (trích xuất `min/max_midi_note`, `required_keys`, Hotspot Bars, gợi ý độ khó/kỹ năng), Quantize, Key/Chord Detection, 2-Axis Grading Engine, `EditCommand` Undo/Redo, chuẩn hóa `NoteInputEvent`. |
| **`desktop-infra`** *(Rust Crate)* | `cpal`, `rustysynth`, `midir`, `sqlx` (SQLite) | Audio Realtime (`< 20 ms`, RAM `< 700 MB`, Salamander `.sf3`), 3 luồng đầu vào (MIDI / Keyboard / Mic YIN), quản lý hàng đợi 1 job `ai-sidecar`, SQLite offline & hàng đợi đồng bộ `sync_queue`. |
| **`frontend/`** *(Tauri v2 + React 19)* | React 19, TypeScript, `shadcn` (`@base-ui/react`), Framer Motion, HTML5 Canvas | Homepage (Đang luyện dở + Đề xuất 5 tham số), Piano Roll Editor, Falling Notes 60fps (hiển thị đầy đủ bàn phím + nhãn `required_keys`), AI Coach 2 giai đoạn, song ngữ `VI/EN`. |
| **`backend/ai-sidecar/`** | Python 3.11, `uv`, `HTDemucs v4`, `Basic Pitch ONNX`, `librosa` | Pha 1 cục bộ: tách stem `segment ≤ 7.8s`, Pre-Flight Gate, chuyển âm Audio-to-MIDI → `exit(0)` trả `0 MB VRAM`. |
| **`backend/api/`** | Rust `Axum`, `SQLx`, PostgreSQL + `pgvector`, Firebase JWKS, `reqwest` (Gemini) | Auth/RBAC (`USER`/`ADMIN`), Song Library & Controlled MIDI Sync, Homepage 5-Factor Recommendation, RAG Coach (`Pre-Practice` + `Post-Practice` + 4 lớp Guardrails), Admin Audit Log (`append-only`). |
| **`frontend-admin/`** | React 19, TypeScript, `shadcn` (`@base-ui/react`) | Quản trị User, Kiểm duyệt Kho bài mẫu & Metadata, Quản trị/Kiểm duyệt Kho tri thức RAG, Dashboard Telemetry & Nhật ký Kiểm toán. |

```mermaid
flowchart TB
    subgraph Client["MÁY NGƯỜI DÙNG (Desktop Local-First — Tauri v2 + Rust + React 19)"]
        UI["Frontend Desktop (React 19 + Canvas 60fps)<br/>Homepage (Đang luyện dở · Đề xuất 5 tham số) · Piano Roll · Falling Notes · AI Coach"]
        CORE["shared-core (Thuần Rust)<br/>Static MIDI Analysis · Auto Metadata (required_keys) · 2-Axis Grading · MicroDrill"]
        INFRA["desktop-infra (Rust)<br/>Pha 2: cpal + rustysynth + midir + Mic YIN (< 20ms, < 700MB RAM)<br/>SQLite Offline (local_projects, local_sessions, sync_queue)"]
        SIDECAR["backend/ai-sidecar (Python uv — Pha 1: max 1 job)<br/>HTDemucs (7.8s) -> Pre-Flight Gate -> Basic Pitch ONNX -> exit(0) (0 MB VRAM)"]
        FS[("Local Disk<br/>original.mp3/wav · stems/*.wav · soundfonts/.sf3 · SQLite")]

        UI <-->|"Tauri IPC / Channel"| CORE
        CORE --> INFRA
        INFRA --> SIDECAR
        INFRA --> FS
        SIDECAR --> FS
    end

    subgraph Server["MÁY CHỦ MỎNG (Rust Axum + PostgreSQL/pgvector)"]
        ADMIN["frontend-admin (Web React 19)<br/>Quản trị User · Duyệt bài & Metadata · Duyệt RAG · Dashboard · Audit Log"]
        API["backend/api (Rust Axum + SQLx + Firebase JWKS)<br/>Auth/RBAC · Song Sync · 5-Factor Recommender · RAG Coach (4 Guardrails) · Audit"]
        PG[("PostgreSQL 16/17 + pgvector (17 Bảng)<br/>users · onboarding_profiles · learning_path_steps · songs · midi_versions<br/>practice_sessions · note_error_logs · skill_profiles · micro_drills<br/>rag_knowledge_docs VECTOR(768) · admin_audit_logs (append-only) · ...")]
        LLM["Gemini API (text-embedding-004 · gemini-2.5-flash)<br/>Timeout 12s · Structured JSON · Offline Fallback"]

        ADMIN <-->|"HTTPS REST + JWT"| API
        API --> PG
        API <-->|"HTTPS"| LLM
    end

    INFRA <-->|"HTTPS REST + Firebase ID Token<br/>(Chỉ đồng bộ MIDI nhẹ, Metadata, Session & RAG — KHÔNG tải audio)"| API
```

---

## 3. Cơ chế Đề xuất Trang chủ & Metadata Bài hát

### 3.1. Xếp hạng Đề xuất Trang chủ theo 5 tham số (`BR-ONB-01`)
Áp dụng trên tập bài `songs` có `approval_status = 'approved'` và `is_active = true` bằng công thức trọng số tuyến tính minh bạch (*không dùng ML hộp đen khi cold-start*):
1. **Độ phù hợp trình độ (`35%`):** `songs.difficulty` đối chiếu `onboarding_profiles.level`.
2. **Độ liên quan kỹ năng yếu (`30%`):** `songs.primary_skill` đối chiếu kỹ năng có `mastery_score` thấp nhất trong `skill_profiles` (hoặc `onboarding_profiles.goal` khi chưa có phiên tập).
3. **Gu âm nhạc (`15%`):** `songs.genre` đối chiếu `onboarding_profiles.music_taste`.
4. **Độ tương thích số phím (`10%`):** `songs.required_keys` đối chiếu `onboarding_profiles.key_count` (`25 / 37 / 49 / 61 / 88`).
5. **Thời lượng & nhịp độ (`10%`):** `songs.duration_ms` và `songs.detected_bpm` đối chiếu `onboarding_profiles.daily_minutes`.

### 3.2. Nguồn quy định Metadata bài hát (2 lớp)
- **Tự động trích xuất từ MIDI (`shared-core`):** `min_midi_note`, `max_midi_note`, `required_keys` (`25/37/49/61/88`), `detected_bpm`, `detected_key`, `duration_ms`, `total_bars`, `total_notes_count`, kèm gợi ý sơ bộ `difficulty` và `primary_skill`.
- **Kiểm duyệt có người trong vòng lặp (`USER` / `ADMIN`):** `USER` đóng góp gán `genre`; `ADMIN` xác nhận/chốt cuối cùng `difficulty`, `primary_skill`, `genre` khi duyệt `approved`.

---

## 4. Tầng AI Coach RAG & 4 Lớp Chống Ảo giác

- **Embedding & Chunking:** `text-embedding-004` (`VECTOR(768)`, chỉ mục `HNSW` cosine), chunk theo cấu trúc mục lục `250–450 tokens` (overlap `10–15%`), ngôn ngữ gốc Tiếng Việt (`rag_knowledge_docs`), trả lời theo ngôn ngữ UI `VI`/`EN`.
- **2 chế độ tư vấn:**
  - *Pre-Practice (`BR-RAG-06`):* Đầu vào là kết quả **Static MIDI Analysis** + `onboarding_profile` → sinh kế hoạch làm quen bài (`demo` → `wait` tách tay chậm → lưu ý ô nhịp khó) + `MicroDrill` khởi đầu (`session_id = NULL`).
  - *Post-Practice:* Đầu vào là bảng lỗi định lượng từ `note_error_logs` + `skill_profiles` → chẩn đoán kỹ thuật + sinh `MicroDrill` sửa đúng ô nhịp yếu.
- **4 lớp Guardrails bắt buộc:**
  1. *Governance Filter:* Chỉ truy xuất `status = 'verified' AND is_active = true`.
  2. *Abstention Threshold:* `cosine < 0.65` → từ chối suy đoán tự do, trả Fallback tất định.
  3. *Schema & Bar Validator:* Ép JSON Schema, kiểm tra `1 ≤ start_bar ≤ end_bar ≤ total_bars`, `0.5 ≤ target_tempo_ratio ≤ 1.0`, mọi `cited_doc_ids` phải thuộc tập chunk vừa truy xuất.
  4. *Truth Priority (`BR-RAG-03`):* Số liệu từ `note_error_logs` / Static MIDI Analysis luôn ưu tiên hơn mô tả chung trong tài liệu.

---

## 5. Tài liệu Đặc tả Chi tiết (Single Source of Truth Map)

| Tài liệu | Nội dung chi tiết |
| :--- | :--- |
| `PRODUCT.md` | Mục tiêu, định vị Hướng 2+, phạm vi In/Out-of-Scope & tiêu chí nghiệm thu |
| `STACK.md` | Công nghệ đã chốt cho 4 phân hệ & 4 ADR (`docs/dev-logs/adr/ADR-0001..0004`) |
| `DESIGN.md` | Dual-Material Skeuomorphic UI, bảng màu WCAG AA, `Montserrat`, `lucide-react` + `morphicons` |
| `docs/business/enum.md` | Toàn bộ Enum `snake_case`, `keyboard_key_count`, `practice_mode` (`demo`/`wait`/`play_along`) |
| `docs/business/business-rules.md` | 23 quy tắc nghiệp vụ (`BR-AUTH`, `BR-ONB`, `BR-MIR`, `BR-PRAC`, `BR-RAG-01..06`, `BR-ADM`) |
| `docs/database/database-design.md` | 17 bảng PostgreSQL + `pgvector` & 3 bảng SQLite Offline |
| `docs/ai-integration/ai-integration.md` | RAG 2 giai đoạn, 4 lớp Guardrails, Fallback & Pipeline `ai-sidecar` |
| `docs/requirements/user-stories.md` | 14 User Stories (`P0`/`P1`/`P2`) kèm kịch bản Gherkin |
| `docs/research/parameter-justification.md` | Bảng căn cứ nguồn & phương pháp thực nghiệm cho mọi tham số/trọng số |
