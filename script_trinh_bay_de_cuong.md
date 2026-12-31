# Kịch Bản Trình Bày Đề Cương Luận Văn Tốt Nghiệp (5–7 Phút)

> **Bối cảnh:** Báo cáo đề cương / xin duyệt ý tưởng với Giảng viên Hướng dẫn (GVHD) — Khoa Công nghệ phần mềm, Trường CNTT&TT, Đại học Cần Thơ.  
> **Tên đề tài (Tiếng Việt):** *Xây dựng hệ thống hỗ trợ luyện tập nhạc cụ ứng dụng AI chuyển đổi âm thanh sang MIDI và tư vấn cá nhân hóa dựa trên RAG*  
> **Tên đề tài (Tiếng Anh):** *Building an Instrument Practice Support System Applying AI Audio-to-MIDI Transcription and RAG-Based Personalized Coaching*  
> **Tên sản phẩm minh họa:** **LexiStudio** (Kiến trúc Hybrid Local-First Desktop App + Backend RAG + Web Admin)

---

## Bảng phân bổ thời gian trình bày

| Phần | Nội dung chính | Thời lượng |
| :--- | :--- | :---: |
| **1. Mở đầu** | Đặt vấn đề, khoảng trống của các công cụ hiện tại & tên đề tài | `0:00 – 1:00` |
| **2. Ý tưởng & Chức năng** | Quy trình nghiệp vụ khép kín 4 giai đoạn của LexiStudio | `1:00 – 2:45` |
| **3. Ứng dụng AI & Kiến trúc** | 3 tầng AI (MIR cục bộ, DSP, RAG chống ảo giác) & kiến trúc Local-First 2 pha | `2:45 – 4:45` |
| **4. Phạm vi, Thực nghiệm & Demo** | Giới hạn In-Scope/Out-of-Scope, chỉ số đánh giá & kịch bản mở Prototype | `4:45 – 6:15` |
| **5. Kết thúc & Xin góp ý** | Chốt đề cương và mở phần trao đổi với GVHD | `6:15 – 6:45` |

---

## Phần 1 — Mở đầu & Lý do chọn đề tài (`0:00 – 1:00`)

> **[Slide 1–2: Tên đề tài & Bối cảnh bài toán]**

**Lời trình bày:**

"Em chào thầy/cô. Hôm nay em xin phép trình bày ý tưởng đề cương Luận văn Tốt nghiệp với tên đề tài dự kiến là: **'Xây dựng hệ thống hỗ trợ luyện tập nhạc cụ ứng dụng AI chuyển đổi âm thanh sang MIDI và tư vấn cá nhân hóa dựa trên RAG'**, với tên sản phẩm minh họa là **LexiStudio**.

Xuất phát từ một vấn đề rất thực tế của người tự học đàn Piano và người làm nhạc hiện nay: khi có một file nhạc `.mp3` hoặc `.wav` yêu thích nhưng không có bản sheet hay file MIDI chuẩn, người học buộc phải nhảy qua rất nhiều công cụ rời rạc — ví dụ dùng **UVR** để tách nhạc nền, sang **Klangio** hay **Basic Pitch** để bóc nốt, đưa vào phần mềm DAW để sửa lại các nốt AI bắt nhầm, rồi lại mở **Synthesia** hay **Yousician** để tập phím.

Các hệ thống hiện có đều bị đứt gãy ở 3 điểm:
1. Các công cụ chuyển âm cloud như **Klangio** tốn phí GPU server và phát sinh rủi ro bản quyền khi người dùng phải tải file nhạc cá nhân lên mạng.
2. Các ứng dụng luyện đàn như **Synthesia** hay **Yousician** chỉ giới hạn trong kho bài dựng sẵn, không cho nạp bài bất kỳ kèm chỉnh sửa nốt.
3. Sau khi tập xong, người học chỉ nhận được điểm số chung chung chứ **không biết nguyên nhân kỹ thuật** vì sao mình đánh trễ nhịp hay sai ngón, và nên tập lại đoạn nào trước.

Vì vậy, em đề xuất xây dựng **LexiStudio** nhằm khép kín toàn bộ quy trình này trong một hệ thống thống nhất."

---

## Phần 2 — Ý tưởng cốt lõi & Các chức năng chính (`1:00 – 2:45`)

> **[Slide 3–4: 5-Step Onboarding, 2 chế độ học & Vòng đời nghiệp vụ 4 giai đoạn]**

**Lời trình bày:**

"Ý tưởng cốt lõi của hệ thống là kết hợp **2 lối đi học tập song song** trên cùng một **vòng đời nghiệp vụ khép kín 4 giai đoạn**:

- **Bước khởi đầu — Onboarding 5 bước & Lộ trình cá nhân hóa (Guided Learning Path):**  
  Khi mới mở app (tương tự chuẩn Simply Piano / flowkey / Yousician), người dùng trả lời 5 nhóm câu hỏi ngắn: *(1) Trình độ hiện tại*, *(2) Mục tiêu học* (giải trí, đệm hát, đọc sheet, nhạc lý, cổ điển), *(3) Loại nhạc cụ* (đàn cơ, đàn điện, MIDI controller, phím ảo), *(4) Cách kết nối* (Micro, USB/Bluetooth MIDI, bàn phím máy tính), và *(5) Thời lượng tập/ngày, nhóm tuổi & gu nhạc*. Từ đó hệ thống tự động thiết lập thiết bị đầu vào, khởi tạo **Hồ sơ kỹ năng động** và để AI sắp xếp sẵn một **Lộ trình học theo chặng** từ kho bài mẫu đã kiểm duyệt — song song với quyền **Tập bất kỳ bài hát nào mình thích** bằng cách nạp file `.mp3`/`.wav`.

- **Giai đoạn 1 — Chuẩn hóa, Kiểm định đầu vào (Pre-Flight Gate) & Biên tập Piano Roll:**  
  Khi người dùng nạp file `.mp3`/`.wav`, AI chạy cục bộ tách stem và kiểm định tín hiệu (**Audio Pre-Flight Gate**): nếu bài có Piano/nhạc đệm rõ thì bóc đa âm 2 tay; nếu bài chỉ có giọng hát (*a cappella*) hoặc không có Piano, hệ thống chủ động cảnh báo và gợi ý chuyển sang chế độ **Bóc giai điệu giọng hát (`Vocal Melody → Piano Lead` đơn âm)**; nếu file chỉ có trống/nhiễu thì cảnh báo độ tin cậy thấp để tránh đổ nốt rác vào màn hình. Sau đó, người dùng biên tập trên **Piano Roll** (nghe song song Audio gốc + MIDI, lọc nốt nhiễu, *Quantize*, chỉnh BPM `×2 / ÷2`, lưu lịch sử phiên bản và xuất `.mid`).

- **Giai đoạn 2 — Luyện tập thời gian thực trên 3 luồng đầu vào thống nhất:**  
  Từ bản MIDI đã chốt, người dùng tập ngay trên giao diện nốt rơi (*Falling Notes*) 60 khung hình/giây kèm bộ tiếng đàn **Salamander Grand Piano**. Hệ thống chuẩn hóa 3 nguồn đầu vào về cùng một luồng sự kiện:
  1. Đàn **USB / Bluetooth MIDI** thật;
  2. **Bàn phím máy tính** (chế độ Chromatic kiểu FL Studio và chế độ *Scale Lock* khóa theo giọng bài hát cho người chưa có đàn);
  3. **Microphone** (dùng cho giai điệu đơn âm).  
  Người học có 2 chế độ: **Wait Mode** (đàn chờ bấm đúng phím mới chạy tiếp để vỡ bài) và **Play-Along Mode** (chấm điểm **2 trục** theo mili-giây: *Trục 1 — thời điểm bấm NoteOn:* `Perfect / Early / Late / Miss`; *Trục 2 — thời lượng giữ nốt kéo dài NoteOff:* `Early Release` nếu ngưng quá sớm `< 65%` độ dài chuẩn và `Overhold` nếu giữ quá lâu `> +250ms` lấn sang nốt sau, có tính Sustain Pedal `CC64`). Toàn bộ lỗi được ghi nhận theo từng ô nhịp.

- **Giai đoạn 3 — Chẩn đoán lỗi bằng RAG & Giao bài tập vi mô (Micro-Drill):**  
  Sau buổi tập, hệ thống tổng hợp bản đồ ô nhịp sai và Hồ sơ kỹ năng động (*Rhythm, Fingering, Chord Transition, Voicing*) để AI Coach phân tích nguyên nhân cụ thể, đồng thời **tự động sinh một Micro-Drill** — tức là cấu hình sẵn vòng lặp A–B ngay tại các ô nhịp sai ở tốc độ chậm (ví dụ 70%) để người dùng bấm tập lại chỉ bằng một cú nhấp chuột.

- **Giai đoạn 4 — Phân hệ Quản trị Web Admin:**  
  Dành cho quản trị viên quản lý tài khoản phân quyền RBAC, kiểm duyệt kho bài mẫu bản quyền mở (*Public Domain*), cập nhật tài liệu nhạc lý đã kiểm duyệt cho kho RAG và theo dõi Dashboard chất lượng AI."

---

## Phần 3 — Ứng dụng AI & Kiến trúc Kỹ thuật phần mềm (`2:45 – 4:45`)

> **[Slide 5–6: 3 tầng AI ứng dụng & Kiến trúc Hybrid Local-First 2 pha]**

**Lời trình bày:**

"Về mặt kỹ thuật và ứng dụng AI, đề tài không dừng ở việc gọi một chatbot API đơn thuần mà kết hợp **3 lớp kỹ thuật AI/DSP** gắn chặt với kiến trúc phần mềm **Hybrid Local-First**:

1. **Tầng AI Học sâu cục bộ (Audio-to-MIDI — MIR):**  
   Hệ thống dùng **HTDemucs v4** để tách stem (xử lý phân đoạn 7–8 giây để không bị tràn bộ nhớ trên máy 4GB VRAM) và **Basic Pitch (ONNX)** để chuyển âm đa âm sang MIDI — có đối chứng thực nghiệm với **MuScriptor Small** và dùng **librosa** để dò nhịp động (*Dynamic Tempo Map*). Ngoài ra, khi người dùng sửa nốt trên Piano Roll, hệ thống ghi nhận cặp dữ liệu *(AI dự đoán → người dùng sửa)* theo cơ chế **Active Learning Telemetry** để định lượng tỷ lệ sửa tay (*Edit Rate*).

2. **Tầng xử lý tín hiệu thời gian thực (DSP):**  
   Khi người dùng tập qua Microphone, hệ thống dùng thuật toán **YIN / MPM** để ước lượng cao độ cơ bản theo thời gian thực ở tầng lõi Rust mà không cần gọi mô hình nặng.

3. **Tầng AI Coach dựa trên Data-Grounded RAG (`PostgreSQL + pgvector`):**  
   Để khắc phục tình trạng ảo giác (*hallucination*) khi LLM tư vấn nhạc lý, em thiết kế **4 lớp rào chắn chống ảo giác**:
   - *Thứ nhất (Abstention Threshold):* Nếu điểm tương đồng cosine với kho tài liệu nhạc lý thấp hơn `0.65`, hệ thống chủ động từ chối trả lời thay vì bịa đặt.
   - *Thứ hai (JSON Schema & Bar Validator):* Mọi bài tập Micro-Drill sinh ra phải hợp lệ về cấu trúc JSON và số ô nhịp thực tế của bài hát.
   - *Thứ ba (Knowledge Governance):* Chỉ truy vấn các tài liệu nhạc lý đã được Admin kiểm duyệt (`is_verified = true`).
   - *Thứ tư (Truth Priority):* Luôn đặt dữ liệu lỗi định lượng từ buổi tập (`note_error_logs`) làm nguồn sự thật cao hơn suy đoán của LLM.

Về mặt **Kiến trúc Kỹ thuật phần mềm**, em chọn **Hybrid Local-First** với Desktop App (`Tauri v2` + `React 19` + lõi `Rust` dùng `rustysynth`/`cpal`) kết hợp Backend REST API mỏng (`PostgreSQL + pgvector`):
- File âm thanh nặng `.mp3`/`.wav` nằm hoàn toàn trên máy người dùng — vừa **0 đồng chi phí GPU server**, vừa **đảm bảo bản quyền**.
- Đặc biệt, tầng Desktop tách cứng **2 pha tài nguyên**: **Pha 1** khởi chạy tiến trình phụ `ai-sidecar` xử lý tuần tự rồi **tự hủy (`exit 0`) để giải phóng 100% VRAM về 0 MB**, đảm bảo **Pha 2** luyện tập thời gian thực chạy nhẹ dưới 700MB RAM với độ trễ âm thanh mục tiêu dưới 20ms."

---

## Phần 4 — Phạm vi thực hiện, Đánh giá thực nghiệm & Demo Prototype (`4:45 – 6:15`)

> **[Slide 7: Phạm vi In-Scope / Out-of-Scope & Kế hoạch đánh giá]**

**Lời trình bày:**

"Để đảm bảo tính khả thi trong thời gian làm luận văn, em giới hạn phạm vi rất rõ ràng:
- **Trong phạm vi (In-Scope):** Hoàn thiện trọn vẹn luồng 4 giai đoạn trên Desktop App + Backend `pgvector` + Web Admin; hỗ trợ chấm điểm đa âm qua MIDI/Bàn phím và đơn âm qua Micro.
- **Ngoài phạm vi (Out-of-Scope — đưa vào hướng phát triển):** Không làm tái tổng hợp sóng âm gốc đa âm như công nghệ DNA của Melodyne, không chấm điểm hợp âm đa âm trực tiếp qua Micro (do nhiễu họa âm và vang phòng), và tách phần thanh toán/gói dịch vụ ra khỏi lõi MVP.

Về **đánh giá thực nghiệm (Benchmark)**, em dự kiến đo 3 nhóm chỉ số định lượng:
1. Chất lượng chuyển âm trên tập bài mẫu: **F1-Score** và tỷ lệ nốt phải sửa tay (**Edit Rate**).
2. Hiệu năng hệ thống thời gian thực: độ trễ âm thanh (**Latency ms**), mức tiêu thụ **RAM/VRAM** giữa Pha 1 và Pha 2.
3. Chất lượng RAG Coach: tỷ lệ trung thực (**Faithfulness**), độ bao phủ ngữ cảnh (**Context Recall**) và tỷ lệ từ chối đúng câu hỏi ngoài phạm vi (**Abstention Accuracy**)."

### Kịch bản Demo nhanh Prototype (~45 giây)

> **[Chuyển sang cửa sổ Prototype `http://localhost:5178/`]**

1. **Tab `Dự án`:** Mở nhanh **Onboarding 5 bước** để chọn trình độ/thiết bị → hệ thống cập nhật **Lộ trình học cá nhân hóa** song song với thư viện bài tự do; sau đó bấm **Import Audio → MIDI**, thử chọn kịch bản *"Chỉ có giọng hát (Vocal-only)"* để minh họa **Audio Pre-Flight Gate** cảnh báo & chuyển sang chế độ *Vocal Melody* cùng tiến trình AI Sidecar tự giải phóng VRAM về `0 MB`.
2. **Tab `Piano Roll`:** Bấm **Lọc nhiễu** & **Quantize**, chỉ vào bảng thống kê *Active Learning Telemetry* (`Edit Rate`) và nút xuất `.mid`.
3. **Tab `Luyện tập`:** Chuyển nhanh giữa **Wait Mode / Play-Along**, chỉnh **Speed / Tempo BPM / Octave**, bấm vài phím trên bàn phím cuộn `C0–C10` (nghe tiếng đàn trực tiếp) rồi bấm **Phân tích RAG →**.
4. **Tab `AI Coach`:** Chỉ vào **Bản đồ lỗi theo ô nhịp**, **Tài liệu trích dẫn `pgvector`**, bấm nút **Test Abstention** để chứng minh rào chắn `< 0.65`, và bấm **Chạy Micro-Drill** để thấy hệ thống tự động quay lại trang Luyện tập với vòng lặp A–B đã thiết lập sẵn.

---

## Phần 5 — Kết thúc & Xin ý kiến GVHD (`6:15 – 6:45`)

**Lời trình bày:**

"Trên đây là toàn bộ ý tưởng, phạm vi chức năng, kiến trúc ứng dụng AI và bản prototype minh họa cho đề tài **'Xây dựng hệ thống hỗ trợ chuyển âm Audio-to-MIDI và luyện tập nhạc cụ thời gian thực tích hợp trợ lý AI dựa trên mô hình RAG'**. Em rất mong nhận được góp ý của thầy/cô về tên đề tài, phạm vi triển khai cũng như các tiêu chí đánh giá thực nghiệm để em hoàn thiện đề cương chính thức. Em xin cảm ơn thầy/cô."

---

## Phụ lục — 5 Câu hỏi GVHD thường hỏi & Gợi ý trả lời ngắn gọn

1. **Hỏi:** *Tại sao em chạy AI chuyển âm ở máy người dùng (Local-First) thay vì đưa lên server?*  
   **Trả lời:** Có 3 lý do thực tế: (1) File nhạc `.mp3`/`.wav` có vấn đề bản quyền nên giữ cục bộ an toàn hơn; (2) Chi phí thuê GPU server cho `HTDemucs` + `Basic Pitch` rất cao trong khi máy cá nhân hoàn toàn chạy được dạng batch offline theo từng bài; (3) Tách cứng Pha 1 (`ai-sidecar` tự thoát trả VRAM) giúp Pha 2 luyện đàn không bị giật lag.

2. **Hỏi:** *Nếu LLM / RAG tư vấn sai kiến thức nhạc lý hoặc bịa ra ô nhịp không tồn tại thì xử lý thế nào?*  
   **Trả lời:** Em áp dụng 4 lớp rào chắn: chỉ truy vấn tài liệu nhạc lý đã được Admin kiểm duyệt (`is_verified = true`), từ chối trả lời nếu cosine similarity `< 0.65` (*Abstention*), bắt buộc đầu ra Micro-Drill qua bộ kiểm định JSON Schema & kiểm tra số ô nhịp hợp lệ, và luôn lấy dữ liệu lỗi thực tế từ `note_error_logs` làm chuẩn.

3. **Hỏi:** *Đề tài có cả Desktop App (Tauri/Rust), AI Sidecar, Backend RAG và Web Admin — liệu khối lượng có quá sức 1 sinh viên không?*  
   **Trả lời:** Em đã kiểm soát rủi ro phạm vi ngay từ đầu: lõi thuật toán dùng mô hình pretrained (`HTDemucs`, `Basic Pitch`) đóng gói qua ONNX/Python chứ không tự train từ đầu; Backend REST API làm mỏng (chỉ đồng bộ MIDI nhẹ và RAG, không lưu file audio); các tính năng ngoài lõi như Billing/Subscription và MCP được xếp vào nhóm tùy chọn mở rộng, không chặn tiến độ MVP.

4. **Hỏi:** *Đề tài của em khác gì so với các ứng dụng nổi tiếng như Synthesia, Yousician hay Klangio?*  
   **Trả lời:** Klangio chỉ dừng ở chuyển âm cloud trả phí, không có luồng luyện tập; Synthesia/Yousician chỉ cho tập bài có sẵn và không cho chỉnh sửa MIDI. LexiStudio nối liền 3 khâu trong một vòng lặp khép kín: **tự chuyển âm cục bộ → sửa nốt Human-in-the-Loop → tập chấm điểm ms & sinh Micro-Drill bằng RAG**.

5. **Hỏi:** *Em sẽ chứng minh hệ thống hoạt động hiệu quả bằng cách nào khi bảo vệ Hội đồng?*  
   **Trả lời:** Em sẽ đánh giá định lượng trên 3 trục: (1) Độ chính xác chuyển âm (`F1-Score` và `Edit Rate` trên tập bài Piano chuẩn); (2) Hiệu năng kỹ thuật (`Latency < 20ms`, `RAM < 700MB`, `VRAM = 0MB` ở Pha 2); và (3) Độ tin cậy của RAG (`Faithfulness`, `Context Recall`, và bộ test case ngoài phạm vi cho `Abstention`).

6. **Hỏi:** *Nếu người dùng nạp một bài hát chỉ có giọng hát (không có Piano) hoặc toàn trống/EDM thì AI bóc MIDI ra tùm lum sẽ xử lý thế nào?*  
   **Trả lời:** Em xử lý bằng cơ chế **Audio Pre-Flight Gate (Fail-Safe)**: sau bước tách stem `HTDemucs`, `librosa` đo năng lượng RMS và tỷ lệ hài âm/gõ của từng track. Nếu track nhạc đệm trống mà track `vocals` rõ, app cảnh báo và gợi ý chuyển sang chế độ **Vocal Melody → Piano Lead** (lọc đơn âm cho tay phải); nếu cả hai đều thiếu cao độ rõ ràng, hệ thống báo *Low Pitch Confidence* trước khi đưa vào Piano Roll thay vì xuất nốt rác.

