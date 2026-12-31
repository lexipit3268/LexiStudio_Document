---
status: proposed
date: 2026-12-29
---

# ADR-0004: Firebase Authentication cho USER và Gemini API (BYO-Key) cho RAG Coach

## Bối cảnh
Hệ thống cần hỗ trợ đăng nhập Email/Mật khẩu, **Google OAuth**, và **quên mật khẩu qua email** cho `USER` trên Desktop App, đồng thời cần LLM có đầu ra JSON Schema ổn định, hỗ trợ trả lời song ngữ VI/EN và có chi phí phù hợp sinh viên cho RAG Coach.

## Các phương án đã cân nhắc
1. **Firebase Authentication (cho `USER`) + Axum JWKS/RBAC (`ADMIN` seed riêng) + Gemini API (`gemini-2.5-flash` + `text-embedding-004`, hỗ trợ BYO-Key)** *(Đã chọn)*
2. **Tự xây toàn bộ OAuth 2.0 + SMTP gửi email từ đầu**: Tốn nhiều thời gian bảo mật và dễ gặp vấn đề chặn cổng SMTP / spam email.
3. **Chạy LLM cục bộ qua Ollama**: Miễn phí API nhưng tiêu tốn thêm 4–8 GB RAM/VRAM trên máy người dùng, mâu thuẫn với mục tiêu giữ Pha 2 `< 700 MB RAM`.

## Quyết định
- Dùng **Firebase Authentication** cho luồng xác thực `USER` (Email/Mật khẩu, Google OAuth, quên mật khẩu gửi email thật). Trên Desktop App (Tauri v2), luồng Google OAuth **mở trình duyệt mặc định của hệ điều hành** (`tauri-plugin-opener`) kết hợp loopback server `http://127.0.0.1:<port>/callback` để tránh lỗi Google chặn WebView2 (`disallowed_useragent`); `backend/api` (Axum) xác thực Firebase ID Token qua JWKS và ánh xạ vào bảng `users` + phân quyền RBAC (`ADMIN` quản lý riêng bằng seed CSDL + Argon2id, không đăng nhập qua Google).
- Dùng **Gemini API** (`gemini-2.5-flash` + `text-embedding-004` khóa cứng **`VECTOR(768)`** trong `pgvector`, hỗ trợ **BYO-API-Key**) gọi trực tiếp từ Axum qua `reqwest`, kết hợp 4 lớp RAG Guardrails và Fallback tất định cục bộ khi mất mạng hoặc hết quota Free Tier (`BR-RAG-05`).

## Hệ quả
- **Tích cực:** Có sẵn Google Sign-In và luồng quên mật khẩu chuẩn production; chi phí API thấp/miễn phí trong phạm vi luận văn; không tăng tải RAM máy người dùng.
- **Đánh đổi:** Luồng đăng nhập mới và hỏi đáp AI Coach cần kết nối Internet (đã giảm thiểu bằng cache phiên cục bộ và Fallback Offline ở `BR-RAG-05`).
