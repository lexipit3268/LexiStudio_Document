---
status: draft
version: 1.1
updated: 2026-12-29
source: /product-spec (Nhóm 3) + /spec-review
---

# Ma trận Phân quyền (RBAC Matrix) — LexiStudio

## 1. Danh sách Vai trò

| Mã vai trò | Tên hiển thị | Cách có tài khoản | Phạm vi ứng dụng |
| :--- | :--- | :--- | :--- |
| `USER` | Người dùng (Học đàn / Biên tập MIDI) | Tự đăng ký bằng Email + Mật khẩu hoặc đăng nhập bằng **Google OAuth** | Desktop App |
| `ADMIN` | Quản trị viên | Tạo sẵn qua seed CSDL (không cho tự đăng ký công khai, không đăng nhập Google) | Web Admin |

*(Không chia nhỏ thêm vai trò phụ trong MVP; mục tiêu sử dụng "học đàn" hay "biên tập/xuất MIDI" là thuộc tính hồ sơ cá nhân trong Onboarding, dùng chung 100% quyền của `USER`.)*

## 2. Nguyên tắc Sở hữu & Kiểm soát Truy cập

- **Dữ liệu cá nhân (Owner-Only):** Dự án bài hát cá nhân (`private`), lịch sử phiên bản MIDI (`midi_versions`), phiên luyện tập (`practice_sessions`), nhật ký lỗi (`note_error_logs`), hồ sơ kỹ năng (`skill_profiles`), lộ trình học (`learning_path_steps`) và đánh dấu yêu thích (`user_bookmarks`) chỉ chủ sở hữu (`owner_id == current_user.id`) mới được xem, sửa hoặc xóa.
- **Kiểm duyệt Kho bài mẫu chung:** `USER` có thể gửi bản MIDI đã chốt (`is_verified = true`) lên kho chung ở trạng thái `pending_review` (đóng băng snapshot `MidiVersion` tại lúc gửi) và được rút lại về `private` trước khi `ADMIN` xử lý; bản nhạc chỉ hiển thị công khai sau khi `ADMIN` duyệt (`approved`). Nếu `USER` sửa tiếp trên Piano Roll, thay đổi chỉ lưu ở bản `private` cục bộ.
- **Khóa tài khoản `USER`:** Khi `ADMIN` khóa tài khoản (`locked`), các bài đã `approved` của user đó vẫn giữ nguyên trong kho chung để không làm hỏng phiên tập người khác; các bài đang `pending_review` tự rút về `private`; toàn bộ đăng nhập/sync/AI Coach online bị chặn.
- **Quản trị tri thức RAG & Audit Log:** Chỉ `ADMIN` được tạo, chỉnh sửa, kiểm duyệt (`verified`) hoặc ngừng dùng (`deprecated`) tài liệu nhạc lý RAG. Mọi thao tác quản trị quan trọng đều tự động ghi vào `admin_audit_logs` theo nguyên tắc **chỉ ghi thêm (`append-only`), không ai được sửa hoặc xóa**.

## 3. Ma trận Quyền theo Nhóm Tài nguyên

*Ký hiệu: `C` = Tạo, `R` = Xem, `U` = Sửa, `D` = Xóa/Ẩn, `(Own)` = Chỉ bản ghi của chính mình, `(Pub)` = Chỉ bản ghi công khai đã duyệt.*

| Nhóm tài nguyên | `USER` | `ADMIN` | Ghi chú nghiệp vụ |
| :--- | :---: | :---: | :--- |
| **Tài khoản & Hồ sơ cá nhân / Onboarding** | `R/U (Own)` | `R/U (Status)` | `ADMIN` có quyền khóa/mở khóa tài khoản `USER`; không tự xóa tài khoản `ADMIN` cuối cùng |
| **Dự án bài hát cá nhân (`private`)** | `C/R/U/D (Own)` | `—` | File audio gốc `.mp3`/`.wav` nằm cục bộ; chỉ đồng bộ metadata & MIDI nhẹ |
| **Kho bài mẫu công khai (`approved`)** | `R (Pub)` | `C/R/U/D (Soft)` | `ADMIN` duyệt, gắn độ khó/BPM hoặc ẩn mềm (`archived`) |
| **Yêu cầu đóng góp bài mẫu (`pending_review`)** | `C/R/U (Withdraw Own)` | `R/U (Approve/Reject)` | Đóng băng snapshot `MidiVersion`; `USER` chỉ rút lại trước khi `ADMIN` xử lý |
| **Lịch sử phiên bản MIDI (`midi_versions`)** | `C/R (Own)` | `R (Pub/Pending)` | `USER` chốt bản `Verified` hoặc khôi phục phiên bản cũ của dự án mình |
| **Đánh dấu yêu thích (`user_bookmarks`)** | `C/R/D (Own)` | `—` | Ghim bài từ dự án cá nhân hoặc kho bài mẫu |
| **Phiên tập, Lỗi chi tiết & Lộ trình học** | `C/R (Own)` | `R (Aggregated)` | `ADMIN` chỉ xem thống kê tổng hợp trên Dashboard, không chỉnh sửa điểm cá nhân |
| **Micro-Drill & Phản hồi AI Coach** | `C/R/U (Own)` | `R/U (Flagged)` | `USER` chạy drill & gắn cờ *"Gợi ý sai"*; `ADMIN` rà soát cờ báo lỗi |
| **Kho tri thức nhạc lý RAG (`rag_knowledge_docs`)** | `—` *(chỉ truy vấn gián tiếp)* | `C/R/U/D` | Chỉ bản `is_verified = true` & `is_active = true` được phép truy xuất |
| **Dashboard Telemetry & Chất lượng AI** | `—` | `R` | Theo dõi `Edit Rate`, hiệu quả cải thiện điểm và tỷ lệ `Abstention` |
| **Nhật ký kiểm toán quản trị (`admin_audit_logs`)** | `—` | `R` *(Append-only)* | Tự động ghi khi `ADMIN` tác động user, bài mẫu, tài liệu RAG, cấu hình; cấm sửa/xóa |

## 4. Chưa chốt

- Chính sách khôi phục mật khẩu qua email (SMTP thật hay mô phỏng trong môi trường luận văn) → chuyển sang Giai đoạn 2 (`/tech-stack`).
