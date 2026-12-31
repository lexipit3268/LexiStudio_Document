# CONTEXT.md — MASTER SPECIFICATION: LEXISTUDIO (v1.1 — Finalized Scope)

> **Single Source of Truth** cho Luận văn Tốt nghiệp ngành Kỹ thuật phần mềm (Đại học Cần Thơ) và làm ngữ cảnh gốc cho các AI Coding Agents (`Antigravity`, `Claude Code`, `Codex`).
>
> **Tên đề tài học thuật đã chốt (theo chuẩn Hội đồng CNPM – ĐHCT):** *Xây dựng hệ thống hỗ trợ luyện tập nhạc cụ ứng dụng AI chuyển đổi âm thanh sang MIDI và tư vấn cá nhân hóa dựa trên RAG.*
>
> **Tên tiếng Anh:** *Building an Instrument Practice Support System Applying AI Audio-to-MIDI Transcription and RAG-Based Personalized Coaching.*
>
> **Trạng thái:** Kiến trúc **Hybrid Local-First** đã chốt hoàn chỉnh (Desktop App `Tauri v2` + `React 19` + lõi `Rust` + AI Sidecar cục bộ + tùy chọn `lexi-mcp` tối giản, kết hợp `backend-api` mỏng, `PostgreSQL` + `pgvector` và `frontend-admin` Web). Phân hệ **Billing / Subscription** xếp ở mức **Could-Do** (ngoài phạm vi Must-Have MVP). Mọi chỉ số về độ chính xác chuyển âm (F1-Score), chất lượng RAG (Faithfulness / Context Recall), độ trễ âm thanh và hiệu năng RAM/VRAM sẽ được xác nhận bằng thực nghiệm (benchmark).

---

## 1. Tổng quan & Phạm vi sản phẩm (Overview & Scope)

### 1.1. Bản chất sản phẩm & Quy trình nghiệp vụ 4 giai đoạn
**LexiStudio** giải quyết bài toán thực tế của người tự học đàn, tập hát và người làm nhạc: muốn tập hoặc phối lại một bản nhạc bất kỳ từ file `.mp3`/`.wav` nhưng không có sheet/MIDI chuẩn, phải chuyển qua nhiều công cụ rời rạc (UVR, Basic Pitch, DAW, app luyện phím) và không biết mình đang đánh sai nhịp/kỹ thuật ở đâu.

Hệ thống vận hành theo **vòng đời nghiệp vụ khép kín 4 giai đoạn** kèm **2 lối đi học tập song song (Học theo Lộ trình & Tập bài tự do)**:
0. **Khởi tạo cá nhân hóa (5-Step Onboarding & Guided Learning Path):** Khi mới mở ứng dụng, người dùng thực hiện khảo sát nhanh gồm 5 nhóm câu hỏi chuẩn ứng dụng học nhạc (Simply Piano / flowkey / Yousician): *(1) Trình độ hiện tại*, *(2) Mục tiêu học*, *(3) Loại nhạc cụ & thiết bị*, *(4) Cách kết nối âm thanh (Micro / USB MIDI / Bluetooth MIDI / Phím ảo)*, *(5) Thói quen luyện tập, nhóm tuổi & gu nhạc*. Hệ thống tự động cấu hình luồng đầu vào mặc định, khởi tạo `Dynamic Skill Profile` ban đầu và dùng AI/RAG xếp **Lộ trình học có cấu trúc (Guided Learning Path)** từ kho bài mẫu đã kiểm duyệt (`Public Domain`), chạy song song với chế độ **Tập bài mình thích (Free Song Practice)**.
1. **Chuẩn hóa & Biên tập Học liệu (Asset Lifecycle + Audio Pre-Flight Gate):** Người dùng nạp file âm thanh (`.mp3`/`.wav`) $\rightarrow$ AI chạy cục bộ tách stem (**HTDemucs**) kèm **Audio Pre-Flight Gate** kiểm định năng lượng RMS & tỷ lệ hài âm/gõ (*Harmonic-to-Percussive Ratio*): nếu bài có Piano/nhạc đệm rõ thì chuyển âm đa âm (**Basic Pitch** / **MuScriptor**); nếu bài chỉ có giọng hát (*Vocal-only / A cappella*) hoặc không có Piano, hệ thống cảnh báo và gợi ý chuyển sang chế độ **Bóc giai điệu chính (`Vocal Melody → Piano Lead`, lọc đơn âm Monophonic)**; nếu file chỉ có trống/tiếng nói thì cảnh báo *Low Pitch Confidence* để tránh đổ nốt rác vào Piano Roll $\rightarrow$ người dùng sửa nốt nhiễu, bật *Easy Filter*, định lượng nhịp (*Quantize*) trên **Piano Roll kiểu Melodyne** (Human-in-the-Loop) $\rightarrow$ chốt bản `Verified` để tập, xuất `.mid` sang DAW hoặc gửi đóng góp lên thư viện chung chờ Admin duyệt.
2. **Luyện tập có cấu trúc & Thu thập hồ sơ năng lực (Practice Workflow):** Người dùng luyện tập trực tiếp trên giao diện nốt rơi (*Falling Notes*) với âm thanh **Salamander Grand Piano** qua 3 luồng đầu vào thống nhất (**Thiết bị MIDI**, **Bàn phím máy tính kiểu FL Studio + Scale Lock**, **Micro đơn âm**). Hệ thống hỗ trợ **Wait Mode** (vỡ bài) và **Play-Along Mode** (chấm *Perfect / Early / Late / Miss* theo mili-giây), lưu bản đồ ô nhịp sai vào PostgreSQL.
3. **Chẩn đoán bằng RAG & Giao bài tập vi mô (Closed-Loop Coaching):** Kết hợp dữ liệu lỗi định lượng từ buổi tập với kho tri thức nhạc lý/kỹ thuật xếp ngón lưu trên **`pgvector`** để AI Coach phân tích nguyên nhân sai (ví dụ: quãng nhảy rộng, lệch phách nghịch) và tự động sinh **Micro-Drill** (tạo sẵn vòng lặp `A–B` đúng ô nhịp sai ở tốc độ $70\%$, tách riêng tay phải) để bấm tập ngay trên App.
4. **Quản trị Hệ thống & Chất lượng AI (Web Admin):** Quản trị viên quản lý người dùng/phân quyền, kiểm duyệt kho bài mẫu bản quyền mở (gắn độ khó, giọng, BPM), cập nhật tài liệu nhạc lý cho kho RAG, quản lý gói dịch vụ và theo dõi Dashboard hiệu quả AI (tỷ lệ nốt phải sửa tay sau chuyển âm, mức cải thiện điểm sau khi tập theo AI Coach).

### 1.2. Phạm vi triển khai (In-Scope vs. Out-of-Scope)
* **Trong phạm vi MVP (In-Scope):**
  * **Desktop App Local-First (`Tauri v2` + `React 19` + `Rust`):** Tận dụng GPU/CPU máy cá nhân chạy `HTDemucs` & `Basic Pitch` (0đ chi phí GPU server, đảm bảo bản quyền vì file nhạc cá nhân không tải lên cloud), phát nhạc độ trễ thấp qua `rustysynth` + `cpal`.
  * **3 nguồn đầu vào thống nhất:** Thiết bị MIDI thật (`midir`), Bàn phím máy tính (`Chromatic` kiểu FL Studio & `Scale Lock` khóa theo giọng bài hát), và Micro (chấm cao độ giai điệu đơn âm qua thuật toán YIN/MPM).
  * **Biên tập Piano Roll & Replay thông minh:** Đồng bộ kép Audio gốc + MIDI Replay (có thanh trộn âm lượng), hỗ trợ bài không rõ BPM / nhịp tự do (*rubato*) qua *Dynamic Tempo Map*, chỉnh tay BPM (`×2 / ÷2`, *Downbeat Offset*), lọc nốt rác, *Quantize*, *Transpose*, xuất `.mid`.
  * **Backend REST API + PostgreSQL (`pgvector`) + Web Admin:** Đăng nhập JWT/RBAC, đồng bộ dự án MIDI nhẹ (On-Exit / Manual Sync), lịch sử phiên bản chỉnh sửa MIDI (`midi_versions`), đánh dấu yêu thích (`user_bookmarks`), kho tri thức RAG có kiểm duyệt & chống ảo giác, và Dashboard Telemetry.
  * **Theo dõi chất lượng AI & Hồ sơ kỹ năng động:** Thống kê **Active Learning** từ lịch sử sửa nốt trên Piano Roll (cặp *MIDI AI dự đoán → MIDI đã sửa tay*, phân loại *false positive*, *octave error*, *timing jitter*) và duy trì **Dynamic Skill Profile** nhẹ theo kỹ năng (*rhythm*, *fingering*, *chord_transition*, *voicing*) để cá nhân hóa độ khó Micro-Drill.
* **Tùy chọn mở rộng (`Should / Could-Do` — không chặn tiến độ Must-Have):**
  * **`lexi-mcp` (MCP Server tối giản qua `stdio`):** Phơi bày 4–5 công cụ tất định từ `lexi-core` (`transcribe_audio`, `quantize_midi`, `detect_chords_and_bpm`, `get_practice_errors`, `generate_micro_drill`) để AI Agent ngoài (`Antigravity` / `Claude Code` / `Codex`) hỗ trợ chuẩn bị học liệu & phân tích lỗi. Không can thiệp vào luồng âm thanh thời gian thực (`<20ms`).
  * **Billing / Subscription (`subscription_plans`, `user_subscriptions`, `payment_transactions`):** Chỉ giữ ở mức `Could-Do` (demo Sandbox nếu dư thời gian sau Tuần 10), tách khỏi lõi bảo vệ luận văn.
* **Ngoài phạm vi MVP (Out-of-Scope — đưa vào Hướng phát triển):**
  * **Không** làm tái tổng hợp và chỉnh sửa sóng âm gốc đa âm (như công nghệ DNA của Melodyne).
  * **Không** chấm điểm hợp âm đa âm qua Microphone (do nhiễu họa âm và tiếng vang phòng; đa âm ưu tiên qua MIDI/Bàn phím).
  * **Không** làm sinh Guitar Tab, tách trống MIDI chi tiết hay hỗ trợ plugin VST3 trực tiếp trong App (chỉ hỗ trợ xuất `.mid` sang DAW hoặc thả file `.sf2`/`.sf3` tùy chỉnh).

---

## 2. Định vị & So sánh các hệ thống tương đương (Related Systems)

| Hệ thống | Bản chất & Nền tảng | Thế mạnh chính | Điểm khác biệt cốt lõi của **LexiStudio** |
| :--- | :--- | :--- | :--- |
| **Ultimate Vocal Remover (UVR)** | Desktop App (Python) | Tách stem audio cực sạch từ bản phối. | UVR chỉ dừng ở xuất file `.wav` rời; LexiStudio nối tiếp sang chuyển âm MIDI, biên tập nốt và luyện tập trực tiếp trên nền nhạc đã tách. |
| **Melodyne** | DAW Plugin thương mại | Chỉnh phô và kéo giãn sóng âm gốc phòng thu. | LexiStudio không tái tổng hợp sóng âm mà tập trung vào **bóc nốt, biên tập Piano Roll và luyện tập chấm điểm thời gian thực**. |
| **Klangio** *(Piano2Notes)* | Cloud SaaS trả phí | Chuyển âm sang MIDI/Sheet/Tab trên cloud. | LexiStudio chạy AI **cục bộ 0đ tiền server**, bảo mật bản quyền file nhạc cá nhân và tích hợp trọn luồng luyện tập chấm điểm + RAG Coach. |
| **Moises / Chordify** | Cloud SaaS / Mobile | Tách track, bắt hợp âm, lặp đoạn để tập. | Không có trình biên tập Piano Roll chi tiết từng nốt và không chấm điểm độ lệch từng phím đàn (ms) qua thiết bị MIDI. |
| **Synthesia / Yousician** | Desktop / Mobile | Luyện phím Falling Notes trực quan, chấm điểm tốt. | Bị giới hạn trong kho bài dựng sẵn; LexiStudio cho phép **nạp bất kỳ bài hát nào** và có **AI Coach (RAG)** giải thích lỗi kèm tự sinh Micro-Drill. |

---

## 3. Kiến trúc hệ thống & Giao tiếp đa tiến trình (Hybrid Local-First)

### 3.1. Phân tầng thành phần (Shared Rust Core + AI Sidecar + Lightweight Server)

| Thành phần | Trách nhiệm | Nguyên tắc thiết kế |
| :--- | :--- | :--- |
| **`lexi-core`** *(Rust Crate)* | Domain & Thuật toán tất định: MIDI Parser/Writer, Quantization, Key & Chord Detection, Onset Matching / DTW Grading Engine, `EditCommand` Undo/Redo, chuẩn hóa `NoteInputEvent`. | **Thuần Rust**, không phụ thuộc Tauri, driver âm thanh hay AI runtime. |
| **`lexi-infra`** *(Rust Crate)* | Hạ tầng cục bộ: `midir` (MIDI Input), `cpal` + `rustysynth` (Audio Out + Salamander `.sf3`), YIN/MPM Pitch Detector (Mic), Quản lý tiến trình Python AI Sidecar (`HTDemucs`, `Basic Pitch`, `MuScriptor`), Streaming Audio Ring-Buffer, Auth/Sync & Telemetry Client. | Tách cứng **Pha 1 (AI Sidecar tự hủy sau khi chạy)** và **Pha 2 (Audio/MIDI Realtime < 700MB RAM)**. |
| **`lexi-tauri`** *(Rust Crate)* | Lớp vỏ Desktop App (Tauri v2), ánh xạ Use Cases sang `#[tauri::command]`, đẩy luồng sự kiện nốt thời gian thực (`Tauri Channel`) lên Canvas UI. | Thin Host; không chứa logic nghiệp vụ hay DSP nặng. |
| **`lexi-mcp`** *(Rust Crate — Should/Could-Do)* | Binary MCP Server tối giản (`stdio` JSON-RPC 2.0) phơi bày 4–5 công cụ tất định của `lexi-core` (`transcribe_audio`, `quantize_midi`, `detect_chords_and_bpm`, `get_practice_errors`, `generate_micro_drill`). | Thin Host dùng chung `lexi-core`; không gọi "AI bọc AI" và không đụng luồng audio thời gian thực. |
| **`ai-sidecar`** *(Python / ONNX)* | Tiến trình phụ chạy theo yêu cầu: tách stem (`HTDemucs` phân đoạn $7\text{–}8\text{s}$), chuyển âm (`Basic Pitch` mặc định / `MuScriptor Small` đối chứng), Beat Tracking (`librosa`). | Chỉ khởi chạy khi import bài mới và **thoát ngay sau khi xong** để giải phóng $100\%$ RAM/VRAM. |
| **`backend-api`** | REST API mỏng kết nối **PostgreSQL + `pgvector`**: Auth/RBAC, Kho bài mẫu công khai, Đồng bộ dự án MIDI nhẹ, RAG Knowledge Search & LLM Coach Proxy/BYO-AI, Telemetry Batch Worker. | Không lưu trữ file `.mp3`/`.wav` cá nhân của người dùng (chỉ lưu dữ liệu MIDI nhẹ & metadata). |
| **`frontend-desktop`** | Giao diện React 19 + TypeScript + Tailwind + HTML5 `<canvas>` (60fps): Homepage Projects, Piano Roll Editor, Falling Notes Practice Stage, AI Coach Panel. | Vẽ nốt bằng Canvas để tránh tạo hàng nghìn thẻ DOM gây giật khung hình. |
| **`frontend-admin`** | Giao diện Web React 19 độc lập cho Admin: Quản lý User/RBAC, Kiểm duyệt kho bài mẫu Public Domain, Quản trị tài liệu RAG (`pgvector`), Dashboard chất lượng AI. | Giao tiếp qua `backend-api` (HTTPS REST + JWT). |

### 3.2. Sơ đồ kiến trúc tổng thể (System Design — Mermaid)

```mermaid
flowchart TB
    subgraph ClientMachine["MÁY NGƯỜI DÙNG (Local-First Desktop App — Windows / Cross-Platform)"]
        direction TB

        subgraph UILayer["Tầng Giao diện (frontend-desktop — React 19 + WebView2)"]
            DESKTOP_UI["Homepage Projects (Auto-Sync on Exit / Manual Sync)<br/>Piano Roll Editor (Human-in-the-Loop) · Canvas Falling Notes (60fps)<br/>3-Input Config (MIDI / Keyboard Scale Lock / Mic) · AI Coach & Micro-Drills"]
        end

        subgraph HostLayer["Tầng Host (lexi-tauri — Tauri v2)"]
            TAURI["IPC Commands · High-Frequency Event Channel (NoteInputEvent)"]
        end

        subgraph CoreLayer["Tầng Lõi Thuật toán (lexi-core — Thuần Rust)"]
            CORE["MIDI Engine (Parser, Quantize, Dynamic Tempo Map, Key/Chord)<br/>Real-Time Grading Engine (Onset Matching / DTW: Perfect / Early / Late / Miss)<br/>EditCommand Undo/Redo · Micro-Drill Generator"]
        end

        subgraph InfraLayer["Tầng Hạ tầng Cục bộ (lexi-infra)"]
            INPUT_MGR["3-Input Unified Manager<br/>midir (USB/BT MIDI) · Low-Level Keyboard (FL/Scale) · cpal Mic (YIN/MPM)"]
            AUDIO_ENG["Low-Latency Audio Engine (Pha 2: < 700MB RAM)<br/>rustysynth (Salamander Grand Piano .sf3) · cpal (WASAPI Shared)<br/>Streaming Stem Ring-Buffer · Metronome & Count-in"]
            SIDECAR_MGR["AI Sidecar Runner (Pha 1: Chạy tuần tự -> Tự hủy giải phóng VRAM)<br/>HTDemucs (Stem Separation) · Basic Pitch / MuScriptor · Beat Tracking"]
            SYNC_CLIENT["Auth, Controlled Sync & Telemetry Client<br/>JWT Cache · MIDI Metadata Sync · telemetry_queue.jsonl"]
        end

        LOCAL_FS[("Local Storage (%LOCALAPPDATA%/LexiStudio)<br/>soundfonts/salamander_lite.sf3 · models/ (HTDemucs, Basic Pitch)<br/>projects/<id>/ (original.mp3, stems/*.wav, draft.mid, verified.mid)")]

        DESKTOP_UI <-->|"Tauri IPC / Channel"| TAURI
        TAURI --> CORE
        CORE --> INPUT_MGR
        CORE --> AUDIO_ENG
        CORE --> SIDECAR_MGR
        CORE --> SYNC_CLIENT

        INPUT_MGR --> AUDIO_ENG
        AUDIO_ENG --> LOCAL_FS
        SIDECAR_MGR --> LOCAL_FS
        SYNC_CLIENT --> LOCAL_FS
    end

    subgraph ServerCloud["MÁY CHỦ QUẢN TRỊ, ĐỒNG BỘ & RAG (Lightweight Server)"]
        direction TB
        ADMIN_WEB["frontend-admin (React 19 Web Browser)<br/>Quản lý User/RBAC · Duyệt Kho bài mẫu Public Domain<br/>Quản trị Kho tri thức RAG · Dashboard Chất lượng AI & Luyện tập"]

        subgraph BackendAPI["backend-api (REST API mỏng)"]
            AUTH_MOD["Auth & RBAC (JWT · Refresh Token)"]
            LIB_MOD["Song Library, Bookmarks & Controlled MIDI Sync"]
            RAG_MOD["AI Coach & RAG Engine<br/>Truy vấn pgvector (Nhạc lý + Lỗi cá nhân) -> LLM JSON Schema"]
            TEL_MOD["Telemetry & Analytics<br/>Rate Limit -> Bulk Insert -> Composite Index + Short Cache"]
        end

        PG[("PostgreSQL + pgvector (14 Bảng)<br/>Users · RefreshTokens · Songs · TranscriptionJobs · MidiVersions<br/>PracticeSessions · NoteErrorLogs · MicroDrills · RagKnowledgeDocs (vector)<br/>UserBookmarks · SubscriptionPlans · UserSubscriptions · PaymentTransactions · AiTelemetryLogs")]

        ADMIN_WEB <-->|"HTTPS REST + JWT"| BackendAPI
        AUTH_MOD --> PG
        LIB_MOD --> PG
        RAG_MOD --> PG
        TEL_MOD --> PG
    end

    SYNC_CLIENT <-->|"HTTPS REST + JWT<br/>(Chỉ đồng bộ MIDI/Metadata nhẹ, Telemetry & Yêu cầu RAG Coach)"| BackendAPI
```

### 3.3. Sơ đồ Use Case tổng quan (PlantUML)

```plantuml
@startuml UseCase_LexiStudio_v1
left to right direction
skinparam packageStyle rectangle
skinparam shadowing false
skinparam roundcorner 12
skinparam actorStyle awesome

actor "Người dùng\n(Người học / Nhạc công)" as User #DBEAFE
actor "Thiết bị MIDI\n(USB / Bluetooth)" as MidiDev #FEF3C7
actor "Quản trị viên\n(Admin)" as Admin #FCE7F3

rectangle "Hệ thống LexiStudio (Desktop App + Backend RAG + Web Admin)" {

  package "Tài khoản & Quản lý Dự án (Homepage)" {
    usecase "UC01: Đăng nhập / Đăng ký tài khoản" as UC01
    usecase "UC02: Onboarding 5 bước, Lộ trình học\n& Quản lý Dự án (Auto-Sync / Manual)" as UC02
    usecase "UC03: Khôi phục lịch sử phiên bản MIDI\n& Đánh dấu yêu thích (Bookmarks)" as UC03
  }

  package "Giai đoạn 1: Chuẩn hóa & Biên tập Học liệu (MIR)" {
    usecase "UC04: Nhập Audio, Kiểm định Pre-Flight\n& Tách Stem cục bộ (HTDemucs)" as UC04
    usecase "UC05: Chuyển âm Audio-to-MIDI\n& Tự động dò BPM / Hợp âm" as UC05
    usecase "UC06: Biên tập Piano Roll kiểu Melodyne\n(Sửa nốt, Quantize, BPM x2/÷2, Xuất .mid)" as UC06
    usecase "UC07: Đóng góp bản MIDI chuẩn\nlên Thư viện chung (chờ duyệt)" as UC07
  }

  package "Giai đoạn 2: Luyện tập & Chấm điểm Thời gian thực" {
    usecase "UC08: Cấu hình nguồn Input\n(MIDI / Phím FL + Scale Lock / Micro)" as UC08
    usecase "UC09: Phát lại đồng bộ Audio + MIDI\n(Salamander Piano, Lặp A–B, Chỉnh tốc độ)" as UC09
    usecase "UC10: Luyện tập Wait Mode & Play-Along\n(Chấm Early/Late & Thời lượng nốt kéo dài)" as UC10
  }

  package "Giai đoạn 3: Huấn luyện AI bằng RAG" {
    usecase "UC11: Phân tích lỗi buổi tập bằng RAG\n(pgvector Nhạc lý + Lịch sử lỗi)" as UC11
    usecase "UC12: Sinh & Chạy bài tập vi mô\n(Micro-Drills tự động cài vòng lặp)" as UC12
    usecase "UC13: Hỏi đáp AI Coach theo ngữ cảnh\nbản nhạc đang tập" as UC13
  }

  package "Giai đoạn 4: Quản trị Hệ thống (Web Admin)" {
    usecase "UC14: Quản lý người dùng & Phân quyền" as UC14
    usecase "UC15: Quản lý & Kiểm duyệt Kho bài mẫu\n(Public Domain / Độ khó / BPM)" as UC15
    usecase "UC16: Quản trị Kho tri thức nhạc lý RAG\n(Upload / Embedding pgvector)" as UC16
    usecase "UC17: Xem Dashboard chất lượng AI\n(Tỷ lệ sửa nốt, Hiệu quả luyện tập)" as UC17
  }
}

User --> UC01
User --> UC02
User --> UC03
User --> UC04
User --> UC05
User --> UC06
User --> UC07
User --> UC08
User --> UC09
User --> UC10
User --> UC11
User --> UC12
User --> UC13

MidiDev --> UC08
MidiDev --> UC10

Admin --> UC01
Admin --> UC14
Admin --> UC15
Admin --> UC16
Admin --> UC17

UC05 ..> UC04 : <<extend>>\n(Tùy chọn tách stem trước)
UC06 ..> UC05 : <<include>>
UC10 ..> UC09 : <<include>>
UC11 ..> UC10 : <<extend>>\n(Sau khi kết thúc phiên tập)
UC12 ..> UC11 : <<include>>

@enduml
```

---

## 4. Thiết kế Kỹ thuật Cốt lõi (MIR, Replay, 3-Input & RAG Coach)

### 4.1. Xử lý AI Cục bộ & Bài toán Replay không biết BPM
* **Pipeline AI tuần tự (Pha 1):** Khi người dùng nạp file `.mp3`/`.wav`, `lexi-infra` gọi `ai-sidecar` chạy tuần tự: (1) `HTDemucs` (tùy chọn tách `piano`/`vocals`/`other`, ép `segment = 7.8s` chống tràn 4GB VRAM) $\rightarrow$ (2) `Basic Pitch` (mặc định, Apache-2.0) hoặc `MuScriptor Small` (chế độ đối chứng đa nhạc cụ) $\rightarrow$ (3) Beat Tracking (`librosa`) ước lượng BPM và tọa độ phách. Sau khi xuất file `draft.mid` và `stems/*.wav`, tiến trình sidecar **tự hủy ngay lập tức** để trả VRAM về $0\text{ MB}$.
* **Replay chính xác kể cả khi không biết BPM:**
  * Đầu ra gốc của `Basic Pitch` là thời gian tuyệt đối tính bằng giây (`start_sec`, `end_sec`). Hệ thống lưu mốc thời gian thực (hoặc sinh **Dynamic Tempo Map** cho bài chơi tự do *rubato*) nên bản MIDI phát lại luôn trùng khít từng mili-giây với file `.mp3` gốc.
  * Cung cấp 3 công cụ Human-in-the-Loop trên Piano Roll để căn lưới ô nhịp: **nhập tay BPM**, **nút `×2 / ÷2`** (sửa lỗi dò lệch nửa/gấp đôi nhịp), và **kéo căn phách đầu tiên (Downbeat Offset)**.

### 4.2. Bộ phát âm thanh `Salamander Grand Piano` & Kiểm soát RAM
* **Âm thanh Stock chất lượng cao:** Sử dụng bộ **Salamander Grand Piano** (Yamaha C5, giấy phép **CC BY 3.0**) được rút gọn bằng công cụ *Polyphone* xuống **4–5 lớp lực đánh (*velocity layers*)** và nén định dạng `.sf3` ($\approx 35\text{–}45\text{ MB}$ ổ cứng, giải nén vào RAM chỉ tốn $\approx 180\text{–}250\text{ MB}$), kết hợp bộ tổng hợp thuần Rust **`rustysynth`** (hỗ trợ Reverb nhẹ và Sustain Pedal `CC64`) đẩy qua **`cpal` (WASAPI Shared)** để đạt độ trễ $10\text{–}20\text{ ms}$ và không khóa tiếng hệ thống lúc demo.
* **Kiểm soát tài nguyên 2 pha:**
  * *Pha 1 (Xử lý AI):* Đỉnh VRAM $1.5\text{–}2.2\text{ GB}$, RAM $1.5\text{–}2.5\text{ GB}$, tự giải phóng về $0$ sau $\approx 20\text{–}35\text{s}$ (bài 3 phút trên GPU tầm trung).
  * *Pha 2 (Biên tập & Luyện tập):* Tổng RAM duy trì ổn định ở mức **$450\text{–}700\text{ MB}$**, CPU $5\text{–}12\%$, nhờ đọc audio stem theo luồng (*ring buffer*) và vẽ toàn bộ nốt rơi bằng HTML5 `<canvas>` (60fps).

### 4.3. Ba luồng Input & Cơ chế Chấm điểm Thời gian thực
Cả 3 nguồn đầu vào được chuẩn hóa tại tầng Rust thành `NoteInputEvent { pitch, velocity, timestamp_ms, is_note_on }`:
1. **Thiết bị MIDI (`midir` — Ưu tiên):** Nhận trực tiếp qua USB/Bluetooth, đầy đủ đa âm, lực đánh và pedal, độ trễ $< 5\text{ ms}$.
2. **Bàn phím máy tính (Chế độ FL Studio + Scale Lock):** Tắt auto-repeat Windows; hỗ trợ **Chromatic** (2 hàng phím trắng/đen kèm phím tắt đổi quãng tám) và **Scale Lock** (khóa hàng phím ngang theo đúng giọng/âm giai vừa phân tích của bài hát để đánh giai điệu không trượt tông).
3. **Micro (`cpal` + thuật toán YIN/MPM):** Thu âm kèm *Noise Gate* lọc ồn nền, độ trễ $25\text{–}45\text{ ms}$, giới hạn phạm vi cho **giai điệu đơn âm / giọng hát**.

**Ba chế độ luyện tập:**
* **Wait Mode (Vỡ bài):** Con trỏ thời gian tự dừng tại nốt/hợp âm đang rơi cho đến khi người chơi bấm đúng phím.
* **Play-Along / Rhythm Mode (Chấm điểm 2 trục — Onset & Hold Duration):** Chạy liên tục ở tốc độ $50\%\text{–}125\%$ (kèm *Tempo BPM* nhập tay, *Count-in* và *Metronome*):
  * **Trục 1 — Thời điểm bấm phím (`NoteOn` / Onset Timing):**
    * Đúng nốt, lệch $|\Delta t| \le 45\text{ ms}$ $\rightarrow$ **Perfect** (xanh lá).
    * Đúng nốt, lệch $45\text{ ms} < |\Delta t| \le 110\text{ ms}$ $\rightarrow$ **Early** (bấm sớm, $\Delta t < 0$) hoặc **Late** (bấm trễ, $\Delta t > 0$) (vàng).
    * Sai nốt hoặc bỏ sót ($|\Delta t| > 110\text{ ms}$) $\rightarrow$ **Wrong Note / Miss** (đỏ, ghi nhận tọa độ ô nhịp vào `note_error_logs`).
  * **Trục 2 — Thời lượng giữ nốt kéo dài (`NoteOff` / Hold Duration — áp dụng cho nốt có `expected_duration_ms >= 450ms`, có tính Sustain Pedal `CC64`):**
    * Nhả phím quá sớm (`actual_hold_ms / expected_duration_ms < 0.65` và không đạp pedal) $\rightarrow$ **Early Release** (Ngưng quá sớm / Đứt tiếng).
    * Giữ phím quá lâu (`actual_release_ms - expected_release_ms > +250ms` lấn sang nốt/hợp âm sau) $\rightarrow$ **Overhold** (Giữ quá lâu / Dính tiếng).
    * Trong ngưỡng đạt (`hold_ratio >= 0.65` và `release_offset_ms <= +250ms`) $\rightarrow$ **Good Hold** (giữ trọn vẹn nốt dài).
* **Tách bè trên nền nhạc thật:** Tắt tiếng Piano gốc trong bộ stem UVR để tiếng đàn của người chơi hòa trực tiếp vào nền *Vocals + Drums + Bass*; hỗ trợ tách tay trái / tay phải trong vòng lặp đoạn `A–B`.

### 4.4. Tầng AI Coach sử dụng RAG (`pgvector`) & Cơ chế Chống ảo giác (RAG Guardrails)
Thay vì làm chatbot hỏi đáp chung chung, AI Coach hoạt động theo cơ chế **Data-Grounded RAG** kết hợp **Dynamic Skill Profile**:
1. **Đầu vào định lượng (Data-Grounded Input):** LLM **không** tự đọc MIDI thô để đoán lỗi. `lexi-core` tính sẵn bản tóm tắt JSON chính xác từ `practice_sessions` + `note_error_logs` (ví dụ: *ô nhịp 9–12 đánh trễ trung bình $+95\text{ ms}$, sót nốt `C#5` khi chuyển hợp âm `A → F#m`*) kết hợp **Dynamic Skill Profile** tích lũy của người dùng (ví dụ: `rhythm_syncopation: 42%`, `wide_chord_transition: 58%`).
2. **Chiến lược Chunking tài liệu nhạc lý (Structure-Aware / Hierarchical Chunking):**
   * Tách theo ranh giới **Heading Markdown (`##`, `###`)** — không cắt cứng theo số ký tự để tránh đứt đôi quy tắc xếp ngón hoặc ví dụ hợp âm.
   * Kích thước mỗi chunk **`250–450 tokens`** (overlap **`40–60 tokens`** chỉ khi một mục quá dài phải tách tiếp theo đoạn văn).
   * Metadata bắt buộc phục vụ Hybrid Search (`SQL WHERE` + `pgvector cosine`): `{ topic: "fingering" | "rhythm" | "chord_transition" | "voicing", instrument, level, source_name, version, is_verified }`.
   * Áp dụng **Parent-Child Retrieval**: embedding phần tóm tắt/mục tiêu ngắn để tăng độ chính xác truy xuất, nạp toàn bộ đoạn hướng dẫn của mục cha khi sinh câu trả lời.
3. **4 lớp Rào chắn Chống ảo giác (Deterministic Guardrails):**
   * **Ngưỡng từ chối (*Abstention Threshold*):** Nếu điểm `cosine_similarity` của Top-$k$ chunk `< 0.65`, hệ thống không ép LLM bịa lời khuyên mà trả về **Fallback xác định** (tạo vòng lặp luyện chậm $70\%$ đúng ô nhịp sai kèm thông báo chưa có tài liệu kỹ thuật phù hợp).
   * **Structured Output + Rule Validator (`JSON Schema`):** Kiểm tra `cited_doc_ids` bắt buộc nằm trong tập chunk đã truy xuất; kiểm tra tham số `microDrill` (`startBar <= endBar <= totalBars`, `0.5 <= targetTempoRatio <= 1.0`). Sai ràng buộc → chặn/retry.
   * **Kiểm duyệt tri thức (Governance):** Tài liệu trong `rag_knowledge_docs` đi theo luồng `draft → verified / deprecated` trên Web Admin; chỉ bản `is_verified = true` được truy xuất. Khi nạp mới, cảnh báo trùng lặp/mâu thuẫn nếu cosine `> 0.90` với chunk cùng `topic` nhưng nội dung khác.
   * **Phân quyền sự thật & Feedback Loop:** Dữ liệu đo lường từ `note_error_logs` luôn là nguồn sự thật cao nhất (ưu tiên hơn mô tả tài liệu nếu mâu thuẫn). Người dùng có nút gắn cờ *"Gợi ý sai / không hữu ích"* trên `micro_drills` để Admin rà soát và gỡ (`is_active = false`).
4. **Đầu ra có cấu trúc (JSON Schema):**
   * `diagnosis`: Giải thích ngắn gọn nguyên nhân kỹ thuật dựa trên tài liệu đã truy xuất (bắt buộc kèm `cited_doc_ids`).
   * `microDrill`: Cấu hình bài tập vi mô bấm chạy ngay trên App (`startBar`, `endBar`, `targetTempoRatio`, `handFocus: "LEFT" | "RIGHT" | "BOTH"`, `targetAccuracyPct`).
   * `coachTips`: 2–3 bước thực hành cụ thể trước khi bấm *Bắt đầu Micro-Drill*.

### 4.5. Active Learning từ Lịch sử Sửa nốt Piano Roll
Mỗi khi người dùng chỉnh sửa nốt trên Piano Roll để chốt `midi_versions` (`is_verified = true`), hệ thống tự tính diff giữa **`draft.mid` (AI dự đoán)** và **`verified.mid` (bản đã sửa tay)** để phân loại 3 nhóm lỗi: *false positive* (nốt nhiễu thừa), *octave error* (lệch quãng tám), và *timing jitter* (lệch nhịp). Số liệu tổng hợp được gửi qua `ai_telemetry_logs` phục vụ đánh giá thực nghiệm trên Dashboard Admin và làm nền tảng tinh chỉnh hậu xử lý trong tương lai.

---

## 5. Thiết kế CSDL PostgreSQL + `pgvector` (14 Bảng)

### 5.1. Sơ đồ ERD PostgreSQL (Mermaid)

```mermaid
classDiagram
    direction TB

    class User {
        +UUID id PK
        +String email UK
        +String password_hash
        +String full_name
        +Enum role
        +Enum status
        +String skill_level
        +Timestamp created_at
    }

    class RefreshToken {
        +UUID id PK
        +UUID user_id FK
        +String token_hash UK
        +String device_name
        +Timestamp expires_at
        +Boolean is_revoked
    }

    class Song {
        +UUID id PK
        +UUID owner_id FK
        +String title
        +String artist
        +Enum visibility
        +Enum approval_status
        +Enum difficulty
        +Float detected_bpm
        +String detected_key
        +Int duration_ms
        +Boolean has_public_domain_license
        +Timestamp synced_at
        +Timestamp created_at
    }

    class TranscriptionJob {
        +UUID id PK
        +UUID song_id FK
        +UUID user_id FK
        +String stem_model
        +String midi_model
        +Enum preflight_status
        +Enum transcription_target
        +Enum status
        +Int processing_ms
        +Float peak_vram_mb
        +Timestamp created_at
    }

    class MidiVersion {
        +UUID id PK
        +UUID song_id FK
        +Int version_number
        +String label
        +JSONB midi_payload
        +Int manual_edited_notes_count
        +Boolean is_verified
        +Timestamp created_at
    }

    class PracticeSession {
        +UUID id PK
        +UUID user_id FK
        +UUID song_id FK
        +UUID midi_version_id FK
        +Enum mode
        +Enum input_source
        +Float tempo_ratio
        +Float accuracy_score
        +Float avg_timing_offset_ms
        +Int perfect_count
        +Int early_late_count
        +Int early_release_count
        +Int overhold_count
        +Int miss_count
        +Timestamp created_at
    }

    class NoteErrorLog {
        +UUID id PK
        +UUID session_id FK
        +Int bar_number
        +Int expected_pitch
        +Int played_pitch
        +Float timing_offset_ms
        +Int expected_duration_ms
        +Int actual_hold_ms
        +Float release_offset_ms
        +Enum error_type
    }

    class MicroDrill {
        +UUID id PK
        +UUID user_id FK
        +UUID session_id FK
        +UUID song_id FK
        +Int start_bar
        +Int end_bar
        +Float target_tempo_ratio
        +Enum hand_focus
        +Text rag_diagnosis
        +JSONB cited_doc_ids
        +Boolean is_completed
        +Timestamp created_at
    }

    class RagKnowledgeDoc {
        +UUID id PK
        +UUID uploaded_by FK
        +String title
        +String category
        +Text content_chunk
        +Vector embedding_vec
        +Boolean is_active
        +Timestamp created_at
    }

    class UserBookmark {
        +UUID id PK
        +UUID user_id FK
        +UUID song_id FK
        +Timestamp created_at
    }

    class SubscriptionPlan {
        +UUID id PK
        +String code UK
        +String name
        +Int price_vnd
        +Int duration_days
        +JSONB features
        +Boolean is_active
    }

    class UserSubscription {
        +UUID id PK
        +UUID user_id FK
        +UUID plan_id FK
        +Enum status
        +Timestamp started_at
        +Timestamp expires_at
    }

    class PaymentTransaction {
        +UUID id PK
        +UUID user_id FK
        +UUID plan_id FK
        +String order_code UK
        +Int amount_vnd
        +String provider
        +Enum status
        +Timestamp paid_at
    }

    class AiTelemetryLog {
        +UUID id PK
        +UUID user_id FK
        +UUID song_id FK
        +String pipeline_stage
        +String model_name
        +Int duration_ms
        +Float edit_rate_pct
        +Timestamp created_at
    }

    User "1" --> "0..*" RefreshToken : sở hữu
    User "1" --> "0..*" Song : tạo / sở hữu
    User "1" --> "0..*" TranscriptionJob : thực thi
    User "1" --> "0..*" PracticeSession : luyện tập
    User "1" --> "0..*" MicroDrill : nhận bài tập
    User "1" --> "0..*" UserBookmark : yêu thích
    User "1" --> "0..*" RagKnowledgeDoc : quản trị
    User "1" --> "0..*" UserSubscription : đăng ký
    User "1" --> "0..*" PaymentTransaction : thanh toán
    User "1" --> "0..*" AiTelemetryLog : báo cáo

    SubscriptionPlan "1" --> "0..*" UserSubscription : áp dụng
    SubscriptionPlan "1" --> "0..*" PaymentTransaction : gói mua

    Song "1" --> "0..*" TranscriptionJob : chuyển âm
    Song "1" *-- "1..*" MidiVersion : phiên bản MIDI
    Song "1" --> "0..*" PracticeSession : được tập
    Song "1" --> "0..*" MicroDrill : tạo bài tập từ
    Song "1" --> "0..*" UserBookmark : được ghim

    MidiVersion "1" --> "0..*" PracticeSession : dùng để chấm
    PracticeSession "1" *-- "0..*" NoteErrorLog : chi tiết lỗi
    PracticeSession "1" --> "0..*" MicroDrill : sinh ra
```

---

## 6. Đánh giá thực nghiệm & Câu hỏi nghiên cứu (Luận văn)

### 6.1. Câu hỏi nghiên cứu (Research Questions)
* **RQ1:** Việc kết hợp tiền xử lý tách stem (**HTDemucs**) với chuyển âm **Audio-to-MIDI** (`Basic Pitch` / `MuScriptor`) và bộ hậu xử lý tất định (*Quantize* + lọc nốt rác) cải thiện độ chính xác nhận diện nốt (**Onset F1-Score, Frame F1-Score**) và giảm tỷ lệ người dùng phải sửa tay như thế nào?
* **RQ2:** Kiến trúc **Hybrid Local-First (Rust `midir`/`cpal`/`rustysynth` + tách cứng 2 pha AI/Realtime)** đảm bảo độ trễ phản hồi âm thanh, độ chính xác chấm điểm thời gian thực (ms) và mức tiêu thụ RAM/VRAM ra sao trên máy cấu hình phổ thông?
* **RQ3:** Hệ thống **AI Coach sử dụng RAG (`pgvector`)** kết hợp tự động sinh **Micro-Drills** có giúp người học cải thiện điểm chính xác và rút ngắn thời gian vỡ đoạn khó so với luyện tập thông thường không?

### 6.2. Kế hoạch Kiểm thử & Đánh giá (Đáp ứng Tiêu chí 6 LVN)
* **Phần 1 — Kiểm thử chức năng & tích hợp:** Kiểm thử xác thực JWT/RBAC, quy trình duyệt kho bài mẫu Public Domain trên Web Admin, đồng bộ dự án MIDI nhẹ (On-Exit / Manual Sync), các thao tác chỉnh sửa Piano Roll (`EditCommand` Undo/Redo), 3 chế độ luyện tập và luồng sinh Micro-Drill từ RAG.
* **Phần 2 — Đánh giá kết quả AI (Chuẩn ngành MIR) & Người dùng thật:**
  * Đo **Onset F1-Score**, **Frame F1-Score** và sai số BPM trên tập bản nhạc có sẵn cặp *(Audio – MIDI chuẩn)*, so sánh 3 cấu hình: *Basic Pitch thô* vs. *HTDemucs + Basic Pitch* vs. *MuScriptor Small*.
  * Thống kê **Active Learning** từ lịch sử sửa nốt Piano Roll theo 3 loại lỗi (*false positive*, *octave error*, *timing jitter*) để chứng minh hiệu quả hậu xử lý.
  * Đánh giá **RAG Guardrails** trên bộ 30–50 tình huống lỗi mẫu: đo **Faithfulness / Groundedness**, **Context Precision / Recall** và tỷ lệ kích hoạt **Abstention Fallback** khi câu hỏi ngoài kho tri thức.
  * Đo độ trễ tổng (*Input-to-Audio Latency*) của 3 luồng MIDI / Bàn phím / Micro và mức RAM/VRAM ở Pha 1 vs. Pha 2.
  * Thử nghiệm trên 10–15 người học đàn/CLB âm nhạc để đo độ cải thiện điểm *Accuracy* và *Timing Offset (ms)* trước và sau khi tập theo **Micro-Drill** do RAG Coach đề xuất (kết hợp **Dynamic Skill Profile**).

---

## 7. Lộ trình triển khai 12 tuần (Vertical Slice First)

1. **Tuần 1–2 (Core Rust, Audio Engine & Salamander `.sf3`):** Dựng workspace Rust (`lexi-core`, `lexi-infra`, `lexi-tauri`), tối ưu SoundFont **Salamander Grand Piano** nén `.sf3`, tích hợp `rustysynth` + `cpal` (WASAPI Shared) và `midir` + ánh xạ bàn phím (Chromatic FL Studio + Scale Lock) phát tiếng độ trễ thấp.
2. **Tuần 3–4 (AI Sidecar Pipeline & Piano Roll cơ bản):** Tích hợp `ai-sidecar` (`HTDemucs` + `Basic Pitch` + Beat Tracking `librosa` tự hủy sau khi chạy), xây dựng trình biên tập Piano Roll trên `<canvas>` hỗ trợ sửa nốt, *Quantize*, *Dynamic Tempo Map*, đồng bộ kép Audio + MIDI Replay và xuất `.mid`. *(Cột mốc: chạy thông suốt từ MP3 ra MIDI phát lại bằng tiếng đàn Salamander).*
3. **Tuần 5–6 (Practice Engine & Micro YIN/MPM):** Hoàn thiện màn hình **Falling Notes** (60fps), **Wait Mode**, **Play-Along Grading** (*Perfect / Early / Late / Miss*), tách bè trên stem UVR, vòng lặp `A–B`, và luồng Input thứ 3 (Micro đơn âm với YIN/MPM).
4. **Tuần 7–8 (Backend API, PostgreSQL 14 Bảng & RAG `pgvector`):** Dựng `backend-api` + schema 14 bảng PostgreSQL, bật `pgvector` nạp kho tài liệu nhạc lý/kỹ thuật ngón, triển khai **AI Coach** xuất JSON Schema sinh **Micro-Drills** bấm chạy trực tiếp trên Desktop App, và cơ chế **Homepage Projects (On-Exit / Manual Sync)**.
5. **Tuần 9–10 (`frontend-admin` & Hoàn thiện sản phẩm):** Xây dựng trang Web Admin (quản lý User, duyệt bài mẫu Public Domain, quản trị tài liệu RAG, Dashboard Telemetry chất lượng AI), bổ sung chế độ đối chứng `MuScriptor Small` và đóng gói bản cài Desktop.
6. **Tuần 11–12 (Benchmark MIR, Thử nghiệm người dùng & Viết Luận văn):** Chạy đo đạc Onset/Frame F1-Score, độ trễ Audio/MIDI, RAM/VRAM, thu thập kết quả thử nghiệm người học với RAG Coach và hoàn thiện báo cáo luận văn.