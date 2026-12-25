# Naruto Fūton: Rasenshuriken — Computer Vision

Hiệu ứng **Fūton: Rasenshuriken** tương tác thời gian thực qua webcam, xây dựng bằng **Python**, **OpenCV**, **MediaPipe HandLandmarker**, **NumPy** và tổng hợp âm thanh **sounddevice**.

## Tính năng nổi bật

- **Hiển thị 21 điểm Hand Landmarks thời gian thực**: Vẽ rõ toàn bộ khung xương và khớp bàn tay nổi trên hiệu ứng, đổi màu trực quan theo từng ngón (đầu ngón xanh lá khi duỗi mở, cam san hô khi đang cụp; khung xương xanh ngọc khi đủ điều kiện gọi Rasenshuriken).
- **Nhận diện mở đủ 5/5 ngón tay (`evaluate_hand_openness`)**: Kết hợp tỉ lệ khoảng cách từ cổ tay và góc duỗi tại khớp `PIP/DIP` để loại bỏ tình trạng nắm hờ hoặc khum tay vẫn hiện hiệu ứng. Có độ trễ mượt (`>= 4/5` ngón khi đang giữ/vung ném) giúp thao tác ném không bị đứt quãng.
- **Lõi cầu Rasengan xoáy 3D (`VORTEX_CORE`)**: Mô phỏng dòng xoáy chakra logarit liền mạch 2 tầng cuộn sâu vào tích điểm trung tâm sáng chói kèm tia hào quang corona 360°.
- **4 lưỡi chém gió Fūma Shuriken (`_render_wind_blades_polar`)**: Dựng trực tiếp trên trường cực mặt đĩa 3D nghiêng theo góc cổ tay, đầu mũi lưỡi liềm sắc nhọn chống răng cưa vuông góc, sợi gió vi mô uốn song song theo chiều xoay, bụi kim gió lấp lánh và gợn sóng áp suất mờ ảo.
- **Vật lý ném Rasenshuriken**: Vung nhanh bàn tay theo hướng bất kỳ hoặc đẩy mạnh lòng bàn tay về phía camera (hoặc nhấn `SPACE`) để phóng đĩa gió xoay siêu thanh kèm vệt đuôi hình nón và vòng sóng âm.
- **Vụ nổ Rasenshuriken Expansion Dome**: Tự phát nổ khi bay tới đích / mép màn hình (hoặc nhấn `E`) với chớp sáng va chạm, rung chấn camera, 14 vòng lưỡi gió đan chéo 3D và đĩa sóng xung kích.
- **Âm thanh tổng hợp thời gian thực (`RasenshurikenAudio`)**: Tiếng ù chakra nén, tiếng rít gió siêu thanh khi tụ cánh, tiếng xé gió Doppler khi ném và tiếng nổ trầm + bão gió gầm rú khi phát nổ.
- **4 biến thể chakra**: `Fūton` (Xanh ngọc cổ điển), `Yōton` (Dung nham), `Bijuudama` (Tím đỏ), `Rikudō` (Lục Đạo vàng kim).

## Yêu cầu & Cài đặt

1. Cài đặt thư viện:

```bash
pip install -r requirements.txt
```

2. Ở lần chạy đầu tiên, `Buổi 10.py` sẽ **tự động tải file model `hand_landmarker.task`** (~7.5 MB) từ Google MediaPipe nếu trong thư mục chưa có (cần kết nối mạng cho lần đầu; không cần tải thủ công).

## Cách chạy

```bash
python "Buổi 10.py"
```

## Điều khiển cử chỉ & phím tắt

| Thao tác / Phím | Chức năng |
| --- | --- |
| Mở đủ **5/5 ngón tay** trước camera | Tụ và kích hoạt Rasenshuriken |
| Cụm / nắm tay lại (`<= 3` ngón mở) | Tắt hiệu ứng |
| Nghiêng cổ tay | Nghiêng góc 3D của đĩa Rasenshuriken |
| **Vung nhanh tay** / **Đẩy tay tới trước** / `SPACE` | Ném Rasenshuriken và phát nổ |
| `1` / `2` / `3` / `4` | Đổi biến thể màu (`Fūton` / `Yōton` / `Bijuudama` / `Rikudō`) |
| `E` | Kích nổ trực tiếp (xem hiệu ứng vụ nổ) |
| `W` / `S` | Chỉnh góc nghiêng 3D khi cầm trên tay |
| `H` | Bật / tắt hiển thị 21 điểm Hand Landmarks |
| `M` | Bật / tắt âm thanh tổng hợp |
| `Q` hoặc `ESC` | Thoát chương trình |

## Cấu trúc file

- `Buổi 10.py` — Mã nguồn chính (hand tracking, VFX Rasenshuriken, throw/explosion, audio; tự tải model ở lần chạy đầu).
- `hand_landmarker.task` — Model MediaPipe HandLandmarker (tự động tải về nếu chưa có trong thư mục).
- `requirements.txt` — Danh sách thư viện Python cần thiết.
- `.gitignore` — Cấu hình chỉ theo dõi các file thuộc project này.
