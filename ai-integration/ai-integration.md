---
status: approve
version: 2.0
updated: 2027-01-01
source: /spec-review architecture + Hướng 2+ chốt phạm vi
---

# Đặc tả Tích hợp AI (AI Integration Spec) — LexiStudio

> Bao gồm 2 phân hệ AI độc lập theo kiến trúc Hybrid Local-First:
>
> 1. **Phân hệ RAG AI Coach (Online trên `backend/api/` với Gemini API + `pgvector`).**
> 2. **Phân hệ Audio-to-MIDI Sidecar (Offline cục bộ trên máy người dùng với Python `uv`).**

---

## 1. Phân hệ RAG AI Coach (`Gemini API` + `pgvector`)

### 1.1. Mô hình, Thiết kế Chunking, Quy trình Ingestion & Cấu trúc System Prompt

- **Embedding:** `text-embedding-004` → xuất vector `VECTOR(768)` lưu vào `rag_knowledge_docs.embedding_vec` (chỉ mục `HNSW` cosine).
- **Quy trình Nạp dữ liệu nội bộ (Ingestion & Chunking Pipeline):**
  1. `ADMIN` tải tài liệu nhạc lý chuẩn (Markdown/PDF đã biên tập Tiếng Việt) lên Web Admin → lưu trạng thái `draft`.
  2. Tách đoạn theo cấu trúc mục lục/đoạn văn với kích thước mục tiêu **`250 – 450 tokens`** (overlap `~10–15%`) để giữ trọn ngữ nghĩa từng kỹ thuật; gắn metadata (`topic`, `level`, `source_name`, `version`, `parent_chunk_id` cho Parent-Child Retrieval).
  3. Gọi `text-embedding-004` sinh `VECTOR(768)` cho từng chunk; chỉ khi `ADMIN` kiểm duyệt chuyển `draft → verified` (`is_verified = true`, `is_active = true`) thì chunk mới được phép đưa vào tập truy xuất.
- **Sinh chẩn đoán & Hỏi đáp:** `gemini-2.5-flash` gọi qua HTTP (`reqwest`) từ `backend/api/src/modules/rag_coach/` sử dụng **Structured Outputs (JSON Schema)** để ép kiểu JSON đầu ra.
- **Hai chế độ hoạt động của AI Coach (giải quyết cả bài toán Cold-Start):**
  1. **Trước khi đàn (*Pre-Practice Plan* — `BR-RAG-06`):** Khi người dùng mở một bài chưa từng đánh thử và chọn *"Hướng dẫn tập bài này"*, Rust `shared-core` chạy **Phân tích tĩnh cấu trúc MIDI (*Static MIDI Analysis*)** trích xuất `detected_bpm`, `total_bars`, `min_midi_note..max_midi_note` (`required_keys`), phân tách 2 tay và các cụm ô nhịp khó (*Hotspot Bars*: mật độ nốt/hợp âm cao nhất). Dữ liệu thật này kết hợp `onboarding_profiles` + `Top-4` chunks `verified` để sinh kế hoạch làm quen bài theo tổ hợp tham số chuẩn (`demo` → `wait` tách tay chậm → lưu ý ô nhịp khó) kèm `MicroDrill` khởi đầu (`session_id = NULL`).
  2. **Sau khi đàn (*Post-Practice Diagnosis*):** Chèn bảng tóm tắt định lượng từ `note_error_logs` (ô nhịp sai nhiều nhất, lệch `Onset`/`Hold Duration`) và `skill_profiles` + ràng buộc `total_bars` để chẩn đoán nguyên nhân kỹ thuật và sinh `MicroDrill` sửa đúng lỗi.
- **Cấu trúc System Prompt chuẩn (4 khối cố định):**
  1. *Vai trò & Giới hạn phạm vi:* Chỉ đóng vai Huấn luyện viên Piano dựa trên ngữ cảnh được cấp; cấm bịa mã tài liệu hoặc trả lời ngoài nhạc lý.
  2. *Sự thật gốc (`Truth Priority`):* Chèn kết quả **Static MIDI Analysis** (pha *Pre-Practice*) hoặc bảng tóm tắt định lượng từ `note_error_logs` & `skill_profiles` (pha *Post-Practice*) + ràng buộc `total_bars`.
  3. *Ngữ cảnh truy xuất (`Top-4` chunks `verified`):* Kèm rõ `doc_id` và `source_name` để trích dẫn.
  4. *Đầu ra bắt buộc:* Theo JSON Schema cố định (`diagnosis`, `action_steps`, `cited_doc_ids`, `micro_drill_config`) và đúng ngôn ngữ `ui_lang` (`vi` hoặc `en` từ header `Accept-Language`).
- **Kịch bản Thực nghiệm Đối chứng (Luận văn):** Đánh giá định lượng trên tập `30–50` tình huống chuẩn, so sánh trực tiếp **Có RAG (4 lớp Guardrails) vs Không có RAG (LLM thuần)** theo các chỉ số `Faithfulness`, `Context Recall`, `Abstention Accuracy` và quét ngưỡng cosine (`0.55..0.75`) — chi tiết căn cứ tham số xem tại `docs/research/parameter-justification.md`.

### 1.2. 4 Lớp Chống Ảo giác (Guardrails — Bắt buộc trước khi trả kết quả)

1. **Lớp 1 — Governance Filter:** Truy vấn SQL bắt buộc `WHERE status = 'verified' AND is_active = true` trước khi xếp hạng tương đồng.
2. **Lớp 2 — Abstention Threshold:** Nếu điểm `cosine_similarity` cao nhất `< 0.65` (tham số đọc từ `system_configs.rag_cosine_threshold`) → **không gọi LLM sinh tự do**, ghi nhận `is_abstained = true` vào `ai_telemetry_logs`, trả thông báo ngoài phạm vi kèm Fallback Micro-Drill tất định (nếu là luồng `/rag/diagnose`).
3. **Lớp 3 — Schema & Bar Validator (Đối chiếu CSDL):** Parse JSON từ Gemini và đối chiếu trực tiếp với PostgreSQL:
   - `1 <= start_bar <= end_bar <= midi_versions.total_bars`.
   - `0.5 <= target_tempo_ratio <= 1.0`.
   - Mọi `cited_doc_ids` bắt buộc là tập con của danh sách chunk vừa truy xuất trong cùng request (loại bỏ ID bịa đặt).
   - Nếu kiểm định thất bại → hạ cấp sang Fallback tất định cục bộ.
4. **Lớp 4 — Truth Priority (`BR-RAG-03`):** Số liệu định lượng từ `note_error_logs` và `skill_profiles` luôn được gắn nhãn là sự thật gốc trong prompt và ưu tiên hơn mô tả chung từ tài liệu.

### 1.3. Timeout, Fallback & Quản lý Chi phí

- **Timeout cứng:** `12 s` cho mỗi lần gọi Gemini API (`reqwest::Client::timeout`).
- **Retry:** Tối đa `1` lần retry nhanh (backoff `500 ms`) chỉ với lỗi mạng tạm thời / `5xx`; không retry với `400` / `429`.
- **Fallback tất định (`BR-RAG-05`):** Khi mất mạng, timeout `> 12 s`, hết quota Free Tier hoặc JSON Schema lỗi → trả ngay Bản đồ lỗi theo ô nhịp + `MicroDrill` tập chậm `70%` đúng cụm ô nhịp sai nhiều nhất (`abstention_fallback = true`, `cited_doc_ids = []`), tuyệt đối không hiển thị lỗi trắng.
- **Kiểm soát chi phí / Quota:**
  - Dùng **Gemini Free Tier** cho phát triển/demo luận văn; hỗ trợ cơ chế **BYO-API-Key** trong trang Cài đặt (gửi qua header bảo mật hoặc lưu cục bộ mã hóa) để tránh gián đoạn khi bảo vệ.
  - Áp dụng Rate Limit `20 req / phút / user` trên `/api/v1/rag/diagnose` và `/api/v1/rag/chat`.
  - Giới hạn độ dài context gửi LLM: tối đa `4` chunks (`~1.600 tokens`) + tóm tắt tối đa `20` lỗi trọng tâm từ `note_error_logs`.

---

## 2. Phân hệ Audio-to-MIDI AI Sidecar (`backend/ai-sidecar/`)

### 2.1. Pipeline & Giới hạn Tài nguyên (Pha 1)

1. **Kiểm tra đầu vào (`BR-MIR-01`):** `desktop-infra` chặn ngay file `> 50 MB`, `> 15 phút` hoặc sai định dạng (`.mp3`, `.wav`, `.ogg`, `.flac`) trước khi spawn tiến trình.
2. **Hàng đợi tuần tự (`BR-MIR-02`):** Tối đa **1 tiến trình `ai-sidecar` (`running`)** tại một thời điểm.
3. **Tách Stem:** `HTDemucs v4` với `segment <= 7.8s` để giữ đỉnh VRAM `< 4 GB` (tự fallback CPU nếu máy không có CUDA).
4. **Audio Pre-Flight Gate (`BR-MIR-04`):** Phân tích RMS & tỷ lệ hài âm/gõ (_HPR_) bằng `librosa`:
   - `piano_rich` → chạy mặc định `piano_full`.
   - `vocal_only` → phát sự kiện JSON-lines cảnh báo & đề xuất `vocal_melody` (đơn âm tay phải).
   - `low_pitch_confidence` → cảnh báo độ tin cậy thấp, chờ người dùng xác nhận tiếp tục hay hủy.
5. **Chuyển âm & Giải phóng VRAM:** Chạy `Basic Pitch ONNX` + dò BPM/Key/Chords → xuất `draft.mid` → gọi `torch.cuda.empty_cache()` và `sys.exit(0)` để đảm bảo **Pha 2 có `0 MB VRAM`**.
6. **Hủy / Sự cố (`BR-MIR-03`):** Khi người dùng hủy hoặc tiến trình treo/crash, `desktop-infra` kill process con, xóa sạch thư mục stem tạm và ghi nhận `cancelled` / `failed`.
