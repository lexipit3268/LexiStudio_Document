# CONTEXT.md — MASTER SPECIFICATION: LEXISTUDIO (v3.0 — Finalized Scope)

> **Single Source of Truth** cho Luận văn Tốt nghiệp ngành Kỹ thuật phần mềm (Đại học Cần Thơ) và làm ngữ cảnh gốc cho các AI Coding Agents (`Antigravity`, `Claude Code`, `Codex`).  
> **Tên đề tài học thuật đề xuất:** *Thiết kế và xây dựng hệ thống biên tập, kết xuất video đồ họa tất định theo hướng Code-to-Video tích hợp tác tử AI qua giao thức MCP và kiểm định chất lượng tự động (LexiStudio).*  
> **Trạng thái:** Kiến trúc đã chốt (Local-First Desktop App + MCP Server); mọi chỉ số về hiệu năng phần cứng, tốc độ render, tỷ lệ vượt qua Auto-QA và độ chính xác căn chỉnh phụ đề sẽ được xác nhận bằng thực nghiệm (benchmark).

---

## 1. Tổng quan & Phạm vi sản phẩm (Overview & Scope)

### 1.1. Bản chất sản phẩm
**LexiStudio** là ứng dụng Desktop chạy cục bộ (**Local-First**) tích hợp **MCP Server**, cho phép tạo và biên tập video ngắn **1–3 phút** từ prompt theo hướng **Contract-Driven Code-to-Video**. Hệ thống hỗ trợ **3 nhóm phong cách đồ họa** dùng chung một lõi kết xuất tất định trên trình duyệt ẩn (Chromium CDP):
1. **Motion Graphics** *(1 mẫu chuẩn: Swiss / Modern Tech Motion — GSAP & SVG)*
2. **Cartoon Giả 2D** *(1–2 mẫu chuẩn: Stickman Storytelling / Flat Vector 2D)*
3. **3D Toon / Low-Poly** *(1–2 mẫu chuẩn: Three.js `MeshToonMaterial` + Viền đen / Pixel Cinematic)*

Thay vì phụ thuộc vào các mô hình khuếch tán tạo điểm ảnh nặng nề hoặc trả phí API tạo giọng nói/nhân vật, AI đóng vai trò sinh kịch bản và module hoạt họa ngắn bám sát **Typed Manifests**, kết hợp giọng đọc tiếng Việt cục bộ đa giọng (**VieNeu-TTS**) và bộ kết xuất xác định (**Rust CDP + FFmpeg Zero-Disk Pipe**) để xuất MP4 hoàn chỉnh.

### 1.2. Đầu ra mục tiêu
* **Định dạng:** `.mp4` (`H.264` + `AAC`), tốc độ khung hình cố định **30fps**.
* **Độ phân giải & Tỷ lệ (Responsive Stage):** Hỗ trợ cả **Ngang `16:9` (`1920×1080`)** và **Dọc `9:16` (`1080×1920`)** với hệ tọa độ chuẩn hóa và vùng an toàn phụ đề tự động.
* **Thời lượng:** Tối đa **3 phút** (`5.400 frames`).
* **Âm thanh:** Chuẩn hóa âm lượng mục tiêu **-14 LUFS** (tự động hạ nhạc nền — Sidechain Auto-Ducking khi có giọng nói); hỗ trợ **5–7 giọng đọc tiếng Việt cục bộ**, kho nhạc/SFX mặc định và **kho âm thanh người dùng tự import (`user-audio`)**.

### 1.3. Phạm vi biên tập (In-Scope vs. Out-of-Scope)
* **Trong phạm vi (In-Scope):**
  * Duyệt và chỉnh sửa **Storyboard Plan** trực quan (lời thoại, chọn giọng đọc, chọn nhóm phong cách 3D/Cartoon/Motion, chọn Shot Card) trước khi sinh âm thanh và mã nguồn (**Human-in-the-Loop**).
  * **Interactive Timeline tinh gọn (Non-Destructive):** Xem trước thời gian thực theo đồng hồ ảo, **Cắt (Split)**, **Xóa (Delete)**, đổi thứ tự cảnh, sửa chữ/phụ đề, tạo lại giọng đọc cho riêng 1 cảnh, kéo thả vị trí thẻ SFX/BGM (từ kho mặc định hoặc `user-audio`), và chat yêu cầu AI sửa cục bộ 1 cảnh (mọi thao tác đi qua `EditCommand` Undo/Redo).
  * **Tích hợp MCP Server (`studio-mcp`):** Cho phép `Antigravity`, `Claude Code`, `Codex` gọi trực tiếp vào lõi Studio để tạo/cập nhật dự án, sau đó mở ngay trên Desktop App để tinh chỉnh.
* **Ngoài phạm vi MVP (Out-of-Scope — đưa vào Hướng phát triển):**
  * **Không** xây dựng trình chỉnh sửa **Keyframe thủ công** (độ nảy/đàn hồi của Motion Graphics được giải quyết bằng hàm vật lý giải tích `sdk.spring()` tích hợp sẵn trong SDK).
  * **Không** xây dựng bản Web SaaS đa người dùng, Auto-Updater 2 tầng qua GitHub Releases, hay Rust CDN Cache Proxy (đóng gói thẳng thư viện JS cốt lõi vào `resources/vendor/`).
  * **Không** nhận và cắt ghép video `.mp4` quay thật (live-action footage) hay tích hợp Blender 3D.

---

## 2. Định vị & So sánh các hệ thống tương đương (Related Systems)

| Hệ thống | Kiến trúc & Runtime | Thế mạnh chính | Điểm khác biệt cốt lõi của **LexiStudio** |
| :--- | :--- | :--- | :--- |
| **JsonCut** | Closed-source Cloud SaaS + MCP | Chỉnh sửa theo lớp JSON, tích hợp 30+ model đám mây trả phí (Veo, Kling, FLUX, ElevenLabs). | LexiStudio là **Open-Source Local-First** dùng **Rust**, **0đ chi phí API media/voice**, tập trung vào tính tất định, Sandbox 3 lớp và tối ưu tiếng Việt. |
| **HyperFrames / OpenMotion** | TypeScript / Node.js / Next.js + Desktop/Cloud | Đa năng cấp công nghiệp (edit footage, remake video, gọi API trả phí). | LexiStudio thay lõi Node.js nặng bằng **Shared Rust Core (4 Crates)**, chạy 100% offline ở bước render và có bộ kiểm định dấu tiếng Việt (`fontReport`). |
| **Lemo-Opuscar** | Claude Code Plugin (Node.js + Python + Blender) | 99 phong cách phim nghệ thuật, tách rõ bộ guide `DIRECTOR.md` / `TECHNIQUE.md` / `STYLE.md`. | LexiStudio kế thừa cách tách guide nhưng đóng gói thành **Desktop App trực quan** có Timeline, hỗ trợ **Ollama Local** và **Checkpointing/Hot-Swap**. |
| **Video-Shotcraft** | Remotion (React/Node.js) + Workbench | 124 thẻ công thức cú máy (Shot Recipes) chuyên quảng cáo UI sản phẩm. | LexiStudio kế thừa tư duy **Shot Recipe Cards** nhưng chạy nhẹ không cần hệ sinh thái Remotion và hỗ trợ đa phong cách (3D/Cartoon/Motion). |
| **LumReels** | Node.js + Python + HyperFrames (Web local) | Tối ưu font & giọng Việt, batch generator, kinh nghiệm xử lý lỗi FFmpeg Windows. | LexiStudio kế thừa bộ 25 font OFL và kinh nghiệm FFmpeg `-14 LUFS`, nâng cấp lên kiến trúc **Rust + Tauri + MCP + Timeline biên tập**. |

---

## 3. Kiến trúc hệ thống & Giao tiếp đa tiến trình cục bộ

### 3.1. Kiến trúc chia sẻ lõi (Dual-Interface Shared Rust Core — 4 Crates)
Một lõi nghiệp vụ thuần Rust duy nhất (`studio-core`) phục vụ song song hai giao diện: **Desktop GUI (`studio-tauri`)** cho con người và **MCP Server (`studio-mcp`)** cho AI Coding Agents.

| Crate | Trách nhiệm | Nguyên tắc phụ thuộc |
| :--- | :--- | :--- |
| **`studio-core`** | Chứa 3 module nội bộ: `domain` (Entity, Frame-Accurate Integer Timebase 30fps, Typed Manifests), `application` (Use cases, Pipeline, `EditCommand` Undo/Redo, Ports/Traits: `TtsAdapter`, `AiProvider`, `SceneRenderer`), và `contracts` (Versioned DTO/JSON Schema). | **Thuần Rust**, không phụ thuộc Tauri, MCP SDK, FFmpeg hay bất kỳ SDK AI nào. |
| **`studio-infra`** | Triển khai các Port: AI Adapters (kèm bảo mật key), `TtsAdapter` (Python sidecar `VieNeu-TTS`), `whisper-rs`, FFmpeg 2-pass Audio Mixer, Local Asset HTTP Server, Scene Hydration Compiler, 3-Layer Sandbox & Auto-QA, Rust Chromium CDP Renderer + Slot Queue, Resource Scheduler. | Phụ thuộc `studio-core`, không chứa logic UI. |
| **`studio-tauri`** | Lớp vỏ Desktop App (Tauri v2), ánh xạ Use Cases sang `#[tauri::command]`, quản lý file watcher (`notify`) và vòng đời ứng dụng. | Phụ thuộc `studio-core` và `studio-infra`. |
| **`studio-mcp`** | Binary MCP Server (`lexistudio-mcp`, giao tiếp `stdio` JSON-RPC 2.0) và CLI cho `Antigravity`, `Claude Code`, `Codex` thao tác trực tiếp vào cùng `studio-core` và `projects/`. | Phụ thuộc `studio-core` và `studio-infra`. |

### 3.2. Sơ đồ giao tiếp đa tiến trình cục bộ (Local Multi-Process Topology)
```text
  [NGƯỜI DÙNG]                                      [AI CODING AGENTS]
  React 19 UI (WebView2)                            Antigravity / Claude Code / Codex
     │  ▲             │                                      │  ▲
     │  │ Tauri IPC   │ postMessage('SEEK', frame)           │  │ MCP Protocol
     │  │ (Commands   ▼                                      │  │ (JSON-RPC 2.0
     │  │  & Events) [<iframe> Preview]                      │  │  qua stdio)
     ▼  │             │ HTTP 127.0.0.1:<port>                ▼  │
  +-------------------+-----------------------+     +-----------+-----------+
  |   studio-tauri (Desktop Host)             |     |  studio-mcp (Binary)  |
  +-------------------+-----------------------+     +-----------+-----------+
                      │                                         │
                      └───────────────────┬─────────────────────┘
                                          ▼
                   [ Shared Workspace: %LOCALAPPDATA%/LexiStudio/ ]
                   (project.json, scenes/*.html, audio/*.wav, user-audio/)
                                          │
      ┌───────────────────┬───────────────┼───────────────┬──────────────────┐
      ▼                   ▼               ▼               ▼                  ▼
 [Local Asset HTTP]  [AI Providers]  [TTS Sidecar]  [Headless Edge]     [ffmpeg.exe]
 127.0.0.1:<port>    • claude CLI    tts_vieneu.py  WebSocket (CDP)     OS Pipe (stdin)
 Phục vụ SDK, font,    (Child Proc)  JSON-Lines     Ép viewport 1080p   Nhận byte khung
 vendor/ (offline)   • Ollama HTTP   qua stdin/     & gọi __studioSeek  hình thô & trộn
                       (:11434)      stdout (CPU)   (Tắt mạng ngoài)    -14 LUFS -> MP4
```

### 3.3. Cấu trúc thư mục (Tách biệt Bundle & User Data)
```text
# 1. Thư mục mã nguồn / Đóng gói (Read-Only Bundle)
lexistudio/
├── Cargo.toml
├── CONTEXT_LexiStudio_v3.md
├── crates/{studio-core, studio-infra, studio-tauri, studio-mcp}/
├── frontend/                   # React 19 + TypeScript + Tailwind + Zustand
└── resources/
    ├── guides/                 # DIRECTOR.md, TECHNIQUE.md
    ├── vendor/                 # Đóng gói cục bộ: gsap.min.js, three.module.min.js (100% offline)
    ├── sdk/studio-sdk.js       # Virtual Clock, spring(), expOut(), mulberry32(), Transitions, fontReport()
    ├── styles/                 # 4–5 Typed StyleManifests (*.md + YAML frontmatter & qa_constraints)
    ├── shots/                  # 10–15 Shot Recipe Cards (*.md)
    ├── skills/                 # motion.md, cartoon-2d.md, threejs-toon.md
    ├── python/                 # tts_vieneu.py (batch runner)
    └── assets/
        ├── fonts/              # 25 họ font OFL tiếng Việt (@fontsource/* .woff2 + fonts.css)
        ├── bgm/                # Kho nhạc nền mặc định
        └── sfx/                # 30 hiệu ứng âm thanh chuẩn nén Opus (.ogg)

# 2. Thư mục dữ liệu trên máy người dùng (%LOCALAPPDATA%/LexiStudio/)
├── credentials.json            # API Key tách biệt (phân quyền chỉ user đọc: icacls/chmod 600)
├── config.json                 # Cấu hình AI Provider, model mặc định, đường dẫn venv Python
├── models/                     # Trọng số AI (VieNeu-TTS, whisper-tiny)
├── custom-styles/              # Styles do người dùng tạo hoặc sinh qua MCP StyleExtractor Skill
├── user-audio/{bgm,sfx}/       # Kho nhạc nền & SFX do người dùng tự import (.mp3, .wav, .ogg)
└── projects/<project-id>/      # project.json, scenes/, audio/, exports/
```

---

## 4. Cơ chế Biên dịch & Kiểm chứng theo Hợp đồng (Chống "Prompt Wrapper")

Để thoát hoàn toàn khỏi mô hình *Prompt Wrapper* (ghép chuỗi văn bản rồi tin tưởng kết quả LLM), LexiStudio tổ chức hệ thống `Style/Skill` như một **Contract-Driven Compilation & Verification System** gồm 4 lớp:

### 4.1. Typed Manifests (`StyleManifest`, `SkillManifest`, `ShotManifest`)
Rust parse phần YAML Frontmatter thành các `struct` định kiểu chặt để điều khiển trực tiếp pipeline và cung cấp ngưỡng chấm lỗi cho `Auto-QA`:
```yaml
---
id: "01-swiss-motion"
category: "motion"              # motion | cartoon | 3d
vendor_libs: ["gsap"]           # Nạp từ resources/vendor/
fonts: { heading: "Space Grotesk", body: "Be Vietnam Pro", mono: "JetBrains Mono" }
qa_constraints:
  min_font_px: 36
  safe_zone_margin_px: { top: 120, bottom: 260, x: 72 }
  max_text_overlap_ratio: 0.0
---
```

### 4.2. Scene Hydration Compiler (AI không viết toàn bộ file HTML)
AI chỉ xuất một module ngắn (thân hàm `setup(stage, sdk)` và `onSeek(timeMs, progress)`, khoảng 40–70 dòng). **Rust Scene Compiler** thực hiện:
1. Quét mã nguồn AI qua **Static Security Linter** (chặn `fetch`, `WebSocket`, `eval`, `iframe`, `requestAnimationFrame`, CSS `@keyframes`/`transition`, `localStorage`).
2. Tự động lắp ghép (Hydrate) thành file `sc_XX.html` hoàn chỉnh gồm: `<meta CSP>` nghiêm ngặt + **DOM Guard Script** + `vendor/` scripts từ `127.0.0.1:<port>` + `fonts.css` + `studio-sdk.js` + mã của AI.

### 4.3. Deterministic Runtime Engine (`sdk/studio-sdk.js`)
Đóng gói toàn bộ thuật toán toán học và đồ họa lõi để AI chỉ gọi API:
* **Analytical Physics & Timing:** `sdk.spring(dt, { stiffness, damping, mass })` (tạo độ nảy đàn hồi chuẩn xác theo thời gian tuyệt đối $t$), `sdk.expOut(dt, k)`, `sdk.interpolate()`, `sdk.random(seed)` (`mulberry32`).
* **Transition & Camera Primitives:** `sdk.transition.whipPull`, `sdk.transition.zoomThrough`, `sdk.transition.clipMorph`, `sdk.camera.tilt3D`.
* **Vietnamese Typography Diagnostics:** `sdk.fontsReady(specs)` và `sdk.fontReport()` kiểm tra bộ ký tự mẫu (`ẮẰẲẴẶ ẤẦẨẪẬ ĐƯƠ Ữ Ỷ Ệ Ọ`) trên **25 họ font OFL tiếng Việt** để bắt lỗi `FONT_FALLBACK`, `FONT_OUTSIDE`, `FONT_SMALL`.

### 4.4. Sandbox 3 Lớp & Closed-Loop Verification (Auto-QA Gate)
* **Lớp 1:** Static Security Linter kiểm tra mã AI trước khi biên dịch.
* **Lớp 2:** `<meta CSP>` + DOM Guard Script + **Chromium cắt mạng 100%** (chỉ đọc từ Local Asset HTTP Server `127.0.0.1:<port>`).
* **Lớp 3:** Headless Chromium ép tua qua 5 mốc (`0%`, `25%`, `50%`, `75%`, `100%`), chạy **DOM Bounding-Box Audit** (`getBoundingClientRect()` kiểm tra tràn khung, vi phạm `qa_constraints.safe_zone_margin_px`, chồng chéo văn bản) và `sdk.fontReport()`.
* **Bounded Self-Healing:** Nếu có lỗi, Rust đóng gói mã lỗi có cấu trúc (ví dụ: `ERR_SAFE_ZONE_BOTTOM`, `ERR_TEXT_OVERLAP`, `ERR_FONT_FALLBACK`) gửi ngược cho AI vá theo dạng **Diff/Patch (`SEARCH / REPLACE`)**, tối đa **2 vòng**.

---

## 5. Kiến trúc AI Provider, Tiết kiệm Token & Chịu lỗi

### 5.1. Thứ tự ưu tiên `trait AiProvider`
1. **Ưu tiên 1 — Local Coding Agents (MVP bắt buộc):**
   * **MCP Server (`studio-mcp`):** `Antigravity` / `Claude Code` / `Codex` gọi trực tiếp bộ tools (`list_styles`, `create_project`, `save_plan`, `generate_audio`, `submit_scene`, `run_auto_qa`, `export_video`).
   * **`ClaudeCliProvider`:** Gọi `claude -p "<prompt>" --output-format json` qua tiến trình con. *Nguyên tắc bảo mật:* Không bao giờ truyền `ANTHROPIC_BASE_URL` bên thứ 3 vào tiến trình `claude` CLI.
2. **Ưu tiên 2 — Fallback chạy Local (MVP bắt buộc):**
   * **`OllamaLocalProvider`:** Chạy offline qua `http://127.0.0.1:11434` (`qwen2.5-coder:7b` / `3b`), tự gửi `"keep_alive": 0` ngay sau khi sinh mã để giải phóng VRAM.
3. **Ưu tiên 3 — Lựa chọn mở rộng (Optional):**
   * **`OpenAiCompatibleProvider`:** 1 adapter chuẩn `/v1/chat/completions` duy nhất kết nối các dịch vụ API ngoài; lưu key riêng trong `credentials.json` (quyền chỉ user đọc), hỗ trợ nút **Thử kết nối** (`GET /v1/models`, 0 token).

### 5.2. Tiết kiệm Token & Phục hồi khi hết hạn mức (Fault Tolerance)
* **Progressive Context Slicing:** Bước sinh mã chỉ gửi đúng **1 cảnh + 1 Style + 1 Skill** (< 1.500 tokens/lần).
* **Per-Scene Checkpointing & Hot-Swap Provider:** Mỗi cảnh vượt qua `Auto-QA` được ghi nguyên tử xuống đĩa (`status: "qa_passed"`). Nếu nguồn AI báo lỗi hết hạn mức (`402/429`), pipeline dừng êm tại `PAUSED_QUOTA_EXCEEDED`, cho phép người dùng **chuyển nóng (Hot-Swap)** sang nguồn khác (ví dụ từ Claude sang Ollama) và bấm **Resume** tiếp tục đúng từ cảnh bị ngắt.

---

## 6. Hệ thống Âm thanh, Phụ đề & Hợp đồng dữ liệu (30fps)

### 6.1. Audio-First Timing & 5–7 Giọng Tiếng Việt (`VieNeu-TTS`)
* **Dual-Text & `vn_normalizer.rs`:** Planner xuất `displayText` (hiển thị) và `spokenText` (phiên âm thuần Việt cho TTS); hỗ trợ chuẩn hóa số/ngày/đơn vị khi người dùng tự sửa lời thoại.
* **Đa giọng đọc (`trait TtsAdapter`):** Triển khai qua **Python Sidecar (`tts_vieneu.py`)** chạy **`pnnbao-ump/VieNeu-TTS`** trên **CPU** (nạp model 1 lần đọc batch JSON-Lines, hỗ trợ **5–7 giọng đọc** tiếng Việt qua `voiceId` và cache embedding `.npz`).
* **Căn chỉnh phụ đề (`AlignmentAdapter`):** Chạy `whisper-tiny` (Q5_1) qua `whisper-rs` trên CPU; tự động fallback sang chia tỷ lệ theo âm tiết nếu sai số vượt ngưỡng và cho phép chỉnh tay trên Timeline.
* **FFmpeg 2-Pass Mixing (`-14 LUFS`):** Trộn giọng đọc + nhạc nền (`builtin` / `user-audio`) + SFX qua `loudnorm` 2 lượt (`I=-14:TP=-1.5:LRA=11`) kèm Sidechain Auto-Ducking. Bắt buộc gắn cờ `-filter_complex_threads 1` kèm timeout và retry tối đa 3 lượt để tránh treo graph trên Windows.

### 6.2. Hợp đồng dữ liệu Timeline (Frame-Accurate Integer Timebase)
```typescript
interface SceneNode {
  id: string;
  index: number;
  styleId: string;
  skillId: string;
  shotCardId?: string;
  voiceId: string;             // Chọn 1 trong 5-7 giọng VieNeu-TTS
  displayText: string;
  spokenText: string;
  visualPrompt: string;
  durationFrames: number;      // Khóa cứng theo độ dài file WAV (30fps)
  trimStartFrame: number;      // Phục vụ thao tác Cắt (Split) không phá hủy
  trimEndFrame: number;
  audioPath?: string;
  status: "planned" | "audio_ready" | "compiled" | "qa_passed" | "failed";
  qaRetryCount: number;
}

interface ProjectSchema {
  schemaVersion: "1.3.0";
  fps: 30;
  aspectRatio: "16:9" | "9:16";
  resolution: { width: number; height: number };
  defaultStyleId: string;
  bgm: { enabled: boolean; source: "builtin" | "user"; trackId: string; volume: number; autoDucking: boolean };
  captionsEnabled: boolean;
  scenes: SceneNode[];
  sfxEvents: { id: string; source: "builtin" | "user"; sfxId: string; startFrame: number; volume: number }[];
  subtitleCues: { id: string; sceneId: string; text: string; startFrame: number; endFrame: number }[];
}
```

---

## 7. Bộ kết xuất (Rust CDP + FFmpeg Pipe) & Stretch Goal

* **Cross-Platform CDP Renderer & Zero-Disk Pipe:** Tự động dò `msedge.exe` / `chrome.exe` có sẵn trên máy, chạy ẩn ở `1920×1080` hoặc `1080×1920`, gọi `window.__studioSeek(frameIndex * 1000 / 30)` và bơm luồng khung hình thô trực tiếp vào `stdin` của `ffmpeg.exe`. Dùng **Slot Queue** tránh xung đột lock trên Windows và đóng/reset page Chromium định kỳ khi render video 3 phút (5.400 frames) để chống memory leak.
* **Stretch Goal (MCP Agent Skill — `StyleExtractor`):** Thay vì xây UI phức tạp trong app, cung cấp 1 Agent Skill cho phép `Antigravity` / `Claude Code` trích 6–8 keyframe từ video mẫu ($\le 30\text{s}$), phân tích bảng màu/nhịp dựng và tự sinh file `StyleManifest` lưu thẳng vào `%LOCALAPPDATA%/LexiStudio/custom-styles/`.

---

## 8. Đánh giá thực nghiệm & Câu hỏi nghiên cứu (Luận văn)

### 8.1. Câu hỏi nghiên cứu (Research Questions)
* **RQ1:** Cơ chế **Typed Manifests + Scene Hydration Compiler + Closed-Loop Auto-QA 3 lớp (DOM Bounds & Vietnamese Font Diagnostics)** cải thiện tỷ lệ sinh mã hoạt họa hợp lệ (trên cả 3 nhóm 3D/Cartoon/Motion), chất lượng hiển thị tiếng Việt và mức tiết kiệm token như thế nào?
* **RQ2:** Kiến trúc **Audio-First Timing (5–7 giọng VieNeu-TTS) + Pure Functional Virtual Clock (`onSeek` & `sdk.spring`) + Zero-Disk CDP/FFmpeg Pipe** đảm bảo tính tất định khung hình, độ chính xác đồng bộ âm thanh–phụ đề và hiệu năng tài nguyên ra sao trên máy cấu hình phổ thông?
* **RQ3:** Kiến trúc **Dual-Interface Shared Rust Core (4 Crates)** duy trì tính nhất quán dữ liệu, tính chịu lỗi (**Checkpointing/Hot-Swap**) và khả năng mở rộng như thế nào khi phục vụ song song **Desktop GUI (Tauri)** và **MCP Server (`studio-mcp`)**?

### 8.2. Chỉ số kiểm thử (Benchmark Metrics)
* Tỷ lệ vượt qua `Auto-QA` ở lần đầu và sau vòng tự vá Diff/Patch (phân nhóm theo 3D / Cartoon / Motion và theo model Claude vs Ollama).
* Lượng token tiêu thụ trung bình/phút video; thời gian render/giây video Full HD (`16:9` & `9:16`); đỉnh tiêu thụ RAM/VRAM khi render 5.400 frames.
* Sai số timestamp phụ đề tiếng Việt (ms) so với dữ liệu gán nhãn tay; kiểm thử bảo mật sandbox 3 lớp (thử gọi mạng/IPC/filesystem từ mã AI).

---

## 9. Lộ trình triển khai 12 tuần (Vertical Slice First)

1. **Tuần 1–2 (Core Workspace, SDK lõi & Rust CDP Renderer):** Dựng workspace 4 crates, viết `studio-sdk.js` (`onSeek`, `sdk.spring()`, `mulberry32`, Transition Primitives, 25 họ font OFL + `fontReport()`), đóng gói `vendor/` (`gsap`, `three`), và hoàn thiện Rust CDP + FFmpeg Pipe (+ Slot Queue) xuất thành công 1 cảnh mẫu Full HD 30fps.
2. **Tuần 3–4 (Audio-First & AI Vertical Slice):** Tích hợp `TtsAdapter` (Python sidecar `VieNeu-TTS` hỗ trợ 5–7 giọng), `whisper-rs`, FFmpeg 2-pass `-14 LUFS` Mixer, `AiProvider` (`Claude CLI` / `Ollama` / `OpenAI-compatible`), Checkpointing/Hot-Swap và luồng Dual-Text `plan.json`. *(Cột mốc: chạy thông suốt từ Prompt ra MP4).*
3. **Tuần 5–6 (Scene Compiler, Auto-QA 3 Lớp & MCP Server):** Hoàn thiện **Typed Manifests**, **Scene Hydration Compiler**, Static Security Linter, **Auto-QA Gate** (DOM Bounds + `fontReport` + Diff/Patch tự vá) và **`studio-mcp`** kết nối thành công với `Antigravity` / `Claude Code`.
4. **Tuần 7–8 (Studio UI & Non-Destructive Timeline):** Xây dựng giao diện React: Màn hình duyệt Storyboard, Interactive Stage Player (`iframe postMessage`), Import `user-audio` và Timeline tinh gọn hỗ trợ **Cắt (Split), Xóa (Delete), Đổi thứ tự, Sửa chữ/Phụ đề, Kéo thả SFX/BGM, Chat AI sửa cảnh** (`EditCommand` Undo/Redo).
5. **Tuần 9–10 (Hoàn thiện 3 nhóm Style & Đóng gói):** Tinh chỉnh 4–5 bộ `styles/*.md` + `skills/*.md` + `shots/*.md` phủ đủ 3 nhóm **Motion / Cartoon / 3D**, kiểm thử ổn định toàn luồng, đóng gói bản chạy Desktop (Tauri) và triển khai `StyleExtractor` MCP Skill nếu dư thời gian.
6. **Tuần 11–12 (Benchmark & Viết Luận văn):** Chạy thực nghiệm đo đạc RAM/VRAM, tốc độ render 1–3 phút, tỷ lệ pass Auto-QA, kiểm thử bảo mật sandbox và hoàn thiện báo cáo luận văn.