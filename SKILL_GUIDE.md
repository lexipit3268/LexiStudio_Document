# SKILL_GUIDE.md — Bản Đồ & Chỉ Dẫn Sử Dụng Bộ Skills (`prototype/skills/`)

Tài liệu này phân tích toàn bộ **10 nhóm skill (36 `SKILL.md`)** hiện có trong `prototype/skills/`, chỉ rõ **mỗi skill dùng để làm gì, dùng khi nào, kết hợp ra sao** và **cách tận dụng cho luận văn LexiStudio**.

---

## 1. Phân loại theo 5 Tầng Sản Xuất Video

### Tầng 1 — Định hướng Nghệ thuật & Hệ thống Chuyển động (Direction & Design System)
| Skill | Bản chất & Nội dung chính | Dùng khi nào? |
| :--- | :--- | :--- |
| **`motion-art-direction`** | Lớp "Creative Director" đứng trên kỹ thuật: *Tone & Energy Matrix* (Calm/Kinetic × Soft/Sharp), *Motion Personality* (Playful/Premium/Corporate/Energetic), *Motion-Language Spec*, *Hierarchy 3 tầng* (Hero/Support/Texture) và *Restraint* (cái gì KHÔNG nên animate). | **Luôn đọc đầu tiên** trước khi làm bất kỳ video mới nào để khóa 1 bộ easing, timing unit và nhịp cắt thống nhất từ đầu đến cuối. |
| **`motion-design`** | Nguyên lý Disney cho UI & Animation (timing, easing, choreography, micro-interactions, loading/page transitions) — áp dụng được cho CSS, GSAP, Framer Motion, Lottie, Spring. | Khi thiết kế chuyển động giao diện (UI/UX của **LexiStudio React**) hoặc cần tinh chỉnh cảm giác vật lý của từng thành phần. |
| **`reference-to-motion/brand-intake`** | Phỏng vấn nhanh + đọc 3–5 ảnh mẫu để sinh ra `brand.md` và `MOTION.md` (bảng màu, font, quy tắc chuyển động). | Khi bắt đầu dự án cho 1 thương hiệu mới chưa có quy chuẩn màu/font/motion. |

---

### Tầng 2 — Đạo diễn Góc máy & Lập Storyboard (Shot & Beat Planning)
| Skill | Bản chất & Nội dung chính | Dùng khi nào? |
| :--- | :--- | :--- |
| **`shot-director`** | Tư duy đạo diễn điện ảnh: khóa lưới nhịp theo **BPM**, **Frame 0 là Poster**, 1 chuyển động camera chính mỗi cảnh (sealed start→end), phân biệt *pan/truck*, *zoom/dolly*, **rút ngắn độ dài cảnh về cao trào** và **giữ khoảng nghỉ tĩnh (held stillness)** trước khi mở cảnh Payoff. Kèm bảng **Storyboard 10 cột**. | **Bắt buộc dùng** khi lập Storyboard cho video có nhịp điệu dồn dập, phim giới thiệu sản phẩm hoặc bất kỳ video nào cần góc máy & nhịp cắt điện ảnh. |
| **`motion-video-director`** | Quy trình sản xuất end-to-end trên máy local (Preflight → `PROGRESS.md` → Voiceover trước → `preview.mjs` contact sheet → Render), tích hợp MCP (Playwright, Firecrawl, LottieFiles, Freesound, ElevenLabs). | Khi chạy dự án thực tế qua CLI/Terminal cần quản lý tài nguyên ngoài, lồng tiếng ngoài hoặc cần script `preview.mjs` tạo contact sheet. |
| **`reference-to-motion/reference-to-motion`** | Tách video/ảnh mẫu thành **MOVES reference** (nhịp, chuyển cảnh) và **LOOK reference** (màu, font, chất liệu) để viết prompt dựng cảnh. | Khi người dùng đưa 1 video mẫu (TikTok/Reel/Ad) hoặc 1 website bảo *"làm giống style này"*. |
| **`reference-to-motion/motion-brief-writer`** | Chuyển ý tưởng thô thành bản brief chuẩn xác (khóa số liệu thật, kích thước, thời lượng). | Khi ý tưởng còn mơ hồ trước khi giao cho agent viết code. |
| **`reference-to-motion/motion-prompt-writer`** | Sinh prompt 8 phần chuẩn cho Claude Motion (không tự render). | Khi muốn xuất prompt copy-paste sang chat khác. |

---

### Tầng 3 — Công thức Theo Thể Loại & Hiệu Ứng (Genre & Effect Recipes)
| Skill | Thể loại / Hiệu ứng | Dùng khi nào? |
| :--- | :--- | :--- |
| **`cinematic-ui-shot`** | Quay UI phần mềm như phim: sân khấu tối (`#000`) hoặc sáng (`#EAE7E2`), góc nghiêng `rotateX/Y/Z`, đổi chiều đường chéo mỗi lần cắt, độ sâu trường ảnh (DOF bokeh), vùng sáng bám theo hành động. | Khi làm **teaser / hero shots / ảnh key visual** cho phần mềm, app hoặc website (lưu ý: không dùng nếu muốn UI phẳng kiểu Apple/HyperFrames). |
| **`reference-to-motion/launch-video`** & **`apple-launch-film`** | Phim ra mắt SaaS 30–45s: bố cục Liquid Glass, gõ prompt, bảng proof, nút/notch biến hình, CTA rõ ràng. | Khi làm video ra mắt sản phẩm công nghệ, khóa học, SaaS. |
| **`reference-to-motion/vox-explainer`** | Phim tài liệu giải thích kiểu Vox (30–60s): **mép giấy xé (torn paper)**, chấm **halftone**, hạt **paper grain**, chữ đậm hẹp, **chuyển động stepped (on twos)**, không bounce. | Khi làm video **giải thích kiến thức, kể chuyện, phong cách giấy cắt (paper-cut)** hoặc documentary. |
| **`reference-to-motion/title-sequence-3d`** | Mở màn 3D bằng **Three.js** (8–15s): camera dolly xuyên qua không gian 3D có đèn/bóng/bloom, chốt bằng tiêu đề lớn. | Khi cần đoạn intro 3D hút mắt trong 3 giây đầu hoặc dựng cảnh **3D Cel-Shaded / 3D Diorama**. |
| **`reference-to-motion/motion-effects`** | **16 công thức hiệu ứng đóng gói sẵn:** *Button→Player, Search→Results, Card→Workspace, Tabs→Panels, Chart Morph, Dashboard Zoom, Spring Stack, Magnetic Dock, Masked Type, Elastic Type, Text→Layout, Image Reveal, Perspective Shift, Glass Focus, Flowing Paths, Particle Logo*. | **Kho vũ khí Motion Graphics:** Bất cứ khi nào muốn video SaaS/Explainer có các chuyển động biến hình mượt mà thay vì cắt cảnh khô khan. |
| **`reference-to-motion/animated-chart`** & **`milestone-reveal`** | Biểu đồ cột biến thành đường, số đếm tăng dần, hàng nghìn hạt tụ thành con số kỷ lục. | Video báo cáo số liệu, khoe thành tích (10k users, -75% tokens...). |
| **`reference-to-motion/newsletter-promo`** & **`loop-cover`** | Trailer ngắn 12–20s cho bài viết/newsletter; GIF cover 896×640 lặp vô tận không giật điểm nối. | Làm ảnh bìa động hoặc teaser bài viết/luận văn. |
| **`reference-to-motion/model-showdown`** | Chạy cùng 1 brief trên 3 AI model rồi ghép so sánh cạnh nhau (`16:9` & `9:16`). | **Rất hữu ích cho phần Benchmark / Đánh giá thực nghiệm của Luận văn!** |
| **`reference-to-motion/reel-export`** | Chuyển video ngang/vuông sang dọc `1080×1920` (Reels/TikTok) đúng chuẩn `yuv420p`, `bt709`, vùng an toàn chữ và kiểm tra `ffprobe`. | Khi cần xuất bản dọc cho TikTok/Shorts/Reels từ bản gốc `16:9`. |

---

### Tầng 4 — Engine & Thư viện Thực thi Code (Runtime & Execution)
| Skill | Công nghệ | Dùng khi nào? |
| :--- | :--- | :--- |
| **`hyperframes`** | HTML/CSS/JS/GSAP/SVG/WebGL → MP4 tất định qua `window.__timelines` + Studio preview + `launch.md` (Establish Workspace → Isolate Action → Return Result, con trỏ lớn 5%, Performed End Card). | **Engine gần nhất với lõi `studio-sdk.js` của LexiStudio.** Đọc kỹ `SKILL.md` và `references/types/launch.md` khi dựng video HTML bằng GSAP/timeline. |
| **`gsap/*`** (`core`, `timeline`, `plugins`, `performance`, `utils`, `react`, `frameworks`, `scrolltrigger`) | Thư viện GSAP chuẩn: timeline lồng nhau, `MorphSVG`, `DrawSVG`, `SplitText`, `Flip`, `CustomEase`, tối ưu 60fps tránh layout thrashing, `useGSAP()` cho React. | Dùng khi viết code hoạt ảnh bằng **GSAP** trong cảnh HTML hoặc khi xây dựng **UI Studio React** của LexiStudio. |
| **`remotion-best-practices/*`** | Hệ sinh thái **Remotion (React + TypeScript)**: `interpolate()`, `Easing.spring()`, `remotion-captions` (SRT/phụ đề), `remotion-maps` (Mapbox/Cesium), `remotion-saas` (Player). | Dùng khi chọn dựng video bằng **React/Remotion** hoặc tham khảo cách thiết kế **Player, Timeline, Captions** trong `frontend/` của LexiStudio. |
| **`text-to-lottie`** | Sinh & sửa file **Lottie/Bodymovin JSON** chạy trên Skia Skottie (icon động, micro-interaction, sticker, loader). | Khi cần xuất asset vector nhẹ dạng `.json` (nhúng vào UI app hoặc làm sticker/hiệu ứng phụ trong cảnh). |

---

## 2. Bảng Tra Cứu Nhanh: Muốn Làm Gì → Mở Bộ Skill Nào?

| Mục tiêu công việc | Combo Skill nên đọc theo thứ tự |
| :--- | :--- |
| **1. Làm video SaaS Ad dồn dập, sang trọng (kiểu Linear/Apple)** | `motion-art-direction` → `shot-director` → `hyperframes` (`references/types/launch.md`) → `reference-to-motion/motion-effects` → `gsap/gsap-timeline` |
| **2. Quay UI phần mềm góc nghiêng 3D điện ảnh (Dark/Light Stage)** | `cinematic-ui-shot` (`references/look.md`) → `shot-director` → `hyperframes` |
| **3. Làm video kể chuyện / hoạt hình Giấy cắt (Paper-Cut) / Explainer** | `motion-art-direction` (Kinetic+Soft) → `reference-to-motion/vox-explainer` → `shot-director` → `gsap/gsap-core` |
| **4. Làm mở màn 3D (Three.js) hoặc cảnh 3D Cel-Shaded** | `reference-to-motion/title-sequence-3d` → `shot-director` → `hyperframes` (`references/runtimes.md`) |
| **5. Làm video số liệu / biểu đồ / khoe benchmark** | `reference-to-motion/animated-chart` + `motion-effects` (`Chart Morph`, `Dashboard Zoom`) |
| **6. Chuyển video ngang `16:9` sang dọc `9:16` đăng TikTok/Reels** | `reference-to-motion/reel-export` |
| **7. Phát triển giao diện Studio React (Timeline, Player, Animation UI)** | `motion-design` + `gsap/gsap-react` + `remotion-best-practices/remotion-interactivity` |
| **8. So sánh chất lượng 3 AI Models cho thực nghiệm Luận văn** | `reference-to-motion/model-showdown` |

---

## 3. Cách Tận Dụng Cho Luận Văn **LexiStudio**

Trong kiến trúc **LexiStudio** ([CONTEXT.md](file:///d:/DU%20LIEU/Project/LuanVan/CONTEXT.md)), **không nên** nhồi nguyên văn các file skill dài hàng trăm dòng này vào prompt lúc chạy thật (sẽ tốn token). Thay vào đó, tách thành 2 vai trò:

1. **Cho Lập trình viên / AI Coding Agent (lúc xây dựng hệ thống):**
   - Dùng `gsap/gsap-react`, `motion-design`, `remotion-best-practices` để xây dựng `frontend/` (Timeline, Player, Micro-interactions).
   - Dùng `hyperframes` + `shot-director` làm chuẩn tham chiếu khi thiết kế `studio-sdk.js` và bộ **Planner AI Prompt** (nhất là quy tắc lưới nhịp BPM, Frame 0 Poster, Action-Safe 90% / Title-Safe 80%).
   - Dùng `reference-to-motion/model-showdown` làm kịch bản test so sánh giữa các AI Provider (`Antigravity` vs `Claude CLI` vs `Ollama`) ở **Tuần 11–12 (Benchmark)**.

2. **Tinh lọc thành `resources/skills/*.md` (< 500 tokens/file) bên trong LexiStudio:**
   - Rút gọn **16 công thức của `motion-effects`** + **`gsap-timeline`** → `resources/skills/gsap-motion.md`.
   - Rút gọn **giấy xé/halftone/stepped của `vox-explainer`** → `resources/skills/paper-cut.md`.
   - Rút gọn **3D camera/bloom của `title-sequence-3d`** → `resources/skills/threejs-scene.md`.
   - Rút gọn **góc nghiêng UI + DOF của `cinematic-ui-shot`** → `resources/skills/cinematic-ui.md`.
