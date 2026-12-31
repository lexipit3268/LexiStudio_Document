# CONTEXT.md — MASTER SPECIFICATION: LEXISTUDIO

> **Single Source of Truth** cho Luận văn Tốt nghiệp ngành Kỹ thuật phần mềm (Đại học Cần Thơ) và làm ngữ cảnh gốc cho các AI Coding Agents (`Antigravity`, `Claude Code`, `Codex`).  
> **Trạng thái:** Kiến trúc đã chốt (Local-First Desktop App + MCP Server); mọi chỉ số về hiệu năng phần cứng, tốc độ render và độ chính xác căn chỉnh phụ đề sẽ được xác nhận bằng thực nghiệm (benchmark).

---

## 1. Tổng quan & Phạm vi sản phẩm (Overview & Scope)

### 1.1. Bản chất sản phẩm
**LexiStudio** là một ứng dụng Desktop chạy cục bộ (**Local-First**) kết hợp **MCP Server**, hoạt động như một **AI-First Storytelling Studio** kiểu CapCut cho phép tạo và biên tập video ngắn **1–3 phút** từ prompt theo cơ chế **Code-to-Video**. Hệ thống tập trung vào các thể loại: **Hoạt hình 3D Cel-Shaded / Giả 2D, Pixel Cinematic, Animation kể chuyện, và Motion Graphics giải thích (Faceless)**.

Thay vì phụ thuộc vào các mô hình khuếch tán tạo điểm ảnh nặng nề hoặc tốn chi phí API vẽ nhân vật/giọng nói, AI đóng vai trò **Đạo diễn & Lập trình viên cảnh**: lập kịch bản phân vai, điều khiển nhân vật tham số hóa (`Parametric Rig`) hoặc viết mã đồ họa web (`HTML/CSS/SVG/GSAP/Three.js`), kết hợp giọng đọc tiếng Việt cục bộ đa vai (**VieNeu-TTS**) và bộ kết xuất xác định (**Rust CDP Renderer + FFmpeg Pipe**) để xuất MP4 hoàn chỉnh.

### 1.2. Đầu ra mục tiêu
* **Định dạng:** `.mp4` (`H.264` + `AAC`), tốc độ khung hình cố định **30fps**.
* **Độ phân giải & Tỷ lệ (Responsive Stage):** Hỗ trợ cả **Ngang `16:9` (`1920×1080`)** cho YouTube/Storytelling và **Dọc `9:16` (`1080×1920`)** cho Reels/Shorts/TikTok với hệ tọa độ sân khấu chuẩn hóa và vùng an toàn phụ đề tự động.
* **Thời lượng:** Tối đa **3 phút** (`5.400 frames`).
* **Âm thanh:** Chuẩn hóa âm lượng mục tiêu **-14 LUFS** (tự động hạ nhạc nền — Sidechain Auto-Ducking khi có giọng nói); hỗ trợ **đa giọng đọc đối thoại**, kho nhạc/SFX mặc định và **kho nhạc/SFX người dùng tự tải thêm (`user-audio`)**.

### 1.3. Phạm vi biên tập (Lightweight Interactive Studio)
* **Trong phạm vi (In-Scope):**
  * Dựng cảnh hoàn toàn bằng mã nguồn đồ họa web: **3D Cel-Shaded Toon** (kiêm **Giả 2D** và **Pixel Cinematic** — ưu tiên MVP), **2D Parametric Puppet** (giai đoạn mở rộng) và **Motion Graphics** (hỗ trợ đính kèm ảnh tĩnh/logo làm tài nguyên minh họa).
  * Duyệt và chỉnh sửa **Storyboard Plan** trực quan (lời thoại, phân vai nhân vật, hành động, góc máy, chọn style/skill/shot card) trước khi sinh giọng nói và code (**Human-in-the-Loop**).
  * **Interactive Timeline kiểu CapCut tinh gọn:** Xem trước thời gian thực theo đồng hồ ảo, đổi thứ tự cảnh, sửa chữ/màu sắc/biểu cảm nhân vật, tạo lại giọng đọc cho riêng 1 cảnh, kéo chỉnh vị trí thẻ SFX, sửa chính tả/mốc phụ đề, bật/tắt hoặc chỉnh âm lượng nhạc nền, và chat yêu cầu AI sửa cục bộ 1 cảnh (hỗ trợ `EditCommand` Undo/Redo).
  * **Tích hợp MCP Server:** Cho phép các AI Agent (`Antigravity`, `Claude Code`, `Codex`) gọi trực tiếp vào lõi Studio để tự động tạo/cập nhật dự án, sau đó mở ngay trên Desktop App để tinh chỉnh.
* **Ngoài phạm vi bắt buộc (Out-of-Scope):**
  * Không xây dựng bản Web SaaS đa người dùng, hệ thống Auth/Cloud Storage hay cộng tác thời gian thực.
  * Không nhận và cắt ghép video `.mp4` quay thật từ ngoài (không xây dựng NLE đa phương tiện cho live-action footage).
  * Không bao gồm keyframe thủ công từng thuộc tính CSS hoặc color grading chuyên sâu.

---

## 2. Định vị & So sánh các hệ thống tương đương (Related Systems)

| Hệ thống | Kiến trúc & Runtime | Thế mạnh chính | Điểm khác biệt cốt lõi của **LexiStudio** |
| :--- | :--- | :--- | :--- |
| **LumReels** | Node.js + Python + HyperFrames (Web local) | 140+ mẫu phong cách bằng text, tối ưu font & giọng Việt, batch generator. | LexiStudio thay lõi Node.js bằng **Rust + Tauri**, bổ sung **Timeline chỉnh sửa trực quan**, **Duyệt Storyboard** và **Parametric Rig** kể chuyện đa vai. |
| **Lemo-Opuscar** | Claude Code Plugin (Node.js + Python + Blender/Canvas) | 99 phong cách phim nghệ thuật, tách rõ bộ guide `DIRECTOR.md` / `TECHNIQUE.md` / `STYLE.md`. | LexiStudio kế thừa cách tách guide cho AI nhưng đóng gói thành **Desktop App trực quan** + hỗ trợ fallback **Ollama Local** (không phụ thuộc độc quyền Claude). |
| **Video-Shotcraft** | Remotion (React/Node.js) + Motion Workbench | 124 thẻ công thức cú máy (shot recipes) chuyên trị video quảng cáo UI sản phẩm. | LexiStudio kế thừa tư duy **Shot Recipe Cards** nhưng tập trung vào **Storytelling nhân vật tiếng Việt** và chạy nhẹ không cần hệ sinh thái Remotion. |
| **HyperFrames / OpenMotion** | TypeScript/Node.js/Next.js + Cloud + Desktop | Đa năng cấp công nghiệp (edit footage, remake video, gọi API trả phí tạo ảnh/video/nhạc). | LexiStudio đi ngách **0 đồng chi phí asset/voice** (Parametric Rig + VieNeu-TTS + Lip-Sync cục bộ), lõi **Rust nhẹ** và tối ưu sâu dấu tiếng Việt. |

---

## 3. Kiến trúc hệ thống (System Architecture)

### 3.1. Kiến trúc chia sẻ lõi phục vụ song song Con người & AI Agent (Dual-Interface Shared Core)
Thay vì tách nhánh Web SaaS, một lõi Rust duy nhất (`studio-core`) phục vụ đồng thời hai giao diện: **Desktop GUI (`studio-tauri`)** cho con người và **MCP Server (`studio-mcp`)** cho AI Coding Agents.

```mermaid
flowchart TB
  subgraph Interfaces[Dual Interfaces]
    GUI[Human Interface\nDesktop UI: React 19 + Tauri v2]
    AGENT[Agent Interface\nAntigravity / Claude Code / Codex]
  end

  subgraph Entry[Thin Host Adapters]
    T[studio-tauri\nTauri Commands & 2-Tier Updater]
    M[studio-mcp\nMCP Server stdio + CLI]
  end

  subgraph Core[Shared Business Core]
    C[studio-core\nmod domain | mod application | mod contracts]
  end

  subgraph Infra[Infrastructure Adapters - studio-infra]
    AI[AI Providers\nAntigravity / Claude CLI / Ollama / Cloud API]
    AUD[Audio Engine\nVieNeu-TTS Sidecar + Whisper-rs + FFmpeg 2-Pass Mixer]
    QA[Auto-QA Gate\n3-Layer Sandbox + Font Report + DOM Bounds]
    REN[Renderer\nRust CDP + FFmpeg Pipe + Slot Queue]
    STO[Storage & Resource Scheduler\nProject JSON + Rust CDN Cache Proxy]
  end

  GUI --> T --> C
  AGENT -->|MCP Protocol| M --> C
  C --> AI
  C --> AUD
  C --> QA
  C --> REN
  C --> STO
```

### 3.2. Cấu trúc Workspace (4 Crates chuẩn Clean Architecture)

| Crate | Trách nhiệm | Nguyên tắc phụ thuộc |
| :--- | :--- | :--- |
| **`studio-core`** | Chứa 3 module nội bộ: `domain` (Entity, Invariant, Frame timebase, Cast/Rig models), `application` (Use cases, Pipeline, `EditCommand` Undo/Redo, Ports/Traits như `TtsAdapter`, `AiProvider`, `SceneRenderer`), và `contracts` (Versioned DTO/JSON Schema). | **Thuần Rust**, không phụ thuộc Tauri, MCP SDK, FFmpeg, hay bất kỳ SDK AI cụ thể nào. |
| **`studio-infra`** | Triển khai các Port của `studio-core`: AI Adapters (kèm bảo mật key), `TtsAdapter` (MVP qua Portable Python sidecar `VieNeu-TTS`, giữ đường nâng cấp ONNX/Rust), `whisper-rs`, FFmpeg 2-pass Audio Mixer, Rust CDN Cache Proxy, 3-Layer Sandbox & Auto-QA, Rust Chromium CDP Renderer + Slot Queue, Resource Scheduler. | Phụ thuộc `studio-core`, không chứa logic UI. |
| **`studio-tauri`** | Lớp vỏ Desktop App (`Setup.exe`), ánh xạ Use Cases sang `#[tauri::command]`, cấu hình `tauri-plugin-updater` và vòng đời ứng dụng. | Phụ thuộc `studio-core` và `studio-infra`. |
| **`studio-mcp`** | Binary MCP Server (`lexistudio-mcp`, giao tiếp `stdio`) và CLI phục vụ `Antigravity`, `Claude Code`, `Codex` gọi trực tiếp vào cùng `studio-core` và cùng thư mục `projects/`. | Phụ thuộc `studio-core` và `studio-infra`. |

### 3.3. Tách biệt Tài nguyên Cài đặt & Dữ liệu Người dùng
```text
# 1. Thư mục mã nguồn / Đóng gói theo bộ cài (Read-Only Bundle)
lexistudio/
├── Cargo.toml
├── CONTEXT.md
├── crates/{studio-core, studio-infra, studio-tauri, studio-mcp}/
├── frontend/                   # React 19 + TS + Tailwind + Zustand
└── resources/
    ├── guides/
    │   ├── DIRECTOR.md         # Luật đạo diễn: nhịp dựng, cảm xúc, góc máy, đối thoại
    │   └── TECHNIQUE.md        # Luật kỹ thuật: onSeek(t), safe-zone, font, sandbox
    ├── sdk/studio-sdk.js       # Runtime lõi: Virtual Clock, PRNG (mulberry32), Responsive Stage, Parametric Rig, fontReport
    ├── styles/                 # Kho template/phong cách mặc định (*.md có YAML frontmatter)
    ├── shots/                  # Thẻ công thức cú máy (Shot Recipe Cards *.md: over-the-shoulder, zoom-shock...)
    ├── skills/                 # Kho hướng dẫn kỹ thuật thư viện (*.md: threejs-toon, gsap, pixel-art, svg, puppet2d)
    ├── python/                 # Sidecar scripts tối giản (tts_vieneu.py batch runner)
    └── assets/
        ├── fonts/              # 25 họ font OFL tiếng Việt chuẩn dấu (@fontsource/* .woff2 + fonts.css)
        ├── bgm/                # Kho nhạc nền mặc định
        └── sfx/                # 30 hiệu ứng âm thanh chuẩn nén Opus/WAV mặc định

# 2. Thư mục dữ liệu phát sinh trên máy người dùng (%LOCALAPPDATA%/LexiStudio/)
├── credentials.json            # API Key tách biệt (phân quyền chỉ user đọc: icacls/chmod 600), không ghi vào .env
├── config.json                 # Cấu hình AI Provider, model mặc định, đường dẫn
├── python-env/                 # Portable Embedded Python / uv env tự tải tại System Doctor (tránh xung đột hệ thống)
├── models/                     # Trọng số AI tải lần đầu (VieNeu-TTS, whisper-tiny)
├── cdn-cache/                  # Cache cục bộ do Rust tải từ CDN (esm.sh/jsdelivr) để phục vụ Chromium offline
├── synced-packs/               # Styles, Shots & Skills mới tải qua cơ chế Hot-Reload
├── custom-styles/              # Styles do người dùng tự tạo hoặc bóc tách từ video mẫu
├── user-audio/                 # Kho nhạc nền & SFX do người dùng tự import
│   ├── bgm/                    # Nhạc nền (.mp3, .wav, .ogg)
│   └── sfx/                    # Hiệu ứng âm thanh (.mp3, .wav, .ogg)
└── projects/                   # Từng dự án độc lập (<project-id>/project.json, scenes/, audio/, exports/)
```

---

## 4. Luồng hoạt động chi tiết (End-to-End & MCP Workflow)

### 4.1. Luồng xử lý chính trên Desktop App (Audio-First Timing)
```text
[1. Nhập Prompt & Tùy chọn]
    • Nhập ý tưởng storytelling + thời lượng mục tiêu (≤ 3 phút) + tỷ lệ (16:9 / 9:16)
    • Chọn Template/Style (*.md), Chế độ dựng, Nhạc nền (mặc định hoặc user-audio) & Caption
          │
          ▼
[2. AI Lập Kịch Bản, Phân Vai & Storyboard Trực Quan]
    • Planner AI đọc DIRECTOR.md + Style tóm tắt -> xuất cast & N phân cảnh (plan.json)
    • Sinh Dual-Text (display_text + spoken_text), gán speakerId, shotCardId, visualSkillId
          │
          ▼
[3. XÉT DUYỆT STORYBOARD (Human-in-the-Loop)]
    • Người dùng xem thẻ cảnh trực quan: sửa lời thoại, đổi vai nói, đổi góc máy/shot card, đổi style/skill
    • Bấm "Duyệt Plan & Dựng Video" để bắt đầu tiêu thụ tài nguyên nặng
          │
          ▼
[4. Tạo Giọng Nói Đa Vai, Lip-Sync Envelope & Căn Nhịp (Audio-First)]
    • VieNeu-TTS Sidecar (CPU) đọc batch spoken_text theo speakerId ──► Khóa durationFrames chính xác (30fps)
    • Tính mảng biên độ RMS theo từng frame (lipSyncEnvelope) cho nhân vật nhép miệng
    • whisper-rs (CPU) căn chỉnh mốc thời gian từng từ cho phụ đề (có fallback chia tỷ lệ âm tiết)
          │
          ▼
[5. Dựng Hoạt Ảnh Từng Cảnh (Hybrid Engine: Director JSON + Skill Codegen)]
    • Chế độ Director JSON (Storytelling/Cartoon/Pixel): AI xuất JSON điều khiển Parametric Rig & Action Primitives
    • Chế độ Custom HTML (Motion/VFX): AI đọc TECHNIQUE.md + 1 Style + 1 Skill sinh scenes/sc_XX.html
          │
          ▼
[6. Dò Lỗi Tự Động & Sandbox 3 Lớp (Auto-QA Gate)]
    • Lớp 1: Static Security Linter chặn eval, iframe, fetch ngoài địa chỉ local proxy
    • Lớp 2: Bọc <meta CSP> + DOM Guard Script + Chromium cắt mạng hoàn toàn (chỉ đọc từ Rust local proxy)
    • Lớp 3: Chạy ngầm kiểm tra lỗi JS, Safe-Zone (16:9 & 9:16) và sdk.fontReport() kiểm dấu tiếng Việt
    • Nếu lỗi ──► Gửi log lỗi cho AI vá theo dạng Diff/Patch (tối đa 2 vòng)
          │
          ▼
[7. Chỉnh Sửa Trên Studio Timeline & Xuất Bản Final]
    • Nạp Cảnh + Giọng đọc đa vai + Nhạc nền/SFX + Caption lên Timeline tinh gọn để xem trước & tinh chỉnh
    • Export: Virtual Clock + Rust CDP + FFmpeg Pipe ──► Full HD 30fps MP4 (-14 LUFS)
```

### 4.2. Luồng điều khiển từ AI Agent qua MCP (`studio-mcp`)
`lexistudio-mcp` cung cấp bộ MCP Tools chuẩn để `Antigravity` / `Claude Code` / `Codex` thao tác trực tiếp:
* `list_styles_and_shots`, `create_project`, `save_storyboard_plan`, `generate_audio_and_align`, `submit_scene`, `run_auto_qa`, `render_preview_frames`, `export_video`.
* Dự án do Agent tạo qua MCP được lưu đúng chuẩn vào `%LOCALAPPDATA%/LexiStudio/projects/<id>/project.json`, người dùng mở Desktop App lên là thấy ngay trên Timeline để chỉnh sửa tiếp.

---

## 5. Hệ thống Guides, Styles, Rig & Sandbox 3 Lớp

### 5.1. Phân tách Tài liệu hướng dẫn cho AI (Kế thừa `lemo-opuscar` & `video-shotcraft`)
* **`guides/DIRECTOR.md`:** Quy tắc kể chuyện, nhịp chuyển cảnh, biểu cảm nhân vật, phân bổ góc máy theo lượt thoại.
* **`guides/TECHNIQUE.md`:** Hợp đồng `onSeek(timeMs)`, cấm `requestAnimationFrame` / CSS animation / `delta-time`, quy tắc Safe-Zone `16:9` & `9:16`.
* **`styles/*.md`:** Đặc tả phong cách bằng số đo cụ thể (mã màu Hex, font, `render_mode`, `pixel_scale`), tách biệt hoàn toàn khỏi nội dung ví dụ.
* **`shots/*.md` (Shot Recipe Cards):** 10–15 thẻ công thức góc máy/chuyển động tái sử dụng (`over-the-shoulder-dialogue`, `dramatic-zoom-shock`, `split-screen-debate`, `hero-stat-reveal`...) cho phép người dùng đổi góc quay trên Storyboard/Timeline mà không cần gõ prompt dài.
* **`skills/*.md`:** Hướng dẫn ngắn (~400–600 tokens) cho từng thư viện (`threejs-toon`, `gsap`, `svg`, `pixel-art`, `puppet2d`) gồm `cdn_imports`, giới hạn hiệu năng và Reference Snippet.

### 5.2. Chuẩn 25 Họ Font Tiếng Việt & Chẩn đoán Dấu
Đóng gói cục bộ **25 họ font OFL có subset `vietnamese` đầy đủ** (`@fontsource/*` tại `resources/assets/fonts/`):
* **Sans/Grotesk:** `Be Vietnam Pro`, `Montserrat`, `Manrope`, `Space Grotesk`, `Barlow Condensed`, `Oswald`, `Anton`, `Nunito`, `Baloo 2`.
* **Serif/Slab/Gothic:** `Playfair Display`, `Lora`, `Cormorant Garamond` *(trang trí không dấu)*, `Alfa Slab One`, `Grenze Gotisch`.
* **Display/Script:** `Bungee`, `Bangers`, `Patrick Hand`, `Mali`, `Dancing Script`, `Lobster`, `Pacifico` *(không dùng cho số)*.
* **Mono/Pixel:** `JetBrains Mono`, `IBM Plex Mono`, `Space Mono`, `VT323`.
* Cung cấp `sdk.fontsReady(specs)` và `sdk.fontReport()` kiểm tra bộ ký tự mẫu (`ẮẰẲẴẶ ẤẦẨẪẬ ĐƯƠ Ữ Ỷ Ệ Ọ`) để phát hiện `FONT_FALLBACK`, `FONT_OUTSIDE`, `FONT_SMALL`.

### 5.3. Runtime lõi (`sdk/studio-sdk.js`) & Chiến lược 1 Bộ Rig Chính cho MVP
* **Tiện ích tất định:** `mulberry32(seed)` PRNG, `prog(t, start, dur)`, `ease`, `lerp`, `Responsive Stage` (`16:9` & `9:16`).
* **Parametric Character & Action Primitives (Ưu tiên 1 bộ Rig `3D Cel-Shaded Toon` cho MVP):**
  * Dùng **Three.js (`MeshToonMaterial` + Inverted Hull Outline)** làm bộ Rig nhân vật cốt lõi duy nhất ở giai đoạn MVP. Nhờ xoay camera linh hoạt và chỉnh shader/độ phân giải, **1 bộ Rig này xuất được ngay 3 phong cách**: **3D Cel-Shaded Cartoon**, **Giả 2D** (góc máy trực giao/hẹp) và **Pixel Cinematic** (`pixel_scale: 4` + `image-rendering: pixelated`). *(Bộ `puppet_2d` bằng SVG thuần được triển khai ở giai đoạn mở rộng Tuần 8–9).*
  * Cung cấp sẵn hàm điều khiển: `char.walkTo(x, t)`, `char.lookAt(target)`, `char.emote(state, t)`, `char.hold(prop)`, `char.lipSync(amplitude)`.

### 5.4. Cơ chế CDN Cache Proxy & Sandbox 3 Lớp (Không lỗ hổng mạng)
* **Tách quyền mạng tuyệt đối:** Chỉ **Rust Backend** được phép truy cập Internet để tải trước các thư viện khai báo trong `cdn_imports` (`esm.sh`/`jsdelivr`) và lưu vào `%LOCALAPPDATA%/LexiStudio/cdn-cache/`.
* **Chromium chạy 100% Offline:** Khi kiểm thử QA hoặc render xuất file, Chromium bị cắt mạng ra ngoài và chỉ được phép tải thư viện/font qua địa chỉ cục bộ do Rust phục vụ (`http://127.0.0.1:<port>/cdn-cache/...` hoặc `studio://localhost/`).
* Kết hợp kiểm tra tĩnh (`RESTRICTED_PATTERNS`), thẻ `<meta CSP>` và DOM Guard Script (chặn `iframe`, `object`, `form`, `window.open`, `navigation`, `target=_blank` và mọi quyền truy cập Tauri IPC/filesystem).

---

## 6. Kiến trúc AI Provider, Bảo mật Key & Tiết kiệm Token

### 6.1. Thứ tự ưu tiên `trait AiProvider` & Bảo mật xác thực
1. **Ưu tiên 1 — Local Coding Agents cài sẵn (MVP bắt buộc):**
   * **`AntigravityProvider`:** Giao tiếp qua cổng **MCP Server (`studio-mcp`)** (hỗ trợ tự cấu hình MCP config cho Antigravity) và thư mục tác vụ `.studio/tasks/`.
   * **`ClaudeCliProvider`:** Gọi `claude -p "<prompt>" --output-format json` qua `tokio::process::Command`. **Nguyên tắc bảo mật:** Không bao giờ truyền `ANTHROPIC_BASE_URL` của bên thứ 3 vào tiến trình `claude` CLI để tránh rò rỉ token đăng nhập Claude của người dùng.
2. **Ưu tiên 2 — Fallback chạy Local (MVP bắt buộc):**
   * **`OllamaLocalProvider`:** Chạy offline qua `http://127.0.0.1:11434` (`qwen2.5-coder:7b` hoặc `3b`), tự động gửi `"keep_alive": 0` ngay sau khi sinh xong code để giải phóng VRAM.
3. **Ưu tiên 3 — Lựa chọn mở rộng (Optional):**
   * **`CloudApiProvider`:** Kết nối Anthropic / OpenAI-compatible API khi người dùng tự nhập API Key.
* **Bảo mật API Key:** Lưu riêng trong `credentials.json` (phân quyền chỉ user đọc: `icacls` / `chmod 600`), không ghi vào `.env`, chỉ hiện 4 ký tự cuối trên UI/log. Hỗ trợ nút **Thử kết nối** gọi `GET /v1/models` (0 token).

### 6.2. Tiết kiệm Token (60–75%) & Phục hồi khi hết Token
* **Progressive Context Slicing:** Bước sinh code chỉ gửi đúng **1 cảnh + 1 Style + 1 Skill** (< 1.500 tokens/lần).
* **Boilerplate & Rig Offloading:** Đẩy xương nhân vật, đồng hồ ảo, auto-fit chữ vào `studio-sdk.js`.
* **Prompt Caching & Diff/Patch Fixing:** Xếp phần tĩnh (`TECHNIQUE.md + Style + Skill`) lên đầu mảng message; khi sửa lỗi QA chỉ yêu cầu trả về khối `SEARCH / REPLACE`.
* **Per-Scene Checkpointing & Hot-Swap Provider:** Mỗi cảnh vượt qua `Auto-QA` được lưu ngay xuống đĩa (`status: "qa_passed"`). Nếu nguồn AI hết hạn mức (`402/429`), pipeline dừng êm tại `PAUSED_QUOTA_EXCEEDED` để người dùng chuyển nóng sang nguồn khác (ví dụ từ Claude sang Ollama Local) và bấm **Resume** tiếp tục đúng từ cảnh bị ngắt.

---

## 7. Hệ thống Âm thanh, Phụ đề & Hợp đồng dữ liệu

### 7.1. Audio-First, Dual-Text & FFmpeg 2-Pass Mixing (`-14 LUFS`)
* **Dual-Text & `vn_normalizer.rs`:** Planner xuất `displayText` (hiển thị) và `spokenText` (phiên âm thuần Việt cho TTS); khi người dùng tự sửa lời thoại trên Studio, `vn_normalizer.rs` chuẩn hóa số/ngày/đơn vị cơ bản.
* **TTS Đa Vai (`trait TtsAdapter`):** MVP triển khai qua **Portable Python Sidecar (`tts_vieneu.py`)** chạy **`pnnbao-ump/VieNeu-TTS`** trên **CPU** (nạp model 1 lần đọc batch JSON, cache embedding `.npz`); giữ nhánh ONNX (`ort`)/GGUF thuần Rust để nâng cấp sau.
* **Lip-Sync & Phụ đề:** Tính mảng biên độ RMS (`0.0..1.0`) theo từng frame 30fps cho `lipSyncEnvelope`. Chạy `whisper-tiny` (Q5_1, ~35MB) qua `whisper-rs` trên CPU qua `AlignmentAdapter` độc lập (tự động fallback chia tỷ lệ theo âm tiết nếu sai số vượt ngưỡng, cho phép sửa tay trên Timeline).
* **Mixing `-14 LUFS` chống treo Windows:** Trộn giọng đọc + nhạc nền (`builtin` / `user-audio`) + SFX qua FFmpeg 2-pass `loudnorm` (`I=-14:TP=-1.5:LRA=11`) kèm Sidechain Auto-Ducking. Bắt buộc truyền `-filter_complex_threads 1` kèm timeout và retry tối đa 3 lần.

### 7.2. Hợp đồng dữ liệu Timeline theo Frame nguyên (30fps)
```typescript
interface DialogueTurn {
  id: string;
  speakerId: string;
  displayText: string;
  spokenText: string;
  startFrame: number;          // Mốc bắt đầu cục bộ trong cảnh
  durationFrames: number;      // Khóa theo độ dài file WAV thực tế (30fps)
  audioPath?: string;
  lipSyncEnvelope?: number[];  // Mảng RMS 0.0..1.0 theo từng frame 30fps
}

interface SceneNode {
  id: string;
  index: number;
  styleId: string;
  skillId: string;
  shotCardId?: string;
  generationMode: "director_json" | "custom_html";
  durationFrames: number;      // Tổng các dialogueTurns + khoảng nghỉ (pauseFrames)
  dialogueTurns: DialogueTurn[];
  status: "planned" | "audio_ready" | "codegen_ready" | "qa_passed" | "failed";
}

interface ProjectSchema {
  schemaVersion: "1.2.0";
  fps: 30;
  aspectRatio: "16:9" | "9:16";
  resolution: { width: number; height: number };
  defaultStyleId: string;
  cast: {
    id: string;
    name: string;
    voiceId: string;
    rigType: "cel_3d" | "puppet_2d";
    appearance: Record<string, string>;
  }[];
  bgm: { enabled: boolean; source: "builtin" | "user"; trackId: string; volume: number; autoDucking: boolean };
  captionsEnabled: boolean;
  scenes: SceneNode[];
  sfxEvents: { id: string; source: "builtin" | "user"; sfxId: string; startFrame: number; volume: number }[];
  subtitleCues: { id: string; sceneId: string; speakerId?: string; text: string; startFrame: number; endFrame: number }[];
}
```
Mọi thao tác chỉnh sửa đều đi qua `EditCommand` (`validate` $\rightarrow$ `execute` $\rightarrow$ `undo/redo`).

---

## 8. Bộ kết xuất, Điều phối tài nguyên & Đóng gói

### 8.1. Rust CDP Renderer, Slot Queue & Resource Scheduler
* **Cross-Platform Browser:** Tự động dò `msedge.exe` / `chrome.exe` trên Windows (hoặc Chromium trên macOS/Linux), chạy ẩn ở kích thước chuẩn (`1920×1080` / `1080×1920`).
* **Zero-Disk Pipe & Slot Queue:** `RenderJob` đi qua vòng đời `queued -> preparing -> rendering -> encoding -> validating -> completed/failed/cancelled`. Gọi `window.__studioSeek(frameIndex * 1000 / 30)` và bơm luồng khung hình thô trực tiếp vào `stdin` của FFmpeg, ghép nối các phân cảnh bằng `-c copy`.
* **Resource Scheduler:** Quản lý CPU/RAM/VRAM và số slot render đồng thời; đóng/reset page Chromium định kỳ khi render video 3 phút (5.400 frames) để chống memory leak; giải phóng VRAM Local LLM trước khi render.

### 8.2. Đóng gói Setup & Cơ chế Update 2 tầng
* **Bộ cài 1 chạm (`LexiStudio-Setup.exe`):** Tauri v2 Bundler đóng gói Desktop App + `lexistudio-mcp` binary + `ffmpeg.exe` tối giản (`externalBin`). Tại màn hình **System Doctor** lần đầu mở app, ứng dụng tự tải **Portable Embedded Python** (hoặc `uv`) vào `%LOCALAPPDATA%/LexiStudio/python-env/` và trọng số AI (`VieNeu-TTS`, `whisper-tiny`) vào `models/` mà không ảnh hưởng môi trường hệ thống.
* **Update tầng 1 (App Binary):** `tauri-plugin-updater` kiểm tra `latest.json` trên GitHub Releases (xác thực chữ ký `.sig`), tự cập nhật giữ nguyên dữ liệu người dùng.
* **Update tầng 2 (Hot-Reload Content Packs):** Đồng bộ `styles/*.md`, `shots/*.md`, `skills/*.md` mới từ `catalog.json` trên GitHub vào `synced-packs/` và nạp nóng không cần cài lại `.exe`.

---

## 9. Tính năng mở rộng ưu tiên thấp (Stretch Goal)

* **Bóc tách Style từ video mẫu (`StyleExtractor`):** Người dùng chọn 1 video mẫu ngắn ($\le 30\text{s}$). Rust dùng FFmpeg dò điểm cắt cảnh tính nhịp độ (`beat_interval_ms`), trích 6–8 keyframe đại diện, quét mã màu chủ đạo bằng crate `image`, sau đó gửi cho Vision AI để sinh file `custom-styles/<ten-mau>.md` mới và render thử 1 cảnh demo 5 giây.

---

## 10. Đánh giá thực nghiệm & Câu hỏi nghiên cứu (Luận văn)

### 10.1. Câu hỏi nghiên cứu (Research Questions)
* **RQ1:** Mô hình **Parametric Rig (`3D Cel-Shaded`) + Action Primitives** kết hợp **Human-in-the-Loop Storyboard + Auto-QA 3 lớp** cải thiện tỷ lệ dựng thành công, tính đồng nhất nhân vật và mức tiết kiệm token như thế nào khi làm video storytelling 1–3 phút?
* **RQ2:** Kiến trúc **Audio-First (Đa giọng + Lip-Sync Envelope) + Pure Functional Time (`onSeek`)** và **Non-Destructive Timeline** đảm bảo độ chính xác đồng bộ hình–tiếng và trải nghiệm tinh chỉnh trực quan ra sao?
* **RQ3:** Kiến trúc **Shared Rust Core (4 Crates)** duy trì tính nhất quán dữ liệu, tính xác định của pipeline và khả năng kiểm soát tài nguyên như thế nào khi phục vụ đồng thời hai giao diện: **Desktop GUI (Tauri)** cho con người và **MCP Server** cho các AI Coding Agents?

### 10.2. Chỉ số kiểm thử & Giới hạn cần xác nhận bằng Benchmark
* **Chỉ số đo đạc:** Tỷ lệ vượt qua `Auto-QA` (kèm `fontReport`) ở lần đầu và sau vòng tự vá; lượng token tiêu thụ trung bình/phút video (Director JSON vs Custom HTML); thời gian render/giây video Full HD (`16:9` & `9:16`); đỉnh tiêu thụ RAM/VRAM khi render 5.400 frames; sai số timestamp phụ đề tiếng Việt; kiểm thử bảo mật sandbox 3 lớp (thử truy cập mạng/IPC/filesystem từ mã AI).
* **Giới hạn chưa được bảo đảm trước khi đo:** Mức mượt tuyệt đối trên máy 4GB VRAM/8GB RAM khi render 3D Cel-Shaded 3 phút, độ chính xác tuyệt đối của Whisper alignment tiếng Việt, và tính giống nhau từng pixel (pixel-identical) giữa các dòng GPU khác nhau.

---

## 11. Lộ trình triển khai 12 tuần (Vertical Slice First)

1. **Tuần 1–2 (Core Contracts, SDK lõi & Rust CDP Renderer):** Dựng workspace 4 crates, viết `studio-sdk.js` lõi (Virtual Clock, `mulberry32`, 25 họ font OFL + `fontReport`, Responsive Stage `16:9`/`9:16`), và hoàn thiện pipeline Rust CDP + FFmpeg Pipe (+ Slot Queue) xuất thành công 1 cảnh mẫu Full HD 30fps.
2. **Tuần 3–4 (Audio-First Đa Vai & AI Vertical Slice):** Tích hợp `TtsAdapter` (Portable Python sidecar `VieNeu-TTS` + Lip-Sync Envelope), `whisper-rs`, FFmpeg 2-pass `-14 LUFS` Mixer, `AiProvider` (`Antigravity` / `Claude CLI` / `Ollama` kèm bảo mật key), luồng Dual-Text `plan.json` và `Auto-QA Gate` 3 lớp. *(Cột mốc: chạy thông suốt từ Prompt ra MP4).*
3. **Tuần 5–6 (Parametric Rig MVP & MCP Server):** Xây dựng bộ Rig chính **`3D Cel-Shaded Toon`** (xuất được cả 3D Cartoon, Giả 2D và Pixel Cinematic) + `Action Primitives` (`walkTo`, `lookAt`, `emote`, `lipSync`) và hoàn thiện `studio-mcp` để `Antigravity` / `Claude Code` tạo dự án trực tiếp.
4. **Tuần 7–8 (Studio UI kiểu CapCut & Interactive Timeline):** Xây dựng giao diện React: System Doctor (tự cài Portable Python & models), Chọn Template/Style/Tỷ lệ, Duyệt Storyboard/Cast/Shot Cards, Interactive Stage Player, Import `user-audio` và Timeline tinh gọn (Scenes, Multi-Voice, BGM, SFX, Subtitle + `EditCommand` Undo/Redo).
5. **Tuần 9–10 (Mở rộng Styles/Shots/Skills, Packaging & Stretch Goal):** Hoàn thiện bộ `guides/`, `styles/*.md`, `shots/*.md`, `skills/*.md` (bổ sung `puppet2d` nếu kịp), Rust CDN Cache Proxy, Checkpointing/Hot-Swap Provider, đóng gói `LexiStudio-Setup.exe` + Auto-Updater 2 tầng; triển khai `StyleExtractor` nếu dư thời gian.
6. **Tuần 11–12 (Benchmark & Viết Luận văn):** Chạy kiểm thử đo đạc RAM/VRAM, tốc độ render 1–3 phút, độ chính xác QA/Alignment, kiểm thử bảo mật sandbox trên phần cứng thực tế và hoàn thiện báo cáo luận văn.