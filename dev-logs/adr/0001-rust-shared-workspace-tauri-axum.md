---
status: proposed
date: 2026-12-29
---

# ADR-0001: Dùng Shared Rust Workspace (Tauri v2 + Axum) làm xương sống toàn hệ thống

## Bối cảnh
LexiStudio gồm Desktop App cần xử lý âm thanh/MIDI độ trễ thấp (`< 20 ms`, RAM `< 700 MB`), Web Admin và một REST API mỏng quản lý đồng bộ MIDI, RAG Coach và Audit Log. Dự án do 1 sinh viên thực hiện nên cần giảm tối đa việc lặp lại kiểu dữ liệu, enum và thuật toán giữa Desktop và Server.

## Các phương án đã cân nhắc
1. **Shared Rust Workspace (`shared-core` + `desktop-infra` + `Tauri v2` + `Axum/SQLx`) + React 19 UI** *(Đã chọn)*
2. **Tauri v2 (Rust) + NestJS (TypeScript) cho Backend API**: Dễ làm CRUD/Guard nhưng phải duy trì 2 bộ domain model & enum riêng biệt.
3. **Electron + NestJS**: Đồng nhất TypeScript nhưng nặng RAM và khó đạt độ trễ audio native thấp như Rust.

## Quyết định
Chọn **Shared Rust Workspace** làm lõi chung cho cả Desktop App (`Tauri v2`) và Backend API (`Axum` + `SQLx`), kết hợp **React 19 + TypeScript + Tailwind v4 + shadcn (`@base-ui/react`) + Framer Motion** cho `frontend/` và `frontend-admin/`.

## Hệ quả
- **Tích cực:** Dùng chung 100% struct, enum `snake_case`, thuật toán MIDI/Quantize và logic kiểm định Micro-Drill từ `shared-core`; hiệu năng cao, nhẹ RAM.
- **Đánh đổi:** Cần thiết lập đường cong học tập cho `Axum` & `SQLx` compile-time query check; biên dịch Rust cần dung lượng `target/` (~4–8 GB trên ổ D).
