---
status: draft
version: 2.0
updated: 2027-01-01
source: /product-spec (Nhóm 5) + /spec-review + Hướng 2+ chốt phạm vi
---

# Quy tắc Nghiệp vụ (Business Rules) — LexiStudio

> Tên trạng thái và vai trò trong tài liệu này khớp 100% với `docs/business/enum.md` và `docs/architecture/rbac-matrix.md`.

---

## 1. Tài khoản, Phân quyền & Onboarding (`BR-AUTH`, `BR-ONB`)

- **BR-AUTH-01 (Đăng ký & Google OAuth):** Email tài khoản `USER` là duy nhất (không phân biệt hoa/thường). `USER` có thể đăng ký bằng Email/Mật khẩu (`auth_provider = local`) hoặc đăng nhập bằng **Google OAuth (`auth_provider = google`)**; nếu email Google trùng tài khoản `local` đã có thì liên kết an toàn vào cùng tài khoản đó. Không cho phép đăng ký hoặc đăng nhập Google vào vai trò `ADMIN`.
- **BR-AUTH-02 (Khóa tài khoản & Hệ quả dữ liệu):** Tài khoản có trạng thái `locked` bị thu hồi token ngay và bị chặn toàn bộ đăng nhập, đồng bộ và gọi AI Coach online. Các bài mẫu đã `approved` mà user đó từng đóng góp **được giữ nguyên** trong kho chung để tránh hỏng lịch sử của người học khác; các bài đang `pending_review` tự động chuyển về `private`.
- **BR-AUTH-03:** Không được phép khóa hoặc xóa tài khoản `ADMIN` cuối cùng đang ở trạng thái `active`.
- **BR-ONB-01 (Khởi tạo Hồ sơ & Đề xuất Trang chủ theo 5 tham số):** Khi `USER` hoàn tất 5 bước Onboarding (gồm cả `key_count` thiết bị `25/37/49/61/88`), hệ thống đồng bộ ngay `input_source` mặc định theo `connection_mode`, khởi tạo `SkillProfile` ban đầu theo `learner_level` và tạo danh sách gợi ý (`LearningPathStep` + đề xuất Trang chủ) từ kho bài `approved` dựa trên hệ chấm điểm trọng số minh bạch gồm **5 tham số**: *(1) Độ phù hợp trình độ (`difficulty` vs `level` — 35%)*, *(2) Độ liên quan kỹ năng yếu (`primary_skill` vs `skill_profiles.mastery_score` hoặc `goal` khi chưa có lịch sử — 30%)*, *(3) Gu âm nhạc (`genre` vs `music_taste` — 15%)*, *(4) Độ tương thích số phím (`required_keys` vs `key_count` — 10%)*, và *(5) Thời lượng/nhịp độ (`duration_ms`, `detected_bpm` vs `daily_minutes` — 10%)*.
- **BR-ONB-02 (Không gian luyện tập độc lập — không khóa cứng):** `USER` có thể bỏ qua hoặc thiết lập lại Onboarding bất cứ lúc nào mà không làm mất lịch sử phiên tập trước đó. Lộ trình gợi ý mang tính định hướng (không khóa cứng quyền mở bài); mỗi bài hát là một không gian luyện tập độc lập (*Practice Workspace*) và `USER` có thể duy trì **nhiều bài luyện dở song song** cùng danh sách `MicroDrill` riêng của từng bài.
- **BR-ONB-03 (Điều kiện hoàn thành chặng gợi ý):** Một `LearningPathStep` chuyển từ `current → completed` (và đánh dấu chặng kế tiếp `upcoming → current`) khi `USER` hoàn tất bài tập ở chế độ `wait` hoặc `play_along` đạt **tổng độ chính xác `≥ 75%`** (với `wait`: tính tỷ lệ bấm đúng phím ngay lần đầu; với `play_along`: đạt `accuracy_score ≥ 75%` ở tốc độ `≥ target_tempo_pct`). Chế độ `demo` chỉ phục vụ nghe mẫu, không tính hoàn thành chặng.

---

## 2. Nhập Audio, Pre-Flight Gate & Biên tập MIDI (`BR-MIR`)

- **BR-MIR-01 (Giới hạn & Miền âm thanh đầu vào):** File audio nhập hỗ trợ `.mp3`, `.wav`, `.ogg`, `.flac`; dung lượng tối đa **50 MB** và thời lượng tối đa **15 phút** (file vượt ngưỡng bị từ chối ngay trước khi khởi chạy AI Sidecar).
  - *Miền đầu vào hỗ trợ tốt:* Bản thu Piano/Keyboard độc tấu, bản nhạc nhiều nhạc cụ (Pop/Ballad/Acoustic) có phần đệm hòa âm hoặc giọng hát rõ, và bản thu chỉ có giọng hát (Acapella/Vocal — chuyển sang chế độ đơn âm).
  - *Miền ngoài phạm vi (cảnh báo, không cam kết độ chính xác):* File chỉ có tiếng nói chuyện (podcast/thoại), tạp âm môi trường, chỉ có bộ gõ/trống không cao độ, hoặc bản thu live rè/méo tiếng (clipping), vang quá dày (reverb nặng) hay nhạc dày đặc chồng chéo tần số.
- **BR-MIR-02 (Hàng đợi tuần tự chống tràn VRAM):** Tại một thời điểm trên máy người dùng chỉ chạy tối đa **1 tiến trình `ai-sidecar` (`running`)**; các yêu cầu thêm vào phải xếp hàng (`queued`). Sau khi chuyển sang `completed`, `failed` hoặc `cancelled`, tiến trình AI phải thoát ngay để giải phóng VRAM về `0 MB`.
- **BR-MIR-03 (Hủy giữa chừng):** Nếu `USER` hủy job ở trạng thái `queued` hoặc `running`, hệ thống phải dừng (kill) tiến trình con, xóa toàn bộ file stem tạm và chuyển trạng thái job sang `cancelled`.
- **BR-MIR-04 (Audio Pre-Flight Gate & Lọc nhiễu 4 lớp Pha 1):** Trước khi tách stem, file audio được chuẩn hóa tần số lấy mẫu (`44.1 kHz` cho tách stem, `22.05 kHz` mono cho nhận dạng nốt) và biên độ. Sau khi tách stem bằng `HTDemucs v4`, hệ thống bắt buộc kiểm định năng lượng RMS & tỷ lệ hài âm/gõ (*HPR*):
  - Nếu `preflight_status = vocal_only`: cảnh báo không có đệm Piano và đề xuất chuyển `transcription_target = vocal_melody` (đơn âm tay phải).
  - Nếu `preflight_status = low_pitch_confidence`: hiển thị cảnh báo độ tin cậy thấp trước khi cho người dùng quyết định tiếp tục hay hủy.
  - Sau khi `Basic Pitch ONNX` suy luận với ngưỡng `onset_threshold` / `frame_threshold` để giảm nốt ma (*ghost notes*), hệ thống hỗ trợ lọc nốt rác siêu ngắn (`< 120 ms` ở *Easy Filter*), lượng tử hóa (*Quantize*) và cho phép người dùng xóa/sửa tay trực tiếp trên Piano Roll (*Human-in-the-Loop*).
- **BR-MIR-05 (Bảo toàn Local-First):** File audio gốc và các file stem `.wav` chỉ lưu cục bộ trên máy người dùng, tuyệt đối không tải lên máy chủ khi đồng bộ dự án.
- **BR-MIR-06 (Lịch sử phiên bản & Active Learning):** Mỗi lần `USER` chốt bản `Verified` trên Piano Roll sẽ tạo một bản ghi `MidiVersion` mới (không ghi đè bản `v1 AI Draft`) và tự động tính thống kê chênh lệch (*false positive*, *octave error*, *timing jitter*, *edit_rate_pct*).
- **BR-MIR-07 (Luồng đóng góp, Metadata 2 lớp, Snapshot & Rút bài):**
  - Metadata kỹ thuật của bài hát áp dụng mô hình **Tự động trích xuất + Kiểm duyệt có người trong vòng lặp**: Rust `shared-core` tự tính từ MIDI các thông số xác định (`min_midi_note`, `max_midi_note`, `required_keys`, `detected_bpm`, `detected_key`, `duration_ms`, `total_bars`, `total_notes_count`) và gợi ý sơ bộ `difficulty`, `primary_skill`; `USER` đóng góp chọn `genre` và `ADMIN` xác nhận/chốt cuối cùng `difficulty`, `primary_skill`, `genre` khi duyệt `approved`.
  - Chỉ dự án có ít nhất một `MidiVersion` đã chốt `is_verified = true` mới được gửi đóng góp (`private → pending_review`). Hệ thống đóng băng đúng snapshot `MidiVersion` tại thời điểm gửi; nếu `USER` tiếp tục sửa trên Piano Roll thì thay đổi chỉ lưu ở bản `private` cục bộ, không làm thay đổi bản công khai.
  - Khi bài đang ở `pending_review` và `ADMIN` chưa xử lý, `USER` được phép tự rút bài về `private` (`pending_review → private`).
  - Nếu bị `ADMIN` từ chối (`rejected`), `USER` được phép chỉnh sửa lại trên Piano Roll, chốt bản `Verified` mới và gửi duyệt lại (`rejected → pending_review`).

### Vòng đời Bài hát (`song_approval_status`)
```mermaid
stateDiagram-v2
    [*] --> private : USER tạo dự án
    private --> pending_review : USER gửi snapshot Verified
    pending_review --> private : USER tự rút trước khi duyệt
    pending_review --> approved : ADMIN duyệt
    pending_review --> rejected : ADMIN từ chối
    rejected --> pending_review : USER sửa và gửi lại
    approved --> archived : ADMIN ẩn mềm
    archived --> approved : ADMIN khôi phục
```

### Vòng đời Job Chuyển âm (`transcription_job_status`)
```mermaid
stateDiagram-v2
    [*] --> queued : USER bấm Import Audio
    queued --> running : Đến lượt thực thi (max 1)
    queued --> cancelled : USER hủy
    running --> completed : Xuất draft.mid & exit(0)
    running --> failed : Lỗi file / runtime
    running --> cancelled : USER hủy & kill process
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

---

## 3. Luyện tập Thời gian thực & Chấm điểm 2 trục (`BR-PRAC`)

- **BR-PRAC-01 (Chế độ Demo & Wait Mode):**
  - Khi ở `practice_mode = demo`, hệ thống phát âm thanh MIDI mẫu kèm sáng phím Falling Notes để người học làm quen giai điệu; không ghi nhận lỗi và không lưu `NoteErrorLog`.
  - Khi ở `practice_mode = wait`, playhead dừng tại nốt/hợp âm đang chờ cho đến khi nhận đủ `NoteOn` đúng cao độ; không chấm phạt `miss` do chờ.
  - Giao diện luôn hiển thị đầy đủ bàn phím cuộn (không ẩn phím ngoài quãng bài), đồng thời hiển thị nhãn `required_keys` (ví dụ `25 phím · C3–C5`) để người dùng tự đối chiếu với thiết bị (kể cả khi dùng `Octave +/-` trên MIDI mini).
- **BR-PRAC-02 (Chấm điểm 2 trục ở Play-Along):**
  - *Trục 1 (`NoteOn`):* `|Δonset| ≤ 45 ms` → `perfect`; `45 ms < |Δonset| ≤ 110 ms` → `early` (`< 0`) hoặc `late` (`> 0`); sai phím → `wrong_note`; quá `+110 ms` chưa bấm → `miss`.
  - *Trục 2 (`NoteOff` cho nốt kéo dài `expected_duration_ms ≥ 450 ms`):* nếu `actual_hold_ms / expected_duration_ms < 0.65` và Sustain Pedal (`CC64`) không bật → ghi nhận `early_release`; nếu `release_offset_ms > +250 ms` → ghi nhận `overhold`.
- **BR-PRAC-03 (Chấm điểm & Lọc nhiễu qua Microphone):** Khi `input_source = mic`, luồng tín hiệu đi qua chuỗi lọc nhiễu thời gian thực gồm **Noise Gate** (ngưỡng RMS loại tạp âm nền phòng), **Bandpass Filter** (`~80 Hz – 4.2 kHz` cắt tiếng ù trầm và rít cao ngoài dải nốt), và thuật toán ước lượng cao độ `YIN/MPM` có kiểm tra độ tin cậy chu kỳ (*periodicity confidence*) kèm ổn định khung (*debounce*). Hệ thống chỉ chấm giai điệu đơn âm qua Microphone (không yêu cầu bấm đồng thời hợp âm đa âm).
- **BR-PRAC-04 (Giao dịch lưu phiên tập & Chế độ Offline):** Luyện tập và chấm điểm luôn hoạt động 100% offline. Khi kết thúc phiên tập, việc lưu `PracticeSession`, danh sách `NoteErrorLog` và cập nhật `SkillProfile` phải thực hiện nguyên tử (atomic) ở cục bộ trước; nếu đang mất mạng hoặc lỗi máy chủ, bản ghi được xếp vào hàng đợi đồng bộ cục bộ để tự đồng bộ lại khi có mạng mà không làm mất kết quả tập.

---

## 4. AI Coach RAG & Quản trị Tri thức (`BR-RAG`, `BR-ADM`)

- **BR-RAG-01 (Ngưỡng từ chối — Abstention & Ngôn ngữ):** Chỉ truy vấn tài liệu có `status = verified` và `is_active = true`. Kho `rag_knowledge_docs` biên tập chuẩn theo **1 ngôn ngữ gốc (Tiếng Việt)**; AI Coach tự động trình bày câu trả lời theo **ngôn ngữ giao diện đang bật (`VI` hoặc `EN`)**. Nếu điểm tương đồng cao nhất `< 0.65`, hệ thống không cho LLM suy đoán tự do mà trả về Fallback xác định (tạo vòng lặp tập chậm 70% tại các ô nhịp sai nhiều nhất kèm thông báo ngoài phạm vi kho tri thức).
- **BR-RAG-02 (Kiểm định Micro-Drill):** Mọi `MicroDrill` sinh ra bắt buộc thỏa: `1 ≤ start_bar ≤ end_bar ≤ total_bars`, `0.5 ≤ target_tempo_ratio ≤ 1.0`, và `cited_doc_ids` phải thuộc tập chunk vừa truy xuất.
- **BR-RAG-03 (Ưu tiên sự thật):** Khi có mâu thuẫn giữa mô tả chung trong tài liệu và số liệu thực tế trong `note_error_logs`, số liệu `note_error_logs` luôn được ưu tiên.
- **BR-RAG-04 (Phản hồi & Rà soát):** Khi `USER` gắn cờ `flagged_invalid` trên một `MicroDrill`, hệ thống gửi thông báo `admin_review_needed` để `ADMIN` kiểm tra tài liệu liên quan và có thể chuyển tài liệu sang `deprecated`.
- **BR-RAG-05 (Fallback khi Offline hoặc LLM API lỗi/timeout):** Khi máy người dùng mất mạng hoặc dịch vụ LLM gặp lỗi/timeout, màn hình AI Coach **không hiển thị lỗi trắng** mà trả về chế độ **Fallback tất định cục bộ**: vẫn hiển thị đầy đủ Bản đồ lỗi theo ô nhịp, Hồ sơ kỹ năng động và tự tạo Micro-Drill tập chậm `70%` đúng ô nhịp sai nhiều nhất kèm thông báo đang ở chế độ ngoại tuyến.
- **BR-RAG-06 (Tư vấn Trước khi đàn — Pre-Practice Plan):** Khi `USER` chưa có phiên tập nào trên bài hát (hoặc chủ động chọn *"Hướng dẫn tập bài này"* trước khi đánh thử), Rust `shared-core` chạy **Phân tích tĩnh cấu trúc MIDI (Static MIDI Analysis)** (tempo, số ô nhịp, quãng phím, phân tách 2 tay, các ô nhịp có mật độ nốt/hợp âm cao nhất) kết hợp `onboarding_profiles` và kho `rag_knowledge_docs` (`verified`) để đề xuất kế hoạch tập theo tổ hợp tham số chuẩn (`demo` → `wait` tách tay chậm → cảnh báo ô nhịp khó). Kế hoạch này tuân thủ đầy đủ 4 lớp Guardrails (kể cả ngưỡng cosine `≥ 0.65` và Bar Validator `1 ≤ start_bar ≤ end_bar ≤ total_bars`) và có Fallback tất định cục bộ khi offline.
- **BR-ADM-01 (Chính sách Xóa mềm vs Xóa cứng):**
  - Bài mẫu công khai (`approved`) đã phát sinh phiên tập và tài liệu RAG (`verified`) đã từng được trích dẫn **chỉ được ẩn mềm** (`archived` / `deprecated`, `is_active = false`), không xóa cứng để bảo toàn toàn vẹn lịch sử học tập & trích dẫn.
  - Dự án cá nhân ở trạng thái `private` (chưa gửi đóng góp công khai) chỉ được phép xóa cứng bởi chính chủ sở hữu `USER` nếu **chưa phát sinh phiên tập (`practice_sessions`)**; nếu đã từng có phiên tập thì hệ thống chặn xóa cứng (`409 Conflict`) và chỉ cho phép **ẩn mềm (`is_active = false`)** để bảo toàn lịch sử điểm & Hồ sơ kỹ năng.
- **BR-ADM-02 (Nhật ký kiểm toán quản trị — Admin Audit Log):** Mọi hành động thay đổi trạng thái hệ thống của `ADMIN` (theo `admin_audit_action`: khóa/mở khóa tài khoản, duyệt/từ chối/ẩn bài mẫu, thêm/duyệt/ngừng dùng tài liệu RAG, xử lý cờ báo lỗi, cập nhật cấu hình hệ thống) bắt buộc ghi một bản ghi `admin_audit_logs` gồm `admin_id`, `action`, `target_type`, `target_id`, `before_state`, `after_state`, `reason`, `ip_address`, `created_at` trong cùng giao dịch nghiệp vụ. Bảng audit log chỉ cho phép **ghi thêm (`append-only`)**, nghiêm cấm sửa hoặc xóa.

### Vòng đời Tài liệu RAG (`rag_doc_status`)
```mermaid
stateDiagram-v2
    [*] --> draft : ADMIN tải lên & chunking
    draft --> verified : ADMIN kiểm duyệt (is_verified=true)
    verified --> deprecated : ADMIN ngừng dùng / phát hiện sai
    deprecated --> verified : ADMIN cập nhật & duyệt lại
```
