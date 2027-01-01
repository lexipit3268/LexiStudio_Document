---
status: draft
version: 2.0
updated: 2027-01-01
source: Quy ước học thuật & Kinh nghiệm bảo vệ Luận văn CNPM ĐHCT + Hướng 2+
---

# Bảng Căn cứ Tham số, Ngưỡng & Chỉ tiêu Thiết kế — LexiStudio

> **Quy ước bắt buộc:** Mọi con số, ngưỡng, biến số, trọng số và chỉ tiêu hiệu năng xuất hiện trong đặc tả (`business-rules.md`, `non-functional-requirements.md`, `ai-integration.md`), mã nguồn và báo cáo Luận văn đều phải được ghi nhận tại đây gồm đủ 4 yếu tố: **(1) Giá trị**, **(2) Giải thích**, **(3) Nguồn căn cứ**, và **(4) Nguyên nhân chọn + Phương pháp thực nghiệm kiểm chứng**.
>
> **Phân loại mức độ căn cứ (để trả lời trung thực trước Hội đồng):**
> - **`[Chuẩn / Học thuật]`**: Có nguồn từ tiêu chuẩn kỹ thuật, bài báo khoa học hoặc đặc tả chính thức của mô hình/API.
> - **`[Giới hạn phần cứng]`**: Bắt nguồn trực tiếp từ ràng buộc tài nguyên máy phổ thông (GPU 4 GB VRAM, màn hình 60 Hz, bộ nhớ Desktop, số phím đàn MIDI).
> - **`[Khởi điểm thực nghiệm]`**: Giá trị thiết kế ban đầu (*Engineering Baseline / Heuristic*) được chọn có lý do rõ ràng, **bắt buộc phải chạy thực nghiệm tinh chỉnh (*Threshold Sweep / Ablation Study*)** trước khi chốt số liệu cuối cùng trong báo cáo.

---

## 1. Tham số Audio / MIDI Thời gian thực & Hiệu năng (Pha 2)

| Tham số / Chỉ tiêu | Giá trị | Loại căn cứ | Giải thích & Nguồn căn cứ | Nguyên nhân chọn & Cách kiểm chứng khi bảo vệ |
| :--- | :---: | :---: | :--- | :--- |
| **Độ trễ Audio/MIDI Realtime** | `< 20 ms` | `[Chuẩn / Học thuật]` | Ngưỡng độ trễ tối đa mà người chơi nhạc cụ chưa cảm nhận rõ sự tách rời giữa thao tác bấm phím và âm thanh phát ra. Tham chiếu: *Wessel & Wright (2002), "Problems and Prospects for Intimate Musical Control of Computers" (Computer Music Journal)* nêu ngưỡng lý tưởng `≤ 10 ms` và ngưỡng chấp nhận cho tương tác nhạc cụ phổ thông khoảng `10–20 ms`. | Trên Windows dùng WASAPI Shared (không bắt buộc driver ASIO chuyên dụng), mức `< 20 ms` khả thi về kỹ thuật và đủ mượt cho người tự học. **Đo kiểm:** ghi timestamp `Instant::now()` tại `midir` callback đến audio output callback của `cpal` (báo cáo `mean`, `p95`, `max` trên 1.000 sự kiện). |
| **Tốc độ khung hình Canvas** | `60 fps` (`< 16.67 ms/frame`) | `[Giới hạn phần cứng]` | Chuẩn tần số quét phổ biến nhất của màn hình máy tính (`60 Hz`, tương ứng `1000 / 60 ≈ 16.67 ms` mỗi khung hình). | Nốt rơi Piano Roll cần chuyển động liên tục không giật để người học canh phách chính xác. **Đo kiểm:** Chrome DevTools / WebView2 Performance trace khi phát bài mật độ cao trên máy test thực tế (ghi rõ cấu hình CPU/GPU tích hợp vs rời). |
| **Ngân sách RAM Pha 2** | `< 700 MB` | `[Giới hạn phần cứng]` | Tổng bộ nhớ tiến trình Desktop App (Tauri WebView2 + Rust Core + SoundFont `.sf3` khoảng 30–50 MB) khi đang luyện tập. | Đặt mục tiêu nhẹ hơn rõ rệt so với app Electron truyền thống và đảm bảo chạy ổn định trên laptop sinh viên 8 GB RAM. **Đo kiểm:** Windows Task Manager / Performance Monitor đo trung bình 5 phút luyện tập. |
| **VRAM Pha 2** | `0 MB` | `[Giới hạn phần cứng]` | Toàn bộ VRAM phải được giải phóng sau khi kết thúc Pha 1 (`ai-sidecar`). | Tránh tranh chấp tài nguyên GPU với WebView2 Canvas 60fps trên máy có GPU 4 GB VRAM. **Đo kiểm:** chụp log `nvidia-smi` tại 3 mốc: Trước Import → Đang chạy Pha 1 → Sau khi `ai-sidecar` `exit(0)`. |

---

## 2. Tham số AI Sidecar & Audio Pre-Flight Gate (Pha 1)

| Tham số / Chỉ tiêu | Giá trị | Loại căn cứ | Giải thích & Nguồn căn cứ | Nguyên nhân chọn & Cách kiểm chứng khi bảo vệ |
| :--- | :---: | :---: | :--- | :--- |
| **Giới hạn file Audio đầu vào** | `≤ 50 MB`, `≤ 15 phút` | `[Giới hạn phần cứng]` | Ngưỡng chặn file audio nhập vào (`BR-MIR-01`). Một bản nhạc `.mp3` 320 kbps dài 15 phút có dung lượng khoảng 36 MB; `.wav` 44.1 kHz ngắn khoảng 4–5 phút cũng nằm trong ngưỡng 50 MB. | Tránh tràn RAM/ổ đĩa tạm khi giải mã sang waveform `.wav` 44.1 kHz stereo và tránh thời gian tách stem kéo dài bất thường trên CPU/GPU phổ thông. |
| **Số job AI chạy đồng thời** | `max = 1` | `[Giới hạn phần cứng]` | Hàng đợi tuần tự (`BR-MIR-02`), chỉ chạy 1 tiến trình `ai-sidecar` tại 1 thời điểm. | `HTDemucs v4` cần khoảng `2–3.5 GB VRAM`; chạy 2 job song song sẽ gây lỗi `CUDA Out of Memory` ngay trên GPU 4 GB. |
| **Độ dài phân đoạn `HTDemucs`** | `segment ≤ 7.8 s` | `[Chuẩn / Học thuật]` | Tham số kiến trúc của *Hybrid Transformer Demucs v4* (*Rouard et al., ICASSP 2023*): mô hình mặc định huấn luyện và suy luận tối ưu với cửa sổ tối đa `7.8 s`. | Đảm bảo đúng miền huấn luyện của mô hình đồng thời khống chế đỉnh tiêu thụ VRAM `< 4 GB`. **Đo kiểm:** đo `peak_vram_mb` bằng `nvidia-smi` / `torch.cuda.max_memory_allocated()`. |
| **Chiều dài nốt tối thiểu chế độ Easy Piano** | `< 120 ms` (lọc bỏ) | `[Khởi điểm thực nghiệm]` | Ở tốc độ phổ biến 100–120 BPM, nốt móc kép (1/16) dài khoảng `125–150 ms`; các nốt ngắn hơn `120 ms` trong kết quả Basic Pitch thường là nhiễu chuyển tiếp (*transient/ornament noise*). | Giúp người mới tập (`Easy Filter`) không bị rối bởi các nốt rác siêu ngắn. **Đo kiểm:** so sánh `Edit Rate` của người dùng giữa ngưỡng `80 / 100 / 120 / 150 ms`. |
| **Ngưỡng lọc nốt ma `Basic Pitch` (`onset/frame threshold`)** | Mặc định thư viện (`0.5` / `0.3`) *(tinh chỉnh thực nghiệm)* | `[Khởi điểm thực nghiệm]` | Hai ngưỡng xác suất của `Basic Pitch ONNX` (*Bittner et al., ICASSP 2022*) kiểm soát độ nhạy phát hiện khởi phát nốt và độ dài khung nốt. | Giảm hiện tượng nốt ma (*ghost notes*) sinh ra từ tạp âm nền và bồi âm phụ (*overtones*). **Đo kiểm:** quét ngưỡng trên tập bài mẫu đối chiếu để tối ưu `F1-Score` và giảm `Edit Rate`. |
| **Chuỗi lọc nhiễu Microphone Pha 2 (`Noise Gate`, `Bandpass`, `Debounce`)** | Bandpass `80 Hz – 4.2 kHz`; Noise Gate RMS & Debounce *(hiệu chuẩn thực nghiệm)* | `[Chuẩn / Học thuật]` + `[Khởi điểm thực nghiệm]` | Dải `80 Hz – 4.2 kHz` bao phủ từ nốt `E2` (~82 Hz) đến `C8` (~4186 Hz) của đàn Piano, cắt bỏ tiếng ù điện/quạt (`< 80 Hz`) và tiếng rít cao tần (`> 4.2 kHz`). Kết hợp *Noise Gate* (RMS) và ngưỡng tin cậy chu kỳ `YIN/MPM` (*de Cheveigné & Kawahara, 2002*) + ổn định khung (*debounce*). | Tránh tạp âm phòng kích hoạt nhầm `NoteOn` khi luyện tập bằng Microphone đơn âm. **Đo kiểm:** thử nghiệm trong môi trường phòng thực tế (có quạt/tiếng ồn nhẹ) đo tỷ lệ kích hoạt nhầm (*False Trigger Rate*). |
| **Ngưỡng RMS & HPR của Pre-Flight Gate** | `[Chờ hiệu chuẩn thực nghiệm]` | `[Khởi điểm thực nghiệm]` | Tỷ lệ năng lượng *Harmonic-to-Percussive Ratio (HPR)* (dùng `librosa.effects.hpss`, *Fitzgerald 2010*) và độ lớn RMS trên stem `other/piano` để phân loại `piano_rich` / `vocal_only` / `low_pitch_confidence`. | Ngăn tình huống "garbage in, garbage out" khi người dùng nạp bản thu chỉ có giọng hát hoặc tiếng trống. **Đo kiểm:** hiệu chuẩn ngưỡng trên bộ mẫu test (bài có piano, bài acapella chỉ giọng hát, bài chỉ trống/nhiễu) để đạt độ chính xác phân loại cao nhất. |

---

## 3. Tham số Chấm điểm 2 trục, Đề xuất Trang chủ & Thiết bị (`BR-PRAC`, `BR-ONB`)

| Tham số / Chỉ tiêu | Giá trị | Loại căn cứ | Giải thích & Nguồn căn cứ | Nguyên nhân chọn & Cách kiểm chứng khi bảo vệ |
| :--- | :---: | :---: | :--- | :--- |
| **Cửa sổ Trục 1 — `Perfect` (`abs(Δonset)`)** | `≤ ±45 ms` | `[Chuẩn / Học thuật]` | Tham chiếu trực tiếp chuẩn đánh giá phát hiện khởi phát nốt của **MIREX / `mir_eval`** (*Raffel et al., ISMIR 2014*: cửa sổ đánh giá Onset tiêu chuẩn là **`±50 ms`**). | Siết nhẹ còn `±45 ms` để người học rèn độ chắc nhịp (tương đương chuẩn `Great/Perfect` của các hệ thống học nhạc & trò chơi nhịp điệu). |
| **Cửa sổ Trục 1 — `Early` / `Late` / `Miss`** | `45 ms < abs(Δonset) ≤ 110 ms` (quá `+110 ms` → `miss`) | `[Khởi điểm thực nghiệm]` | Ngưỡng biên nhận diện lệch nhịp trước khi tính là bỏ sót nốt (`BR-PRAC-02`). Ở 120 BPM, nửa phách (móc đơn) dài `250 ms`; `±110 ms` giữ cửa sổ nhỏ hơn một nửa khoảng cách giữa 2 nốt móc đơn liên tiếp để tránh khớp nhầm sang nốt kế tiếp. | Cân bằng giữa độ khoan dung cho người mới học và tránh chấm nhầm nốt liền kề. **Đo kiểm:** kiểm thử trên các bản MIDI 60–140 BPM để đảm bảo không chồng lấn cửa sổ. |
| **Ngưỡng độ dài kích hoạt Trục 2 (`Hold Duration`)** | `expected_duration_ms ≥ 450 ms` | `[Khởi điểm thực nghiệm]` | Chỉ chấm lỗi giữ nốt (`early_release` / `overhold`) với các nốt kéo dài (tương đương nốt đen/nốt trắng ở nhịp chậm–trung bình: ở 120 BPM, nốt đen = `500 ms`; ở 100 BPM = `600 ms`). | Nốt ngắn (móc đơn/móc kép) bản chất đã bấm-nhả rất nhanh; áp Trục 2 lên nốt ngắn sẽ gây phạt oan. |
| **Ngưỡng `early_release` & `overhold`** | `hold_ratio < 0.65` (không đạp `CC64`) · `release_offset_ms > +250 ms` | `[Khởi điểm thực nghiệm]` | Nếu người chơi nhả phím khi chưa giữ đủ 65% thời lượng nốt (mà không đạp Sustain Pedal `CC64`) → đứt câu (`early_release`); giữ lố quá `250 ms` → đè sang nốt sau (`overhold`). | Khắc phục điểm mù của các hệ thống chỉ chấm `NoteOn`. **Đo kiểm:** kiểm thử thực tế với người chơi thử trên các nốt trắng/nốt tròn có và không có Sustain Pedal để tinh chỉnh nếu cần. |
| **Dải BPM hợp lệ trên Piano Roll** | `40 – 220 BPM` | `[Chuẩn / Học thuật]` | Bao phủ toàn bộ dải ký hiệu nhịp âm nhạc cổ điển và hiện đại từ *Grave* (~40 BPM) đến *Prestissimo* (~200–220 BPM). | Ngăn lỗi nhập liệu vô lý (`BPM = 10` hay `500`) làm hỏng lưới ô nhịp (`US-05`). |
| **Ngưỡng hoàn thành chặng gợi ý** | `accuracy_score ≥ 75%` | `[Khởi điểm thực nghiệm]` | Điều kiện chuyển chặng gợi ý `current → completed` (`BR-ONB-03`) khi đạt tốc độ `≥ target_tempo_pct` (lộ trình gợi ý không khóa cứng quyền mở bài tự do). | Đủ nghiêm để đảm bảo người học nắm được phần lớn bài trước khi hoàn thành chặng, nhưng không quá gắt (như 95%) gây nản cho người tự học. |
| **Trọng số đề xuất bài Trang chủ (5 tham số)** | Độ khó `35%` · Kỹ năng yếu `30%` · Gu nhạc `15%` · Tương thích phím `10%` · Thời lượng/BPM `10%` | `[Khởi điểm thực nghiệm]` | Hệ chấm điểm tuyến tính minh bạch (`BR-ONB-01`) dùng để xếp hạng kho bài `approved` trên Trang chủ thay vì mô hình ML hộp đen trong giai đoạn ít dữ liệu (*cold-start*). | Ưu tiên tuyệt đối sự vừa sức (Độ khó + Kỹ năng yếu chiếm `65%`) trước sở thích cá nhân và phần cứng (`35%`). **Đo kiểm:** đánh giá mức độ phù hợp gợi ý trên kịch bản hồ sơ mẫu (người mới 25 phím, người trung cấp 61 phím...) và tinh chỉnh trọng số khi thử nghiệm người dùng. |
| **Ngưỡng phân loại số phím bài hát (`required_keys`)** | `25 / 37 / 49 / 61 / 88` phím (từ `max_midi_note - min_midi_note + 1`) | `[Giới hạn phần cứng]` | Các kích thước chuẩn công nghiệp của đàn MIDI Controller và Piano điện tử hiện hành (`25` phím = 2 quãng tám `C3–C5`, `49` = 4 quãng tám, `61` = 5 quãng tám, `88` = Piano đầy đủ). | Giúp người dùng đối chiếu trực tiếp bài hát với thiết bị mình có (kể cả khi dùng `Octave +/-` trên MIDI mini 25 phím) mà không cần ẩn phím trên UI Piano Roll. |

---

## 4. Tham số RAG AI Coach & 4 Lớp Chống Ảo giác (`BR-RAG`)

| Tham số / Chỉ tiêu | Giá trị | Loại căn cứ | Giải thích & Nguồn căn cứ | Nguyên nhân chọn & Cách kiểm chứng khi bảo vệ |
| :--- | :---: | :---: | :--- | :--- |
| **Chiều vector Embedding** | `VECTOR(768)` | `[Chuẩn / Học thuật]` | Kích thước vector đầu ra chuẩn của mô hình **`text-embedding-004`** (Google Gemini Embedding API). | Khớp trực tiếp đặc tả mô hình đã chọn ở `ADR-0004`, tối ưu dung lượng lưu trữ và tốc độ chỉ mục `HNSW` trên `pgvector`. |
| **Kích thước phân đoạn tài liệu (Chunk size)** | `250 – 450 tokens` (kèm overlap ~10–15%) | `[Chuẩn / Học thuật]` | Thực hành tiêu chuẩn cho RAG văn bản hướng dẫn kỹ thuật (mỗi chunk đủ trọn vẹn 1 khái niệm/bài tập nhạc lý mà không làm loãng ngữ nghĩa vector). Kết hợp *Parent-Child Retrieval* (`parent_chunk_id`) để trả ngữ cảnh đầy đủ khi cần. | Chống tình trạng chunk quá nhỏ mất ngữ cảnh hoặc quá lớn làm giảm độ chính xác truy xuất cosine. **Đo kiểm:** đánh giá `Context Recall` trên tập câu hỏi chuẩn. |
| **Số lượng chunk đưa vào Prompt (`Top-K`)** | `Top-4` chunks (`~1.600 tokens`) | `[Khởi điểm thực nghiệm]` | Lấy tối đa 4 đoạn tài liệu đạt ngưỡng cao nhất sau Hybrid Search. | Đủ cung cấp 2–4 dẫn chứng nhạc lý cho 1–2 nhóm lỗi chính mà vẫn giữ prompt gọn, giảm độ trễ và tránh *Lost in the Middle* (*Liu et al., TACL 2024*). |
| **Ngưỡng từ chối `Abstention` (Cosine Similarity)** | `cosine ≥ 0.65` *(cấu hình động qua `system_configs`)* | `[Khởi điểm thực nghiệm]` | Nếu điểm tương đồng cosine cao nhất của các chunk `verified` nhỏ hơn `0.65` → hệ thống từ chối để LLM suy đoán tự do (`BR-RAG-01`). | Mức `0.65` là **ngưỡng khởi điểm** phổ biến cho cosine similarity của embedding đa ngữ/tiếng Việt. **Bắt buộc kiểm chứng khi bảo vệ:** chạy thực nghiệm quét ngưỡng (*Threshold Sweep*) tại các mốc `0.55 / 0.60 / 0.65 / 0.70 / 0.75` trên tập `30–50` câu hỏi (gồm câu hỏi đúng nhạc lý và câu hỏi ngoài lề) để chọn ngưỡng có F1 / Abstention Accuracy cao nhất và báo cáo biểu đồ kết quả. |
| **Tốc độ mặc định Micro-Drill Fallback** | `70%` (`target_tempo_ratio = 0.70`, biên `0.50 – 1.00`) | `[Khởi điểm thực nghiệm]` | Khi sinh bài tập sửa lỗi ở cụm ô nhịp sai nhiều nhất (`BR-RAG-02`, `BR-RAG-05`), giảm tốc độ còn 70% để người học luyện trí nhớ cơ bắp (*muscle memory*) rồi tăng dần lên 85% → 100%. | Giảm vừa đủ để sửa lỗi lệch nhịp/luồn ngón mà không làm biến dạng cảm nhận tiết tấu của giai điệu như khi kéo quá chậm (< 50%). |
| **Timeout gọi Gemini API** | `12 s` (retry tối đa 1 lần lỗi mạng/5xx) | `[Khởi điểm thực nghiệm]` | Ngưỡng chờ tối đa trước khi hạ cấp về Fallback tất định cục bộ (`BR-RAG-05`). | Phản hồi `gemini-2.5-flash` trung bình mất `2–5 s`; chờ quá `12 s` gây cảm giác treo giao diện sau buổi tập. |

---

## 5. Tham số API, Độ tin cậy & Bảo mật (`non-functional-requirements.md`)

| Tham số / Chỉ tiêu | Giá trị | Loại căn cứ | Giải thích & Nguồn căn cứ | Nguyên nhân chọn & Cách kiểm chứng khi bảo vệ |
| :--- | :---: | :---: | :--- | :--- |
| **Thời gian phản hồi API CRUD (`p95`)** | `p95 < 300 ms` | `[Chuẩn / Học thuật]` | `p95` (phân vị thứ 95) nghĩa là 95% tổng số request có thời gian phản hồi nhanh hơn `300 ms`. Tham chiếu ngưỡng phản hồi UI tương tác (*Jakob Nielsen — Usability Engineering*: `< 100 ms` tức thì, `< 1000 ms` không đứt mạch suy nghĩ). | Đặt mục tiêu `p95 < 300 ms` cho API Rust Axum + PostgreSQL để giao diện quản lý dự án & Admin mượt mà. **Lưu ý bảo vệ:** tuyệt đối chỉ báo cáo con số này sau khi **đo thực tế** bằng công cụ tải (như `wrk` / `oha` / `k6` trên `backend/api`), ghi rõ môi trường đo và số lượng request. |
| **Rate Limit (Chống lạm dụng)** | Login Admin: `5 req/phút/IP` · RAG: `20 req/phút/user` · CRUD: `120 req/phút/user` | `[Khởi điểm thực nghiệm]` | Ngưỡng chặn brute-force đăng nhập quản trị và chống spam làm cạn quota Gemini API Free Tier. | Bảo vệ tài nguyên máy chủ & khóa API trong quá trình chạy thực tế/demo. |
| **Kích thước trang danh sách (`page_size`)** | Mặc định `20`, tối đa `100` | `[Chuẩn / Học thuật]` | Thực hành chuẩn thiết kế REST API tránh truy vấn không giới hạn gây nghẽn RAM/băng thông. | Đảm bảo ổn định truy vấn khi dữ liệu tăng trưởng. |
| **Tập kiểm thử thực nghiệm RAG** | `30 – 50` tình huống chuẩn | `[Khởi điểm thực nghiệm]` | Gồm 2 nhóm đối chứng: câu hỏi/chẩn đoán **trong phạm vi kho nhạc lý** và câu hỏi **ngoài phạm vi** (test Abstention), đồng thời **so sánh trực tiếp giữa Có RAG (4 lớp Guardrails) vs Không có RAG (LLM thuần)**. | Trả lời trực tiếp câu hỏi trọng tâm của Hội đồng: *"RAG thực sự giúp giảm ảo giác và tăng độ chính xác bao nhiêu so với gọi LLM trực tiếp?"* |
