---
status: proposed
date: 2026-12-29
---

# ADR-0002: Tách cứng Pha 1 AI Sidecar cục bộ (tự hủy trả VRAM) và Pha 2 Audio Realtime

## Bối cảnh
Người dùng nạp file `.mp3`/`.wav` cá nhân (bản quyền nhạy cảm) để tách stem và chuyển âm Audio-to-MIDI, sau đó luyện đàn thời gian thực ở độ trễ `< 20 ms` trên máy tính cá nhân cấu hình tầm trung (RAM 8–16 GB, GPU 4 GB VRAM hoặc CPU).

## Các phương án đã cân nhắc
1. **Chạy AI Sidecar cục bộ (Python 3.11 + `HTDemucs v4` + `Basic Pitch ONNX` + `librosa`) theo hàng đợi 1 job, xong tự `exit(0)`** *(Đã chọn)*
2. **Đẩy AI chuyển âm lên Cloud GPU Server**: Tốn chi phí thuê GPU và phát sinh rủi ro pháp lý khi tải file nhạc cá nhân lên mạng.
3. **Bỏ tách stem `HTDemucs`, chỉ chạy `Basic Pitch`**: Nhẹ đĩa hơn nhưng chất lượng chuyển âm kém hơn hẳn trên bài có giọng hát/trống và khó làm Pre-Flight Gate tách stem.

## Quyết định
Chọn kiến trúc **2 pha tách biệt tài nguyên**: Pha 1 gọi `backend/ai-sidecar` (Python 3.11 quản lý bằng **`uv`**, `.venv` đặt trên ổ D, Tauri định vị qua biến `AI_SIDECAR_PYTHON`) xử lý tuần tự tối đa 1 job (phân đoạn `7.8s` chống tràn 4 GB VRAM và *Audio Pre-Flight Gate*) rồi **thoát ngay (`exit 0`)** trả VRAM về `0 MB`; Pha 2 chạy hoàn toàn bằng lõi Rust (`cpal` + `rustysynth` Salamander `.sf3` + `midir` + YIN/MPM + `tauri-plugin-notification` cho nhắc giờ tập) giữ RAM ổn định `< 700 MB`.

## Hệ quả
- **Tích cực:** 0đ chi phí GPU server, bảo vệ bản quyền file nhạc cá nhân, Pha 2 luyện tập mượt không bị AI chiếm VRAM.
- **Đánh đổi:** Máy người dùng cần cài/đóng gói môi trường Python AI Sidecar (~5–7 GB nếu dùng PyTorch CUDA hoặc ~2 GB CPU) đặt trên ổ D.
