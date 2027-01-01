---
status: draft
version: 2.0
updated: 2027-01-01
source: /system-design (Phần 4) + /spec-review + Hướng 2+ chốt phạm vi
---

# Thiết kế Cơ sở Dữ liệu (Database Design) — LexiStudio

> **Hệ quản trị:** PostgreSQL 16/17 + `pgvector` (`VECTOR(768)`) trên Server · SQLite qua `sqlx` trên Desktop Offline (`ADR-0003`).
> **Quy ước chung:**
> - Khóa chính: **`UUID` (v4/v7)** trên toàn bộ bảng để tạo bản ghi offline trên SQLite rồi đồng bộ lên PostgreSQL không bị đụng ID.
> - Múi giờ: Toàn bộ cột `TIMESTAMPTZ` lưu theo chuẩn **UTC**; riêng `onboarding_profiles.reminder_time` (`TIME`) hiểu theo giờ địa phương trên máy người dùng (Desktop OS scheduler).
> - Migration: Chỉ chạy qua **`sqlx migrate`** (tách `migrations/postgres/` và `migrations/sqlite/`); không sửa schema trực tiếp trên DB chạy thật (chi tiết tại `docs/architecture/deployment.md`).
> - Tên Enum & giá trị khớp 100% `docs/business/enum.md`.

---

## 1. Sơ đồ Quan hệ Thực thể — PostgreSQL Server (`erDiagram`)

```mermaid
erDiagram
    users ||--o{ refresh_tokens : "owns"
    users ||--o{ notifications : "receives"
    users ||--o| onboarding_profiles : "has"
    users ||--o{ learning_path_steps : "follows"
    users ||--o{ songs : "owns"
    users ||--o{ user_bookmarks : "pins"
    users ||--o{ transcription_jobs : "runs"
    users ||--o{ practice_sessions : "plays"
    users ||--o{ skill_profiles : "builds"
    users ||--o{ micro_drills : "receives"
    users ||--o{ rag_knowledge_docs : "manages"
    users ||--o{ admin_audit_logs : "performs"
    users ||--o{ ai_telemetry_logs : "emits"
    users ||--o{ system_configs : "updates"

    songs ||--|{ midi_versions : "versions"
    songs ||--o{ user_bookmarks : "bookmarked_by"
    songs ||--o{ transcription_jobs : "transcribed_by"
    songs ||--o{ learning_path_steps : "assigned_in"
    songs ||--o{ practice_sessions : "practiced_in"
    songs ||--o{ micro_drills : "drilled_on"

    midi_versions ||--o{ practice_sessions : "graded_against"
    practice_sessions ||--o{ note_error_logs : "records"
    practice_sessions ||--o{ micro_drills : "triggers"
    rag_knowledge_docs ||--o{ rag_knowledge_docs : "parent_child"
```

---

## 2. Từ điển Dữ liệu — PostgreSQL Server (17 Bảng)

### 2.1. Module `auth`

#### `users`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh người dùng |
| `email` | `VARCHAR(255)` | UNIQUE, NOT NULL | Email duy nhất (lowercase, `BR-AUTH-01`) |
| `firebase_uid` | `VARCHAR(128)` | UNIQUE, NULL | UID từ Firebase Auth (dành cho `USER`) |
| `password_hash` | `TEXT` | NULL | Argon2id hash (chỉ dùng cho `ADMIN` seed) |
| `full_name` | `VARCHAR(120)` | NOT NULL | Tên hiển thị |
| `role` | `ENUM` | NOT NULL | `USER` \| `ADMIN` |
| `auth_provider` | `ENUM` | NOT NULL | `local` \| `google` |
| `status` | `ENUM` | NOT NULL | `active` \| `locked` |
| `preferred_lang` | `VARCHAR(5)` | DEFAULT `'vi'` | Ngôn ngữ UI (`vi` \| `en`) |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm tạo / cập nhật |

#### `refresh_tokens`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh token |
| `user_id` | `UUID` | FK → `users.id` | Chủ sở hữu token (`ADMIN` Web session) |
| `token_hash` | `VARCHAR(128)` | UNIQUE, NOT NULL | Hash SHA-256 của Refresh Token |
| `device_name` | `VARCHAR(120)` | NULL | Tên trình duyệt / thiết bị |
| `expires_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm hết hạn |
| `is_revoked` | `BOOLEAN` | DEFAULT `false` | Thu hồi khi đăng xuất hoặc khóa tài khoản |

---

### 2.2. Module `onboarding`

#### `onboarding_profiles`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh hồ sơ khảo sát |
| `user_id` | `UUID` | UNIQUE, FK → `users.id` | 1–1 với `USER` |
| `level` | `ENUM` | NOT NULL | `zero` \| `basic` \| `intermediate` |
| `goal` | `ENUM` | NOT NULL | `favorite_songs` \| `accompaniment` \| `technique_building` \| `theory_improv` \| `classical` |
| `instrument_type` | `ENUM` | NOT NULL | `acoustic_piano` \| `digital_piano` \| `midi_controller` \| `virtual_keyboard` |
| `key_count` | `SMALLINT` | NOT NULL, DEFAULT `61` | Số phím thiết bị (`25` \| `37` \| `49` \| `61` \| `88`), dùng đối chiếu `songs.required_keys` |
| `connection_mode` | `ENUM` | NOT NULL | `usb_midi` \| `bt_midi` \| `mic_yin` \| `pc_keyboard` |
| `daily_minutes` | `SMALLINT` | NOT NULL | `15` \| `30` \| `45` |
| `reminder_time` | `TIME` | NULL | Khung giờ nhắc tập hằng ngày |
| `age_group` | `ENUM` | NOT NULL | `kid` \| `student` \| `adult` |
| `music_taste` | `ENUM` | NOT NULL | `pop` \| `classical` \| `soundtrack` \| `ballad` |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | Lần thiết lập gần nhất |

#### `learning_path_steps`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh chặng lộ trình |
| `user_id` | `UUID` | FK → `users.id` | Người học sở hữu |
| `song_id` | `UUID` | FK → `songs.id` | Chỉ trỏ bài `approval_status = 'approved'` (`BR-ONB-01`) |
| `step_number` | `SMALLINT` | NOT NULL | Thứ tự chặng (`1, 2, 3...`) |
| `focus_skill` | `ENUM` | NOT NULL | `rhythm` \| `fingering` \| `chord_transition` \| `voicing` |
| `target_tempo_pct` | `SMALLINT` | NOT NULL | Mục tiêu tốc độ (`50..100`) |
| `status` | `ENUM` | NOT NULL | `upcoming` \| `current` \| `completed` |
| `completed_at` | `TIMESTAMPTZ` | NULL | Thời điểm đạt `≥ 75%` (`BR-ONB-03`) |

---

### 2.3. Module `songs`

#### `songs`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh bài hát |
| `owner_id` | `UUID` | FK → `users.id` | Chủ sở hữu dự án |
| `title` | `VARCHAR(200)` | NOT NULL | Tên bài hát |
| `artist` | `VARCHAR(160)` | NOT NULL | Tác giả / Nguồn |
| `source_type` | `VARCHAR(32)` | NOT NULL | `user_import` \| `public_domain` |
| `approval_status` | `ENUM` | NOT NULL | `private` \| `pending_review` \| `approved` \| `rejected` \| `archived` |
| `submitted_version_id` | `UUID` | FK → `midi_versions.id`, NULL | Snapshot `MidiVersion` đóng băng lúc gửi duyệt (`BR-MIR-07`) |
| `rejection_reason` | `TEXT` | NULL | Lý do từ chối từ `ADMIN` |
| `difficulty` | `ENUM` | NOT NULL | `beginner` \| `intermediate` \| `advanced` *(Rust gợi ý từ MIDI, Admin chốt khi duyệt)* |
| `genre` | `ENUM` | NULL | `pop` \| `classical` \| `soundtrack` \| `ballad` *(User/Admin gán, dùng chấm điểm đề xuất)* |
| `primary_skill` | `ENUM` | NULL | `rhythm` \| `fingering` \| `chord_transition` \| `voicing` *(Rust gợi ý từ MIDI, Admin chốt)* |
| `min_midi_note` | `SMALLINT` | NULL | Nốt MIDI thấp nhất (`0..127`), tự trích xuất từ MIDI |
| `max_midi_note` | `SMALLINT` | NULL | Nốt MIDI cao nhất (`0..127`), tự trích xuất từ MIDI |
| `required_keys` | `SMALLINT` | NULL | Ngưỡng số phím khuyến nghị (`25` \| `37` \| `49` \| `61` \| `88`) quy đổi từ `max - min + 1` |
| `detected_bpm` | `REAL` | NOT NULL | Nhịp BPM (`40..220`) |
| `detected_key` | `VARCHAR(24)` | NOT NULL | Giọng/Tone (ví dụ `D Major`, `A Minor`) |
| `duration_ms` | `INT` | NOT NULL | Thời lượng bài (tối đa `900000` ms = 15p) |
| `is_rubato` | `BOOLEAN` | DEFAULT `false` | Đánh dấu bài nhịp tự do |
| `downbeat_offset_ms` | `INT` | DEFAULT `0` | Độ lệch phách đầu tiên |
| `is_active` | `BOOLEAN` | DEFAULT `true` | Cờ ẩn mềm (`BR-ADM-01`) |
| `synced_at` / `created_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm đồng bộ / tạo |

#### `midi_versions`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh phiên bản MIDI |
| `song_id` | `UUID` | FK → `songs.id` | Bài hát sở hữu |
| `version_number` | `INT` | NOT NULL | Số phiên bản tăng dần (`1 = AI Draft`, `2+ = Verified`) |
| `label` | `VARCHAR(120)` | NOT NULL | Nhãn phiên bản |
| `midi_payload` | `JSONB` | NOT NULL | Danh sách nốt, hợp âm & Tempo Map nhẹ (không chứa audio) |
| `total_bars` | `INT` | NOT NULL, `CHECK (total_bars >= 1)` | Tổng số ô nhịp của bản MIDI (dùng cho Rule Validator `BR-RAG-02`) |
| `total_notes_count` | `INT` | NOT NULL, `CHECK (total_notes_count >= 0)` | Tổng số nốt của phiên bản |
| `manual_edited_notes_count` | `INT` | DEFAULT `0` | Tổng số nốt đã sửa tay |
| `edit_rate_pct` | `REAL` | DEFAULT `0` | Tỷ lệ chỉnh sửa Active Learning (`manual_edited / max(total_notes, 1) * 100`) |
| `false_positive_edits` | `INT` | DEFAULT `0` | Số nốt nhiễu đã lọc |
| `octave_error_edits` | `INT` | DEFAULT `0` | Số nốt lệch quãng tám đã sửa |
| `timing_jitter_edits` | `INT` | DEFAULT `0` | Số nốt chỉnh nhịp/Quantize |
| `is_verified` | `BOOLEAN` | DEFAULT `false` | Đã chốt `Verified` bởi `USER` |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm tạo |

#### `user_bookmarks` & `transcription_jobs`
- **`user_bookmarks`:** `id` (PK), `user_id` (FK), `song_id` (FK), `created_at` — `UNIQUE(user_id, song_id)`.
- **`transcription_jobs`:** `id` (PK), `song_id` (FK), `user_id` (FK), `stem_model` (`VARCHAR`), `midi_model` (`VARCHAR`), `preflight_status` (`piano_rich` \| `vocal_only` \| `low_pitch_confidence`), `transcription_target` (`piano_full` \| `vocal_melody` \| `easy_piano`), `status` (`queued` \| `running` \| `completed` \| `failed` \| `cancelled`), `processing_ms` (`INT`), `peak_vram_mb` (`REAL`), `created_at`.

---

### 2.4. Module `practice`

#### `practice_sessions`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh phiên tập |
| `user_id` | `UUID` | FK → `users.id` | Người tập |
| `song_id` | `UUID` | FK → `songs.id` | Bài đã tập |
| `midi_version_id` | `UUID` | FK → `midi_versions.id` | Phiên bản MIDI dùng để chấm |
| `mode` | `ENUM` | NOT NULL | `wait` \| `play_along` *(chế độ `demo` chỉ nghe mẫu, không lưu phiên chấm điểm)* |
| `input_source` | `ENUM` | NOT NULL | `midi` \| `keyboard_fl` \| `keyboard_scale` \| `mic` |
| `tempo_ratio` | `REAL` | NOT NULL | Tỷ lệ tốc độ thực tế |
| `accuracy_score` | `REAL` | NOT NULL | Điểm chính xác (`0..100`) |
| `avg_timing_offset_ms` | `REAL` | NOT NULL | Độ lệch nhịp trung bình (ms) |
| `perfect_count` / `early_late_count` / `early_release_count` / `overhold_count` / `miss_count` | `INT` | NOT NULL | Đếm lỗi 2 trục (`Onset` + `Hold Duration`) |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm hoàn tất phiên |

#### `note_error_logs` & `skill_profiles`
- **`note_error_logs`:** `id` (PK), `session_id` (FK → `practice_sessions.id`), `bar_number` (`INT`), `expected_pitch` (`SMALLINT`), `played_pitch` (`SMALLINT`, NULL), `timing_offset_ms` (`REAL`), `expected_duration_ms` (`INT`, NULL), `actual_hold_ms` (`INT`, NULL), `release_offset_ms` (`REAL`, NULL), `error_type` (`perfect` \| `early` \| `late` \| `wrong_note` \| `miss` \| `early_release` \| `overhold`). *Index:* `(session_id, bar_number)`.
- **`skill_profiles`:** `id` (PK), `user_id` (FK), `skill_topic` (`rhythm` \| `fingering` \| `chord_transition` \| `voicing`), `mastery_score` (`REAL`), `sample_count` (`INT`), `updated_at` — `UNIQUE(user_id, skill_topic)`.

---

### 2.5. Module `rag_coach`

#### `rag_knowledge_docs`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh chunk tài liệu |
| `uploaded_by` / `reviewer_id` | `UUID` | FK → `users.id` | Admin tải lên / kiểm duyệt |
| `parent_chunk_id` | `UUID` | FK → `rag_knowledge_docs.id`, NULL | Phục vụ Parent-Child Retrieval |
| `title` | `VARCHAR(200)` | NOT NULL | Tiêu đề mục nhạc lý |
| `topic` | `ENUM` | NOT NULL | `rhythm` \| `fingering` \| `chord_transition` \| `voicing` |
| `level` | `ENUM` | NOT NULL | `beginner` \| `intermediate` \| `advanced` |
| `source_name` | `VARCHAR(200)` | NOT NULL | Nguồn trích dẫn học thuật |
| `version` | `VARCHAR(32)` | NOT NULL | Phiên bản tài liệu |
| `content_chunk` | `TEXT` | NOT NULL | Nội dung gốc Tiếng Việt (`250–450 tokens`) |
| `embedding_vec` | `VECTOR(768)` | NOT NULL | Vector nhúng từ `text-embedding-004` (`HNSW` cosine index) |
| `status` | `ENUM` | NOT NULL | `draft` \| `verified` \| `deprecated` |
| `is_verified` / `is_active` | `BOOLEAN` | NOT NULL | Cờ lọc cứng trước khi tìm kiếm (`BR-RAG-01`); ràng buộc `CHECK ((status = 'verified') = (is_verified AND is_active))` chống lệch trạng thái |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm tạo |

#### `micro_drills`
- `id` (PK), `user_id` (FK), `session_id` (FK → `practice_sessions.id`, NULL — `NULL` nếu sinh từ giai đoạn *Pre-Practice* trước khi đánh thử), `song_id` (FK), `start_bar` (`INT`), `end_bar` (`INT`, `CHECK (start_bar >= 1 AND end_bar >= start_bar)`), `target_tempo_ratio` (`REAL`, `CHECK (target_tempo_ratio BETWEEN 0.5 AND 1.0)`), `hand_focus` (`both` \| `right` \| `left`), `rag_diagnosis` (`TEXT`), `cited_doc_ids` (`JSONB`), `abstention_fallback` (`BOOLEAN`), `drill_feedback` (`none` \| `helpful` \| `flagged_invalid`), `resolved_by` (`UUID`, FK → `users.id`, NULL), `resolved_at` (`TIMESTAMPTZ`, NULL), `resolution_note` (`TEXT`, NULL), `is_completed` (`BOOLEAN`), `created_at`.

---

### 2.6. Module `admin_audit`

#### `admin_audit_logs` *(Append-only — cấm `UPDATE` / `DELETE`)*
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh log |
| `admin_id` | `UUID` | FK → `users.id` | Quản trị viên thực hiện |
| `action` | `ENUM` | NOT NULL | Giá trị trong `admin_audit_action` (`enum.md`) |
| `target_type` | `VARCHAR(48)` | NOT NULL | `user` \| `song` \| `rag_doc` \| `micro_drill` \| `system_config` |
| `target_id` | `UUID` | NULL | ID đối tượng bị tác động |
| `before_state` / `after_state` | `JSONB` | NULL | Ảnh chụp dữ liệu trước và sau thay đổi |
| `reason` | `TEXT` | NULL | Lý do thao tác |
| `ip_address` | `VARCHAR(64)` | NULL | Địa chỉ IP thực hiện |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm ghi nhận |

#### `ai_telemetry_logs`
- `id` (PK), `user_id` (FK), `song_id` (FK, NULL), `pipeline_stage` (`VARCHAR`, ví dụ `transcription` \| `rag_pre_practice` \| `rag_diagnose` \| `rag_chat`), `model_name` (`VARCHAR`), `duration_ms` (`INT`), `edit_rate_pct` (`REAL`, NULL), `is_abstained` (`BOOLEAN`, DEFAULT `false`), `created_at`.

#### `system_configs`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `key` | `VARCHAR(80)` | PK | Khóa cấu hình (ví dụ `rag_cosine_threshold`, `rag_timeout_ms`, `max_audio_size_mb`) |
| `value_json` | `JSONB` | NOT NULL | Giá trị cấu hình hiện hành |
| `description` | `TEXT` | NOT NULL | Mô tả tham số |
| `updated_by` | `UUID` | FK → `users.id`, NULL | `ADMIN` cập nhật gần nhất |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm cập nhật |

#### `notifications`
| Cột | Kiểu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | PK | Định danh thông báo server-side |
| `user_id` | `UUID` | FK → `users.id` (`ON DELETE CASCADE`) | Người nhận (`USER` cho `contribution_reviewed`, `ADMIN` cho `admin_review_needed`) |
| `event_type` | `VARCHAR(48)` | NOT NULL | Giá trị khớp Bảng Thông báo trong `enum.md` |
| `title` | `VARCHAR(200)` | NOT NULL | Tiêu đề ngắn |
| `body` | `TEXT` | NOT NULL | Nội dung tóm tắt |
| `payload_json` | `JSONB` | NULL | Tham chiếu (`song_id`, `drill_id`, `rejection_reason`...) |
| `is_read` | `BOOLEAN` | DEFAULT `false` | Trạng thái đã đọc |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | Thời điểm tạo |

---

## 3. Quy tắc Khóa ngoại (`ON DELETE`) & Chỉ mục Chính (Indexes)

### 3.1. Hành vi Khóa ngoại khi xóa dự án `private` (`BR-ADM-01`)
- `practice_sessions.song_id` → **`ON DELETE RESTRICT`**: Nếu dự án `private` đã phát sinh bất kỳ phiên tập nào, PostgreSQL chặn xóa cứng (API trả `409 Conflict` và hướng dẫn ẩn mềm `is_active = false`).
- `midi_versions.song_id`, `user_bookmarks.song_id`, `transcription_jobs.song_id` → **`ON DELETE CASCADE`**: Cho phép xóa sạch dự án `private` chưa từng luyện tập.
- `ai_telemetry_logs.song_id` → **`ON DELETE SET NULL`**: Giữ nguyên số liệu thống kê AI ngay cả khi bài `private` bị xóa.
- `note_error_logs.session_id` → **`ON DELETE CASCADE`**; `admin_audit_logs` → **`ON DELETE RESTRICT`** trên `admin_id` (bảo toàn lịch sử kiểm toán).

### 3.2. Chỉ mục Chính (PostgreSQL Indexes)
| Bảng | Chỉ mục | Mục đích truy vấn |
| :--- | :--- | :--- |
| `songs` | `(owner_id, approval_status, is_active)` | Lọc dự án cá nhân & Kho bài mẫu `approved` |
| `midi_versions` | `UNIQUE (song_id, version_number)` | Chống trùng số phiên bản & tra cứu nhanh lịch sử |
| `practice_sessions` | `(user_id, created_at DESC)` | Lịch sử phiên tập gần nhất & tiến độ |
| `note_error_logs` | `(session_id, bar_number)` | Dựng Bản đồ lỗi theo ô nhịp & RAG Truth Priority |
| `learning_path_steps` | `UNIQUE (user_id, step_number)` | Hiển thị lộ trình học theo thứ tự chặng |
| `rag_knowledge_docs` | `HNSW (embedding_vec vector_cosine_ops)` + `(status, is_active, topic)` | Hybrid Search `pgvector` tốc độ cao |
| `micro_drills` | `(drill_feedback, resolved_at)` | Hàng đợi cờ báo sai `flagged_invalid` cho Admin |
| `notifications` | `(user_id, is_read, created_at DESC)` | Đếm badge chưa đọc & danh sách thông báo |
| `admin_audit_logs` | `(created_at DESC, action)` | Lọc & tra cứu Nhật ký kiểm toán quản trị |

---

## 4. Bộ đệm Cục bộ — SQLite Desktop (`local_engine`)

3 bảng gọn giúp Desktop App chạy 100% offline (`BR-PRAC-04`, `BR-MIR-05`):
1. **`local_projects`:** `song_id` (UUID PK), `local_audio_path` (đường dẫn `.mp3`/`.wav` cục bộ — không bao giờ sync lên server), `local_stems_dir`, `latest_midi_json`, `dirty` (`BOOLEAN`), `updated_at`.
2. **`local_sessions`:** Lưu bản sao nguyên tử `PracticeSession + NoteErrorLog` (UUID trùng server) ngay khi kết thúc phiên tập.
3. **`sync_queue`:** `id` (UUID PK), `entity_type` (`song` \| `midi_version` \| `practice_session` \| `onboarding`), `entity_id` (UUID), `payload_json` (`TEXT`), `retry_count` (`INT`), `last_error` (`TEXT`), `created_at`.
