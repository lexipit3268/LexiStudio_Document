---
status: draft
version: 1.2
updated: 2026-12-29
source: /product-spec (Nhóm 5) + /spec-review (business & architecture)
---

# Quy tắc Nghiệp vụ (Business Rules) — LexiStudio

> Tên trạng thái và vai trò trong tài liệu này khớp 100% với `docs/business/enum.md` và `docs/architecture/rbac-matrix.md`.

---

## 1. Tài khoản, Phân quyền & Onboarding (`BR-AUTH`, `BR-ONB`)

- **BR-AUTH-01 (Đăng ký & Google OAuth):** Email tài khoản `USER` là duy nhất (không phân biệt hoa/thường). `USER` có thể đăng ký bằng Email/Mật khẩu (`auth_provider = local`) hoặc đăng nhập bằng **Google OAuth (`auth_provider = google`)**; nếu email Google trùng tài khoản `local` đã có thì liên kết an toàn vào cùng tài khoản đó. Không cho phép đăng ký hoặc đăng nhập Google vào vai trò `ADMIN`.
- **BR-AUTH-02 (Khóa tài khoản & Hệ quả dữ liệu):** Tài khoản có trạng thái `locked` bị thu hồi token ngay và bị chặn toàn bộ đăng nhập, đồng bộ và gọi AI Coach online. Các bài mẫu đã `approved` mà user đó từng đóng góp **được giữ nguyên** trong kho chung để tránh hỏng lịch sử của người học khác; các bài đang `pending_review` tự động chuyển về `private`.
- **BR-AUTH-03:** Không được phép khóa hoặc xóa tài khoản `ADMIN` cuối cùng đang ở trạng thái `active`.
- **BR-ONB-01:** Khi `USER` mới hoàn tất 5 bước Onboarding, hệ thống đồng bộ ngay `input_source` mặc định theo `connection_mode`, khởi tạo `SkillProfile` ban đầu theo `learner_level` và tạo chuỗi `LearningPathStep` chỉ từ các bài mẫu có trạng thái `approved`.
- **BR-ONB-02:** `USER` có thể bỏ qua hoặc thiết lập lại Onboarding bất cứ lúc nào mà không làm mất lịch sử phiên tập trước đó; 2 chế độ **Học theo Lộ trình** và **Tập bài tự do** luôn hoạt động song song.
- **BR-ONB-03 (Điều kiện hoàn thành chặng lộ trình):** Một `LearningPathStep` chuyển từ `current → completed` (và tự mở khóa chặng kế tiếp `upcoming → current`) khi `USER` hoàn tất bài tập ở **bất kỳ chế độ nào** (`wait` hoặc `play_along`) đạt **tổng độ chính xác `≥ 75%`** (với `wait`: tính tỷ lệ bấm đúng phím ngay lần đầu; với `play_along`: đạt `accuracy_score ≥ 75%` ở tốc độ `≥ target_tempo_pct`).

---

## 2. Nhập Audio, Pre-Flight Gate & Biên tập MIDI (`BR-MIR`)

- **BR-MIR-01 (Giới hạn đầu vào):** File audio nhập hỗ trợ `.mp3`, `.wav`, `.ogg`, `.flac`; dung lượng tối đa **50 MB** và thời lượng tối đa **15 phút**. File vượt ngưỡng bị từ chối ngay trước khi khởi chạy AI Sidecar.
- **BR-MIR-02 (Hàng đợi tuần tự chống tràn VRAM):** Tại một thời điểm trên máy người dùng chỉ chạy tối đa **1 tiến trình `ai-sidecar` (`running`)**; các yêu cầu thêm vào phải xếp hàng (`queued`). Sau khi chuyển sang `completed`, `failed` hoặc `cancelled`, tiến trình AI phải thoát ngay để giải phóng VRAM về `0 MB`.
- **BR-MIR-03 (Hủy giữa chừng):** Nếu `USER` hủy job ở trạng thái `queued` hoặc `running`, hệ thống phải dừng (kill) tiến trình con, xóa toàn bộ file stem tạm và chuyển trạng thái job sang `cancelled`.
- **BR-MIR-04 (Audio Pre-Flight Gate):** Sau khi tách stem, hệ thống bắt buộc kiểm định năng lượng RMS & tỷ lệ hài âm/gõ (*HPR*):
  - Nếu `preflight_status = vocal_only`: cảnh báo không có đệm Piano và đề xuất chuyển `transcription_target = vocal_melody` (đơn âm tay phải).
  - Nếu `preflight_status = low_pitch_confidence`: hiển thị cảnh báo độ tin cậy thấp trước khi cho người dùng quyết định tiếp tục hay hủy.
- **BR-MIR-05 (Bảo toàn Local-First):** File audio gốc và các file stem `.wav` chỉ lưu cục bộ trên máy người dùng, tuyệt đối không tải lên máy chủ khi đồng bộ dự án.
- **BR-MIR-06 (Lịch sử phiên bản & Active Learning):** Mỗi lần `USER` chốt bản `Verified` trên Piano Roll sẽ tạo một bản ghi `MidiVersion` mới (không ghi đè bản `v1 AI Draft`) và tự động tính thống kê chênh lệch (*false positive*, *octave error*, *timing jitter*, *edit_rate_pct*).
- **BR-MIR-07 (Luồng đóng góp, Snapshot & Rút bài):**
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

- **BR-PRAC-01 (Chế độ Wait Mode):** Khi ở `practice_mode = wait`, playhead dừng tại nốt/hợp âm đang chờ cho đến khi nhận đủ `NoteOn` đúng cao độ; không chấm phạt `miss` do chờ.
- **BR-PRAC-02 (Chấm điểm 2 trục ở Play-Along):**
  - *Trục 1 (`NoteOn`):* `|Δonset| ≤ 45 ms` → `perfect`; `45 ms < |Δonset| ≤ 110 ms` → `early` (`< 0`) hoặc `late` (`> 0`); sai phím → `wrong_note`; quá `+110 ms` chưa bấm → `miss`.
  - *Trục 2 (`NoteOff` cho nốt kéo dài `expected_duration_ms ≥ 450 ms`):* nếu `actual_hold_ms / expected_duration_ms < 0.65` và Sustain Pedal (`CC64`) không bật → ghi nhận `early_release`; nếu `release_offset_ms > +250 ms` → ghi nhận `overhold`.
- **BR-PRAC-03 (Chấm điểm qua Microphone):** Khi `input_source = mic`, hệ thống chỉ chấm giai điệu đơn âm (không yêu cầu bấm đồng thời hợp âm đa âm).
- **BR-PRAC-04 (Giao dịch lưu phiên tập & Chế độ Offline):** Luyện tập và chấm điểm luôn hoạt động 100% offline. Khi kết thúc phiên tập, việc lưu `PracticeSession`, danh sách `NoteErrorLog` và cập nhật `SkillProfile` phải thực hiện nguyên tử (atomic) ở cục bộ trước; nếu đang mất mạng hoặc lỗi máy chủ, bản ghi được xếp vào hàng đợi đồng bộ cục bộ để tự đồng bộ lại khi có mạng mà không làm mất kết quả tập.

---

## 4. AI Coach RAG & Quản trị Tri thức (`BR-RAG`, `BR-ADM`)

- **BR-RAG-01 (Ngưỡng từ chối — Abstention & Ngôn ngữ):** Chỉ truy vấn tài liệu có `status = verified` và `is_active = true`. Kho `rag_knowledge_docs` biên tập chuẩn theo **1 ngôn ngữ gốc (Tiếng Việt)**; AI Coach tự động trình bày câu trả lời theo **ngôn ngữ giao diện đang bật (`VI` hoặc `EN`)**. Nếu điểm tương đồng cao nhất `< 0.65`, hệ thống không cho LLM suy đoán tự do mà trả về Fallback xác định (tạo vòng lặp tập chậm 70% tại các ô nhịp sai nhiều nhất kèm thông báo ngoài phạm vi kho tri thức).
- **BR-RAG-02 (Kiểm định Micro-Drill):** Mọi `MicroDrill` sinh ra bắt buộc thỏa: `1 ≤ start_bar ≤ end_bar ≤ total_bars`, `0.5 ≤ target_tempo_ratio ≤ 1.0`, và `cited_doc_ids` phải thuộc tập chunk vừa truy xuất.
- **BR-RAG-03 (Ưu tiên sự thật):** Khi có mâu thuẫn giữa mô tả chung trong tài liệu và số liệu thực tế trong `note_error_logs`, số liệu `note_error_logs` luôn được ưu tiên.
- **BR-RAG-04 (Phản hồi & Rà soát):** Khi `USER` gắn cờ `flagged_invalid` trên một `MicroDrill`, hệ thống gửi thông báo `admin_review_needed` để `ADMIN` kiểm tra tài liệu liên quan và có thể chuyển tài liệu sang `deprecated`.
- **BR-RAG-05 (Fallback khi Offline hoặc LLM API lỗi/timeout):** Khi máy người dùng mất mạng hoặc dịch vụ LLM gặp lỗi/timeout, màn hình AI Coach **không hiển thị lỗi trắng** mà trả về chế độ **Fallback tất định cục bộ**: vẫn hiển thị đầy đủ Bản đồ lỗi theo ô nhịp, Hồ sơ kỹ năng động và tự tạo Micro-Drill tập chậm `70%` đúng ô nhịp sai nhiều nhất kèm thông báo đang ở chế độ ngoại tuyến.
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
