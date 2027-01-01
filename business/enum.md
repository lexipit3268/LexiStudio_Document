---
status: draft
version: 2.0
updated: 2027-01-01
source: /product-spec (Nhóm 4) + /spec-review + Hướng 2+ chốt phạm vi
---

# Danh mục Thực thể, Trạng thái & Thông báo (Enums) — LexiStudio

> **Quy ước đặt tên:**
> - Mã vai trò (`role`): `UPPER_SNAKE_CASE` (`USER`, `ADMIN`).
> - Toàn bộ giá trị Enum trạng thái / phân loại: tiếng Anh `snake_case` chữ thường để khớp trực tiếp giữa PostgreSQL `ENUM`, Rust `serde` và TypeScript union.

---

## 1. Tài khoản & Onboarding

### `auth_provider`
| Giá trị | Ý nghĩa |
| :--- | :--- |
| `local` | Đăng ký/đăng nhập bằng Email & Mật khẩu |
| `google` | Đăng nhập bằng tài khoản Google (OAuth 2.0) |

### `user_status`
| Giá trị | Ý nghĩa | Chuyển sang |
| :--- | :--- | :--- |
| `active` | Tài khoản hoạt động bình thường | `locked` |
| `locked` | Bị `ADMIN` khóa truy cập | `active` |

### `learner_level`
| Giá trị | Ý nghĩa |
| :--- | :--- |
| `zero` | Mới làm quen (chưa biết đọc bản nhạc, cần luyện trực quan chậm với Wait Mode) |
| `basic` | Cơ bản (biết nốt / hợp âm đơn giản) |
| `intermediate` | Trung cấp (đã chơi được bài hoàn chỉnh) |

### `learner_goal`
| Giá trị | Ý nghĩa |
| :--- | :--- |
| `favorite_songs` | Chơi giải trí theo bài hát yêu thích |
| `accompaniment` | Đệm hát cơ bản & nâng cao |
| `technique_building` | Cải thiện nhịp điệu, trường độ & kỹ thuật ngón |
| `theory_improv` | Học nhạc lý thực hành & ứng tác theo Scale |
| `classical` | Luyện kỹ thuật cổ điển |

### `instrument_type`, `connection_mode` & `keyboard_key_count`
- `instrument_type`: `acoustic_piano` | `digital_piano` | `midi_controller` | `virtual_keyboard`
- `connection_mode`: `usb_midi` | `bt_midi` | `mic_yin` | `pc_keyboard`
- `keyboard_key_count` *(SMALLINT)*: `25` | `37` | `49` | `61` | `88` *(số phím của thiết bị người dùng; dùng để đối chiếu với `songs.required_keys` khi đề xuất bài)*
- `age_group`: `kid` | `student` | `adult`
- `music_taste` / `song_genre`: `pop` | `classical` | `soundtrack` | `ballad`

### `learning_path_step_status`
| Giá trị | Ý nghĩa | Chuyển sang |
| :--- | :--- | :--- |
| `upcoming` | Chặng chưa mở / kế tiếp | `current` |
| `current` | Chặng đang luyện tập hiện tại | `completed` |
| `completed` | Đã hoàn thành mục tiêu độ chính xác | *(trạng thái cuối, vẫn mở tập lại được)* |

---

## 2. Bài hát, Chuyển âm AI (MIR) & Đóng góp

### `song_approval_status` (Vòng đời bài hát)
| Giá trị | Ý nghĩa | Chuyển sang |
| :--- | :--- | :--- |
| `private` | Dự án cá nhân của `USER` | `pending_review` |
| `pending_review` | `USER` đã gửi đóng góp lên thư viện chung, chờ `ADMIN` duyệt | `approved`, `rejected`, `private` *(USER tự rút)* |
| `approved` | `ADMIN` đã duyệt, hiển thị công khai trong Kho bài mẫu | `archived` *(ẩn mềm bởi `ADMIN`)* |
| `rejected` | `ADMIN` từ chối kèm lý do; `USER` có thể sửa Piano Roll và gửi lại | `pending_review` |
| `archived` | Bài mẫu đã ẩn mềm (`is_active = false`), giữ nguyên lịch sử phiên tập cũ | `approved` |

### `transcription_job_status` (Vòng đời Job AI Sidecar)
| Giá trị | Ý nghĩa | Chuyển sang |
| :--- | :--- | :--- |
| `queued` | Đang chờ trong hàng đợi tuần tự (chỉ 1 job chạy tại 1 thời điểm) | `running`, `cancelled` |
| `running` | Đang chạy `ai-sidecar` (tách stem + Pre-Flight + chuyển âm) | `completed`, `failed`, `cancelled` |
| `completed` | Hoàn tất, đã xuất `draft.mid` và giải phóng VRAM về `0 MB` | *(trạng thái cuối)* |
| `failed` | Lỗi xử lý audio hoặc file hỏng | *(trạng thái cuối)* |
| `cancelled` | Người dùng hủy giữa chừng (đã kill tiến trình & dọn file tạm) | *(trạng thái cuối)* |

### `preflight_status` & `transcription_target`
- `preflight_status`: `piano_rich` *(đạt chuẩn đa âm)* | `vocal_only` *(không có Piano, gợi ý bóc giai điệu giọng hát)* | `low_pitch_confidence` *(toàn trống/tiếng nói, cảnh báo độ tin cậy thấp)*
- `transcription_target`: `piano_full` *(2 tay đa âm)* | `vocal_melody` *(đơn âm tay phải)* | `easy_piano` *(lọc nốt ngắn < 120ms)*
- `song_difficulty`: `beginner` | `intermediate` | `advanced`

---

## 3. Luyện tập & Chấm điểm 2 trục

### `practice_mode`, `input_source`, `hand_focus`
- `practice_mode`: `demo` *(nghe mẫu kèm sáng phím Falling Notes để làm quen bài)* | `wait` *(chờ bấm đúng từng nốt)* | `play_along` *(chạy theo nhịp & chấm điểm 2 trục)*
- `input_source`: `midi` | `keyboard_fl` | `keyboard_scale` | `mic`
- `hand_focus`: `both` | `right` | `left`

### `note_error_type` (Chấm điểm 2 trục: Onset + Hold Duration)
| Giá trị | Trục chấm | Ý nghĩa |
| :--- | :--- | :--- |
| `perfect` | Trục 1 (`NoteOn`) | Đúng phím, `|Δonset| ≤ 45 ms` |
| `early` | Trục 1 (`NoteOn`) | Đúng phím, bấm sớm `-110 ms ≤ Δonset < -45 ms` |
| `late` | Trục 1 (`NoteOn`) | Đúng phím, bấm trễ `+45 ms < Δonset ≤ +110 ms` |
| `wrong_note` | Trục 1 (`NoteOn`) | Bấm sai phím không có trong bản nhạc tại thời điểm đó |
| `miss` | Trục 1 (`NoteOn`) | Bỏ sót nốt (`Δonset > +110 ms`) |
| `early_release` | Trục 2 (`NoteOff`) | Nhả nốt dài (`≥ 450 ms`) quá sớm (`hold_ratio < 0.65`, không đạp pedal) |
| `overhold` | Trục 2 (`NoteOff`) | Giữ nốt dài quá lâu (`release_offset_ms > +250 ms`) lấn sang nốt sau |

---

## 4. Kho tri thức RAG & Phản hồi Coach

### `rag_doc_status` (Vòng đời tài liệu nhạc lý)
| Giá trị | Ý nghĩa | Chuyển sang |
| :--- | :--- | :--- |
| `draft` | Mới tải lên / đang biên tập chunk, chưa được truy vấn | `verified` |
| `verified` | Đã kiểm duyệt (`is_verified = true`), được phép truy xuất `pgvector` | `deprecated` |
| `deprecated` | Đã ngừng dùng (`is_active = false`), giữ tham chiếu cho lịch sử cũ | `verified` |

### `rag_topic` & `drill_feedback`
- `rag_topic`: `rhythm` | `fingering` | `chord_transition` | `voicing`
- `drill_feedback`: `none` | `helpful` | `flagged_invalid`

### `admin_audit_action` (Nhật ký hoạt động quản trị — Append-only)
| Giá trị | Ý nghĩa |
| :--- | :--- |
| `user_locked` / `user_unlocked` | Khóa hoặc mở khóa tài khoản `USER` |
| `song_created` / `song_updated` | Tạo mới bài mẫu *Public Domain* hoặc chỉnh sửa metadata (độ khó, BPM, giọng) trên Kho bài mẫu |
| `song_approved` / `song_rejected` / `song_archived` / `song_restored` | Duyệt, từ chối, ẩn mềm hoặc khôi phục bài mẫu trong kho chung |
| `rag_doc_created` / `rag_doc_verified` / `rag_doc_deprecated` | Thêm mới, kiểm duyệt hoặc ngừng dùng tài liệu nhạc lý RAG |
| `flagged_drill_resolved` | Xử lý cờ báo gợi ý AI Coach sai từ người dùng |
| `system_config_updated` | Thay đổi tham số cấu hình hệ thống (ngưỡng RAG, giới hạn, tham số Admin) |

---

## 5. Bảng Loại Thông báo (Notification Events)

| Mã sự kiện | Đối tượng nhận | Kênh hiển thị | Nội dung kích hoạt |
| :--- | :---: | :--- | :--- |
| `transcription_completed` | `USER` | Toast (Desktop) | AI Sidecar chuyển âm xong và đã trả VRAM về `0 MB` |
| `transcription_failed` | `USER` | Toast (Desktop) | File audio lỗi hoặc tiến trình chuyển âm thất bại |
| `preflight_warning` | `USER` | Banner + Toast | Pre-Flight Gate phát hiện `vocal_only` hoặc `low_pitch_confidence` |
| `contribution_reviewed` | `USER` | Toast / Badge | `ADMIN` duyệt (`approved`) hoặc từ chối (`rejected`) bài đóng góp |
| `daily_practice_reminder` | `USER` | Thông báo Desktop | Nhắc giờ luyện tập hằng ngày theo khung giờ đã chọn ở Onboarding |
| `micro_drill_ready` | `USER` | Toast (Desktop) | AI Coach đã sinh Micro-Drill mới sau buổi tập |
| `sync_status` | `USER` | Toast + TopDeck | Báo lỗi mất mạng khi đồng bộ MIDI (`sync_failed`) hoặc đồng bộ xong |
| `input_device_alert` | `USER` | Toast (Desktop) | Cáp USB/BT MIDI bị ngắt kết nối đột ngột hoặc chưa cấp quyền Micro |
| `admin_review_needed` | `ADMIN` | Badge (Web Admin) | Có bài đóng góp `pending_review` mới hoặc Micro-Drill bị gắn cờ `flagged_invalid` |
