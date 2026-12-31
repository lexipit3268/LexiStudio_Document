---
status: proposed
date: 2026-12-29
---

# ADR-0003: CSDL kép PostgreSQL + pgvector (Server) và SQLite qua SQLx (Desktop Offline)

## Bối cảnh
Theo `BR-PRAC-04`, người dùng phải luyện tập và lưu kết quả chấm điểm 100% offline ngay cả khi mất mạng, đồng thời hệ thống cần truy vấn vector `pgvector` cho RAG Coach và quản trị dữ liệu tập trung trên Web Admin.

## Các phương án đã cân nhắc
1. **PostgreSQL 16/17 + `pgvector` (Server) kết hợp SQLite cục bộ qua `sqlx` (Desktop)** *(Đã chọn)*
2. **PostgreSQL (Server) + File JSON cục bộ (Desktop)**: Đơn giản ban đầu nhưng dễ hỏng file khi crash lúc đang ghi và khó truy vấn lịch sử phiên tập/hàng đợi đồng bộ.

## Quyết định
Chọn **PostgreSQL 16/17 + `pgvector`** làm CSDL chính trên server (hỗ trợ Hybrid Search SQL + Cosine Similarity và `admin_audit_logs`), kết hợp **SQLite cục bộ** trên Desktop App thông qua cùng một crate **`sqlx`** của Rust để lưu dự án, phiên tập và hàng đợi đồng bộ offline nguyên tử (ACID).

## Hệ quả
- **Tích cực:** Bảo toàn dữ liệu 100% khi mất điện/mất mạng; dùng chung 1 thư viện `sqlx` và công cụ `sqlx migrate` trong Rust.
- **Đánh đổi:** Cần duy trì 2 bộ migration nhỏ (PostgreSQL cho Server và SQLite rút gọn cho bộ đệm Desktop).
