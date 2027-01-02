# PHẦN MỞ ĐẦU LUẬN VĂN TỐT NGHIỆP (TỪ BÌA ĐẾN HẾT TÓM LƯỢC)

> Bản nháp Markdown phục vụ duyệt nội dung trước khi đưa vào LaTeX (`docs/thesis/chapters/00_*.tex`).
> Các vị trí `[...]` là thông tin thời gian hoặc số liệu đo đạc thực tế sẽ điền sau khi hoàn tất thực nghiệm và chốt lịch bảo vệ.

---

## 1. BÌA CHÍNH (MẪU LV-01)

ĐẠI HỌC CẦN THƠ
TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG
KHOA CÔNG NGHỆ PHẦN MỀM

*(Logo Đại học Cần Thơ)*

**LUẬN VĂN TỐT NGHIỆP ĐẠI HỌC**
**NGÀNH KỸ THUẬT PHẦN MỀM**

**XÂY DỰNG HỆ THỐNG HỖ TRỢ LUYỆN TẬP NHẠC CỤ ỨNG DỤNG AI CHUYỂN ĐỔI ÂM THANH SANG MIDI VÀ TƯ VẤN CÁ NHÂN HÓA DỰA TRÊN RAG**

**Sinh viên thực hiện:** Nguyễn Phước Lộc — MSSV: B2303828
**Giảng viên hướng dẫn:** TS. Trương Xuân Việt

Cần Thơ, `[MM/YYYY]`

---

## 2. BÌA PHỤ (MẪU LV-02)

ĐẠI HỌC CẦN THƠ
TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG
KHOA CÔNG NGHỆ PHẦN MỀM

*(Logo Đại học Cần Thơ)*

**LUẬN VĂN TỐT NGHIỆP ĐẠI HỌC**
**NGÀNH KỸ THUẬT PHẦN MỀM**

**XÂY DỰNG HỆ THỐNG HỖ TRỢ LUYỆN TẬP NHẠC CỤ ỨNG DỤNG AI CHUYỂN ĐỔI ÂM THANH SANG MIDI VÀ TƯ VẤN CÁ NHÂN HÓA DỰA TRÊN RAG**

*(Building an Instrument Practice Support System Applying AI Audio-to-MIDI Transcription and RAG-Based Personalized Coaching)*

- **Sinh viên thực hiện:** Nguyễn Phước Lộc
- **MSSV:** B2303828
- **Lớp:** `[Mã lớp]` — Khóa: 49
- **Giảng viên hướng dẫn:** TS. Trương Xuân Việt

Cần Thơ, `[MM/YYYY]`

---

## 3. XÁC NHẬN CHỈNH SỬA LUẬN VĂN THEO YÊU CẦU CỦA HỘI ĐỒNG

*(Trang hành chính theo mẫu Trường CNTT&TT — Đại học Cần Thơ)*

- **Tên đề tài:** Xây dựng hệ thống hỗ trợ luyện tập nhạc cụ ứng dụng AI chuyển đổi âm thanh sang MIDI và tư vấn cá nhân hóa dựa trên RAG
- **Sinh viên thực hiện:** Nguyễn Phước Lộc — MSSV: B2303828
- **Ngành:** Kỹ thuật phần mềm — Khóa: 49
- **Ngày bảo vệ:** `[DD/MM/YYYY]`

Tôi xin xác nhận đã tiếp thu và hoàn tất việc chỉnh sửa quyển luận văn theo các ý kiến đóng góp của Hội đồng đánh giá luận văn tốt nghiệp.

*(Khung chữ ký: Xác nhận của Giảng viên hướng dẫn TS. Trương Xuân Việt — Xác nhận của Chủ tịch Hội đồng — Sinh viên thực hiện Nguyễn Phước Lộc)*

---

## 4. LỜI CẢM ƠN

Trong suốt thời gian học tập tại Trường Công nghệ Thông tin và Truyền thông, Đại học Cần Thơ, em đã nhận được nhiều kiến thức nền tảng và sự hỗ trợ quý báu để hoàn thành quyển luận văn tốt nghiệp với đề tài *"Xây dựng hệ thống hỗ trợ luyện tập nhạc cụ ứng dụng AI chuyển đổi âm thanh sang MIDI và tư vấn cá nhân hóa dựa trên RAG"*.

Trước hết, em xin gửi lời cảm ơn chân thành đến TS. Trương Xuân Việt, giảng viên hướng dẫn trực tiếp của đề tài. Thầy đã dành nhiều thời gian theo dõi tiến độ, góp ý thẳng thắn về phạm vi bài toán, kiến trúc kỹ thuật và cách trình bày khoa học để em kịp thời điều chỉnh những thiếu sót trong quá trình thực hiện.

Em cũng xin cảm ơn quý thầy cô Khoa Công nghệ phần mềm và Trường Công nghệ Thông tin và Truyền thông đã tận tình giảng dạy, truyền đạt kinh nghiệm nghề nghiệp trong suốt bốn năm đại học. Những môn học chuyên ngành là nền tảng trực tiếp giúp em triển khai hệ thống này.

Cuối cùng, em xin cảm ơn gia đình và bạn bè đã luôn động viên, chia sẻ áp lực và tạo điều kiện thuận lợi để em tập trung hoàn thành luận văn. Do thời gian và kinh nghiệm thực tế còn hạn chế, quyển luận văn khó tránh khỏi những thiếu sót nhất định. Em rất mong nhận được ý kiến đóng góp từ quý thầy cô trong Hội đồng để đề tài được hoàn thiện hơn.

*Cần Thơ, ngày ... tháng ... năm ...*
**Sinh viên thực hiện**
*(Ký và ghi rõ họ tên)*
**Nguyễn Phước Lộc**

---

## 5. CAM KẾT KẾT QUẢ

Tôi xin cam kết toàn bộ nội dung nghiên cứu, thiết kế kiến trúc, mã nguồn cài đặt và các kết quả thực nghiệm trình bày trong quyển luận văn này đều do chính tôi thực hiện dưới sự hướng dẫn của TS. Trương Xuân Việt. Các kết quả đạt được là trung thực và chưa từng được công bố trong bất kỳ đồ án hay luận văn cùng bậc học nào trước đây.

Mọi tài liệu tham khảo, mô hình mã nguồn mở, thư viện phần mềm và dịch vụ bên thứ ba sử dụng trong hệ thống đều được trích dẫn rõ nguồn gốc trong danh mục tài liệu tham khảo và tuân thủ đúng giấy phép quy định. Tôi xin chịu hoàn toàn trách nhiệm trước Khoa và Nhà trường nếu có bất kỳ sai phạm nào liên quan đến tính trung thực của luận văn.

*Cần Thơ, ngày ... tháng ... năm ...*
**Sinh viên thực hiện**
*(Ký và ghi rõ họ tên)*
**Nguyễn Phước Lộc**

---

## 6. NHẬN XÉT CỦA GIẢNG VIÊN HƯỚNG DẪN

*(Trang mẫu dành cho TS. Trương Xuân Việt ghi nhận xét và ký xác nhận sau khi hoàn thiện luận văn.)*

---

## 7. NHẬN XÉT CỦA HỘI ĐỒNG PHẢN BIỆN

*(Trang mẫu dành cho Hội đồng phản biện ghi nhận xét và ký xác nhận.)*

---

## 8. MỤC LỤC — DANH MỤC BẢNG — DANH MỤC HÌNH

*(Ba danh mục này sẽ được LaTeX tự động sinh từ cấu trúc chương, bảng và hình của toàn bộ quyển luận văn.)*

---

## 9. DANH MỤC KÝ HIỆU VÀ THUẬT NGỮ VIẾT TẮT

*(Sắp xếp theo thứ tự Alphabet)*

| Từ viết tắt | Diễn giải đầy đủ |
| :--- | :--- |
| AI | Artificial Intelligence (Trí tuệ nhân tạo) |
| API | Application Programming Interface (Giao diện lập trình ứng dụng) |
| BPM | Beats Per Minute (Số phách mỗi phút) |
| CRUD | Create, Read, Update, Delete (Tạo, đọc, cập nhật, xóa dữ liệu) |
| DAW | Digital Audio Workstation (Trạm làm việc âm thanh số) |
| DSP | Digital Signal Processing (Xử lý tín hiệu số) |
| ERD | Entity-Relationship Diagram (Sơ đồ thực thể kết hợp) |
| HPR | Harmonic-to-Percussive Ratio (Tỷ lệ năng lượng hài âm trên bộ gõ) |
| IPC | Inter-Process Communication (Giao tiếp liên tiến trình) |
| JWT | JSON Web Token |
| LLM | Large Language Model (Mô hình ngôn ngữ lớn) |
| MIDI | Musical Instrument Digital Interface (Giao diện số cho nhạc cụ) |
| MIR | Music Information Retrieval (Truy xuất thông tin âm nhạc) |
| MPM | McLeod Pitch Method (Thuật toán ước lượng cao độ McLeod) |
| MVP | Minimum Viable Product (Sản phẩm khả dụng tối thiểu) |
| OMR | Optical Music Recognition (Nhận dạng bản nhạc quang học) |
| ONNX | Open Neural Network Exchange (Định dạng trao đổi mô hình học sâu mở) |
| RAG | Retrieval-Augmented Generation (Sinh văn bản tăng cường truy xuất) |
| RBAC | Role-Based Access Control (Kiểm soát truy cập theo vai trò) |
| REST | Representational State Transfer |
| RMS | Root Mean Square (Giá trị hiệu dụng biên độ tín hiệu âm thanh) |
| UI/UX | User Interface / User Experience (Giao diện / Trải nghiệm người dùng) |
| VRAM | Video Random Access Memory (Bộ nhớ đồ họa GPU) |
| YIN | YIN Pitch Estimation Algorithm (Thuật toán ước lượng cao độ YIN) |

---

## 10. TÓM LƯỢC

Bối cảnh: Người tự học đàn Piano và Keyboard thường muốn thực hành trực tiếp trên những bản nhạc yêu thích thay vì bị giới hạn trong kho bài mẫu cố định của giáo trình. Tuy nhiên, phần lớn người học chỉ có tệp âm thanh thông thường (.mp3, .wav) mà thiếu bản nhạc số MIDI để luyện tập. Việc tự chuẩn bị học liệu đòi hỏi thao tác rời rạc qua nhiều công cụ từ tách nhạc cụ, chuyển đổi âm thanh sang nốt nhạc đến lọc nhiễu, trong khi các dịch vụ chuyển âm trực tuyến làm phát sinh chi phí GPU máy chủ và rủi ro bản quyền khi tải nhạc cá nhân lên mạng. Ở chiều ngược lại, các ứng dụng luyện đàn phổ biến thường đóng kín kho bài; khi người chơi đánh sai, phần mềm chỉ báo đỏ vị trí nốt hoặc chấm điểm tổng quát mà chưa chỉ ra nguyên nhân kỹ thuật nằm ở thời điểm nhấn phím, thời lượng giữ phím hay cách dùng bàn đạp ngân.

Mục tiêu: Đề tài “**Xây dựng hệ thống hỗ trợ luyện tập nhạc cụ ứng dụng AI chuyển đổi âm thanh sang MIDI và tư vấn cá nhân hóa dựa trên RAG**” phục vụ người tự học Piano và Keyboard (từ mới làm quen đến trung cấp), người chơi nhạc cần tách nhạc cụ và biên tập MIDI, cùng quản trị viên hệ thống. Trọng tâm của đề tài là vòng lặp luyện tập thời gian thực, đo lường lỗi định lượng và tư vấn sửa lỗi kỹ thuật cá nhân hóa, kết hợp chuyển đổi âm thanh sang MIDI ngay trên máy người dùng để mở rộng nguồn bài tập. Hệ thống tổ chức mỗi bài hát thành một không gian luyện tập độc lập, cho phép duy trì nhiều bài tập song song trên giao diện nốt rơi trực quan (ứng dụng máy tính Windows), đi kèm trang quản trị web và hỗ trợ song ngữ Việt - Anh. Đề tài không triển khai chuyển đổi sang bản nhạc khuông cổ điển, nhận dạng ảnh bản nhạc, khóa học video, thanh toán trực tuyến, mạng xã hội hay ứng dụng di động.

Phương pháp: Hệ thống áp dụng kiến trúc lai ưu tiên xử lý cục bộ (Local-First) gồm ứng dụng máy tính (Tauri v2, lõi Rust, giao diện React 19/TypeScript), tiến trình AI cục bộ (Python 3.11 quản lý qua uv), máy chủ API (Rust Axum, PostgreSQL/pgvector, Firebase Auth) và SQLite ngoại tuyến. Thiết kế tách cứng Pha 1 và Pha 2: toàn bộ tệp âm thanh cá nhân chỉ xử lý trên máy người dùng theo hàng đợi tối đa một tác vụ, sau khi tách nốt xong sẽ thoát ngay để giải phóng VRAM về 0 MB. Ở Pha 1, tín hiệu đầu vào (tối đa 50 MB, 15 phút) đi qua chuẩn hóa tần số lấy mẫu, tách nguồn âm bằng HTDemucs v4 (phân đoạn tối đa 7,8 giây), kiểm định qua cổng Audio Pre-Flight Gate (librosa đo RMS và HPR) rồi nhận dạng nốt bằng Basic Pitch ONNX kèm biên tập Piano Roll và ghi nhận tỷ lệ sửa tay (Edit Rate). Ở Pha 2, lõi âm thanh Rust (cpal, rustysynth, midir) vận hành luyện tập ngoại tuyến 60 khung hình/giây cho ba nguồn đầu vào thống nhất (đàn MIDI 25 đến 88 phím, bàn phím máy tính và Microphone đơn âm có chuỗi lọc nhiễu Noise Gate, băng thông và ước lượng cao độ YIN/MPM), hỗ trợ ba chế độ Demo, Wait Mode, Play-Along cùng thuật toán chấm điểm hai trục theo thời điểm nhấn phím và độ dài giữ phím (có xét bàn đạp ngân CC64). Để tư vấn sửa lỗi, huấn luyện viên AI dùng RAG (pgvector 768 chiều và Gemini API) hoạt động trước khi đàn (phân tích tĩnh MIDI) và sau khi đàn (đọc nhật ký lỗi định lượng), áp dụng bốn lớp chống ảo giác (chỉ truy xuất tài liệu đã duyệt, ngưỡng từ chối cosine khởi điểm 0,65, kiểm tra lược đồ JSON và chỉ số ô nhịp, ưu tiên dữ liệu lỗi đo thực tế) kèm cơ chế dự phòng tất định khi ngoại tuyến và tạo nhanh bài tập lặp chậm (Micro-Drill). Song song đó, hồ sơ kỹ năng tự cập nhật sau mỗi buổi tập để xếp hạng bài gợi ý theo năm tham số; phân hệ quản trị web hỗ trợ quản lý tài khoản, duyệt bài mẫu, kiểm duyệt tri thức RAG và lưu nhật ký kiểm toán chỉ ghi thêm.

Kết quả: `[Chưa có — sẽ bổ sung sau khi hoàn tất cài đặt, kiểm thử và đo đạc thực nghiệm hệ thống.]`

Kết luận: `[Chưa có — sẽ bổ sung sau khi tổng hợp kết quả thực nghiệm và đánh giá hoàn chỉnh đề tài.]`

**Từ khóa:** Chuyển đổi âm thanh sang MIDI, luyện tập nhạc cụ thời gian thực, chấm điểm hai trục, RAG, xử lý cục bộ Local-First.

---

## 11. ABSTRACT

Context: Self-taught Piano and Keyboard learners often want to practice directly on songs they enjoy instead of staying within fixed textbook catalogs. However, most learners only have standard audio files (.mp3 or .wav) and lack clean MIDI scores for practice software. Preparing practice material manually requires chaining separate tools for stem separation, audio-to-MIDI transcription, and noise cleanup, while cloud transcription services incur GPU server costs and copyright risks when uploading personal recordings. Conversely, popular practice applications lock users into closed song libraries; when a learner makes a mistake, these apps typically highlight the wrong note or show an overall score without explaining whether the technical cause lies in onset timing, hold duration, or sustain pedal control.

Objective: This thesis builds an “**Instrument Practice Support System Applying AI Audio-to-MIDI Transcription and RAG-Based Personalized Coaching**” for self-taught Piano and Keyboard learners (from beginner to intermediate levels), musicians who need stem separation and MIDI editing, and system administrators. The core focus is the real-time practice loop, quantitative error measurement, and personalized corrective coaching, paired with local audio-to-MIDI transcription on the user's machine to expand practice material. Each song is organized as an independent practice workspace supporting multiple in-progress pieces in parallel through a Falling Notes desktop interface (Windows), alongside a web administration portal and bilingual Vietnamese - English support. The scope excludes automatic staff notation conversion, optical music recognition, video courses, online billing, social networking, and mobile applications.

Methodology: The system uses a hybrid Local-First architecture comprising a desktop application (Tauri v2, Rust core, React 19 and TypeScript UI), a local Python 3.11 AI sidecar managed with uv, an API server (Rust Axum, PostgreSQL/pgvector, Firebase Auth), and local SQLite storage. Phase 1 and Phase 2 are strictly separated: personal audio files remain on the user's machine and run in a single-job queue that exits immediately upon completion to release VRAM back to 0 MB. In Phase 1, audio inputs (up to 50 MB and 15 minutes) undergo sample-rate normalization, source separation with HTDemucs v4 (segments up to 7.8 seconds), signal checks via an Audio Pre-Flight Gate (librosa RMS and HPR), and note transcription with Basic Pitch ONNX, followed by Piano Roll editing that logs the manual Edit Rate. In Phase 2, the Rust audio engine (cpal, rustysynth, midir) runs offline practice at 60 fps across three unified inputs (25 to 88-key MIDI keyboards, computer keyboards, and monophonic microphones filtered by an RMS Noise Gate, bandpass filter, and YIN/MPM pitch estimation), supporting Demo, Wait Mode, and Play-Along with two-axis grading on onset timing and hold duration (accounting for Sustain Pedal CC64). For coaching, a RAG-based AI coach (768-dimensional pgvector and Gemini API) operates before playing (static MIDI analysis) and after playing (quantitative error logs), enforcing four anti-hallucination guardrails (verified documents only, an initial 0.65 cosine abstention threshold, JSON schema and bar-index validation, and priority for measured error logs), an offline deterministic fallback, and one-click slow practice loops (Micro-Drills). A dynamic skill profile updates after each session to rank recommended songs across five parameters, while the web portal manages accounts, public-domain songs, RAG documents, and an append-only audit log.

Results: `[Not yet available — to be completed after system implementation, testing, and experimental evaluation.]`

Conclusion: `[Not yet available — to be completed upon consolidating experimental results and final evaluation of the thesis.]`

**Keywords:** Audio-to-MIDI transcription, real-time instrument practice, two-axis grading, RAG, Local-First architecture.
