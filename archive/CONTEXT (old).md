# CONTEXT.md — MASTER SPECIFICATION: CODE-TO-VIDEO STUDIO

> **Single Source of Truth** cho Luận văn Tốt nghiệp ngành Kỹ thuật phần mềm (Đại học Cần Thơ) và làm ngữ cảnh chuẩn cho các AI Coding Agents (`Antigravity`, `Claude Code`, `Codex`).  
> **Trạng thái:** Kiến trúc đã chốt (đã đối chiếu và tinh chỉnh từ thực nghiệm **LumReels**); mọi chỉ số về hiệu năng phần cứng, tốc độ render và độ chính xác căn chỉnh phụ đề sẽ được xác nhận bằng thực nghiệm (benchmark).

---

## 1. Tổng quan & Phạm vi sản phẩm (Overview & Scope)

### 1.1. Bản chất sản phẩm
**Code-to-Video Studio** là một nền tảng **AI-First Storytelling Studio** kiểu CapCut, cho phép tạo và biên tập video ngắn **1–3 phút** từ một prompt duy nhất theo cơ chế **Code-to-Video**. Người dùng có thể chọn nhiều **Template / Style** khác nhau để dựng thành nhiều thể loại hình ảnh: **Hoạt hình giả 2D (Parametric Puppet), 3D Cel-Shaded Cartoon, Pixel Cinematic, Animation kể chuyện, và Motion Graphics giải thích**.

Thay vì phụ thuộc vào các mô hình khuếch tán tạo điểm ảnh nặng nề hoặc tốn chi phí API vẽ asset/nhân vật, AI đóng vai trò **Đạo diễn & Lập trình viên cảnh**: lập kịch bản phân vai, điều khiển nhân vật tham số hóa có hành động/tương tác tự nhiên, hoặc viết mã đồ họa web (`HTML/CSS/SVG/GSAP/Three.js/...`), kết hợp giọng đọc tiếng Việt cục bộ đa vai (**VieNeu-TTS**) và bộ kết xuất xác định (**Deterministic CDP Renderer**) để xuất file MP4 hoàn chỉnh.

### 1.2. Đầu ra mục tiêu
* **Định dạng:** `.mp4` (`H.264` + `AAC`), tốc độ khung hình cố định **30fps**.
* **Độ phân giải & Tỷ lệ (Responsive Stage):** Hỗ trợ đầy đủ cả **Ngang `16:9` (`1920×1080`)** cho YouTube/Storytelling và **Dọc `9:16` (`1080×1920`)** cho Reels/Shorts/TikTok thông qua hệ tọa độ sân khấu chuẩn hóa và vùng an toàn phụ đề tự động.
* **Thời lượng:** Tối đa **3 phút** (`5.400 frames`).
* **Âm thanh:** Chuẩn hóa âm lượng mục tiêu **-14 LUFS** (tự động hạ nhạc nền — Auto-Ducking khi có giọng nói); hỗ trợ **đa giọng đọc đối thoại**, kho nhạc/SFX mặc định (kế thừa từ LumReels + bộ nhạc bổ sung) và **kho nhạc/SFX do người dùng tự tải thêm**.

### 1.3. Phạm vi biên tập (Lightweight Interactive Studio)
* **Trong phạm vi (In-Scope):**
  * Đa dạng thể loại dựng cảnh bằng code: **2D Parametric Puppet (giả 2D)**, **3D Cel-Shaded Toon**, **Pixel Cinematic**, **Motion Graphics** (vẫn hỗ trợ đính kèm ảnh tĩnh/logo làm tài nguyên minh họa khi cần).
  * Duyệt và chỉnh sửa **Storyboard Plan** trực quan (lời thoại, phân vai nhân vật, hành động tương tác, góc máy, chọn style/skill) trước khi sinh giọng nói và code (Human-in-the-Loop).
  * **Interactive Timeline kiểu CapCut tinh gọn:** Xem trước thời gian thực theo đồng hồ ảo, đổi thứ tự cảnh, sửa chữ/màu sắc/biểu cảm nhân vật, tạo lại giọng đọc cho riêng 1 cảnh, kéo chỉnh vị trí thẻ SFX (*whoosh*, *pop*, hoặc SFX tự tải lên), sửa chính tả/mốc phụ đề, bật/tắt hoặc chỉnh âm lượng nhạc nền tự nhập, và chat yêu cầu AI sửa cục bộ 1 cảnh (có Undo/Redo).
* **Ngoài phạm vi bắt buộc (Out-of-Scope):**
  * Không nhận và cắt ghép video `.mp4` quay thật từ ngoài (không xây dựng NLE đa phương tiện kiểu Premiere/CapCut truyền thống cho footage quay thật).
  * Không bao gồm keyframe thủ công từng thuộc tính CSS, color grading chuyên sâu hay cộng tác nhiều người thời gian thực.

---

## 2. Kiến trúc hệ thống (System Architecture)

### 2.1. Kiến trúc đa nền tảng chia sẻ lõi (Desktop App + Web SaaS)
Ứng dụng được thiết kế chính dưới dạng **Desktop App (Tauri v2)** chạy mượt trên máy cá nhân, đồng thời chia sẻ 100% lõi nghiệp vụ Rust để có thể triển khai lên **Web Server (Axum)** như một dịch vụ **SaaS**.

```mermaid
flowchart TB
  subgraph Clients[Presentation Layer - React 19 + TypeScript]
    D[Desktop App UI\nTauri v2 Window]
    W[Web SaaS UI\nBrowser]
  end

  subgraph Entry[Runtime Hosts]
    T[studio-tauri\nTauri Commands & Updater]
    S[studio-server\nAxum REST + WebSocket]
  end

  subgraph Core[Shared Business Core]
    C[studio-core\nmod domain | mod application | mod contracts]
  end

  subgraph Infra[Infrastructure Adapters - studio-infra]
    AI[AI Providers\nAntigravity / Claude CLI / Ollama / Cloud API]
    AUD[Audio Engine\nVieNeu-TTS Sidecar + Whisper-rs + FFmpeg 2-Pass Mixer]
    QA[Auto-QA Gate\n3-Layer Sandbox + Font Report + DOM Bounds]
    REN[Renderer\nRust CDP + FFmpeg Pipe + Slot Queue]
    STO[Storage & Resource Scheduler\nProject JSON + CDN Cache Proxy]
  end

  D --> T --> C
  W --> S --> C
  C --> AI
  C --> AUD
  C --> QA
  C --> REN
  C --> STO
```

### 2.2. Cấu trúc Workspace (4 Crates chuẩn Clean Architecture)
Tổ chức thành **4 crates** giúp giữ trọn ranh giới phụ thuộc (Clean Architecture) để bảo vệ luận văn nhưng tránh sự cồng kềnh khi phát triển độc lập trong 12 tuần:

| Crate | Trách nhiệm | Nguyên tắc phụ thuộc |
| :--- | :--- | :--- |
| **`studio-core`** | Chứa 3 module nội bộ: `domain` (Entity, Invariant, Frame timebase, Cast/Rig models), `application` (Use cases, Pipeline, `EditCommand` Undo/Redo, Ports/Traits như `TtsAdapter`, `AiProvider`, `SceneRenderer`), và `contracts` (Versioned DTO/JSON Schema). | **Thuần Rust**, không phụ thuộc Tauri, Axum, FFmpeg, hay bất kỳ SDK AI cụ thể nào. |
| **`studio-infra`** | Triển khai thực tế các Port của `studio-core`: AI Adapters (kèm bảo mật key), `TtsAdapter` (MVP qua Python sidecar `VieNeu-TTS` nạp 1 lần, tách nhánh ONNX/Rust nâng cấp sau), `whisper-rs`, FFmpeg 2-pass Audio Mixer, CDN Cache Proxy, 3-Layer Sandbox & Auto-QA, Rust Chromium CDP Renderer + Slot Queue, Resource Scheduler. | Phụ thuộc `studio-core`, không chứa logic UI. |
| **`studio-tauri`** | Lớp vỏ Desktop App (`Setup.exe`), ánh xạ Use Cases sang `#[tauri::command]`, cấu hình `tauri-plugin-updater` và quản lý tiến trình nền. | Phụ thuộc `studio-core` và `studio-infra`. |
| **`studio-server`** | Lớp vỏ Web SaaS dùng Axum (REST API + WebSocket tiến độ + Object Storage/DB adapter) khi host lên Linux/Docker. | Phụ thuộc `studio-core` và `studio-infra`. |

### 2.3. Tách biệt Tài nguyên Cài đặt & Dữ liệu Người dùng
```text
# 1. Thư mục mã nguồn / Đóng gói theo bộ cài (Read-Only Bundle)
code-to-video-studio/
├── Cargo.toml
├── CONTEXT.md
├── crates/{studio-core, studio-infra, studio-tauri, studio-server}/
├── frontend/                   # React 19 + TS + Tailwind + Zustand
└── resources/
    ├── sdk/studio-sdk.js       # Runtime lõi: Virtual Clock, PRNG (mulberry32), Responsive Stage, Parametric Rig, fontsReady & fontReport
    ├── styles/                 # Kho template/phong cách mặc định (*.md có YAML frontmatter + khuôn Guidance chuẩn)
    ├── skills/                 # Kho hướng dẫn kỹ thuật (*.md: gsap, threejs-toon, puppet2d, pixel-art, svg...)
    ├── python/                 # Sidecar scripts tối giản (tts_vieneu.py batch runner)
    └── assets/
        ├── fonts/              # 25 họ font OFL tiếng Việt chuẩn dấu (@fontsource/* .woff2 + fonts.css)
        ├── bgm/                # Kho nhạc nền mặc định (kế thừa từ LumReels + nhạc bổ sung)
        └── sfx/                # Bộ hiệu ứng âm thanh chuẩn nén Opus/WAV mặc định

# 2. Thư mục dữ liệu phát sinh trên máy người dùng (%LOCALAPPDATA%/CodeToVideoStudio/)
├── credentials.json            # API Key tách biệt (phân quyền chỉ user đọc: icacls/chmod 600), không ghi vào .env
├── config.json                 # Cấu hình AI Provider, model mặc định, đường dẫn
├── models/                     # Trọng số AI tải lần đầu (VieNeu-TTS, whisper-tiny)
├── cdn-cache/                  # Cache cục bộ cho thư viện JS tải từ CDN (esm.sh/jsdelivr)
├── synced-packs/               # Styles & Skills mới tải qua cơ chế Hot-Reload
├── custom-styles/              # Styles do người dùng tự tạo hoặc bóc tách từ video mẫu
├── user-audio/                 # Kho nhạc nền & SFX chất lượng cao do người dùng tự kiếm/tải thêm
│   ├── bgm/                    # Nhạc nền (.mp3, .wav, .ogg)
│   └── sfx/                    # Hiệu ứng âm thanh (.mp3, .wav, .ogg)
└── projects/                   # Từng dự án độc lập (<project-id>/project.json, scenes/, audio/)
```

---

## 3. Luồng hoạt động chi tiết (End-to-End Workflow)

Hệ thống chạy theo quy trình **7 bước tuần tự**, đảm bảo nguyên tắc **Audio-First Timing** (tạo giọng nói trước khi dựng/khóa nhịp animation để đồng bộ chính xác từng khung hình):

```text
[1. Nhập Prompt & Tùy chọn]
    • Nhập ý tưởng storytelling + thời lượng mục tiêu (≤ 3 phút) + tỷ lệ (16:9 / 9:16)
    • Chọn Template/Style (*.md), Chế độ dựng (Puppet 2D / Cel-Shaded 3D / Pixel / Motion), Nhạc nền (mặc định hoặc user-audio) & Caption
          │
          ▼
[2. AI Lập Kịch Bản, Phân Vai & Storyboard Trực Quan]
    • Planner AI phân rã thành danh sách nhân vật (cast) và N phân cảnh (plan.json)
    • Sinh Dual-Text (display_text + spoken_text), gán vai người nói (speakerId), hành động tương tác & góc máy
          │
          ▼
[3. XÉT DUYỆT STORYBOARD (Human-in-the-Loop)]
    • Người dùng xem thẻ cảnh trực quan: sửa lời thoại, đổi vai nói, sửa hành động/biểu cảm, đổi template/skill từng cảnh
    • Bấm "Duyệt Plan & Dựng Video" để bắt đầu tiêu thụ tài nguyên nặng
          │
          ▼
[4. Tạo Giọng Nói Đa Vai, Biên Độ Nhép Miệng & Căn Nhịp (Audio-First)]
    • VieNeu-TTS Sidecar (CPU) đọc batch spoken_text theo speakerId ──► Khóa thời lượng chính xác (frameIndex 30fps)
    • Trích xuất mảng biên độ âm thanh theo frame (lipSyncEnvelope) cho nhân vật nhép miệng
    • whisper-rs (CPU) căn chỉnh mốc thời gian từng từ để tạo phụ đề (Caption)
          │
          ▼
[5. Dựng Hoạt Ảnh Từng Cảnh (Hybrid Engine: Director JSON + Skill Codegen)]
    • Chế độ Storytelling/Cartoon/3D Giả 2D: AI xuất Director JSON (hoặc đoạn script ngắn gọi Action Primitives của studio-sdk.js) để giữ nhân vật đồng nhất suốt 1–3 phút
    • Chế độ Motion/VFX đặc biệt: AI nhận 1 cảnh + 1 Style (*.md) + 1 Skill (*.md) sinh file scenes/sc_XX.html tuân thủ onSeek(timeMs)
          │
          ▼
[6. Dò Lỗi Tự Động & Sandbox 3 Lớp (Auto-QA Gate)]
    • Lớp 1: Static Security Linter chặn từ khóa/mẫu truy cập mạng lạ, eval, iframe, fetch ngoài ./lib/
    • Lớp 2: Bọc <meta CSP> + DOM Guard Script (chặn navigation, window.open, target=_blank, MutationObserver) + Chromium offline
    • Lớp 3: Chạy ngầm kiểm tra lỗi JS, Safe-Zone (16:9 & 9:16), và fontReport() (kiểm glyph tiếng Việt, font fallback)
    • Nếu lỗi ──► Gửi log lỗi cho AI vá theo dạng Diff/Patch (tối đa 2 vòng)
          │
          ▼
[7. Chỉnh Sửa Trên Studio Timeline & Xuất Bản Final]
    • Nạp Cảnh + Giọng đọc đa vai + Nhạc nền/SFX (từ kho hệ thống hoặc user-audio) + Caption lên Timeline để tinh chỉnh
    • Export: Virtual Clock + Rust CDP + FFmpeg Pipe ──► Full HD 30fps MP4 (-14 LUFS)
```

---

## 4. Hệ thống Template/Style, Giả 2D & Library Skills

### 4.1. Đa Template / Style & Khuôn Guidance (`resources/styles/*.md`)
Người dùng có thể chọn các bộ Style cho toàn dự án hoặc ghi đè từng phân cảnh. Mỗi Style là file Markdown kèm YAML frontmatter và tuân thủ khuôn **Guidance tách phong cách khỏi nội dung mẫu** (tham khảo `GUIDANCE-SPEC.md` của LumReels: mô tả bằng số đo hex/tỷ lệ `%`/mốc giây, không hardcode tên thương hiệu hay nội dung ví dụ vào cảnh):
```markdown
---
id: "02-pixel-cinematic"
name: "Cinematic Pixel Art"
render_mode: "cel_3d_pixel"      # motion | puppet_2d | cel_3d | cel_3d_pixel
pixel_scale: 4                   # Hạ độ phân giải 4x + image-rendering: pixelated
bg_color: "#0D0F1A"
accent_color: "#FF5A5F"
heading_font: "VT323"
body_font: "Be Vietnam Pro"
default_bgm: "tense_cinematic"
---
## Quy tắc thị giác & Góc máy
- Thanh letterbox điện ảnh trên/dưới, ánh sáng tương phản ấm–lạnh (rim light).
- Sử dụng chuyển góc máy (wide -> close-up -> over-the-shoulder) theo lượt thoại nhân vật.
```

Các nhóm Template/Style mục tiêu của hệ thống:
1. **Cartoon Giả 2D (Parametric Puppet):** Nét viền đậm, tô màu phẳng, phù hợp kể chuyện hài hước/lịch sử/đời thường.
2. **3D Cel-Shaded Toon:** Dựng bằng `Three.js` (`MeshToonMaterial` + Inverted Hull Outline) tạo cảm giác hoạt hình 2D nhưng xoay camera 360° mượt mà.
3. **Pixel Cinematic:** Kết hợp `Cel-Shaded` hoặc `Canvas 2D` render ở độ phân giải thấp và phóng đại sắc nét (`pixelated`) kèm ánh sáng điện ảnh.
4. **Motion Graphics / Explainer:** Biểu đồ, typography động, hiệu ứng hạt/shader cho nội dung giải thích kiến thức.

### 4.2. Chuẩn 25 Họ Font Tiếng Việt & Bảng Quy Đổi
Kế thừa bộ **25 họ font OFL có subset `vietnamese` đầy đủ** (`@fontsource/*`, lưu cục bộ tại `resources/assets/fonts/`):
- **Sans / Grotesk:** `Be Vietnam Pro`, `Montserrat`, `Manrope`, `Space Grotesk`, `Barlow Condensed`, `Oswald`, `Anton`, `Nunito`, `Baloo 2`.
- **Serif / Slab / Gothic:** `Playfair Display`, `Lora`, `Cormorant Garamond` *(chỉ dùng trang trí không dấu, chữ Việt dùng `Playfair Display`)*, `Alfa Slab One`, `Grenze Gotisch`.
- **Display / Script / Viết tay:** `Bungee`, `Bangers`, `Patrick Hand`, `Mali`, `Dancing Script`, `Lobster`, `Pacifico` *(script không dùng cho số)*.
- **Mono / Pixel:** `JetBrains Mono`, `IBM Plex Mono`, `Space Mono`, `VT323`.
- Mọi tên font lạ từ prompt/guidance (như *Bebas Neue, Fredoka, Poppins, Inter, Roboto...*) được quy đổi về 25 font chuẩn thông qua bảng ánh xạ trong Skill để triệt tiêu lỗi mất dấu tiếng Việt.

### 4.3. Bộ Library Skills cho AI/Agent (`resources/skills/*.md`)
Mỗi kỹ thuật (`puppet2d.md`, `threejs-toon.md`, `gsap.md`, `pixel-art.md`, `svg.md`...) có một file hướng dẫn ngắn (~400–600 tokens) gồm:
1. Khối khai báo `cdn_imports` (`esm.sh` / `jsdelivr`) hoặc `./lib/vendor/` cục bộ.
2. Quy tắc bắt buộc đồng bộ đồng hồ ảo (**cấm** `requestAnimationFrame`, **cấm** tích lũy `delta-time`, **cấm** CSS `animation`/`transition`, dùng `sdk.random(seed)` tạo dữ liệu ngoài `onSeek`).
3. Giới hạn tải đồ họa cho máy phổ thông và chuẩn bố cục thích ứng `16:9` / `9:16`.
4. Đoạn mã mẫu chuẩn (Reference Snippet) để AI bám theo.

### 4.4. Runtime lõi (`sdk/studio-sdk.js`): Responsive Stage, Parametric Rig & Font Report
* Mọi file cảnh `sc_XX.html` nhúng `studio-sdk.js` và khai báo `window.Studio.defineScene({ durationMs, setup(stage, sdk), onSeek(timeMs, progress) })`.
* **Tiện ích tất định (kế thừa từ `scene.js`):** `mulberry32(seed)` PRNG, `prog(t, start, dur)`, `ease` (`outCubic`, `inOutCubic`, `outBack`, `outExpo`), `lerp`, `fmtNum`, cầu nối GSAP paused timeline khi cần.
* **Font Readiness & Diagnostics:** Cung cấp `sdk.fontsReady(specs)` (bắt buộc chờ trước khi vẽ Canvas/WebGL) và `sdk.fontReport()` kiểm tra mẫu ký tự tiếng Việt (`ẮẰẲẴẶ ẤẦẨẪẬ ĐƯƠ Ữ Ỷ Ệ Ọ`) để phát hiện `FONT_FALLBACK`, `FONT_OUTSIDE`, `FONT_WEIGHT`, `FONT_DIGITS`, `FONT_SMALL`.
* **Responsive Stage (`16:9` & `9:16`):** Cung cấp hệ tọa độ sân khấu chuẩn hóa (`stage.width`, `stage.height`, `stage.aspect`) và Safe-Zone cho phụ đề để cùng 1 kịch bản có thể xuất cả video ngang và dọc.
* **Parametric Character & Interaction Engine (0 đồng chi phí asset):**
  * **Tạo nhân vật bằng JSON:** Tùy biến kiểu tóc, màu da, trang phục, phụ kiện cho cả **2D SVG Rig** và **3D Cel-Shaded Rig** để giữ đồng nhất nhân vật suốt 1–3 phút.
  * **Action & Interaction Primitives:** Cung cấp sẵn `char.walkTo(x, t)`, `char.lookAt(target)`, `char.emote(state, t)` (*angry, point, shocked, slump, nod, crossed_arms*), `char.hold(prop)`, `char.lipSync(amplitude)`.
* **Rust CDN Cache Proxy & Sandbox 3 Lớp:** Rust cache thư viện từ `esm.sh` vào `%LOCALAPPDATA%/cdn-cache/`. Cảnh được kiểm tra tĩnh (`RESTRICTED_PATTERNS`), bọc `<meta CSP>` + DOM Guard Script (chặn `iframe`, `object`, `embed`, `form`, `window.open`, `navigation`, `target=_blank`, vô hiệu `innerHTML`/`appendChild` chèn thẻ cấm) và chạy trong Chromium tắt mạng.

---

## 5. Kiến trúc AI Provider, Bảo mật Key & Tiết kiệm Token

### 5.1. Thứ tự ưu tiên `trait AiProvider` & Bảo mật xác thực
1. **Ưu tiên 1 — Local Coding Agents cài sẵn trên máy người dùng (MVP bắt buộc):**
   * **`AntigravityProvider`:** Giao tiếp qua thư mục tác vụ (`.studio/tasks/sc_XX.task.json` + Rust `notify` file watcher) và cổng **MCP Server** tích hợp sẵn để Antigravity đọc `plan.json`, đọc file `skills/*.md` và ghi mã cảnh trực tiếp.
   * **`ClaudeCliProvider`:** Gọi trực tiếp tiến trình con `claude -p "<prompt>" --output-format json` qua `tokio::process::Command`. **Nguyên tắc bảo mật:** Không bao giờ truyền `ANTHROPIC_BASE_URL` của bên thứ 3 vào tiến trình `claude` CLI để tránh gửi nhầm token đăng nhập Claude của người dùng ra ngoài.
2. **Ưu tiên 2 — Fallback chạy Local (MVP bắt buộc):**
   * **`OllamaLocalProvider`:** Chạy offline qua `http://127.0.0.1:11434` (`qwen2.5-coder:7b` hoặc `3b`), tự động gửi `"keep_alive": 0` ngay sau khi sinh xong code để giải phóng VRAM.
3. **Ưu tiên 3 — Lựa chọn mở rộng (Optional):**
   * **`CloudApiProvider`:** Kết nối Anthropic API / OpenAI-compatible API (`/chat/completions`, `/v1/messages`) khi người dùng nhập API Key cá nhân (hoặc khi chạy Web SaaS).
* **Quản lý API Key an toàn:** Lưu tách biệt trong `credentials.json` với quyền truy cập chỉ dành cho tài khoản hiện tại (`icacls` trên Windows / `chmod 600` trên Unix), không ghi vào `.env`, chỉ hiển thị 4 ký tự cuối trên UI/log. Hỗ trợ nút **Thử kết nối** gọi `GET /v1/models` không tốn token (bắt buộc `https://`, chỉ cho phép `http://` với `localhost`/`127.0.0.1`).

### 5.2. Chiến lược tiết kiệm Token (giảm 60–75% chi phí)
* **Progressive Context Slicing:** Bước Planner chỉ nhận tóm tắt Style và danh sách tên `skill_id`. Bước dựng cảnh chỉ gửi dữ liệu của **1 phân cảnh duy nhất + 1 Style + 1 Skill** (< 1.500 tokens/lần).
* **Boilerplate & Rig Offloading:** Đẩy toàn bộ CSS reset, đồng hồ ảo, xương nhân vật, chu kỳ đi bộ/nhép miệng vào `studio-sdk.js` để AI chỉ viết kịch bản tương tác ngắn hoặc Director JSON.
* **Prompt Caching:** Xếp cố định `System Rules + Style.md + Skill.md` ở đầu mảng tin nhắn.
* **Diff/Patch Fixing:** Khi `Auto-QA` báo lỗi hoặc người dùng yêu cầu sửa nhẹ 1 cảnh, AI chỉ trả về khối thay đổi ngắn (`SEARCH / REPLACE`).

### 5.3. Phục hồi khi hết Token giữa chừng (Checkpointing & Hot-Swap)
* Mỗi cảnh vượt qua `Auto-QA` được ghi ngay xuống đĩa và đánh dấu `"status": "ready"` trong `project.json`.
* Nếu nguồn AI hiện tại báo lỗi hết hạn mức (`402/429` hoặc chạm giới hạn phiên), pipeline tạm dừng ở trạng thái `PAUSED_QUOTA_EXCEEDED`, giữ nguyên các cảnh đã xong và cho phép người dùng **chuyển nóng (Hot-Swap)** sang nguồn khác (ví dụ từ Claude/API sang Ollama Local) để bấm **Resume** tiếp tục đúng từ cảnh bị ngắt.

---

## 6. Hệ thống Âm thanh, Phụ đề & Hợp đồng dữ liệu

### 6.1. Dual-Text & Chuẩn hóa tiếng Việt
* Planner AI xuất 2 trường: `display_text` (hiển thị chuẩn trên màn hình) và `spoken_text` (phiên âm thuần chữ cái tiếng Việt cho TTS).
* Khi người dùng tự sửa lời thoại thủ công trên Studio, module `vn_normalizer.rs` chuyển đổi số đếm, ngày tháng, đơn vị cơ bản trước khi đọc (cho phép chỉnh tay bản đọc nếu cần).

### 6.2. TTS Đa Vai (Hybrid Port), Lip-Sync, Căn chỉnh Phụ đề & Mixing `-14 LUFS`
* **Giọng đọc đa vai (Multi-Voice — Hybrid Port):** `studio-core` định nghĩa `trait TtsAdapter` độc lập. Trong giai đoạn MVP, `studio-infra` triển khai qua **Python Sidecar (`tts_vieneu.py`)** dùng **`pnnbao-ump/VieNeu-TTS`** chạy 100% trên **CPU** (nạp model 1 lần đọc batch JSON, hỗ trợ cache embedding `.npz`), đảm bảo độ ổn định cho tiếng Việt; giữ nhánh ONNX (`ort`) / GGUF (`llama-cpp-2`) thuần Rust làm hướng nâng cấp sau. Cho phép gán nhiều giọng khác nhau (Người kể chuyện, Nhân vật A, Nhân vật B) trong cùng 1 dự án.
* **Lip-Sync Amplitude Envelope:** Trong lúc tạo file WAV, Rust tính sẵn mảng biên độ RMS chuẩn hóa (`0.0..1.0`) theo từng frame 30fps để truyền vào `char.lipSync(...)`.
* **Phụ đề từng từ:** Chạy `whisper-tiny` (Q5_1, ~35MB) qua `whisper-rs` trên **CPU** để lấy timestamp từng từ. Tách lớp `AlignmentAdapter` độc lập: nếu sai số vượt ngưỡng trong kiểm thử, tự động fallback sang chia tỷ lệ theo âm tiết và cho phép chỉnh trực tiếp trên Track Subtitle.
* **Kho Âm thanh Hệ thống & Tự tải thêm (`user-audio`):** Kết hợp kho nhạc nền/SFX mặc định (kế thừa từ LumReels + kho nhạc bổ sung) với file `.mp3`, `.wav`, `.ogg` người dùng tự import vào `user-audio/{bgm,sfx}/`.
* **FFmpeg 2-Pass Mixing Pipeline (kế thừa kinh nghiệm LumReels):** Chuẩn hóa từng lớp (nhạc nền & giọng đọc chuẩn `-16 dBFS` RMS, SFX đỉnh `-1 dBFS`), áp dụng **Sidechain Auto-Ducking** khi có giọng nói, và chạy **`loudnorm` 2 lượt** đạt chuẩn **`-14 LUFS`** (`TP=-1.5`, `LRA=11`). Bắt buộc gắn cờ `-filter_complex_threads 1` kèm cơ chế timeout & retry tối đa 3 lượt để tránh lỗi treo graph sidechain của FFmpeg trên Windows.

### 6.3. Hợp đồng Timeline theo Frame nguyên (30fps)
Lưu mốc thời gian bằng **số nguyên chỉ số khung hình (`frameIndex`)** để triệt tiêu sai số dấu phẩy động khi đồng bộ:
```typescript
interface ProjectSchema {
  schemaVersion: "1.1.0";
  fps: 30;
  aspectRatio: "16:9" | "9:16";
  resolution: { width: number; height: number }; // 1920x1080 hoặc 1080x1920
  defaultStyleId: string;
  cast: {
    id: string;
    name: string;
    voiceId: string;
    rigType: "puppet_2d" | "cel_3d";
    appearance: Record<string, string>; // Tóc, màu áo, phụ kiện...
  }[];
  bgm: { enabled: boolean; source: "builtin" | "user"; trackId: string; volume: number; autoDucking: boolean };
  captionsEnabled: boolean;
  scenes: SceneNode[]; // Lưu thứ tự, styleId, skillId, durationFrames, dialogueTurns (speakerId, displayText, spokenText, lipSyncEnvelope), status
  sfxEvents: { id: string; source: "builtin" | "user"; sfxId: string; startFrame: number; volume: number }[];
  subtitleCues: { id: string; sceneId: string; speakerId?: string; text: string; startFrame: number; endFrame: number }[];
}
```
Mọi thao tác sửa đổi trên Studio đều đi qua `EditCommand` (`validate` $\rightarrow$ `execute` $\rightarrow$ `undo/redo`).

---

## 7. Bộ kết xuất, Điều phối tài nguyên & Đóng gói

### 7.1. Cross-Platform Rust CDP Renderer & FFmpeg Pipe
* **Dò trình duyệt tự động:** Dùng `msedge.exe` / `chrome.exe` có sẵn trên Windows Local, hoặc `chromium --no-sandbox` trong Docker Linux (khi chạy Web SaaS).
* **Zero-Disk Pipe & Slot Queue:** `RenderJob` chạy qua vòng đời `queued -> preparing -> rendering -> encoding -> validating -> completed/failed/cancelled`. Trình duyệt chạy ẩn ở kích thước chuẩn (`1920×1080` hoặc `1080×1920`), gọi `window.__studioSeek(frameIndex * 1000 / 30)` và bơm luồng khung hình thô trực tiếp vào `stdin` của FFmpeg (không lưu hàng nghìn file PNG tạm ra ổ cứng, không phụ thuộc Node.js runtime). Dùng cơ chế **Slot Queue** kiểm soát số tiến trình render đồng thời (tránh lỗi xung đột lock trên Windows), sau cùng ghép nối các phân cảnh (`-c copy`) và trộn âm thanh chuẩn `-14 LUFS`.

### 7.2. Resource Scheduler
Quản lý đồng thời CPU, RAM, VRAM và số lượng browser worker; xếp hàng tác vụ nặng tuần tự theo khả năng máy, đóng/reset page Chromium định kỳ khi render phim dài 3 phút để tránh rò rỉ bộ nhớ, và chủ động giải phóng VRAM của Local LLM trước khi khởi động tiến trình render đồ họa.

### 7.3. Đóng gói Setup & Cơ chế Update 2 tầng (Desktop App)
* **Bộ cài 1 chạm:** Tauri v2 Bundler đóng gói thành `CodeToVideoStudio-Setup.exe` (NSIS), nhúng sẵn `ffmpeg.exe` tối giản qua `externalBin`. Các trọng số AI nặng (`VieNeu-TTS`, `whisper-tiny`) và môi trường Python sidecar tối giản được kiểm tra/tải tự động ở màn hình **System Doctor** lần đầu mở app về `%LOCALAPPDATA%/models/`.
* **Update tầng 1 (App Binary):** Dùng `tauri-plugin-updater` kiểm tra `latest.json` trên GitHub Releases (có xác thực chữ ký `.sig`), tự tải bản vá và khởi động lại mà giữ nguyên dữ liệu người dùng.
* **Update tầng 2 (Hot-Reload Styles & Skills):** Đồng bộ các file `styles/*.md` và `skills/*.md` mới từ `catalog.json` trên GitHub về thư mục `synced-packs/` và nạp nóng lên giao diện không cần tải lại bộ cài `.exe`.

---

## 8. Tính năng mở rộng ưu tiên thấp (Stretch Goal)

* **Bóc tách Style từ video mẫu (`StyleExtractor`):** Người dùng tải lên 1 video mẫu ngắn ($\le 30\text{s}$). Rust dùng FFmpeg dò điểm cắt cảnh để tính nhịp độ (`beat_interval_ms`), trích 6–8 keyframe đại diện, quét mã màu chủ đạo bằng crate `image`, sau đó gửi cho Vision AI để sinh file `custom-styles/<ten-mau>.md` mới và render thử 1 cảnh demo 5 giây.

---

## 9. Đánh giá thực nghiệm & Câu hỏi nghiên cứu (Luận văn)

### 9.1. Câu hỏi nghiên cứu (Research Questions)
* **RQ1:** Mô hình **Parametric Rig + Action Primitives (Giả 2D / Cel-Shaded 3D)** kết hợp **Human-in-the-Loop Storyboard + Auto-QA 3 lớp** cải thiện tỷ lệ dựng thành công, tính đồng nhất nhân vật và mức tiết kiệm token như thế nào khi làm video storytelling 1–3 phút?
* **RQ2:** Kiến trúc **Audio-First (Đa giọng + Lip-Sync Envelope) + Pure Functional Time (`onSeek`)** và **Non-Destructive Timeline** đảm bảo độ chính xác đồng bộ hình–tiếng và trải nghiệm chỉnh sửa kiểu CapCut ra sao?
* **RQ3:** Kiến trúc **Shared Rust Core (4 Crates)** duy trì tính nhất quán dữ liệu và hiệu năng tài nguyên giữa bản **Desktop App (Tauri)** và **Web SaaS (Axum)** như thế nào?

### 9.2. Chỉ số kiểm thử & Giới hạn chưa được bảo đảm trước khi đo
* **Chỉ số đo đạc:** Tỷ lệ vượt qua `Auto-QA` (kèm `fontReport`) ở lần đầu và sau vòng tự vá; lượng token tiêu thụ trung bình/phút video ở 2 chế độ (Director JSON vs Custom Code); thời gian render/giây video Full HD (`16:9` & `9:16`); đỉnh tiêu thụ RAM/VRAM khi render 5.400 frames; sai số timestamp phụ đề tiếng Việt; kiểm thử bảo mật sandbox 3 lớp.
* **Giới hạn cần xác nhận bằng benchmark:** Không cam kết cứng trước khi đo các yếu tố: mức mượt tuyệt đối trên máy 4GB VRAM/8GB RAM khi render 3D Cel-Shaded 3 phút, độ chính xác tuyệt đối của Whisper alignment tiếng Việt, và tính giống nhau từng pixel (pixel-identical) giữa các dòng GPU khác nhau.

---

## 10. Lộ trình triển khai 12 tuần (Vertical Slice First)

Ưu tiên xây dựng luồng chạy xuyên suốt (**Prompt $\rightarrow$ MP4**) ngay trong 4 tuần đầu để loại bỏ rủi ro kỹ thuật sớm:

1. **Tuần 1–2 (Core Contracts, SDK & Rust CDP Renderer):** Dựng workspace 4 crates, viết `studio-sdk.js` (Virtual Clock, `mulberry32`, `fontsReady`/`fontReport`, Responsive Stage `16:9`/`9:16`, khung đầu tiên của `Parametric Rig`), tích hợp 25 họ font OFL tiếng Việt, và hoàn thiện pipeline Rust CDP + FFmpeg Pipe (+ Slot Queue) xuất thành công 1 cảnh Full HD 30fps.
2. **Tuần 3–4 (Audio-First Đa Vai & AI Vertical Slice):** Tích hợp `TtsAdapter` (Python sidecar `VieNeu-TTS` + Lip-Sync Envelope), `whisper-rs`, FFmpeg 2-pass `-14 LUFS` Mixer, `AiProvider` (`Antigravity` / `Claude CLI` / `Ollama` kèm bảo mật key), luồng Dual-Text `plan.json` và `Auto-QA Gate` 3 lớp. *(Cột mốc: chạy thông suốt từ Prompt ra MP4).*
3. **Tuần 5–7 (Studio UI kiểu CapCut & Interactive Timeline):** Xây dựng giao diện React: System Doctor, Chọn Template/Style & Tỷ lệ, Duyệt Storyboard/Cast, Interactive Stage Player, Import `user-audio` và Timeline tinh gọn (Scenes, Multi-Voice, BGM, SFX, Subtitle + `EditCommand` Undo/Redo).
4. **Tuần 8–9 (Mở rộng Styles/Skills, 3D Cel-Shaded/Pixel & Packaging):** Hoàn thiện các bộ `styles/*.md` & `skills/*.md` (`puppet2d`, `threejs-toon`, `pixel-art`, `gsap`), mở rộng kho nhạc nền, CDN Cache Proxy, Checkpointing/Hot-Swap Provider, đóng gói Tauri `Setup.exe` và Auto-Updater 2 tầng.
5. **Tuần 10 (Web SaaS Host & Stretch Goal):** Hoàn thiện `studio-server` (Axum + Docker Linux Chromium) chứng minh kiến trúc Shared-Core; nếu dư thời gian triển khai module `StyleExtractor` từ video mẫu.
6. **Tuần 11–12 (Benchmark & Viết Luận văn):** Chạy kiểm thử đo đạc RAM/VRAM, tốc độ render 1–3 phút, độ chính xác QA/Alignment trên phần cứng thực tế và hoàn thiện báo cáo luận văn.
