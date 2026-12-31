# CONTEXT.md — MASTER SPECIFICATION: LEXISTUDIO (v4.0 — Finalized Architecture)

> **Single Source of Truth** cho Luận văn Tốt nghiệp ngành Kỹ thuật phần mềm (Đại học Cần Thơ) và làm ngữ cảnh gốc cho các AI Coding Agents (`Antigravity`, `Claude Code`, `Codex`).
>
> **Tên đề tài học thuật đề xuất:** *Thiết kế và xây dựng hệ thống biên tập, kết xuất video đồ họa tất định theo hướng Code-to-Video tích hợp tác tử AI qua giao thức MCP và kiểm định chất lượng tự động (LexiStudio).*
>
> **Trạng thái:** Kiến trúc **Hybrid Local-First** đã chốt hoàn chỉnh (Desktop App + MCP Server chạy cục bộ kết hợp `backend-api` mỏng, `PostgreSQL` 14 bảng và `frontend-admin` Web). Mọi chỉ số về hiệu năng phần cứng, tốc độ render, tỷ lệ vượt qua Auto-QA và độ chính xác căn chỉnh phụ đề sẽ được xác nhận bằng thực nghiệm (benchmark).

---

## 1. Tổng quan & Phạm vi sản phẩm (Overview & Scope)

### 1.1. Bản chất sản phẩm
**LexiStudio** là hệ thống sản xuất và biên tập video ngắn (**1–3 phút**) theo hướng **Contract-Driven Code-to-Video**, vận hành theo mô hình **Hybrid Local-First**:
* **Phía máy người dùng (Local-First Desktop & MCP Runtime):** Ứng dụng Desktop (`Tauri v2` + `React 19`) tích hợp `MCP Server` (`studio-mcp`), thực thi toàn bộ tác vụ nặng cục bộ gồm: mở rộng ý tưởng (`Prompt Enhancer`), tổng hợp giọng đọc tiếng Việt đa vai (`VieNeu-TTS`), căn chỉnh phụ đề (`Whisper`), biên dịch cảnh theo hợp đồng (`Typed Manifests` + `Style Pack`), kiểm định chất lượng 3 lớp (`Auto-QA`), biên tập Timeline không phá hủy và kết xuất `.mp4` qua `Headless Chromium CDP + FFmpeg Zero-Disk Pipe`.
* **Phía máy chủ quản trị & đồng bộ (`backend-api` + `PostgreSQL` + `frontend-admin`):** Dịch vụ REST API mỏng kết nối CSDL quan hệ **PostgreSQL** và giao diện quản trị Web độc lập (`frontend-admin`), đảm nhiệm xác thực người dùng (JWT/RBAC), phân phối/kiểm duyệt kho `Style Pack` & âm thanh, đồng bộ dự án nhẹ theo cơ chế **On-Exit / Explicit Sync**, lưu trữ mốc phiên bản (`Project Snapshots`), thanh toán gói dịch vụ (`Subscription & Billing`) và tổng hợp dữ liệu chẩn đoán (`Telemetry`) phục vụ vận hành và đánh giá thực nghiệm.

Hệ thống hỗ trợ **3 nhóm phong cách đồ họa** dùng chung một lõi kết xuất tất định:
1. **Motion Graphics** *(Swiss / Modern Tech Motion — GSAP & SVG)*
2. **Cartoon Giả 2D** *(Modern Vector Cartoon / Stickman Storytelling)*
3. **3D Toon / Low-Poly** *(Three.js `MeshToonMaterial` / 2D Sprite trong sân khấu 3D tối giản)*

### 1.2. Đầu ra mục tiêu
* **Định dạng:** `.mp4` (`H.264` + `AAC`), tốc độ khung hình cố định **30fps**.
* **Độ phân giải & Tỷ lệ (Responsive Stage):** Hỗ trợ cả **Ngang `16:9` (`1920×1080`)** và **Dọc `9:16` (`1080×1920`)** với hệ tọa độ chuẩn hóa và vùng an toàn phụ đề tự động.
* **Thời lượng:** Tối đa **3 phút** (`5.400 frames`).
* **Âm thanh:** Chuẩn hóa âm lượng mục tiêu **-14 LUFS** (tự động hạ nhạc nền — Sidechain Auto-Ducking khi có giọng nói); hỗ trợ **5–7 giọng đọc tiếng Việt cục bộ**, kho nhạc/SFX hệ thống và **kho âm thanh người dùng tự import (`user-audio`)**.

### 1.3. Luồng trải nghiệm & Phạm vi biên tập (In-Scope vs. Out-of-Scope)
* **Luồng điều hướng & Đồng bộ dự án (Project-First Homepage & Controlled Cloud Sync):**
  * Màn hình khởi đầu của Desktop App sau khi đăng nhập (hoặc tiếp tục phiên offline đã cache JWT) là **Trang Quản lý Dự án (Homepage — Projects Dashboard)**, hiển thị danh sách dự án cục bộ kèm trạng thái đồng bộ đám mây (`Local Only`, `Synced`, `Pending Sync`) và công tắc **Tự động đồng bộ khi thoát dự án (`Auto-Sync on Exit`)**.
  * Trong suốt quá trình làm việc bên trong một dự án (lập Storyboard, sinh giọng, biên tập Timeline, render), mọi thay đổi được lưu tức thời xuống ổ đĩa cục bộ (`%LOCALAPPDATA%/LexiStudio/projects/<id>/`) để đảm bảo tốc độ và không tốn băng thông.
  * Hệ thống **chỉ đẩy metadata & mã kịch bản dự án lên PostgreSQL** tại đúng **2 thời điểm**: (1) người dùng bấm nút **Lưu lên Cloud (Sync Now)** trong thanh công cụ dự án hoặc trên card dự án ở Homepage, hoặc (2) người dùng thoát dự án quay trở về **Homepage** khi tùy chọn `Auto-Sync on Exit` đang bật (chỉ chạy nếu dự án có thay đổi mới so với lần sync gần nhất và nằm trong hạn mức gói dịch vụ).
* **Trong phạm vi (In-Scope):**
  * **Prompt Enhancer & Human-in-the-Loop Storyboard:** Mở rộng ý tưởng thô thành bản tóm tắt có cấu trúc (`CreativeBrief`), thiết lập phân vai nhân vật (`Cast Setup` gắn với giọng đọc), duyệt kịch bản phân cảnh và chọn `Style Pack` / `Shot Card`.
  * **Tách rời `Core SDK` và `Style Pack` động + `StyleExtractor` (Luồng A):** Cho phép Admin/User thêm phong cách mới từ Web Admin hoặc trích xuất trực tiếp từ video mẫu ($\le 30\text{s}$).
  * **Interactive Timeline không phá hủy:** Xem trước theo đồng hồ ảo, **Cắt (Split)**, **Xóa (Delete)**, đổi thứ tự cảnh, sửa chữ/phụ đề, tạo lại giọng đọc riêng 1 cảnh, kéo thả SFX/BGM (`builtin` hoặc `user-audio`), và **Sửa cục bộ từng Scene bằng AI** (mọi thao tác qua `EditCommand` Undo/Redo).
  * **MCP Server (`studio-mcp`):** Cho phép `Antigravity`, `Claude Code`, `Codex` điều phối trực tiếp trên lõi Studio và đồng bộ giao diện qua File Watcher.
  * **Quản trị Web (`frontend-admin`) & Gói dịch vụ (`Billing`):** Quản lý User/RBAC, duyệt `Style Pack` / `Audio`, đánh dấu yêu thích (`Bookmarks`), khôi phục mốc phiên bản (`Project Snapshots`), thanh toán Sandbox (PayOS/VietQR) và Dashboard Telemetry.
* **Ngoài phạm vi MVP (Out-of-Scope — đưa vào Hướng phát triển):**
  * **Không** xây dựng trình chỉnh sửa **Keyframe thủ công** (độ nảy được giải quyết bằng hàm vật lý giải tích `sdk.spring()`).
  * **Không** hỗ trợ import nhân vật gắn xương phức tạp (**Live2D `.moc3`, Spine, mô hình 3D `.glb` có skeletal animation**) hay tự vẽ nhân vật giải phẫu phức tạp từ số 0 bằng code.
  * **Không** nhận cắt ghép video `.mp4` quay thật (live-action footage) hay render video trên máy chủ cloud.

---

## 2. Định vị & So sánh các hệ thống tương đương (Related Systems)

| Hệ thống | Kiến trúc & Runtime | Thế mạnh chính | Điểm khác biệt cốt lõi của **LexiStudio** |
| :--- | :--- | :--- | :--- |
| **JsonCut** | Closed-source Cloud SaaS + MCP | Chỉnh sửa theo lớp JSON, tích hợp 30+ model đám mây trả phí (Veo, Kling, FLUX, ElevenLabs). | LexiStudio vận hành **Hybrid Local-First** dùng **Rust**, **0đ chi phí render/voice đám mây**, tập trung vào tính tất định, Sandbox 3 lớp và tối ưu tiếng Việt. |
| **HyperFrames / OpenMotion** | TypeScript / Node.js / Next.js + Desktop/Cloud | Đa năng cấp công nghiệp (edit footage, remake video, gọi API trả phí). | LexiStudio thay lõi Node.js nặng bằng **Shared Rust Core (4 Crates)**, kiểm định dấu tiếng Việt (`fontReport`) và có Web Admin quản trị kho Style/Telemetry. |
| **Lemo-Opuscar** | Claude Code Plugin (Node.js + Python + Blender) | 99 phong cách phim nghệ thuật, tách rõ bộ guide `DIRECTOR.md` / `TECHNIQUE.md` / `STYLE.md`. | LexiStudio kế thừa cách tách guide nhưng đóng gói thành **Desktop App trực quan** có Homepage quản lý dự án, Timeline, `Prompt Enhancer` và `Checkpointing`. |
| **Video-Shotcraft** | Remotion (React/Node.js) + Workbench | 124 thẻ công thức cú máy (Shot Recipes) chuyên quảng cáo UI sản phẩm. | LexiStudio kế thừa tư duy **Shot Recipe Cards** nhưng chạy nhẹ không cần hệ sinh thái Remotion và hỗ trợ đa phong cách (Motion / Cartoon / 3D). |
| **LumReels** | Node.js + Python + HyperFrames (Web local) | Tối ưu font & giọng Việt, batch generator, kinh nghiệm xử lý lỗi FFmpeg Windows. | LexiStudio kế thừa bộ 25 font OFL và kinh nghiệm FFmpeg `-14 LUFS`, nâng cấp lên kiến trúc **Rust + Tauri + MCP + Web Admin + PostgreSQL**. |

---

## 3. Kiến trúc hệ thống & Giao tiếp đa tiến trình (Hybrid Local-First)

### 3.1. Kiến trúc chia sẻ lõi (Dual-Interface Shared Rust Core — 4 Crates)
Một lõi nghiệp vụ thuần Rust duy nhất (`studio-core`) phục vụ song song hai giao diện cục bộ (**Desktop GUI `studio-tauri`** và **MCP Server `studio-mcp`**), đồng thời giao tiếp với **`backend-api`** qua HTTPS REST:

| Crate / Thành phần | Trách nhiệm | Nguyên tắc phụ thuộc |
| :--- | :--- | :--- |
| **`studio-core`** | Chứa 3 module nội bộ: `domain` (Entity, Frame-Accurate Integer Timebase 30fps, Typed Manifests, `StylePack`, `CreativeBrief`), `application` (Use cases, Pipeline, `EditCommand` Undo/Redo, Ports/Traits: `TtsAdapter`, `AiProvider`, `SceneRenderer`), và `contracts` (Versioned DTO/JSON Schema). | **Thuần Rust**, không phụ thuộc Tauri, MCP SDK, FFmpeg hay bất kỳ SDK AI nào. |
| **`studio-infra`** | Triển khai các Port: `OpenAiCompatibleProvider` & `ClaudeCliProvider` (kèm bảo mật key), `StyleExtractor` (Luồng A), `TtsAdapter` (Python sidecar `VieNeu-TTS`), `whisper-rs`, FFmpeg 2-pass Audio Mixer, Local Asset HTTP Server, Scene Hydration Compiler, 3-Layer Sandbox & Auto-QA, Rust Chromium CDP Renderer + Slot Queue, Auth/Sync Client & Telemetry Batch Queue. | Phụ thuộc `studio-core`, không chứa logic UI. |
| **`studio-tauri`** | Lớp vỏ Desktop App (Tauri v2), ánh xạ Use Cases sang `#[tauri::command]`, quản lý file watcher (`notify`) và vòng đời ứng dụng. | Phụ thuộc `studio-core` và `studio-infra`. |
| **`studio-mcp`** | Binary MCP Server (`lexistudio-mcp`, giao tiếp `stdio` JSON-RPC 2.0) cho `Antigravity`, `Claude Code`, `Codex` thao tác trực tiếp vào cùng `studio-core` và thư mục dự án cục bộ. | Phụ thuộc `studio-core` và `studio-infra`. |
| **`backend-api`** | REST API mỏng kết nối **PostgreSQL**, xử lý Auth/RBAC, danh mục `Style Pack` / `Shot` / `Audio`, `Bookmarks`, `Project Sync & Snapshots`, `Billing` (PayOS/VietQR Sandbox Webhook) và tiếp nhận lô `Telemetry`. | Độc lập với máy người dùng; không xử lý media nặng. |
| **`frontend-desktop`** | Giao diện React 19 + TypeScript + Tailwind + Zustand trên Desktop App (Homepage Projects, Prompt Enhancer, Cast Setup, Storyboard, Timeline, Preview, Billing modal). | Giao tiếp qua Tauri IPC & `127.0.0.1` Preview Server. |
| **`frontend-admin`** | Giao diện React 19 độc lập chạy trên trình duyệt cho Admin (Quản lý User/RBAC, duyệt `Style Pack` / `Audio`, cấu hình gói dịch vụ & giao dịch, Dashboard Telemetry). | Giao tiếp qua `backend-api` (HTTPS REST + JWT). |

### 3.2. Sơ đồ kiến trúc tổng thể (System Design — Mermaid)
```mermaid
flowchart TB
    subgraph ClientMachine["MÁY NGƯỜI DÙNG (Local-First Desktop & MCP Runtime)"]
        direction TB

        subgraph UILayer["Tầng Giao diện & Tác tử"]
            DESKTOP_UI["frontend-desktop (React 19 + WebView2)<br/>Homepage Projects (Auto-Sync on Exit / Manual Sync)<br/>Prompt Enhancer · Cast Setup · Storyboard · Timeline<br/>StyleExtractor UI · iframe Preview (postMessage SEEK)"]
            MCP_CLIENT["AI Coding Agents<br/>Antigravity · Claude Code · Codex"]
        end

        subgraph HostLayer["Tầng Host Adapters (Thin Hosts)"]
            TAURI["studio-tauri (Tauri v2)<br/>IPC Commands · Event Stream · File Watcher"]
            MCP_SRV["studio-mcp (Binary)<br/>MCP Server (stdio JSON-RPC 2.0)"]
        end

        subgraph CoreLayer["Tầng Lõi Nghiệp vụ (Thuần Rust — Clean Architecture)"]
            CORE["studio-core<br/>Domain (30fps Timebase, Typed Manifests, StylePack, Brief)<br/>Application (Pipeline, EditCommand Undo/Redo, Ports)<br/>Contracts (Versioned JSON Schema)"]
        end

        subgraph InfraLayer["Tầng Hạ tầng Cục bộ (studio-infra)"]
            AI_ADAPT["AI Provider Adapters (BYO-AI)<br/>OpenAI-Compatible (Cloud & Local) · Claude CLI<br/>Checkpointing & Hot-Swap"]
            EXTRACTOR["StyleExtractor Engine (Luồng A)<br/>FFmpeg Scene Detect & Keyframes · K-Means Color<br/>Vision LLM (JSON Schema) -> Style Pack + Preview QA"]
            COMPILER["Scene Hydration Compiler & Auto-QA (3 Lớp)<br/>Static Linter · Nạp studio-sdk.js (cố định) + style-runtime.js (động)<br/>CSP/DOM Guard · DOM Bounds + fontReport · Self-Healing"]
            AUDIO["Audio-First Engine<br/>VieNeu-TTS Sidecar (5–7 giọng, CPU)<br/>whisper-rs · FFmpeg 2-pass (-14 LUFS)"]
            RENDER["Deterministic Renderer<br/>Local Asset HTTP (127.0.0.1) · Vendor JS (offline)<br/>Headless Chromium CDP -> Zero-Disk FFmpeg Pipe"]
            SYNC_CLIENT["Auth, Controlled Sync & Telemetry Client<br/>JWT Cache · On-Exit/Manual Project Sync · telemetry_queue.jsonl"]
        end

        LOCAL_FS[("Local Storage (%LOCALAPPDATA%/LexiStudio)<br/>credentials.json · models/ · style-packs/ · telemetry_queue.jsonl<br/>projects/<id>/ · user-audio/ · user-characters/")]

        DESKTOP_UI <-->|"Tauri IPC"| TAURI
        DESKTOP_UI -.->|"HTTP 127.0.0.1<br/>(Offline Preview)"| RENDER
        MCP_CLIENT <-->|"MCP stdio"| MCP_SRV
        TAURI --> CORE
        MCP_SRV --> CORE

        CORE --> AI_ADAPT
        CORE --> EXTRACTOR
        CORE --> COMPILER
        CORE --> AUDIO
        CORE --> RENDER
        CORE --> SYNC_CLIENT

        EXTRACTOR --> AI_ADAPT
        EXTRACTOR --> COMPILER
        AI_ADAPT --> LOCAL_FS
        COMPILER --> LOCAL_FS
        AUDIO --> LOCAL_FS
        RENDER --> LOCAL_FS
        SYNC_CLIENT --> LOCAL_FS
    end

    subgraph ServerCloud["MÁY CHỦ QUẢN TRỊ & ĐỒNG BỘ (Lightweight Management Server)"]
        direction TB
        ADMIN_WEB["frontend-admin (React 19 Web Browser)<br/>Quản lý User/RBAC · Duyệt Style Pack / Shot / Audio<br/>Quản lý Gói cước & Giao dịch · Dashboard Telemetry"]

        subgraph BackendAPI["backend-api (REST API mỏng)"]
            AUTH_MOD["Auth & RBAC<br/>JWT · Refresh Token"]
            CAT_MOD["Catalog, Bookmarks & Approval<br/>Style Pack · Shots · Audio · User Bookmarks"]
            SYNC_MOD["Controlled Sync & Snapshots<br/>Project Metadata · Scene Scripts · Snapshots (3/10)"]
            BILL_MOD["Subscription & Billing<br/>Plans · PayOS/VietQR Sandbox · HMAC Webhook"]
            TEL_MOD["Telemetry Ingestion & Analytics<br/>Rate Limit -> Bounded Channel -> Bulk Insert -> Short Cache"]
        end

        PG[("PostgreSQL (14 Bảng)<br/>Users · RefreshTokens · SubscriptionPlans · UserSubscriptions<br/>PaymentTransactions · StyleManifests · ShotRecipes · AudioAssets<br/>UserBookmarks · Projects · ProjectSnapshots · Scenes · QaAuditLogs · RenderJobs")]
        OBJ_STO[("Static Asset Storage<br/>BGM / SFX hệ thống (.ogg/.mp3)")]

        ADMIN_WEB <-->|"HTTPS REST + JWT"| BackendAPI
        AUTH_MOD --> PG
        CAT_MOD --> PG
        CAT_MOD --> OBJ_STO
        SYNC_MOD --> PG
        BILL_MOD --> PG
        TEL_MOD --> PG
    end

    SYNC_CLIENT <-->|"HTTPS REST + JWT<br/>(On-Exit/Manual Sync, Tải/Publish Style, Batch Telemetry)"| BackendAPI
```

### 3.3. Sơ đồ Use Case tổng quan (PlantUML)
```plantuml
@startuml UseCase_LexiStudio_v4
left to right direction
skinparam packageStyle rectangle
skinparam shadowing false
skinparam roundcorner 12
skinparam actorStyle awesome

actor "Người dùng\n(Creator)" as User #DBEAFE
actor "AI Coding Agent\n(MCP Client)" as Agent #FEF3C7
actor "Quản trị viên\n(Admin)" as Admin #FCE7F3
actor "Cổng Thanh toán\n(PayOS/VietQR Sandbox)" as Gateway #DCFCE7

rectangle "Hệ thống LexiStudio (Desktop App + MCP + Backend + Web Admin)" {

  package "Tài khoản, Gói dịch vụ & Đồng bộ có kiểm soát" {
    usecase "UC01: Đăng nhập / Đăng ký tài khoản" as UC01
    usecase "UC02: Cấu hình AI Provider (BYO-AI)\n& Quyền riêng tư Telemetry" as UC02
    usecase "UC03: Quản lý Dự án tại Homepage\n(Auto-Sync khi thoát / Lưu thủ công)" as UC03
    usecase "UC04: Lưu & Khôi phục mốc phiên bản\n(Project Snapshots)" as UC04
    usecase "UC05: Đánh dấu yêu thích tài nguyên\n(Bookmarks: Style / Shot / Audio)" as UC05
    usecase "UC06: Nâng cấp gói Pro qua thanh toán QR" as UC06
  }

  package "Tạo & Quản lý Style Pack (Luồng A)" {
    usecase "UC07: Trích xuất Style Pack từ Video mẫu\n(FFmpeg + Vision AI)" as UC07
    usecase "UC08: Đóng góp Style Pack lên hệ thống\n(Publish chờ duyệt)" as UC08
  }

  package "Sản xuất & Biên tập Video (Desktop / MCP)" {
    usecase "UC09: Mở rộng ý tưởng có cấu trúc\n(Prompt Enhancer -> CreativeBrief)" as UC09
    usecase "UC10: Thiết lập Phân vai (Cast Setup)\n& Import nhân vật 2D / Âm thanh" as UC10
    usecase "UC11: Lập & duyệt Storyboard AI\n(Human-in-the-Loop)" as UC11
    usecase "UC12: Sinh giọng Việt (5–7 giọng)\n& Căn chỉnh phụ đề" as UC12
    usecase "UC13: Biên dịch cảnh theo Style Pack\n& Kiểm định Auto-QA (3 lớp)" as UC13
    usecase "UC14: Biên tập Timeline & Sửa cục bộ\ntừng Scene bằng AI" as UC14
    usecase "UC15: Xuất bản video MP4\n(CDP + FFmpeg Pipe, -14 LUFS)" as UC15
    usecase "UC16: Điều phối tạo/cập nhật dự án\nqua MCP Tools (stdio)" as UC16
  }

  package "Cơ chế Tự động & Chịu lỗi" {
    usecase "UC17: Tự vá lỗi mã cảnh\n(Self-Healing Diff/Patch)" as UC17
    usecase "UC18: Chuyển nóng AI Provider\n(Checkpointing & Hot-Swap)" as UC18
    usecase "UC19: Gom lô & Đẩy Telemetry\n(Auto-QA & Render Logs)" as UC19
  }

  package "Quản trị Hệ thống (Web Admin)" {
    usecase "UC20: Quản lý người dùng & Phân quyền" as UC20
    usecase "UC21: Quản lý & Kiểm duyệt\nStyle Pack / Shot Recipe / Audio" as UC21
    usecase "UC22: Quản lý gói cước & Đối soát giao dịch" as UC22
    usecase "UC23: Xem Dashboard thống kê\nAuto-QA, Hiệu năng & Doanh thu" as UC23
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
User --> UC14
User --> UC15

Gateway --> UC06 : Webhook xác nhận

Agent --> UC12
Agent --> UC13
Agent --> UC15
Agent --> UC16

Admin --> UC01
Admin --> UC20
Admin --> UC21
Admin --> UC22
Admin --> UC23

UC07 ..> UC13 : <<include>>\n(Chạy thử QA cảnh mẫu)
UC08 ..> UC07 : <<extend>>
UC11 ..> UC09 : <<extend>>\n(Nhận CreativeBrief)
UC17 ..> UC13 : <<extend>>\n(Khi rớt Auto-QA)
UC18 ..> UC13 : <<extend>>\n(Khi hết Quota AI)
UC13 ..> UC19 : <<include>>
UC15 ..> UC19 : <<include>>

@enduml
```

### 3.4. Cấu trúc thư mục tổng thể (Tách biệt Bundle, Local Data & Server)
```text
lexistudio/
├── Cargo.toml
├── CONTEXT_LexiStudio_v4.md
├── crates/
│   ├── studio-core/            # Thuần Rust: Domain, Application, Contracts (30fps)
│   ├── studio-infra/           # Rust: AI Adapters, StyleExtractor, Compiler/QA, TTS/Whisper, CDP/FFmpeg, Sync/Telemetry
│   ├── studio-tauri/           # Desktop Host (Tauri v2)
│   └── studio-mcp/             # Binary MCP Server (stdio JSON-RPC 2.0)
├── backend-api/                # REST API mỏng + PostgreSQL Migrations + Billing Webhook + Telemetry Worker
├── frontend-desktop/           # React 19 UI cho Creator (Homepage Projects, Enhancer, Storyboard, Timeline)
├── frontend-admin/             # React 19 Web UI độc lập cho Admin (Users, Catalog Approval, Billing, Dashboard)
└── resources/                  # Read-Only Bundle đóng gói kèm Desktop App
    ├── guides/                 # DIRECTOR.md, TECHNIQUE.md
    ├── vendor/                 # gsap.min.js, three.module.min.js (100% offline)
    ├── sdk/studio-sdk.js       # Core Runtime cố định (Virtual Clock, spring, fontReport, sprite/svgRig)
    ├── styles/                 # 4–5 Default Style Packs (mỗi gói gồm manifest.yaml, guide.md, style-runtime.js)
    ├── shots/                  # 10–15 Shot Recipe Cards (*.md)
    ├── python/                 # tts_vieneu.py (batch runner)
    └── assets/
        ├── fonts/              # 25 họ font OFL tiếng Việt (@fontsource/* .woff2 + fonts.css)
        ├── bgm/                # Kho nhạc nền mặc định
        └── sfx/                # 30 hiệu ứng âm thanh chuẩn nén Opus (.ogg)

# Thư mục dữ liệu cục bộ trên máy người dùng (%LOCALAPPDATA%/LexiStudio/)
├── credentials.json            # API Key cá nhân (chỉ user đọc: icacls/chmod 600)
├── config.json                 # Cấu hình AI Provider, autoSyncOnExit, telemetryOptIn, đường dẫn Python
├── telemetry_queue.jsonl       # Hàng đợi log chẩn đoán gom lô & đẩy bù khi offline
├── models/                     # Trọng số AI cục bộ (VieNeu-TTS, whisper-tiny)
├── style-packs/                # Style Packs tải từ server hoặc trích xuất qua StyleExtractor
├── user-audio/{bgm,sfx}/       # Kho âm thanh tự import + metadata.json
├── user-characters/            # Nhân vật 2D tự import (PNGTuber Sprite / Layered SVG)
└── projects/<project-id>/      # project.json, scenes/*.html, audio/*.wav, exports/*.mp4
```

---

## 4. Quy trình Sáng tạo, Biên dịch & Kiểm chứng theo Hợp đồng

### 4.1. `Prompt Enhancer` (Mở rộng ý tưởng có cấu trúc trước Storyboard)
Đặt ngay trước bước lập Storyboard trên `frontend-desktop` (người dùng có thể bỏ qua nếu đã có kịch bản chi tiết, hoặc để MCP Agent tự mở rộng khi dùng qua `studio-mcp`):
1. **Đầu vào tối giản:** Người dùng nhập 1–2 câu ý tưởng thô, chọn thời lượng mục tiêu (`30s` / `60s` / `90s`+), tỷ lệ (`16:9` / `9:16`) và `Style Pack`.
2. **Sinh `CreativeBrief` JSON Schema:** AI đang kích hoạt mở rộng thành 5 trường có cấu trúc:
   * `targetAudienceAndTone`: Đối tượng khán giả và giọng điệu thuyết minh.
   * `hook`: Câu mở đầu thu hút trong 3 giây đầu tiên.
   * `outline`: Dàn ý các luận điểm chính (*Mở bài – Diễn giải – Kết luận*).
   * `visualAndCastDirection`: Gợi ý bối cảnh đồ họa và danh sách nhân vật (`cast`).
   * `estimatedSceneCount`: Số phân cảnh đề xuất khớp với thời lượng mục tiêu.
3. **Human-in-the-Loop:** Người dùng chỉnh sửa trực tiếp từng mục hoặc yêu cầu gợi ý lại trước khi chuyển sang bước lập Storyboard.

### 4.2. Tách rời `Core SDK` và `Style Pack` động + `StyleExtractor` (Luồng A)
* **`studio-sdk.js` (Core Runtime cố định):** Chỉ cung cấp nguyên thủy kỹ thuật dùng chung: `window.__studioSeek(timeMs)`, `sdk.prog()`, `sdk.spring()`, `sdk.expOut()`, `sdk.random(seed)`, chuẩn hóa `16:9`/`9:16` và `safeZone`, `sdk.autoFitText()`, `sdk.fontReport()` (kiểm tra ký tự mẫu `ẮẰẲẴẶ ẤẦẨẪẬ ĐƯƠ Ữ Ỷ Ệ Ọ` trên 25 font OFL), cùng bộ điều khiển chuyển động cho nhân vật nhập ngoài (`sdk.sprite.character()`, `sdk.svgRig.animate()`).
* **`Style Pack` (Gói plugin động):** Lưu trên PostgreSQL và đồng bộ về máy, mỗi gói gồm 3 phần:
  1. `manifest.yaml`: Định danh, nhóm (`motion` | `cartoon` | `3d`), bảng màu Hex, font OFL, thư viện nền (`gsap` | `three`) và ngưỡng `qa_constraints`.
  2. `guide.md`: Quy tắc thẩm mỹ, nhịp dựng và đặc tả API hướng dẫn AI sinh mã cảnh.
  3. `style-runtime.js` *(tùy chọn)*: Mã JS định nghĩa bộ dựng nhân vật hoặc hiệu ứng đặc thù của riêng phong cách đó. Khi biên dịch cảnh, Rust tự động nạp `studio-sdk.js` $\rightarrow$ `style-runtime.js` $\rightarrow$ mã cảnh AI, và cả hai đều chịu sự kiểm soát của Sandbox 3 lớp.
* **`StyleExtractor` (Luồng A — Tích hợp trực tiếp trong Desktop App & Web Admin):**
  1. **Trích xuất tín hiệu định lượng (FFmpeg — 0 token):** Dò điểm cắt cảnh (`select='gt(scene,0.3)'`), trích 6–8 keyframe đại diện và chạy phân cụm màu K-Means rút ra bảng màu Hex chính xác.
  2. **Phân tích thị giác có cấu trúc (Vision LLM — JSON Schema):** Gửi 6–8 keyframe kèm bảng màu và nhịp dựng để AI phân loại nhóm phong cách, ánh xạ sang font tiếng Việt gần nhất trong kho 25 font OFL và sinh bộ `manifest.yaml` + `guide.md` (+ khung `style-runtime.js` nếu cần).
  3. **Kiểm chứng tự động:** Hệ thống render thử 1 cảnh mẫu 5 giây bằng `Style Pack` vừa tạo và chạy `Auto-QA` (kiểm tra tương phản WCAG, vùng an toàn và `fontReport`) trước khi lưu thành tài sản dùng lại.

### 4.3. Phân vai nhân vật (`Cast Setup`), Import 2D & Sửa cục bộ từng Scene
* **Thiết lập Phân vai (`Cast Setup`):** Khai báo danh sách nhân vật dùng xuyên suốt dự án và gắn cứng mỗi nhân vật với **1 giọng đọc `voiceId`** (trong 5–7 giọng `VieNeu-TTS`) để đảm bảo đồng nhất tạo hình và giọng nói.
* **Ranh giới nhân vật:**
  * *AI tự sinh theo Style Pack:* Tập trung vào các phong cách hình khối/2D tối giản như **Modern Vector Cartoon** và **2D Sprite đặt trong sân khấu 3D tối giản**.
  * *Người dùng tự import (`user-characters/`):* Hỗ trợ trong MVP hai định dạng gọn nhẹ: **PNGTuber Sprite** (1–4 ảnh `.png` theo trạng thái `idle`, `talking`, `happy`, `surprised`) và **Layered SVG** (tách sẵn nhóm `head`, `arm_left`, `arm_right`, `leg_left`, `leg_right`, `mouth`).
* **Sửa cục bộ từng Scene (Targeted Scene Editing):** Cho phép chọn riêng 1 cảnh trên Timeline và nhập yêu cầu sửa cho AI. Hệ thống chỉ gửi đúng mã nguồn cảnh đó kèm `StyleManifest` để nhận bản vá `SEARCH / REPLACE`, chạy `Auto-QA` riêng cho cảnh đó, không ảnh hưởng các cảnh khác và hỗ trợ Undo/Redo qua `EditCommand`.

### 4.4. Scene Hydration Compiler & Sandbox 3 Lớp (`Auto-QA Gate`)
* **Lớp 1 (Static Security Linter):** Chặn `fetch`, `WebSocket`, `eval`, `iframe`, `requestAnimationFrame`, CSS `@keyframes`/`transition`, `localStorage` trong cả `style-runtime.js` lẫn mã cảnh AI (40–70 dòng hàm `setup` và `onSeek`).
* **Lớp 2 (Runtime Isolation):** Lắp ghép HTML với `<meta CSP>` nghiêm ngặt + DOM Guard Script + **Chromium cắt mạng 100%** (chỉ đọc từ `127.0.0.1:<port>`).
* **Lớp 3 (DOM Bounding-Box & Vietnamese Typography Audit):** Tua qua 5 mốc (`0%`, `25%`, `50%`, `75%`, `100%`), kiểm tra tràn khung, vi phạm `safe_zone_margin_px`, chồng chéo văn bản và `sdk.fontReport()`. Nếu lỗi, gửi cấu trúc lỗi cho AI vá bằng Diff/Patch tối đa **2 vòng**.

---

## 5. Kiến trúc AI Provider (BYO-AI), Âm thanh & Hợp đồng dữ liệu

### 5.1. Kiến trúc AI Provider chọn chủ động (BYO-AI)
Người dùng chủ động chọn **1 trong 2 chế độ độc lập** (không ép cài đặt nhiều tầng dự phòng):
1. **Chế độ MCP (`studio-mcp`):** Kết nối `Antigravity` / `Claude Code` / `Codex` qua `stdio` JSON-RPC 2.0; Desktop App không gọi API LLM.
2. **Chế độ chạy trực tiếp trong App (1 Active Provider duy nhất):**
   * **`OpenAiCompatibleProvider`:** Một adapter chuẩn `/v1/chat/completions` duy nhất phục vụ cả **Cloud API** (Gemini API, OpenAI, OpenRouter — lưu key cục bộ tại `credentials.json`) lẫn **Local API** (Ollama, LM Studio qua `http://127.0.0.1:...`), kèm nút *Thử kết nối* (`GET /v1/models`, 0 token).
   * **`ClaudeCliProvider` *(tùy chọn)*:** Gọi tiến trình con `claude -p` (không truyền `ANTHROPIC_BASE_URL` bên thứ 3).
* **Chịu lỗi (Checkpointing & Hot-Swap):** Mỗi cảnh đạt `Auto-QA` được lưu checkpoint cục bộ (`qa_passed`). Nếu nguồn AI đang dùng báo lỗi hết hạn mức (`429`), pipeline tạm dừng êm tại `PAUSED_QUOTA_EXCEEDED` để người dùng đổi sang cấu hình khác và bấm **Resume**.

### 5.2. Hệ thống Âm thanh, Phụ đề & Import `user-audio`
* **Audio-First Timing:** Dual-Text (`displayText` / `spokenText` qua `vn_normalizer.rs`), Python Sidecar **`VieNeu-TTS`** chạy CPU hỗ trợ **5–7 giọng Việt**, căn phụ đề qua `whisper-rs` (`whisper-tiny` Q5_1) và trộn âm **FFmpeg 2-Pass `-14 LUFS`** (`-filter_complex_threads 1`) kèm Sidechain Auto-Ducking.
* **Chuẩn hóa metadata khi import `user-audio`:** Người dùng chọn loại (`BGM` / `SFX`), chọn nhóm ngữ cảnh (`tags`: `transition`, `emphasis`, `error`, `upbeat`...) và nhập mô tả ngắn ($\le 100$ ký tự, mặc định lấy tên file + tags), kết hợp `ffprobe` tự đo `duration_ms` để AI đặt đúng mốc `startFrame`.

### 5.3. Hợp đồng dữ liệu Timeline cục bộ (30fps Integer Timebase)
```typescript
interface CharacterCast {
  id: string;
  name: string;
  source: "style_preset" | "user_sprite" | "user_svg_rig";
  presetId?: string;
  spriteStates?: { idle: string; talking?: string; happy?: string; surprised?: string };
  svgAssetPath?: string;
  voiceId: string;
  description?: string;
}

interface SceneNode {
  id: string;
  index: number;
  styleId: string;
  skillId: string;
  shotCardId?: string;
  parentSceneId?: string;      // Truy vết cảnh gốc khi thực hiện thao tác Split không phá hủy
  speakerId?: string;
  voiceId: string;
  displayText: string;
  spokenText: string;
  visualPrompt: string;
  generatedScript: string;
  compiledHtmlPath?: string;
  durationFrames: number;
  trimStartFrame: number;
  trimEndFrame: number;
  audioPath?: string;
  status: "planned" | "audio_ready" | "compiled" | "qa_passed" | "failed";
  qaRetryCount: number;
}

interface ProjectSchema {
  schemaVersion: "2.0.0";
  fps: 30;
  aspectRatio: "16:9" | "9:16";
  resolution: { width: number; height: number };
  defaultStyleId: string;
  captionsEnabled: boolean;
  syncState: {
    cloudProjectId?: string;
    autoSyncOnExit: boolean;
    isDirty: boolean;
    lastSyncedAt?: string;
  };
  bgm: { enabled: boolean; source: "builtin" | "user"; trackId: string; volume: number; autoDucking: boolean };
  cast: CharacterCast[];
  scenes: SceneNode[];
  sfxEvents: { id: string; source: "builtin" | "user"; sfxId: string; startFrame: number; volume: number }[];
  subtitleCues: { id: string; sceneId: string; text: string; startFrame: number; endFrame: number }[];
}
```

---

## 6. Thiết kế CSDL PostgreSQL (14 Bảng), Gói dịch vụ & Chịu tải Telemetry

### 6.1. Sơ đồ ERD PostgreSQL (Class Diagram không có Method — Mermaid)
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
        +String default_voice_id
        +String default_aspect_ratio
        +Timestamp created_at
        +Timestamp updated_at
    }

    class RefreshToken {
        +UUID id PK
        +UUID user_id FK
        +String token_hash UK
        +String device_name
        +Timestamp expires_at
        +Boolean is_revoked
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
        +Timestamp created_at
    }

    class UserSubscription {
        +UUID id PK
        +UUID user_id FK
        +UUID plan_id FK
        +Enum status
        +Timestamp started_at
        +Timestamp expires_at
        +Timestamp created_at
    }

    class PaymentTransaction {
        +UUID id PK
        +UUID user_id FK
        +UUID plan_id FK
        +String order_code UK
        +Int amount_vnd
        +String provider
        +Enum status
        +String gateway_tx_id
        +Timestamp paid_at
        +Timestamp created_at
    }

    class StyleManifest {
        +UUID id PK
        +UUID author_id FK
        +String slug UK
        +String name
        +Enum category
        +Enum access_tier
        +Enum approval_status
        +String version
        +JSONB yaml_metadata
        +Text markdown_guide
        +Text runtime_js
        +Boolean is_system_default
        +Timestamp created_at
        +Timestamp updated_at
    }

    class ShotRecipe {
        +UUID id PK
        +UUID created_by FK
        +String slug UK
        +String name
        +String category
        +Text markdown_guide
        +Boolean is_active
        +Timestamp created_at
    }

    class AudioAsset {
        +UUID id PK
        +UUID uploaded_by FK
        +String name
        +Enum asset_type
        +Enum source_scope
        +Enum access_tier
        +JSONB tags
        +String description
        +String file_url
        +Int duration_ms
        +String format
        +Boolean is_active
        +Timestamp created_at
    }

    class UserBookmark {
        +UUID id PK
        +UUID user_id FK
        +Enum target_type
        +UUID target_id
        +Timestamp created_at
    }

    class Project {
        +UUID id PK
        +UUID user_id FK
        +UUID default_style_id FK
        +UUID bgm_asset_id FK
        +String title
        +Text prompt
        +Enum aspect_ratio
        +Int fps
        +Boolean captions_enabled
        +JSONB cast_metadata
        +JSONB timeline_metadata
        +String schema_version
        +Timestamp synced_at
        +Timestamp created_at
        +Timestamp updated_at
    }

    class ProjectSnapshot {
        +UUID id PK
        +UUID project_id FK
        +Int version_number
        +String label
        +JSONB snapshot_payload
        +Timestamp created_at
    }

    class Scene {
        +UUID id PK
        +UUID project_id FK
        +UUID style_id FK
        +UUID shot_recipe_id FK
        +UUID parent_scene_id FK
        +Int scene_index
        +String speaker_id
        +String voice_id
        +Text display_text
        +Text spoken_text
        +Text visual_prompt
        +Text generated_script
        +Int duration_frames
        +Int trim_start_frame
        +Int trim_end_frame
        +Enum status
        +Int qa_retry_count
        +Timestamp updated_at
    }

    class QaAuditLog {
        +UUID id PK
        +UUID scene_id FK
        +UUID user_id FK
        +String ai_provider
        +String ai_model
        +Int attempt_number
        +Boolean passed
        +Boolean sandbox_passed
        +Boolean font_report_passed
        +Boolean safe_zone_passed
        +JSONB error_codes
        +Int prompt_tokens
        +Int completion_tokens
        +Timestamp created_at
    }

    class RenderJob {
        +UUID id PK
        +UUID project_id FK
        +UUID user_id FK
        +Enum status
        +Int total_frames
        +Int render_duration_ms
        +Float peak_ram_mb
        +Float peak_vram_mb
        +Float lufs_measured
        +Text error_message
        +Timestamp created_at
        +Timestamp completed_at
    }

    User "1" --> "0..*" RefreshToken : sở hữu
    User "1" --> "0..*" UserSubscription : đăng ký
    SubscriptionPlan "1" --> "0..*" UserSubscription : áp dụng
    User "1" --> "0..*" PaymentTransaction : thanh toán
    SubscriptionPlan "1" --> "0..*" PaymentTransaction : gói mua

    User "1" --> "0..*" StyleManifest : tác giả
    User "1" --> "0..*" ShotRecipe : quản lý
    User "1" --> "0..*" AudioAsset : tải lên
    User "1" --> "0..*" UserBookmark : đánh dấu
    User "1" --> "0..*" Project : sở hữu
    User "1" --> "0..*" QaAuditLog : phát sinh
    User "1" --> "0..*" RenderJob : thực thi

    StyleManifest "1" --> "0..*" Project : phong cách mặc định
    AudioAsset "0..1" <-- "0..*" Project : nhạc nền BGM
    Project "1" *-- "0..*" ProjectSnapshot : lưu mốc phiên bản
    Project "1" *-- "1..*" Scene : gồm các phân cảnh
    StyleManifest "1" --> "0..*" Scene : áp dụng cho
    ShotRecipe "0..1" <-- "0..*" Scene : dùng góc máy
    Scene "0..1" <-- "0..*" Scene : cắt từ

    Scene "1" --> "0..*" QaAuditLog : lịch sử kiểm định
    Project "1" --> "0..*" RenderJob : lịch sử xuất bản
```

### 6.2. Phân tầng Gói dịch vụ (`Subscription & Billing` — Phạm vi `Will-Do`)
Tích hợp cổng thanh toán kiểm thử **PayOS / VietQR Sandbox** qua Webhook có xác thực chữ ký HMAC (deploy `backend-api` lên môi trường cloud hoặc mở tunnel HTTPS khi demo):

| Quyền lợi (`subscription_plans.features`) | Gói Miễn phí (`FREE`) | Gói Nâng cao (`PRO`) |
| :--- | :--- | :--- |
| **Đồng bộ dự án lên Cloud (`max_projects`)** | Tối đa `5 dự án` (dự án cục bộ không giới hạn) | Không giới hạn (`-1`) |
| **Lưu mốc phiên bản (`max_snapshots_per_project`)** | `3 snapshots / dự án` | `10 snapshots / dự án` (xoay vòng) |
| **Kho Style Pack & Âm thanh (`unlock_premium_styles`)** | Bộ tài nguyên hạng `FREE` | Mở khóa toàn bộ tài nguyên hạng `PRO` |
| **Trích xuất Style từ Video (`allow_style_extractor`)** | Không | Có (Luồng A) |
| **Import nhân vật 2D tùy chỉnh (`allow_custom_characters`)** | Chỉ dùng nhân vật có sẵn của Style | Hỗ trợ import *PNGTuber Sprite* & *Layered SVG* |

### 6.3. Kiến trúc Chịu tải cho Luồng Telemetry (4 Lớp)
1. **Client Batching & Jitter (`studio-infra`):** Ghi log tạm vào `telemetry_queue.jsonl`, gom thành từng lô (`5–20 bản ghi` hoặc định kỳ `30s`) kèm độ trễ ngẫu nhiên `0–3s`, tự đẩy bù khi có mạng trở lại.
2. **Middleware Rate Limiting (`backend-api`):** Token Bucket giới hạn `60 requests/phút/user`, khóa kích thước payload `<= 32 KB/batch` (`429` / `413`).
3. **Async Channel & Bulk Insert:** Endpoint `POST /api/v1/telemetry/batch` đẩy vào `bounded channel` và trả về `202 Accepted` ngay; Background Worker định kỳ mỗi `500 ms` hoặc đủ `100 bản ghi` thực hiện một lệnh `INSERT` gộp duy nhất vào PostgreSQL.
4. **Truy vấn tổng hợp tối ưu cho Web Admin:** Dùng **Composite Index** (`(style_id, created_at)`, `(ai_provider, passed)`) trên PostgreSQL kết hợp **in-memory cache ngắn hạn (`10–15s`)** trên `backend-api` (tự invalidate khi có batch mới), đảm bảo biểu đồ trên `frontend-admin` nhảy số liệu gần như tức thì khi demo.

---

## 7. Đánh giá thực nghiệm & Câu hỏi nghiên cứu (Luận văn)

### 7.1. Câu hỏi nghiên cứu (Research Questions)
* **RQ1:** Cơ chế **Prompt Enhancer (`CreativeBrief`) + Typed Manifests & Pluggable Style Pack + Closed-Loop Auto-QA 3 lớp (DOM Bounds & Vietnamese Font Diagnostics)** cải thiện tỷ lệ sinh mã hoạt họa hợp lệ (trên cả 3 nhóm Motion / Cartoon / 3D), tính nhất quán nhân vật và mức tiết kiệm token như thế nào?
* **RQ2:** Kiến trúc **Audio-First Timing (5–7 giọng VieNeu-TTS) + Pure Functional Virtual Clock (`onSeek` & `sdk.spring`) + Zero-Disk CDP/FFmpeg Pipe** đảm bảo tính tất định khung hình, độ chính xác đồng bộ âm thanh–phụ đề và hiệu năng tài nguyên ra sao trên máy cấu hình phổ thông?
* **RQ3:** Kiến trúc **Hybrid Local-First (Shared Rust Core phục vụ song song Desktop App & MCP Server kết hợp Backend/PostgreSQL mỏng với Controlled Sync & Batch Telemetry)** duy trì tính nhất quán dữ liệu, khả năng mở rộng kho Style động và độ chịu tải ra sao?

### 7.2. Kế hoạch Kiểm thử & Đánh giá (Đáp ứng Tiêu chí 6 LVN)
* **Phần 1 — Kiểm thử chức năng & tích hợp (Functional & Integration Testing):**
  * Kiểm thử xác thực JWT/RBAC, phân quyền gói `FREE` vs `PRO` và luồng thanh toán Webhook Sandbox.
  * Kiểm thử luồng điều hướng Homepage Projects, đồng bộ có kiểm soát (**Auto-Sync on Exit** khi `isDirty = true` vs. **Manual Sync**), `User Bookmarks` và khôi phục `Project Snapshots`.
  * Kiểm thử quy trình duyệt `Style Pack` trên `frontend-admin`, `StyleExtractor` (Luồng A), các thao tác Timeline (`Split`, `Delete`, `Undo/Redo`, Targeted Scene Editing) và bộ công cụ `studio-mcp`.
* **Phần 2 — Đánh giá kết quả AI & Hiệu năng hệ thống (AI & Benchmark Evaluation):**
  * So sánh chất lượng kịch bản và tỷ lệ vượt `Auto-QA` giữa *Prompt thô* và *Prompt qua Enhancer*.
  * Đo tỷ lệ vượt `Auto-QA` ở lần đầu và sau vòng tự vá Diff/Patch (phân nhóm theo Motion / Cartoon / 3D và đối chiếu giữa model Cloud API với model Local).
  * Đo độ chính xác dấu tiếng Việt (`fontReport`), sai số timestamp phụ đề `Whisper` (ms) so với gán nhãn tay, lượng token trung bình/phút video, thời gian render/giây video Full HD (`16:9` & `9:16`), đỉnh tiêu thụ RAM/VRAM và thông lượng tiếp nhận lô Telemetry.

---

## 8. Lộ trình triển khai 12 tuần (Vertical Slice First)

1. **Tuần 1–2 (Core Workspace, SDK lõi & Rust CDP Renderer):** Dựng workspace Rust 4 crates, viết `studio-sdk.js` (`onSeek`, `sdk.spring()`, `mulberry32`, 25 font OFL + `fontReport()`, helper cho `PNGTuber Sprite` & `Layered SVG`), đóng gói `vendor/` (`gsap`, `three`), và hoàn thiện Rust CDP + FFmpeg Pipe (+ Slot Queue) xuất cảnh mẫu Full HD 30fps.
2. **Tuần 3–4 (Audio-First, AI BYO-AI & Khung Backend/PostgreSQL):** Tích hợp `VieNeu-TTS` (5–7 giọng), `whisper-rs`, FFmpeg 2-pass `-14 LUFS`, `OpenAiCompatibleProvider` + `ClaudeCliProvider` + Checkpointing/Hot-Swap, và dựng `backend-api` + schema **14 bảng PostgreSQL** (Auth, Catalog, Bookmarks, Controlled Sync & Snapshots, Telemetry Bulk Worker). *(Cột mốc: chạy thông suốt từ Prompt ra MP4).*
3. **Tuần 5–6 (Prompt Enhancer, Scene Compiler, Auto-QA 3 Lớp & MCP Server):** Hoàn thiện `Prompt Enhancer`, **Scene Hydration Compiler** (nạp `studio-sdk.js` + `style-runtime.js`), Static Security Linter, **Auto-QA Gate** + Diff/Patch tự vá, và **`studio-mcp`** kết nối `Antigravity` / `Claude Code`.
4. **Tuần 7–8 (`frontend-desktop` & Non-Destructive Timeline):** Xây dựng **Homepage Projects** (tích hợp `Auto-Sync on Exit` & `Manual Sync`), màn hình `Prompt Enhancer`, `Cast Setup` (import `user-characters`), duyệt Storyboard, `Bookmarks`, `Snapshots`, import `user-audio` và Timeline không phá hủy + Targeted Scene Editing (`EditCommand` Undo/Redo).
5. **Tuần 9–10 (`frontend-admin`, `StyleExtractor` Luồng A & Thanh toán Sandbox):** Xây dựng Web Admin (quản lý User, kiểm duyệt `Style Pack`/`Audio`, Dashboard Telemetry), tích hợp **PayOS/VietQR Sandbox Webhook** cho gói `FREE`/`PRO`, hoàn thiện `StyleExtractor` (Luồng A) cùng 4–5 bộ `Style Pack` chuẩn phủ đủ 3 nhóm `Motion / Cartoon / 3D`, và đóng gói ứng dụng.
6. **Tuần 11–12 (Kiểm thử, Benchmark & Viết Luận văn):** Chạy toàn bộ bộ test case chức năng, thực nghiệm đo đạc hiệu năng/Auto-QA/Telemetry và hoàn thiện báo cáo luận văn.