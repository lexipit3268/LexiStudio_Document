---
status: draft
version: 2.0
updated: 2027-01-01
source: /product-spec (Nhóm 6) + /spec-review + Hướng 2+ chốt phạm vi
---

# User Stories & Kịch bản Nghiệm thu (Gherkin) — LexiStudio

> Vai trò khớp `docs/architecture/rbac-matrix.md` (`USER`, `ADMIN`), trạng thái khớp `docs/business/enum.md`, quy tắc khớp `docs/business/business-rules.md`.
>
> **Phân tầng ưu tiên:** `P0` = Lõi bắt buộc (Luyện tập, RAG Coach, Lộ trình AI, Auth & Import cơ bản) · `P1` = Quan trọng (Biên tập nâng cao, Đóng góp, Admin & Audit Log) · `P2` = Tối ưu trải nghiệm (Tùy biến màu theme, phím cuộn mở rộng).

---

## US-01 `[P0]` — Đăng ký, đăng nhập (Email & Google OAuth) và bảo vệ phiên
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-AUTH-01`, `BR-AUTH-02`
- **Mô tả:** Là một `USER`, tôi muốn đăng ký/đăng nhập bằng Email/Mật khẩu hoặc tài khoản **Google OAuth** để đồng bộ dự án MIDI và lịch sử luyện tập cá nhân an toàn.

```gherkin
Scenario: Đăng nhập bằng Google OAuth thành công
  Given USER chọn "Đăng nhập bằng Google" trên Desktop App
  When Google xác thực thành công email "hocvien@gmail.com"
  Then hệ thống tạo hoặc liên kết tài khoản với role "USER", auth_provider = "google", status = "active"
  And cấp phiên đăng nhập cục bộ để mở Homepage

Scenario: Tài khoản bị khóa bị chặn đăng nhập
  Given tài khoản "hocvien@ctu.edu.vn" đang có status "locked"
  When USER thực hiện đăng nhập bằng mật khẩu hoặc Google
  Then hệ thống từ chối truy cập với mã 403 và thông báo tài khoản đang bị khóa
```

---

## US-02 `[P0]` — Onboarding 5 bước, Đề xuất Trang chủ & Không gian luyện tập theo bài
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-ONB-01`, `BR-ONB-02`, `BR-ONB-03`
- **Mô tả:** Là một `USER` mới, tôi muốn trả lời 5 nhóm câu hỏi khảo sát (gồm cả số phím thiết bị `25/37/49/61/88`) để hệ thống tự cấu hình đầu vào, đề xuất bài phù hợp theo 5 tham số trên Trang chủ và cho phép tôi luyện tập song song nhiều bài dở mà không bị khóa cứng.

```gherkin
Scenario: Hoàn tất 5 bước Onboarding và nhận đề xuất bài trên Trang chủ
  Given USER đã đăng nhập và mở hộp thoại Onboarding
  When USER chọn trình độ "basic", mục tiêu "favorite_songs", nhạc cụ "midi_controller", key_count = 25, kết nối "usb_midi" và thời lượng 30 phút/ngày
  Then hệ thống lưu hồ sơ Onboarding và đặt input_source mặc định là "midi"
  And khởi tạo SkillProfile ban đầu cùng danh sách bài đề xuất từ kho "approved" xếp hạng theo 5 tham số (độ khó, kỹ năng yếu, gu nhạc, tương thích số phím, thời lượng/BPM)
  And mỗi thẻ bài hiển thị rõ nhãn số phím yêu cầu (ví dụ "25 phím · C3–C5")

Scenario: Duy trì nhiều bài luyện dở song song và hoàn thành chặng gợi ý >= 75%
  Given USER đang có 2 bài luyện dở trong mục "Đang luyện dở" và đang ở chặng gợi ý số 2
  When USER tự do mở một bài khác trong kho hoặc hoàn tất bài ở chặng 2 đạt độ chính xác 82% (>= 75%)
  Then hệ thống vẫn giữ nguyên tiến độ và MicroDrill riêng của các bài đang luyện dở
  And chặng 2 chuyển sang status "completed" và đánh dấu chặng 3 sang "current"

Scenario: Bỏ qua Onboarding để tập bài tự do ngay
  Given USER mở ứng dụng lần đầu
  When USER bấm bỏ qua Onboarding
  Then hệ thống vẫn cho phép vào Homepage nạp bài tự do
  And giữ nút "Thiết lập Lộ trình" để USER thực hiện lại bất cứ lúc nào
```

---

## US-03 `[P1]` — Quản lý dự án, xóa dự án private, đồng bộ MIDI & song ngữ VI/EN
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-MIR-05`, `BR-ADM-01`
- **Mô tả:** Là một `USER`, tôi muốn quản lý/xóa dự án cá nhân, đánh dấu yêu thích, đồng bộ metadata MIDI lên máy chủ khi có mạng và chuyển đổi ngôn ngữ Việt/Anh tức thì.

```gherkin
Scenario: Đồng bộ dự án MIDI nhẹ mà không tải file audio
  Given USER đã chỉnh sửa nốt trên dự án cá nhân "private"
  When USER bấm nút "Sync" (hoặc thoát ứng dụng) khi có kết nối mạng
  Then hệ thống chỉ gửi metadata và dữ liệu MIDI nhẹ lên máy chủ
  And giữ nguyên file audio .mp3/.wav ở máy cục bộ, hiển thị thông báo "sync_status"

Scenario: Xóa cứng dự án private cá nhân chưa đóng góp
  Given USER sở hữu dự án đang ở trạng thái "private" chưa từng gửi đóng góp
  When USER xác nhận xóa dự án này
  Then hệ thống xóa vĩnh viễn dự án cùng các MidiVersion cá nhân của dự án đó

Scenario: Chuyển đổi ngôn ngữ giao diện giữa Tiếng Việt và Tiếng Anh
  Given USER đang dùng giao diện tiếng Việt
  When USER chọn chuyển ngôn ngữ sang "EN"
  Then toàn bộ nhãn giao diện và phản hồi AI Coach tiếp theo chuyển sang tiếng Anh mà không làm mất phiên đang mở

Scenario: Mất mạng khi đồng bộ dự án
  Given máy người dùng đang ngoại tuyến
  When USER bấm "Sync"
  Then hệ thống giữ nguyên thay đổi cục bộ và hiển thị thông báo lỗi đồng bộ để tự thử lại khi có mạng
```

---

## US-04 `[P0]` — Nhập file Audio, Kiểm định Pre-Flight Gate & Hàng đợi AI Sidecar
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-MIR-01`, `BR-MIR-02`, `BR-MIR-03`, `BR-MIR-04`
- **Mô tả:** Là một `USER`, tôi muốn nạp file `.mp3`/`.wav` để AI chạy cục bộ tách stem, kiểm định xem bài có Piano hay chỉ có giọng hát (*Pre-Flight Gate*), chuyển sang MIDI và tự giải phóng VRAM về `0 MB`.

```gherkin
Scenario: Bài chỉ có giọng hát (Vocal-only) được Pre-Flight Gate xử lý an toàn
  Given USER chọn file audio hợp lệ (<= 50MB, <= 15 phút) chỉ chứa giọng hát
  When AI Sidecar tách stem và chạy Pre-Flight Gate
  Then hệ thống gắn preflight_status = "vocal_only" và hiển thị cảnh báo không có đệm Piano
  And đề xuất chuyển sang transcription_target = "vocal_melody" (đơn âm tay phải)
  And sau khi job chuyển sang "completed", tiến trình AI tự thoát trả VRAM về 0 MB

Scenario: Từ chối file vượt giới hạn dung lượng hoặc thời lượng
  Given USER chọn file audio dung lượng 75 MB (vượt giới hạn 50 MB)
  When USER bấm chạy Pipeline chuyển âm
  Then hệ thống chặn ngay ở bước kiểm tra đầu vào và thông báo giới hạn tối đa 50 MB / 15 phút

Scenario: Hủy job chuyển âm đang chạy giữa chừng
  Given một TranscriptionJob đang ở trạng thái "running"
  When USER bấm hủy tiến trình
  Then hệ thống dừng (kill) tiến trình AI Sidecar, xóa file stem tạm và chuyển job sang "cancelled"
```

---

## US-05 `[P1]` — Biên tập Piano Roll, Phân tích Tone/Hợp âm, Nhập tay BPM & Phiên bản Verified
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-MIR-06`
- **Mô tả:** Là một `USER`, tôi muốn xem kết quả phân tích giọng/tone bài hát (Trưởng/Thứ) và hợp âm theo ô nhịp, nghe song song Audio gốc + MIDI, chỉnh sửa nốt, nhập tay BPM trực tiếp (hoặc `×2 / ÷2`, *Downbeat Offset*), lọc nhiễu, Quantize, xuất `.mid` và chốt/khôi phục phiên bản `Verified`.

```gherkin
Scenario: Sửa nốt, nhập tay BPM, xem Tone/Hợp âm và chốt bản Verified
  Given bài hát đã có bản "v1 AI Draft" kèm kết quả dò giọng (ví dụ "D Major") và hợp âm theo ô nhịp
  When USER nhập tay BPM từ 92 thành 96, kéo sửa một nốt sai cao độ, chạy "Lọc nhiễu" và bấm "Chốt Verified"
  Then hệ thống tạo MidiVersion mới với is_verified = true (giữ nguyên bản v1 AI Draft)
  And tính thống kê Active Learning (false_positive, octave_error, timing_jitter, edit_rate_pct)
  And cho phép xuất file chuẩn .mid về máy

Scenario: Nhập BPM ngoài ngưỡng hợp lệ bị chặn
  Given USER đang ở màn hình Piano Roll
  When USER nhập giá trị BPM = 10 hoặc BPM = 500
  Then hệ thống tự động giới hạn / cảnh báo về dải BPM hợp lệ (40–220 BPM) và không làm hỏng lưới nhịp
```

---

## US-06 `[P1]` — Đóng góp bản MIDI `Verified` lên Thư viện chung & Rút bài gửi nhầm
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-MIR-07`
- **Mô tả:** Là một `USER`, tôi muốn gửi snapshot bản MIDI `Verified` lên Thư viện chung, tự rút lại nếu gửi nhầm trước khi Admin duyệt, và chỉnh sửa gửi lại nếu bị từ chối.

```gherkin
Scenario: Gửi đóng góp snapshot MIDI đã chốt Verified thành công
  Given dự án của USER đang ở trạng thái "private" và có ít nhất 1 MidiVersion với is_verified = true
  When USER bấm "Đóng góp lên Thư viện chung"
  Then hệ thống đóng băng snapshot MidiVersion, chuyển bài hát sang "pending_review" và gửi thông báo "admin_review_needed" tới ADMIN

Scenario: USER tự rút bài đang chờ duyệt về private
  Given bài hát của USER đang ở trạng thái "pending_review" và ADMIN chưa xử lý
  When USER bấm "Rút yêu cầu đóng góp"
  Then trạng thái bài hát quay về "private" và biến mất khỏi hàng đợi duyệt của ADMIN

Scenario: Bị chặn gửi đóng góp khi chưa chốt bản Verified
  Given dự án chỉ mới có bản "v1 AI Draft" (chưa có bản is_verified = true)
  When USER bấm "Đóng góp lên Thư viện chung"
  Then hệ thống chặn thao tác và yêu cầu USER kiểm tra, chốt bản Verified trước khi gửi duyệt
```

---

## US-07 `[P0]` — Luyện tập trên 3 nguồn đầu vào thống nhất, Chế độ Demo & Wait Mode
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-PRAC-01`, `BR-PRAC-03`
- **Mô tả:** Là một `USER`, tôi muốn chọn luyện tập qua USB/BT MIDI, Bàn phím máy tính (*FL Key* hoặc *Scale Lock* khóa theo tone bài hát) hoặc Micro YIN, xem nghe mẫu (*Demo*) và dùng *Wait Mode* để làm quen từng nốt chậm rãi.

```gherkin
Scenario: Nghe mẫu ở chế độ Demo trước khi tự đánh
  Given USER mở một bài hát mới và bật practice_mode = "demo"
  When USER bấm Phát
  Then hệ thống phát âm thanh MIDI mẫu đồng bộ sáng phím trên Falling Notes
  And không ghi nhận lỗi hay tạo bản ghi NoteErrorLog

Scenario: Wait Mode dừng chờ đúng nốt rồi tự chạy tiếp
  Given USER bật practice_mode = "wait" với input_source = "keyboard_scale" (khóa theo giọng D Major)
  When nốt rơi chạm vạch đích
  Then playhead dừng lại chờ cho đến khi USER bấm đúng phím tương ứng
  And không cộng lỗi "miss" trong thời gian chờ

Scenario: Cảnh báo khi thiết bị MIDI bị ngắt kết nối hoặc Micro thiếu quyền
  Given USER chọn input_source = "mic" nhưng chưa cấp quyền Microphone
  When hệ thống khởi tạo bộ thu âm YIN
  Then hệ thống hiển thị thông báo "input_device_alert" và hướng dẫn chuyển sang bàn phím ảo
```

---

## US-08 `[P0]` — Luyện tập Play-Along Chấm điểm 2 trục (Onset & Hold Duration)
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-PRAC-02`, `BR-PRAC-04`
- **Mô tả:** Là một `USER`, tôi muốn tập ở chế độ *Play-Along* với điều chỉnh **Speed (%)**, **Tempo (BPM nhập số)** và **Octave (+/-)** để hệ thống chấm cả thời điểm bấm (`Early/Late`) lẫn thời lượng giữ nốt dài (`Early Release/Overhold`), rồi lưu kết quả nguyên tử.

```gherkin
Scenario: Chấm đúng cả Onset và lỗi giữ nốt kéo dài (Early Release / Overhold)
  Given USER đang tập ở chế độ "play_along" với một nốt trắng dài 1200 ms (không đạp Sustain Pedal)
  When USER bấm đúng thời điểm (lệch +20 ms) nhưng nhả phím ngay sau 400 ms (hold_ratio = 33% < 65%)
  Then hệ thống ghi nhận Onset là "perfect" nhưng ghi nhận thêm lỗi Hold Duration là "early_release"
  And khi kết thúc phiên, lưu nguyên tử PracticeSession + NoteErrorLog + cập nhật SkillProfile

Scenario: Đạp Sustain Pedal (CC64) không bị phạt oan lỗi Early Release
  Given USER đang giữ Sustain Pedal (CC64 = ON) khi chơi nốt dài 1200 ms
  When USER nhấc ngón tay sớm ở 500 ms nhưng vẫn giữ chân pedal tới hết nốt
  Then hệ thống không ghi nhận lỗi "early_release"
```

---

## US-09 `[P0]` — Tư vấn AI Coach 2 giai đoạn (Pre-Practice & Post-Practice), Micro-Drill 1-Click & Fallback Offline
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-RAG-01`, `BR-RAG-02`, `BR-RAG-03`, `BR-RAG-04`, `BR-RAG-05`, `BR-RAG-06`
- **Mô tả:** Là một `USER`, tôi muốn nhận hướng dẫn kế hoạch luyện tập ngay cả khi **chưa đánh thử lần nào (*Pre-Practice*)**, sau khi tập xong nhận chẩn đoán định lượng kèm trích dẫn giáo trình (*Post-Practice*), bấm **1 click** để chạy ngay **Micro-Drill**, vẫn có Fallback khi offline và gắn cờ nếu gợi ý sai.

```gherkin
Scenario: Nhận Kế hoạch luyện tập trước khi đàn (Pre-Practice) khi chưa có phiên tập
  Given USER mở một bài hát lần đầu và chưa có PracticeSession nào
  When USER bấm "Hướng dẫn tập bài này"
  Then Rust Core chạy Phân tích tĩnh cấu trúc MIDI (tempo, số ô nhịp, quãng phím, ô nhịp dày nốt/khó nhất)
  And AI Coach kết hợp onboarding_profile + kho nhạc lý "verified" trả về kế hoạch làm quen bài theo tham số chuẩn (nghe mẫu Demo -> Wait Mode tách tay chậm -> lưu ý ô nhịp khó) kèm Micro-Drill khởi đầu hợp lệ

Scenario: Nhận chẩn đoán có trích dẫn và bấm Chạy Micro-Drill 1-click
  Given USER vừa hoàn tất phiên tập bị lệch nhịp nhiều ở ô nhịp 3–4
  When hệ thống truy vấn kho nhạc lý "verified" có cosine similarity >= 0.65
  Then AI Coach trả về chẩn đoán theo ngôn ngữ giao diện đang bật kèm danh sách cited_doc_ids hợp lệ
  And khi USER bấm "Chạy Micro-Drill", app mở thẳng màn Luyện tập đã cài sẵn Loop Bar 3–4, Speed 70% và Hand Focus tương ứng

Scenario: Mất mạng hoặc LLM lỗi vẫn trả về Fallback tất định cục bộ
  Given USER vừa hoàn tất phiên tập nhưng máy đang ngoại tuyến hoặc LLM API timeout
  When màn hình AI Coach mở lên
  Then hệ thống hiển thị đầy đủ Bản đồ lỗi theo ô nhịp và tự sinh Micro-Drill tập chậm 70% kèm thông báo chế độ ngoại tuyến

Scenario: Gắn cờ báo gợi ý AI Coach chưa chính xác
  Given USER đang xem một Micro-Drill do AI Coach tạo
  When USER bấm nút "Gợi ý sai?"
  Then hệ thống cập nhật drill_feedback = "flagged_invalid" và gửi thông báo "admin_review_needed" cho ADMIN
```

---

## US-10 `[P0]` — Hỏi đáp AI Coach theo ngữ cảnh bài hát & Chống ảo giác (Abstention)
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-RAG-01`
- **Mô tả:** Là một `USER`, tôi muốn đặt câu hỏi về cách xếp ngón, nhịp điệu hay hợp âm của bài đang tập và được bảo vệ khỏi câu trả lời bịa đặt khi hỏi ngoài phạm vi.

```gherkin
Scenario: Trả lời đúng câu hỏi kỹ thuật nhạc lý có trích dẫn
  Given USER đang mở bài "Canon in D" ở màn hình AI Coach
  When USER hỏi "Làm sao luồn ngón cái mượt ở đoạn móc đơn?"
  Then hệ thống truy xuất chunk đạt cosine >= 0.65 và trả lời kèm mã tài liệu trích dẫn

Scenario: Chủ động từ chối trả lời câu hỏi ngoài kho nhạc lý (Abstention < 0.65)
  Given USER đang ở khung hỏi đáp AI Coach
  When USER hỏi "Hôm nay thời tiết Cần Thơ thế nào?"
  Then điểm tương đồng < 0.65 kích hoạt Abstention Guardrail
  And hệ thống từ chối trả lời ngoài phạm vi thay vì để LLM tự suy diễn
```

---

## US-11 `[P1]` — Quản trị Người dùng & Kiểm duyệt Kho bài mẫu (Web Admin)
- **Vai trò:** `ADMIN`
- **Quy tắc liên quan:** `BR-AUTH-02`, `BR-AUTH-03`, `BR-MIR-07`, `BR-ADM-01`
- **Mô tả:** Là một `ADMIN`, tôi muốn quản lý trạng thái tài khoản `USER` và duyệt/từ chối/ẩn mềm các bài mẫu đóng góp trên Web Admin.

```gherkin
Scenario: Duyệt bài đóng góp lên Kho bài mẫu công khai
  Given có một bài hát đang ở trạng thái "pending_review"
  When ADMIN kiểm tra độ khó, BPM và bấm "Duyệt"
  Then bài hát chuyển sang trạng thái "approved", hiển thị công khai và gửi thông báo "contribution_reviewed" cho chủ sở hữu

Scenario: Chặn khóa tài khoản ADMIN cuối cùng
  Given hệ thống chỉ còn 1 tài khoản ADMIN ở trạng thái "active"
  When ADMIN cố gắng khóa tài khoản đó
  Then hệ thống chặn thao tác theo quy tắc BR-AUTH-03
```

---

## US-12 `[P1]` — Quản trị Kho tri thức RAG & Dashboard Chất lượng AI (Web Admin)
- **Vai trò:** `ADMIN`
- **Quy tắc liên quan:** `BR-RAG-01`, `BR-RAG-04`, `BR-ADM-01`
- **Mô tả:** Là một `ADMIN`, tôi muốn tải lên/kiểm duyệt tài liệu nhạc lý RAG (`draft → verified → deprecated`), xử lý các gợi ý bị người dùng gắn cờ và theo dõi chỉ số *Edit Rate* / *Abstention* trên Dashboard.

```gherkin
Scenario: Duyệt tài liệu nhạc lý mới vào kho truy xuất RAG
  Given ADMIN vừa tải lên và chia chunk một tài liệu nhạc lý ở trạng thái "draft"
  When ADMIN bấm "Xác nhận kiểm duyệt (Verify)"
  Then tài liệu chuyển sang status = "verified" (is_verified = true) và bắt đầu được AI Coach truy xuất

Scenario: Ẩn mềm tài liệu RAG đã từng được trích dẫn khi phát hiện sai sót
  Given một tài liệu RAG đang "verified" đã từng xuất hiện trong cited_doc_ids của người dùng
  When ADMIN xử lý cờ báo lỗi và ngừng sử dụng tài liệu này
  Then hệ thống chuyển tài liệu sang "deprecated" (is_active = false) thay vì xóa cứng
```

---

## US-13 `[P2]` — Tùy biến Giao diện, Màu chủ đạo & Bàn phím cuộn C0–C10
- **Vai trò:** `USER`
- **Quy tắc liên quan:** `BR-ONB-02`
- **Mô tả:** Là một `USER`, tôi muốn chuyển đổi chế độ Sáng/Tối, chọn màu chủ đạo từ preset hoặc bộ chọn màu HSV tùy chỉnh, và cuộn bàn phím từ `C0` đến `C10` kèm nút *Về giữa (C4)* để phù hợp mắt nhìn và quãng âm của bài hát.

```gherkin
Scenario: Đổi màu chủ đạo tùy chỉnh và lưu tự động
  Given USER đang sử dụng Desktop App
  When USER mở bộ chọn màu trên TopDeck, chọn preset hoặc kéo bảng màu HSV
  Then toàn bộ nút chính, thanh trượt, biểu đồ và nốt trên Canvas đổi màu đồng bộ tức thì và lưu lại cho lần mở sau

Scenario: Cuộn bàn phím sang quãng cao và quay nhanh về C4
  Given USER đã cuộn bàn phím luyện tập sang quãng C7–C9
  When USER bấm nút "Về giữa (C4)"
  Then cả Canvas nốt rơi và bàn phím Piano cuộn đồng bộ mượt mà về tâm C4
```

---

## US-14 `[P1]` — Ghi & Tra cứu Nhật ký Hoạt động Quản trị (Admin Audit Log)
- **Vai trò:** `ADMIN`
- **Quy tắc liên quan:** `BR-ADM-02`
- **Mô tả:** Là một `ADMIN`, tôi muốn mọi hành động thay đổi trạng thái hệ thống (khóa user, duyệt bài mẫu, duyệt/ẩn tài liệu RAG, đổi cấu hình) đều được tự động ghi log không thể sửa xóa và cho phép tra cứu lọc theo thời gian/hành động.

```gherkin
Scenario: Tự động ghi Audit Log khi ADMIN duyệt bài mẫu hoặc khóa tài khoản
  Given ADMIN đang đăng nhập trên Web Admin
  When ADMIN thực hiện khóa một tài khoản USER (active -> locked) kèm lý do
  Then hệ thống tự động ghi 1 bản ghi vào admin_audit_logs với action = "user_locked", before_state, after_state và admin_id trong cùng giao dịch
  And ADMIN có thể lọc xem bản ghi này trên trang Nhật ký kiểm toán

Scenario: Chặn mọi yêu cầu sửa hoặc xóa bản ghi Audit Log
  Given bảng admin_audit_logs đã có các bản ghi lịch sử
  When bất kỳ người dùng hoặc ADMIN nào gửi yêu cầu chỉnh sửa hoặc xóa bản ghi audit log
  Then hệ thống từ chối với mã 403 theo nguyên tắc append-only (BR-ADM-02)
```
