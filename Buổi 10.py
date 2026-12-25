# -*- coding: utf-8 -*-
"""
Buổi 10: Hiệu ứng Fūton: Rasenshuriken chuẩn Movie (Naruto vs Momoshiki / Shippuden)
(OpenCV + MediaPipe HandLandmarker + Cử chỉ Ném + Vụ Nổ Khổng Lồ + Âm Thanh Rít Gió)

Thiết kế chuẩn theo file naruto-uzumaki-naruto.gif:
  1. LÕI CẦU RASENGAN MÀU XANH NGỌC SÁNG RỰC (Electric Aqua-Cyan):
     - Quả cầu 3D nổi bật ở tâm mang đúng sắc xanh ngọc lam sáng chói (turquoise-aqua)
       của anime movie, với các dải plasma xoáy cuộn bên trong, viền cầu phát sáng rực
       và quầng sáng xanh hắt lên bàn tay.
  2. 4 LƯỠI CHÉM GIÓ KHỔNG LỒ MỜ ẢO (Huge Ethereal Translucent Wind Blades):
     - 4 lưỡi kiếm gió uốn cong cực đại (sải cánh vươn tới ~7.2x bán kính cầu),
       bản cánh rộng đầy uy lực nhưng mang chất khí gió MỜ ẢO, bán trong suốt
       (nhìn xuyên nhẹ thấy nền phía sau giống hệt hiệu ứng khí động học trong GIF).
     - Kèm các gợn sóng áp suất không khí và những sợi gió mảnh quất dài ra ngoài.
  3. HIỆU ỨNG NÉM RASENSHURIKEN (bằng cử chỉ vung/đẩy tay hoặc phím SPACE):
     - Phóng đĩa Rasenshuriken xoay tốc độ siêu thanh kèm vệt đuôi gió, sợi gió xé không khí
       và vòng sóng âm.
  4. HIỆU ỨNG VỤ NỔ KHỔNG LỒ (Rasenshuriken Expansion Dome):
     - Chớp sáng va chạm + rung chấn camera + quả cầu bão gió xanh ngọc trắng chói
       với 14 vòng lưỡi gió chém đan chéo 3D và đĩa sóng xung kích.

Phím tắt:
  [1] Fūton: Rasenshuriken (Chuẩn GIF - Lõi xanh ngọc, cánh gió khổng lồ mờ ảo)
  [2] Senpō: Yōton Rasenshuriken (Dung Nham - Son Gokū)
  [3] Bijuudama Rasenshuriken (Bom Vĩ Thú - Tím đỏ)
  [4] Rikudō Rasenshuriken (Lục Đạo / Kurama - Vàng kim)
  [SPACE] Ném Rasenshuriken ngay
  [E] Kích nổ trực tiếp (xem hiệu ứng vụ nổ)
  [W] / [S] Chỉnh góc nghiêng 3D khi cầm trên tay
  [M] Bật / tắt âm thanh
  [H] Bật / tắt khung xương bàn tay
  [Q] hoặc [ESC] Thoát
"""

from collections import deque
import math
import os
import random
import threading
import time
import urllib.request

import cv2
import mediapipe as mp
import numpy as np

try:
    import sounddevice as sd
    HAS_AUDIO = True
except Exception:
    HAS_AUDIO = False


# ======================================================================
# BẢNG MÀU CHUẨN SAMPLED TỪ naruto-uzumaki-naruto.gif (BGR)
# ======================================================================
THEMES = {
    1: {
        "name": "Futon: Rasenshuriken (Vortex Core)",
        # Bảng màu chuẩn lấy mẫu trực tiếp từ screenshot2-1541560209622640041565.png.webp
        "core_deep": (182, 118, 52),      # Xanh đại dương sâu ở rãnh xoáy (p10)
        "core_aqua": (235, 180, 108),     # Xanh da trời rực rỡ ở thân xoáy (p50)
        "core_crest": (255, 228, 158),    # Xanh băng sáng ở đỉnh sợi xoáy (p95)
        "core_rim": (255, 236, 175),      # Viền cầu + tia hào quang corona 360°
        "core_hot": (255, 255, 252),      # Tích điểm trung tâm trắng chói
        "core_sing_glow": (255, 242, 130),# Ánh xanh cyan chói quanh tích điểm
        "core_halo": (245, 192, 108),     # Quầng sáng xanh da trời hắt ra tay & gốc cánh
        # 4 lưỡi chém gió khổng lồ mờ ảo
        "blade_mist": (246, 240, 226),
        "blade_glow": (255, 250, 236),
        "blade_edge": (255, 252, 242),
        "wind_ripple": (248, 224, 178),
        # Vụ nổ
        "exp_outer": (245, 185, 88),
        "exp_mid": (255, 238, 178),
    },
    2: {
        "name": "Yoton: Rasenshuriken",
        "core_deep": (15, 38, 175),
        "core_aqua": (35, 115, 245),
        "core_crest": (95, 195, 255),
        "core_rim": (110, 205, 255),
        "core_hot": (235, 252, 255),
        "core_sing_glow": (80, 185, 255),
        "core_halo": (25, 95, 245),
        "blade_mist": (70, 145, 240),
        "blade_glow": (140, 215, 255),
        "blade_edge": (215, 248, 255),
        "wind_ripple": (60, 165, 255),
        "exp_outer": (20, 85, 255),
        "exp_mid": (85, 185, 255),
    },
    3: {
        "name": "Bijuudama Rasenshuriken",
        "core_deep": (95, 18, 138),
        "core_aqua": (205, 65, 225),
        "core_crest": (252, 155, 255),
        "core_rim": (250, 145, 255),
        "core_hot": (255, 235, 255),
        "core_sing_glow": (245, 125, 255),
        "core_halo": (195, 40, 185),
        "blade_mist": (210, 95, 225),
        "blade_glow": (248, 175, 255),
        "blade_edge": (255, 225, 255),
        "wind_ripple": (235, 125, 245),
        "exp_outer": (195, 40, 185),
        "exp_mid": (245, 135, 250),
    },
    4: {
        "name": "Rikudo Rasenshuriken",
        "core_deep": (18, 105, 195),
        "core_aqua": (55, 195, 250),
        "core_crest": (165, 242, 255),
        "core_rim": (155, 242, 255),
        "core_hot": (250, 255, 255),
        "core_sing_glow": (110, 232, 255),
        "core_halo": (35, 185, 250),
        "blade_mist": (105, 215, 250),
        "blade_glow": (185, 246, 255),
        "blade_edge": (242, 255, 255),
        "wind_ripple": (125, 230, 255),
        "exp_outer": (35, 190, 255),
        "exp_mid": (145, 240, 255),
    },
}

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]


# ======================================================================
# TEXTURE XOÁY CHAKRA LỎNG-KHÍ LIỀN MẠCH & BẢNG TRA CẦU 3D (CHUẨN ẢNH MẪU!)
# ======================================================================
def _make_seamless_turbulence(size=256, beta=1.65, seed=42):
    """
    Tạo texture nhiễu xoáy mây/khí liền mạch tuần hoàn 2 chiều (seamless 2D spectral fBm)
    bằng biến đổi Fourier ngược — không bao giờ có đường nối khi xoay 360°.
    """
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(size)[:, None]
    fx = np.fft.fftfreq(size)[None, :]
    freq = np.sqrt(fx * fx + fy * fy)
    freq[0, 0] = 1.0

    # Phổ năng lượng 1 / f^beta tạo vân khí cuộn xoáy mịn tự nhiên giống dòng chakra anime
    amp = 1.0 / (freq ** beta)
    amp[0, 0] = 0.0
    # Cắt tần số siêu cao gây nhiễu hạt thô
    amp *= np.exp(-((freq / 0.28) ** 2))

    phases = rng.uniform(0.0, 2.0 * np.pi, size=(size, size))
    spectrum = amp * np.exp(1j * phases)
    field = np.fft.ifft2(spectrum).real.astype(np.float32)

    # Chuẩn hóa về [0, 1]
    f_min, f_max = float(field.min()), float(field.max())
    return (field - f_min) / max(1e-6, f_max - f_min)


def _build_vortex_sphere_assets(grid_size=160, tex_size=256):
    """
    Tiền tính toán texture vân xoáy khí-nước và bảng tra cầu 3D (LUT) để render quả cầu
    Rasengan xoáy cuộn chi tiết cực cao (chuẩn screenshot2-1541560209622640041565.png.webp)
    chỉ trong ~1.5 ms mỗi frame!
    """
    # 1. Hai lớp texture vân xoáy liền mạch: mây chakra cuộn + sợi tơ gió mảnh sắc nét
    cloud_tex = _make_seamless_turbulence(tex_size, beta=1.55, seed=101)
    raw_vein = _make_seamless_turbulence(tex_size, beta=1.30, seed=202)
    # Ridged turbulence: biến đường đồng mức 0.5 thành các sợi tơ dòng khí sáng cực mịn!
    vein_tex = (1.0 - np.abs(2.0 * raw_vein - 1.0)) ** 2.8
    vein_tex = (vein_tex / max(1e-5, float(vein_tex.max()))).astype(np.float32)

    # 2. Bảng tra tọa độ cầu 3D trên lưới vuông [-1.62, +1.62] (chứa cả cầu r=1.0 và corona r=1.55!)
    extent = 1.62
    lin = np.linspace(-extent, extent, grid_size, dtype=np.float32)
    xx, yy = np.meshgrid(lin, lin)
    dist = np.sqrt(xx * xx + yy * yy)
    theta = np.arctan2(yy, xx)  # [-pi, pi]

    # Biến dạng hình cầu 3D thật (spherical projection): nén vân gần viền cầu tạo độ cong 3D!
    d_clamped = np.clip(dist, 0.0, 0.999)
    phi_3d = (2.0 / np.pi) * np.arcsin(d_clamped)  # 0 ở tâm -> 1 ở viền cầu

    # Góc xoắn logarit hút chặt mọi dòng khí vào tích điểm trung tâm (r -> 0)!
    # Hai lớp xoáy có độ xoắn khác nhau tạo chiều sâu cuộn chồng tầng cực ảo diệu
    theta_unit = (theta + np.pi) / (2.0 * np.pi)  # [0, 1)
    log_twist_a = 0.62 * np.log(phi_3d + 0.11)
    log_twist_b = 0.42 * np.log(phi_3d + 0.16)

    u_base_a = (theta_unit * 2.0 + log_twist_a) * tex_size
    v_base_a = (phi_3d * 1.45) * tex_size

    u_base_b = (theta_unit * 3.0 + log_twist_b) * tex_size
    v_base_b = (phi_3d * 1.85) * tex_size

    # 3. Mặt nạ tia hào quang corona 360° mảnh mịn tỏa quanh viền quả cầu (giống ảnh mẫu!)
    # Kết hợp nhiều tần số góc cao để tạo ~48 tia sáng mảnh tự nhiên không đều tăm tắp
    ang_bins = 512
    rng_c = np.random.default_rng(77)
    ray_1d = rng_c.uniform(0.25, 1.0, size=ang_bins).astype(np.float32)
    # Làm mượt nhẹ theo góc (tuần hoàn) để mỗi tia sắc mảnh nhưng không răng cưa
    ray_pad = np.concatenate([ray_1d[-4:], ray_1d, ray_1d[:4]])
    kernel_1d = np.array([0.1, 0.25, 0.3, 0.25, 0.1], dtype=np.float32)
    ray_smooth = np.convolve(ray_pad, kernel_1d, mode="same")[4:-4]
    ray_smooth = ((ray_smooth - ray_smooth.min()) / max(1e-5, ray_smooth.max() - ray_smooth.min())) ** 1.35

    # Mặt nạ biên cầu mềm mượt + độ sáng hội tụ vào tích điểm trung tâm
    sphere_mask = np.clip((1.03 - dist) / 0.08, 0.0, 1.0).astype(np.float32)
    # Tích điểm trung tâm (pinpoint singularity) + quầng cyan sáng chói xung quanh tích điểm
    sing_pinpoint = np.exp(-((dist / 0.11) ** 2)).astype(np.float32)
    sing_cyan = np.exp(-((dist / 0.30) ** 1.8)).astype(np.float32)
    rim_edge = np.exp(-(((dist - 0.96) / 0.06) ** 2)).astype(np.float32)

    # Độ rơi của tia corona 360° từ viền cầu r=0.95 tỏa ra r=1.55 (về đúng 0 trước biên 1.62!)
    corona_rad = np.clip((dist - 0.92) / 0.10, 0.0, 1.0) * (
        np.clip(1.0 - (dist - 0.98) / 0.58, 0.0, 1.0) ** 1.75
    )
    halo_win = np.clip(1.0 - (dist / 1.58) ** 2, 0.0, 1.0) ** 2
    outer_glow = (np.exp(-((dist / 1.18) ** 2.1)) * halo_win).astype(np.float32)

    return {
        "grid_size": grid_size,
        "tex_size": tex_size,
        "extent": extent,
        "cloud_tex": cloud_tex,
        "vein_tex": vein_tex,
        "u_a": u_base_a.astype(np.float32),
        "v_a": v_base_a.astype(np.float32),
        "u_b": u_base_b.astype(np.float32),
        "v_b": v_base_b.astype(np.float32),
        "theta_unit": theta_unit.astype(np.float32),
        "ray_1d": ray_smooth.astype(np.float32),
        "ang_bins": ang_bins,
        "dist": dist.astype(np.float32),
        "sphere_mask": sphere_mask,
        "sing_pinpoint": sing_pinpoint,
        "sing_cyan": sing_cyan,
        "rim_edge": rim_edge,
        "corona_rad": corona_rad.astype(np.float32),
        "outer_glow": outer_glow,
    }


VORTEX_CORE = _build_vortex_sphere_assets(grid_size=160, tex_size=256)


# ======================================================================
# HÀM HỖ TRỢ LÀM MỜ NHANH & MÀU
# ======================================================================
def _fast_blur(img, kernel_size, scale=0.5):
    """Làm mờ nhanh và siêu mượt bằng downscale -> GaussianBlur -> upscale."""
    h, w = img.shape[:2]
    if h < 16 or w < 16:
        k = max(3, int(kernel_size) | 1)
        return cv2.GaussianBlur(img, (k, k), 0)
    sw = max(8, int(w * scale))
    sh = max(8, int(h * scale))
    small = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_AREA)
    k = max(3, (int(kernel_size * scale) | 1))
    k = min(k, 51)
    small = cv2.GaussianBlur(small, (k, k), 0)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


def _scale_color(bgr, factor):
    return (
        min(255, int(bgr[0] * factor)),
        min(255, int(bgr[1] * factor)),
        min(255, int(bgr[2] * factor)),
    )


# ======================================================================
# ÂM THANH THỜI GIAN THỰC: TỤ CHAKRA + XÉ GIÓ KHI NÉM + VỤ NỔ KHỔNG LỒ
# ======================================================================
class RasenshurikenAudio:
    def __init__(self, sample_rate=44100):
        self.sr = sample_rate
        self.muted = False
        self.charge = 0.0
        self.flight = 0.0
        self.explosion = 0.0
        self._phase = 0.0
        self._stream = None
        self._lock = threading.Lock()

    def start(self):
        if not HAS_AUDIO:
            return
        try:
            self._stream = sd.OutputStream(
                samplerate=self.sr,
                channels=1,
                dtype="float32",
                blocksize=1024,
                callback=self._callback,
            )
            self._stream.start()
        except Exception:
            self._stream = None

    def update(self, charge, flight=0.0, explosion=0.0):
        with self._lock:
            self.charge = float(max(0.0, min(1.0, charge)))
            self.flight = float(max(0.0, min(1.0, flight)))
            self.explosion = float(max(0.0, min(1.0, explosion)))

    def toggle_mute(self):
        with self._lock:
            self.muted = not self.muted
            return self.muted

    def _callback(self, outdata, frames, _time_info, _status):
        with self._lock:
            c = self.charge
            fl = self.flight
            exp = self.explosion
            muted = self.muted

        if muted or (c < 0.03 and fl < 0.02 and exp < 0.02):
            outdata.fill(0.0)
            return

        t = (self._phase + np.arange(frames, dtype=np.float64)) / self.sr
        self._phase = (self._phase + frames) % (self.sr * 1000)

        sig = np.zeros(frames, dtype=np.float64)

        if c >= 0.03:
            blade_factor = max(0.0, (c - 0.28) / 0.72)
            wobble = 1.0 + 0.016 * np.sin(2.0 * np.pi * 18.0 * t)
            f1 = (1180.0 + 980.0 * blade_factor) * wobble
            f2 = (1850.0 + 1480.0 * blade_factor) * wobble
            f3 = (2980.0 + 1620.0 * blade_factor) * wobble
            screech = (
                0.34 * np.sin(2.0 * np.pi * f1 * t)
                + 0.27 * np.sin(2.0 * np.pi * f2 * t)
                + 0.14 * np.sin(2.0 * np.pi * f3 * t)
            ) * (blade_factor ** 1.25)

            chop_env = 0.62 + 0.38 * np.sin(2.0 * np.pi * (14.0 + 20.0 * c) * t)
            raw_n = np.random.uniform(-1.0, 1.0, size=frames)
            wind_n = np.diff(raw_n, prepend=raw_n[0]) * 0.58 * chop_env

            hum = (
                0.38 * np.sin(2.0 * np.pi * (95.0 + 35.0 * c) * t)
                + 0.20 * np.sin(2.0 * np.pi * (190.0 + 70.0 * c) * t)
            )
            sig += (0.28 * hum + 0.34 * wind_n + 0.24 * screech) * c

        if fl >= 0.02:
            doppler = 1.35 - 0.55 * fl
            whoosh_n = np.random.uniform(-1.0, 1.0, size=frames)
            whoosh_hi = np.diff(whoosh_n, prepend=whoosh_n[0]) * 0.65
            whistle = (
                0.45 * np.sin(2.0 * np.pi * (2400.0 * doppler) * t)
                + 0.30 * np.sin(2.0 * np.pi * (3600.0 * doppler) * t)
            )
            sig += (0.45 * whoosh_hi + 0.38 * whistle) * (0.55 + 0.45 * (1.0 - fl))

        if exp >= 0.02:
            impact_env = math.exp(-exp * 5.5)
            storm_env = math.sin(min(1.0, exp) * math.pi)
            sub_freq = 42.0 + 95.0 * impact_env
            sub_boom = np.sin(2.0 * np.pi * sub_freq * t) * impact_env * 1.15

            noise = np.random.uniform(-1.0, 1.0, size=frames)
            roar_low = np.convolve(noise, np.ones(7) / 7.0, mode="same")
            roar_hi = np.diff(noise, prepend=noise[0]) * 0.45
            blade_shred = np.sin(2.0 * np.pi * (1450.0 + 700.0 * storm_env) * t) * 0.16
            sig += sub_boom + (0.75 * roar_low + 0.40 * roar_hi + blade_shred) * storm_env

        sig = np.clip(sig * 0.27, -0.90, 0.90).astype(np.float32)
        outdata[:, 0] = sig

    def stop(self):
        if self._stream is not None:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:
                pass
            self._stream = None


# ======================================================================
# PHÁT HIỆN CỬ CHỈ BÀN TAY & CỬ CHỈ NÉM
# ======================================================================
def _joint_cos_angle(p_a, p_b, p_c):
    """Tính cos góc gập tại khớp p_b giữa 2 đoạn (p_a -> p_b) và (p_b -> p_c). Duỗi thẳng -> gần 1.0."""
    v1x, v1y = p_b[0] - p_a[0], p_b[1] - p_a[1]
    v2x, v2y = p_c[0] - p_b[0], p_c[1] - p_b[1]
    n1 = math.hypot(v1x, v1y)
    n2 = math.hypot(v2x, v2y)
    if n1 < 1e-4 or n2 < 1e-4:
        return 0.0
    return (v1x * v2x + v1y * v2y) / (n1 * n2)


def evaluate_hand_openness(hand_lms, w, h, currently_active=False):
    """
    Kiểm tra chính xác từng ngón tay (Cái, Trỏ, Giữa, Áp út, Út) có đang MỞ DUỖI RA hay không:
      - Kiểm tra cả tỉ lệ khoảng cách từ cổ tay lẫn góc duỗi thẳng tại khớp PIP & DIP
        (loại bỏ triệt để trường hợp nắm hờ / khum tay / chỉ mở 1-3 ngón mà vẫn hiện hiệu ứng).
      - Để bắt đầu gọi Rasenshuriken: bắt buộc mở đủ cả 5/5 ngón tay.
      - Khi đang giữ/vung ném (currently_active=True): giữ mượt nếu còn >= 4/5 ngón mở (ít nhất 3 ngón chính).
    Trả về (is_open: bool, finger_open: list[bool] gồm 5 phần tử [thumb, index, middle, ring, pinky]).
    """
    pts = [(lm.x * w, lm.y * h) for lm in hand_lms]
    wx, wy = pts[0]
    palm_len = max(12.0, math.hypot(pts[9][0] - wx, pts[9][1] - wy))

    # 1. Ngón cái (landmarks 1-2-3-4): phải mở tách khỏi lòng bàn tay và duỗi khớp IP
    d_tip_pinky = math.hypot(pts[4][0] - pts[17][0], pts[4][1] - pts[17][1])
    d_ip_pinky = math.hypot(pts[3][0] - pts[17][0], pts[3][1] - pts[17][1])
    d_mcp_pinky = math.hypot(pts[2][0] - pts[17][0], pts[2][1] - pts[17][1])
    d_tip_idx_mcp = math.hypot(pts[4][0] - pts[5][0], pts[4][1] - pts[5][1])
    cos_thumb = _joint_cos_angle(pts[2], pts[3], pts[4])

    thumb_open = (
        cos_thumb > 0.42
        and d_tip_pinky > d_ip_pinky * 1.04
        and d_tip_pinky > d_mcp_pinky * 1.18
        and d_tip_idx_mcp > palm_len * 0.36
    )

    # 2. Bốn ngón chính: Trỏ (5-6-7-8), Giữa (9-10-11-12), Áp út (13-14-15-16), Út (17-18-19-20)
    finger_chains = [
        (5, 6, 7, 8),
        (9, 10, 11, 12),
        (13, 14, 15, 16),
        (17, 18, 19, 20),
    ]
    main_open = []
    for mcp_i, pip_i, dip_i, tip_i in finger_chains:
        d_mcp = math.hypot(pts[mcp_i][0] - wx, pts[mcp_i][1] - wy)
        d_pip = math.hypot(pts[pip_i][0] - wx, pts[pip_i][1] - wy)
        d_dip = math.hypot(pts[dip_i][0] - wx, pts[dip_i][1] - wy)
        d_tip = math.hypot(pts[tip_i][0] - wx, pts[tip_i][1] - wy)

        cos_pip = _joint_cos_angle(pts[mcp_i], pts[pip_i], pts[dip_i])
        cos_dip = _joint_cos_angle(pts[pip_i], pts[dip_i], pts[tip_i])

        is_ext = (
            d_tip > d_pip * 1.18
            and d_tip > d_dip * 1.05
            and d_tip > d_mcp * 1.38
            and cos_pip > 0.58
            and cos_dip > 0.48
        )
        main_open.append(is_ext)

    finger_open = [thumb_open] + main_open
    total_open = sum(1 for f in finger_open if f)
    main_count = sum(1 for f in main_open if f)

    if currently_active:
        is_open = (total_open >= 4) and (main_count >= 3)
    else:
        is_open = total_open == 5

    return is_open, finger_open


def is_hand_raised_open(hand_lms, w, h):
    """Wrapper tương thích ngược: trả về True khi cả 5/5 ngón tay mở duỗi."""
    return evaluate_hand_openness(hand_lms, w, h)[0]


def get_hand_pose(hand_lms, w, h):
    """
    Tính tâm đặt Rasenshuriken nổi ngay trên lòng bàn tay mở (giống cảnh Naruto đỡ quả cầu
    xanh ngọc trong naruto-uzumaki-naruto.gif), kích thước bàn tay và góc nghiêng roll.
    """
    wrist = hand_lms[0]
    idx_mcp = hand_lms[5]
    mid_mcp = hand_lms[9]
    mid_tip = hand_lms[12]
    pinky_mcp = hand_lms[17]

    dx = (mid_mcp.x - wrist.x) * w
    dy = (mid_mcp.y - wrist.y) * h
    hand_size = max(22.0, math.hypot(dx, dy))

    cx = (mid_mcp.x * 0.50 + mid_tip.x * 0.50) * w
    cy = (mid_mcp.y * 0.40 + mid_tip.y * 0.60) * h - hand_size * 0.36

    palm_dx = (pinky_mcp.x - idx_mcp.x) * w
    palm_dy = (pinky_mcp.y - idx_mcp.y) * h
    raw_roll = math.atan2(palm_dy, palm_dx)
    if raw_roll > math.pi / 2:
        raw_roll -= math.pi
    elif raw_roll < -math.pi / 2:
        raw_roll += math.pi
    roll_rad = max(-0.45, min(0.45, raw_roll * 0.45))

    return int(cx), int(cy), hand_size, roll_rad


def detect_throw_from_history(pos_history, frame_w, frame_h):
    """Phát hiện động tác vung tay hoặc đẩy tay về phía camera để NÉM Rasenshuriken."""
    if len(pos_history) < 4:
        return False, 0.0, 0.0, None

    t_now, x_now, y_now, sz_now = pos_history[-1]
    ref = None
    for sample in pos_history:
        dt_s = t_now - sample[0]
        if 0.08 <= dt_s <= 0.20:
            ref = sample
            break
    if ref is None:
        ref = pos_history[0]

    t_old, x_old, y_old, sz_old = ref
    dt_span = max(0.05, t_now - t_old)

    vx = (x_now - x_old) / dt_span
    vy = (y_now - y_old) / dt_span
    speed = math.hypot(vx, vy)

    if speed > frame_w * 1.15:
        launch_speed = max(960.0, min(1600.0, speed * 1.05))
        ux, uy = vx / speed, vy / speed
        return True, ux * launch_speed, uy * launch_speed, "swipe"

    size_ratio = sz_now / max(15.0, sz_old)
    if size_ratio > 1.28 and dt_span <= 0.18:
        target_dx = (frame_w * 0.5 - x_now) * 1.2 + vx * 0.35
        target_dy = (frame_h * 0.42 - y_now) * 1.2 + vy * 0.35
        return True, target_dx, target_dy, "forward"

    return False, 0.0, 0.0, None


# ======================================================================
# VẼ RASENSHURIKEN: LÕI CẦU XOÁY + 4 LƯỠI KIẾM GIÓ FŪMA SHURIKEN
# ======================================================================
def _draw_aqua_movie_sphere_core(roi_h, roi_w, lcx, lcy, core_r, t, theme, charge):
    """
    Vẽ QUẢ CẦU RASENGAN XOÁY KHÍ-NƯỚC CUỘN SÂU VÀO TÍCH ĐIỂM (chuẩn screenshot2-1541560209622640041565.png.webp):
      1. 2 tầng dòng xoáy chakra logarit (mây khí cuộn + sợi tơ chakra mảnh sắc nét)
         liên tục xoay & hút thẳng vào tích điểm sáng rực giữa tâm!
      2. Tích điểm trung tâm trắng chói bọc quầng xanh cyan rực rỡ
      3. Các tia sáng corona 360° mảnh mịn tỏa quanh toàn bộ viền quả cầu
      4. Tốc độ cực nhanh (~1.5 ms/frame) nhờ tra bảng LUT trên lưới 160x160 rồi phóng mượt!
    Trả về (core_bgr_f, core_alpha_f, halo_bgr_f) trong [0, 1].
    """
    vc = VORTEX_CORE
    ts = vc["tex_size"]
    mask_ts = ts - 1  # ts = 256 -> bitwise & 255 cực nhanh!

    # 1. Tra cứu 2 lớp vân xoáy chakra liên tục cuộn xoay và hút vào tâm (v + t*speed)
    ua = (vc["u_a"] - t * 185.0).astype(np.int32) & mask_ts
    va = (vc["v_a"] + t * 140.0).astype(np.int32) & mask_ts

    ub = (vc["u_b"] - t * 115.0).astype(np.int32) & mask_ts
    vb = (vc["v_b"] + t * 88.0).astype(np.int32) & mask_ts

    cloud_a = vc["cloud_tex"][va, ua]
    cloud_b = vc["cloud_tex"][vb, ub]
    vein_a = vc["vein_tex"][va, ua]
    vein_b = vc["vein_tex"][vb, ub]

    # Phối 2 tầng xoáy tạo hiệu ứng dòng khí-nước đan xen dày đặc như ảnh Naruto cầm Rasengan!
    swirl_body = 0.58 * cloud_a + 0.42 * cloud_b
    swirl_filaments = np.clip(0.68 * vein_a + 0.48 * vein_b, 0.0, 1.0)

    c_deep = np.array(theme["core_deep"], dtype=np.float32) / 255.0
    c_aqua = np.array(theme["core_aqua"], dtype=np.float32) / 255.0
    c_crest = np.array(theme["core_crest"], dtype=np.float32) / 255.0
    c_rim = np.array(theme["core_rim"], dtype=np.float32) / 255.0
    c_sing = np.array(theme["core_sing_glow"], dtype=np.float32) / 255.0
    c_hot = np.array(theme["core_hot"], dtype=np.float32) / 255.0
    c_halo = np.array(theme["core_halo"], dtype=np.float32) / 255.0

    # Dải màu 3 bậc chuẩn ảnh mẫu: rãnh xanh sâu -> thân xanh da trời -> đỉnh tơ xoáy trắng xanh băng
    t1 = np.clip(swirl_body * 1.35, 0.0, 1.0)[..., None]
    sphere_rgb = c_deep * (1.0 - t1) + c_aqua * t1

    # Cộng các sợi tơ xoáy khí mảnh dày đặc (tăng rõ độ tương phản sợi xoáy như trong ảnh!)
    fib_w = (swirl_filaments ** 1.15 * 0.72)[..., None]
    sphere_rgb = sphere_rgb * (1.0 - fib_w * 0.35) + c_crest * fib_w

    # Tối nhẹ sát viền ngoài (3D sphere shading) rồi cộng viền sáng mảnh & tích điểm chói rực ở tâm!
    shade_3d = np.clip(1.08 - 0.38 * (vc["dist"] ** 2), 0.55, 1.08)[..., None]
    sphere_rgb = sphere_rgb * shade_3d
    sphere_rgb = (
        sphere_rgb
        + (vc["rim_edge"] * 0.34)[..., None] * c_rim
        + (vc["sing_cyan"] * 0.85)[..., None] * c_sing
        + (vc["sing_pinpoint"] * 1.15)[..., None] * c_hot
    )
    sphere_rgb = np.clip(sphere_rgb, 0.0, 1.0)

    # Độ trong mờ tự nhiên của quả cầu (đặc sáng ở tâm & sợi xoáy, hơi trong mờ nhẹ ở rãnh tối)
    sphere_a = vc["sphere_mask"] * (0.76 + 0.24 * np.clip(swirl_filaments + vc["sing_cyan"], 0.0, 1.0))
    sphere_a = np.clip(sphere_a * min(1.0, 0.40 + 0.60 * charge), 0.0, 0.96)

    # 2. Tia hào quang corona 360° mảnh mịn tỏa xung quanh viền cầu (xoay & rung nhẹ như ảnh mẫu!)
    ang_idx = ((vc["theta_unit"] + t * 0.22) * vc["ang_bins"]).astype(np.int32) % vc["ang_bins"]
    ray_val = vc["ray_1d"][ang_idx]
    corona_intensity = vc["corona_rad"] * (0.35 + 0.65 * ray_val) * (0.68 * charge)
    halo_patch = (
        (vc["outer_glow"] * 0.52 * charge)[..., None] * c_halo
        + corona_intensity[..., None] * c_rim
    )
    halo_patch = np.clip(halo_patch, 0.0, 1.0)

    # 3. Đặt patch (grid_size x grid_size) vào đúng vị trí (lcx, lcy) với bán kính cr trên ROI
    cr = max(10, int(core_r))
    half_px = max(12, int(round(cr * vc["extent"])))
    full_px = half_px * 2 + 1

    rgb_resized = cv2.resize(sphere_rgb, (full_px, full_px), interpolation=cv2.INTER_LINEAR)
    a_resized = cv2.resize(sphere_a, (full_px, full_px), interpolation=cv2.INTER_LINEAR)
    halo_resized = cv2.resize(halo_patch, (full_px, full_px), interpolation=cv2.INTER_LINEAR)

    core_bgr = np.zeros((roi_h, roi_w, 3), dtype=np.float32)
    core_alpha = np.zeros((roi_h, roi_w), dtype=np.float32)
    halo_bgr = np.zeros((roi_h, roi_w, 3), dtype=np.float32)

    # Cắt ghép an toàn vào ROI khi quả cầu ở sát mép khung hình
    dx1 = lcx - half_px
    dy1 = lcy - half_px
    dx2 = dx1 + full_px
    dy2 = dy1 + full_px

    rx1 = max(0, dx1)
    ry1 = max(0, dy1)
    rx2 = min(roi_w, dx2)
    ry2 = min(roi_h, dy2)

    if rx2 > rx1 and ry2 > ry1:
        sx1 = rx1 - dx1
        sy1 = ry1 - dy1
        sx2 = sx1 + (rx2 - rx1)
        sy2 = sy1 + (ry2 - ry1)
        core_bgr[ry1:ry2, rx1:rx2] = rgb_resized[sy1:sy2, sx1:sx2]
        core_alpha[ry1:ry2, rx1:rx2] = a_resized[sy1:sy2, sx1:sx2]
        halo_bgr[ry1:ry2, rx1:rx2] = halo_resized[sy1:sy2, sx1:sx2]

    return core_bgr, core_alpha, halo_bgr


# ======================================================================
# 4 LƯỠI CHÉM GIÓ CHUẨN ANIME - RENDER TRƯỜNG CỰC (POLAR FIELD) TRÊN MẶT ĐĨA 3D
# ======================================================================
# Đặc trưng lưỡi gió Rasenshuriken trong Naruto Shippuden (Ep 88 vs Kakuzu, Ep 163 vs Pain):
#   - Vòng sáng trắng bao quanh lõi Rasengan, nơi 4 lưỡi gió bám vào
#   - 4 lưỡi Fūma Shuriken cong vút về sau, MÉP CHÉM TRƯỚC SẮC TRẮNG CHÓI,
#     thân lưỡi phát sáng rồi tan dần thành vệt gió nhòe phía sau (motion blur do xoay siêu tốc)
#   - Thân lưỡi gồm vô số sợi gió mảnh chạy dọc theo chiều xoay (hàng nghìn lưỡi gió vi mô)
#   - Đĩa gió mờ ảo xoay quanh và các vệt gió áp suất cắt ngang bên ngoài mũi lưỡi
BLADE_R_IN = 0.96      # Bám sát ngay ngoài quả cầu lõi, liền khối không hở khe tối
BLADE_R_TIP = 7.35     # Sải lưỡi gió cực đại, vuốt nhọn sắc lẹm ở đầu mũi
BLADE_SWEEP = 1.58     # Độ uốn cong ~90° chuẩn dáng lưỡi liềm Fūma Shuriken anime


def _smoothstep(e0, e1, x):
    k = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return k * k * (3.0 - 2.0 * k)


def _render_wind_blades_polar(sh, sw, slcx, slcy, s_bscale, pitch_rad, roll_rad, spin, t, theme, blade_ease):
    """
    Dựng 4 lưỡi chém gió Fūma Shuriken chuẩn anime trên tọa độ cực mặt đĩa 3D:
      - Gốc 4 cánh ôm liền thành vòng xoáy cổ cánh sáng rực quanh quả cầu lõi
      - Thân cánh phồng rộng uy lực rồi khép nhọn dần về 0 tại đầu mũi (mũi kiếm lưỡi liềm sắc bén, không bị cụt)
      - Chống răng cưa vuông góc thật theo tiếp tuyến xoắn ốc (slope_fac) suốt tới tận đầu mũi ngang
      - Vô số sợi gió vi mô uốn cong song song theo chiều lượn của lưỡi kiếm + bụi kim gió lấp lánh
    Trả về (wind_rgb [0..1] HxWx3, soft_alpha HxW).
    """
    vc = VORTEX_CORE
    m = vc["tex_size"] - 1
    two_pi = np.float32(2.0 * math.pi)
    sector = np.float32(math.pi / 2.0)

    R_IN = np.float32(BLADE_R_IN)
    R_TIP = np.float32(BLADE_R_TIP)
    SWEEP = np.float32(BLADE_SWEEP)
    SPAN = R_TIP - R_IN
    sb = max(2.0, float(s_bscale))

    # 1. Ánh xạ ngược pixel -> tọa độ cực (r, theta) trên mặt phẳng đĩa nghiêng 3D
    jj = np.arange(sw, dtype=np.float32) - np.float32(slcx)
    ii = np.arange(sh, dtype=np.float32) - np.float32(slcy)
    X, Y = np.meshgrid(jj, ii)
    cr, sr = np.float32(math.cos(roll_rad)), np.float32(math.sin(roll_rad))
    cosp = np.float32(max(0.22, math.cos(pitch_rad)))
    dxn = (X * cr + Y * sr) / np.float32(sb)
    dyn = (-X * sr + Y * cr) / np.float32(sb * cosp)
    r = np.sqrt(dxn * dxn + dyn * dyn)
    theta = np.arctan2(dyn, dxn)

    rel = theta - np.float32(spin)

    # 2. Đường cong mép chém trước & khoảng cách vuông góc thật tới tiếp tuyến xoắn ốc
    u = np.clip((r - R_IN) / SPAN, 0.0, 1.05)
    u_c = np.minimum(u, 1.0)
    sqrt_u = np.sqrt(u)
    lead = SWEEP * (u * sqrt_u)

    r_safe = np.maximum(r, 1.0)
    dlead_dr = (1.5 * SWEEP / SPAN) * sqrt_u
    slope_fac = np.sqrt(1.0 + (r_safe * dlead_dr) ** 2)

    d = np.mod(rel - lead, sector)
    d_ahead = sector - d

    one_m_u = np.clip(1.0 - u, 0.0, 1.0)
    belly = 0.82 + 0.52 * (4.0 * u_c * (1.0 - u_c))
    w_ang = (1.42 * one_m_u * np.sqrt(one_m_u) * belly + 0.012).astype(np.float32)

    in_r = _smoothstep(R_IN - 0.14, R_IN + 0.22, r) * (1.0 - _smoothstep(0.975, 1.03, u))
    q = d / w_ang
    q_aa = np.maximum(0.16, (1.45 / sb) * slope_fac / (r_safe * w_ang))
    inside_blade = _smoothstep(1.0 + q_aa, 1.0 - q_aa, q) * in_r

    # 3. Sợi gió vi mô chạy song song theo đường cong lưỡi kiếm
    stream_coord = np.mod(rel - lead * 0.82, two_pi) / two_pi
    flow = np.float32(t * 78.0)
    col1 = (stream_coord * 256.0 + flow).astype(np.int32) & m
    row1 = (r * 32.0 - t * 24.0).astype(np.int32) & m
    col2 = (stream_coord * 512.0 + flow * 1.55 + 91.0).astype(np.int32) & m
    row2 = (r * 19.0 + 47.0).astype(np.int32) & m
    fibers = 0.60 * vc["vein_tex"][row1, col1] + 0.48 * vc["vein_tex"][row2, col2]
    cloud = vc["cloud_tex"][(r * 12.0 + 29.0).astype(np.int32) & m, col1]

    # 4. Khoảng cách vuông góc chống răng cưa Nyquist dọc theo toàn bộ lưỡi cong
    ew = np.float32(max(0.13, 1.55 / sb))
    pw = np.float32(max(0.11, 1.25 / sb))
    tw = np.float32(max(0.15, 1.55 / sb))
    ww = np.float32(max(0.16, 1.65 / sb))

    perp_d = (d * r_safe) / slope_fac
    perp_ahead = (d_ahead * r_safe) / slope_fac

    lead_razor = (1.0 / (1.0 + (perp_d / ew) ** 2)) * in_r * _smoothstep(1.04, 0.86, u)
    pre_sheen = (1.0 / (1.0 + (perp_ahead / pw) ** 2)) * in_r * (1.0 - 0.35 * u_c)

    trail_perp = (np.abs(d - w_ang) * r_safe) / slope_fac
    trail_rim = (1.0 / (1.0 + (trail_perp / tw) ** 2)) * in_r * _smoothstep(0.08, 0.25, u_c) * 0.56

    spine = (1.0 / (1.0 + 5.5 * (q - 0.18) ** 2)) * inside_blade
    blade_silk = inside_blade * (0.46 + 0.54 * cloud) * (1.0 - 0.28 * q) + inside_blade * fibers * 0.68

    over_q = np.maximum(0.0, d - w_ang)
    wake = (0.45 * cloud + 0.65 * fibers) * (1.0 / (1.0 + (over_q / 0.42) ** 2)) * in_r * (1.0 - 0.35 * u_c)

    u_whip = np.clip((r - (R_TIP - 0.45)) / 1.30, 0.0, 1.0)
    whip_mask = _smoothstep(0.0, 0.22, u_whip) * (1.0 - _smoothstep(0.58, 1.0, u_whip))
    whip_ang = np.mod(rel - (SWEEP + 0.45 * u_whip), sector)
    whip_perp = (whip_ang * r_safe) / np.float32(2.6)
    tip_whip = (1.0 / (1.0 + (whip_perp / ww) ** 2)) * whip_mask * 0.72

    # 5. Vòng xoáy cổ cánh sáng rực ôm sát quanh quả cầu xanh
    hub_wave = 0.80 + 0.20 * np.sin(theta * 4.0 - t * 28.0)
    hub_ring = (1.0 / (1.0 + ((r - 1.18) / 0.13) ** 2)) * hub_wave * 1.12
    hub_aura = (1.0 / (1.0 + ((r - 1.35) / 0.55) ** 2)) * 0.48

    # 6. Gợn sóng áp suất gió xoay mượt ngoài không trung (triệt tiêu mượt về 0 trước r=8.55)
    outer_win = 1.0 - _smoothstep(8.05, 8.55, r)
    outer_ripples = np.zeros_like(r)
    for R0, wid, k_w, om in ((5.75, 0.22, 2.0, -10.0), (7.50, 0.21, 3.0, 12.0), (8.15, 0.19, 2.0, -8.5)):
        band = 1.0 / (1.0 + ((r - R0) / wid) ** 2)
        seg = _smoothstep(0.52, 0.96, 0.5 + 0.5 * np.sin(k_w * theta + t * om + R0 * 1.3))
        outer_ripples += band * seg
    outer_ripples *= outer_win

    # 7. Bụi kim gió lấp lánh vi mô bên trong thân lưỡi
    col_g = (stream_coord * 512.0 + t * 190.0).astype(np.int32) & m
    glint_raw = vc["vein_tex"][(r * 48.0).astype(np.int32) & m, col_g]
    sparkles = (glint_raw * glint_raw * glint_raw) * inside_blade * 1.25

    # 8. Phối màu trắng tinh khiết + xanh băng ngọc ảo diệu
    shimmer = np.float32(blade_ease * (0.94 + 0.06 * math.sin(t * 29.0)))

    c_white = np.array(theme["blade_edge"], dtype=np.float32) / 255.0
    c_glow = np.array(theme["blade_glow"], dtype=np.float32) / 255.0
    c_ice = np.array(theme["core_crest"], dtype=np.float32) / 255.0
    c_aqua = np.array(theme["core_halo"], dtype=np.float32) / 255.0

    i_pure_white = (lead_razor * 1.12 + spine * 0.62 + sparkles + hub_ring * 0.95 + tip_whip * 0.80 + pre_sheen * 0.36) * shimmer
    i_pure_white = cv2.GaussianBlur(i_pure_white.astype(np.float32), (3, 3), 0)
    i_silky_blade = (blade_silk * 0.82 + trail_rim * 0.72) * shimmer
    i_icy_aqua = ((wake * 0.48 + hub_aura + inside_blade * 0.24) * outer_win + outer_ripples * 0.34) * shimmer

    core_proximity = (1.0 / (1.0 + ((r - 1.15) / 1.35) ** 2))[..., None]
    blade_col = c_glow * (1.0 - 0.42 * core_proximity) + c_ice * (0.42 * core_proximity)
    wake_col = c_ice * 0.65 + c_aqua * 0.35

    rgb = (
        i_pure_white[..., None] * c_white
        + i_silky_blade[..., None] * blade_col
        + i_icy_aqua[..., None] * wake_col
    ).astype(np.float32)

    k_bl = max(5, (int(sb * 0.85) | 1))
    k_bl = min(k_bl, 27)
    rgb = rgb + cv2.GaussianBlur(rgb, (k_bl, k_bl), 0) * 0.62
    rgb = 1.0 - np.exp(-rgb * 1.35)

    soft_a = np.clip(i_pure_white * 0.46 + i_silky_blade * 0.38 + i_icy_aqua * 0.16, 0.0, 0.64).astype(np.float32)
    return rgb.astype(np.float32), soft_a



def draw_rasenshuriken(
    frame,
    center,
    core_base_radius,
    charge,
    t,
    theme,
    pitch_deg=44.0,
    roll_rad=0.0,
    spin_mult=1.0,
):
    """
    Vẽ Fūton: Rasenshuriken chuẩn theo naruto-uzumaki-naruto.gif:
      - Quả cầu Rasengan ở tâm màu XANH NGỌC SÁNG RỰC (electric aqua-cyan) đầy nổi bật
      - 4 LƯỠI KIẾM GIÓ CỰC ĐẠI (~7.2x bán kính cầu) mang hiệu ứng MỜ ẢO, bán trong suốt
        (nhìn xuyên nhẹ nền, phát sáng khí gió trắng-ngọc mượt mà)
      - Gợn sóng không khí & sợi gió mảnh quất dài quanh không gian
    """
    if charge <= 0.02:
        return

    h, w = frame.shape[:2]
    cx, cy = int(center[0]), int(center[1])

    pulse = 1.0 + 0.035 * math.sin(t * 23.0) + 0.015 * math.sin(t * 45.0)

    # Giai đoạn 1 (0 -> 0.36): Tụ quả cầu Rasengan xanh ngọc to rõ nổi bật
    core_growth = min(1.0, charge / 0.36)
    core_r = max(10.0, core_base_radius * 1.28 * (0.30 + 0.70 * core_growth) * pulse)

    # Giai đoạn 2 (0.22 -> 0.80): 4 lưỡi kiếm gió khổng lồ mờ ảo bung rộng ra (~7.2x base -> cực to!)
    blade_growth = max(0.0, min(1.0, (charge - 0.22) / 0.56))
    blade_ease = 1.0 - (1.0 - blade_growth) ** 3
    blade_scale = core_base_radius * (0.38 + 0.72 * blade_ease) * pulse

    max_extent = max(core_r * 2.5, blade_scale * 8.55)
    pad = int(max_extent * 1.04) + 14

    x1 = max(0, cx - pad)
    y1 = max(0, cy - pad)
    x2 = min(w, cx + pad)
    y2 = min(h, cy + pad)

    roi_w = x2 - x1
    roi_h = y2 - y1
    if roi_w <= 8 or roi_h <= 8:
        return

    lcx = cx - x1
    lcy = cy - y1
    pitch_rad = math.radians(pitch_deg)

    spin_speed = (11.5 + 14.5 * blade_ease) * spin_mult
    base_spin = -t * spin_speed

    # ------------------------------------------------------------------
    # 4 LƯỠI CHÉM GIÓ CHUẨN ANIME (render trường cực ở 0.38x rồi phóng mượt lên ROI)
    # ------------------------------------------------------------------
    s = 0.38
    sw = max(16, int(roi_w * s))
    sh = max(16, int(roi_h * s))
    slcx = int(lcx * s)
    slcy = int(lcy * s)
    s_bscale = max(2.0, blade_scale * s)

    c_glow = np.array(theme["blade_glow"], dtype=np.float32) / 255.0

    if blade_growth > 0.02:
        wind_small, soft_a_small = _render_wind_blades_polar(
            sh, sw, slcx, slcy, s_bscale, pitch_rad, roll_rad, base_spin, t, theme, blade_ease
        )
        wind_total = cv2.resize(wind_small, (roi_w, roi_h), interpolation=cv2.INTER_LINEAR)
        soft_a = cv2.resize(soft_a_small, (roi_w, roi_h), interpolation=cv2.INTER_LINEAR)[..., None]
    else:
        wind_total = np.zeros((roi_h, roi_w, 3), dtype=np.float32)
        soft_a = np.zeros((roi_h, roi_w, 1), dtype=np.float32)

    # ------------------------------------------------------------------
    # LỚP 3: QUẢ CẦU RASENGAN XANH NGỌC SÁNG RỰC Ở CHÍNH GIỮA (FULL-RES!)
    # ------------------------------------------------------------------
    core_bgr_f, core_alpha_f, halo_bgr_f = _draw_aqua_movie_sphere_core(
        roi_h, roi_w, lcx, lcy, core_r, t, theme, charge
    )

    # ------------------------------------------------------------------
    # PHA TRỘN MỜ ẢO + QUẦNG SÁNG XANH NGỌC + LÕI CẦU XANH NGỌC SÁNG RỰC
    # ------------------------------------------------------------------
    roi_f = frame[y1:y2, x1:x2].astype(np.float32) / 255.0
    out = 1.0 - (1.0 - roi_f) * (1.0 - wind_total)
    out = out * (1.0 - soft_a) + np.clip(wind_total * 1.15 + c_glow * 0.10, 0.0, 1.0) * soft_a
    out = 1.0 - (1.0 - out) * (1.0 - np.clip(halo_bgr_f, 0.0, 0.88))

    a_core = np.clip(core_alpha_f, 0.0, 0.97)[..., None]
    out = out * (1.0 - a_core) + core_bgr_f * a_core

    bloom = (core_alpha_f ** 2 * 0.20)[..., None] * (np.array(theme["core_rim"], dtype=np.float32) / 255.0)
    out = np.clip(out + bloom, 0.0, 1.0)

    frame[y1:y2, x1:x2] = (out * 255.0).astype(np.uint8)


# ======================================================================
# HIỆU ỨNG NÉM BAY (THROW) & VỤ NỔ KHỔNG LỒ (EXPLOSION)
# ======================================================================
def draw_throw_projectile(frame, proj, t):
    """
    Vẽ Rasenshuriken đang bay xé gió (giống F10 -> F15 -> F17 trong naruto-uzumaki-naruto.gif):
      - Vệt đuôi gió mờ ảo hình nón + vòng sóng âm + sợi gió xé không khí
      - Đĩa Rasenshuriken ép nghiêng sắc lẹm với quả cầu xanh ngọc rực sáng ở tâm
    """
    theme = THEMES[proj["theme_id"]]
    trail = proj["trail"]
    h, w = frame.shape[:2]

    if len(trail) >= 2:
        trail_mask_out = np.zeros((h, w), dtype=np.uint8)
        trail_mask_in = np.zeros((h, w), dtype=np.uint8)
        pts_arr = np.asarray(trail, dtype=np.float64)
        n = len(pts_arr)

        left_out, right_out = [], []
        left_in, right_in = [], []
        for i in range(n):
            frac = i / float(n - 1)
            if i == 0:
                tx, ty = pts_arr[1] - pts_arr[0]
            elif i == n - 1:
                tx, ty = pts_arr[-1] - pts_arr[-2]
            else:
                tx, ty = pts_arr[i + 1] - pts_arr[i - 1]
            tlen = max(1e-3, math.hypot(tx, ty))
            nx, ny = -ty / tlen, tx / tlen

            w_out = proj["core_r"] * (0.14 + 2.35 * (frac ** 1.25))
            w_in = proj["core_r"] * (0.04 + 0.72 * (frac ** 1.40))
            px, py = pts_arr[i]
            left_out.append([px + nx * w_out, py + ny * w_out])
            right_out.append([px - nx * w_out, py - ny * w_out])
            left_in.append([px + nx * w_in, py + ny * w_in])
            right_in.append([px - nx * w_in, py - ny * w_in])

        cv2.fillPoly(trail_mask_out, [np.array(left_out + right_out[::-1], dtype=np.int32)], 150, cv2.LINE_AA)
        cv2.fillPoly(trail_mask_in, [np.array(left_in + right_in[::-1], dtype=np.int32)], 210, cv2.LINE_AA)

        vx, vy = proj["vx"], proj["vy"]
        flight_ang_deg = math.degrees(math.atan2(vy, vx)) + 90.0
        for frac_idx in (0.40, 0.75):
            idx_pt = min(n - 1, max(0, int(frac_idx * (n - 1))))
            px, py = int(trail[idx_pt][0]), int(trail[idx_pt][1])
            rr = int(proj["core_r"] * (2.8 + 1.9 * (1.0 - frac_idx)))
            cv2.ellipse(
                trail_mask_in,
                (px, py),
                (max(4, rr), max(3, int(rr * 0.26))),
                flight_ang_deg,
                0,
                360,
                int(175 * frac_idx),
                2,
                cv2.LINE_AA,
            )

        out_f = _fast_blur(trail_mask_out, 29, scale=0.35).astype(np.float32) / 255.0
        in_f = _fast_blur(trail_mask_in, 11, scale=0.5).astype(np.float32) / 255.0

        f_f = frame.astype(np.float32) / 255.0
        c_aqua = np.array(theme["core_halo"], dtype=np.float32) / 255.0
        c_wh = np.array(theme["blade_edge"], dtype=np.float32) / 255.0

        trail_glow = np.clip((out_f * 0.52)[..., None] * c_aqua + (in_f * 0.68)[..., None] * c_wh, 0.0, 0.92)
        res = 1.0 - (1.0 - f_f) * (1.0 - trail_glow)
        frame[:] = (np.clip(res, 0.0, 1.0) * 255.0).astype(np.uint8)

    draw_rasenshuriken(
        frame,
        (proj["x"], proj["y"]),
        proj["core_r"],
        charge=1.0,
        t=t,
        theme=theme,
        pitch_deg=proj["pitch_deg"],
        roll_rad=proj["roll_rad"],
        spin_mult=1.9,
    )


def draw_rasenshuriken_explosion(frame, exp, t):
    """
    Vẽ VỤ NỔ RASENSHURIKEN KHỔNG LỒ màu xanh ngọc - trắng chói:
      - Chớp sáng va chạm + các sợi gió xé tỏa toàn màn hình (như F17/F19 của GIF!)
      - Quả cầu bão gió xanh ngọc khổng lồ với 14 vòng lưỡi gió đan chéo 3D + Mach shockwave
    """
    p = exp["progress"]
    if p <= 0.0 or p >= 1.0:
        return

    h, w = frame.shape[:2]
    cx, cy = int(exp["x"]), int(exp["y"])
    theme = THEMES[exp["theme_id"]]
    base_r = exp["base_r"]
    rng = random.Random(exp["seed"])

    expand_ease = 1.0 - (1.0 - min(1.0, p * 1.18)) ** 3.2
    max_dome_r = max(base_r * 9.0, min(w, h) * 0.48)
    dome_r = max(14, int(base_r * 1.4 + max_dome_r * expand_ease))

    if p < 0.12:
        vis = p / 0.12
    elif p < 0.62:
        vis = 1.0
    else:
        vis = max(0.0, 1.0 - (p - 0.62) / 0.38) ** 1.35

    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    sharp = np.zeros((h, w, 3), dtype=np.uint8)

    cv2.circle(canvas, (cx, cy), int(dome_r * 1.38), _scale_color(theme["exp_outer"], 0.54 * vis), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), dome_r, _scale_color(theme["exp_mid"], 0.66 * vis), -1, cv2.LINE_AA)
    inner_core_r = max(4, int(dome_r * (0.48 * (1.0 - 0.45 * p))))
    cv2.circle(canvas, (cx, cy), inner_core_r, _scale_color(theme["core_hot"], 0.96 * vis), -1, cv2.LINE_AA)

    # Đĩa sóng xung kích ngang (Horizontal Mach Disc)
    shock_rx = int(dome_r * (1.40 + 0.55 * p))
    shock_ry = max(6, int(shock_rx * 0.24))
    cv2.ellipse(
        canvas,
        (cx, cy),
        (shock_rx, shock_ry),
        0,
        0,
        360,
        _scale_color(theme["exp_mid"], 0.72 * vis),
        max(3, int(dome_r * 0.065)),
        cv2.LINE_AA,
    )
    cv2.ellipse(
        sharp,
        (cx, cy),
        (shock_rx, shock_ry),
        0,
        0,
        360,
        _scale_color(theme["blade_edge"], 0.92 * vis),
        max(2, int(dome_r * 0.020)),
        cv2.LINE_AA,
    )

    # 14 vòng lưỡi gió chém đan chéo 3D bên trong vòm bão
    for k in range(14):
        r_ratio = 0.42 + 0.56 * ((k % 5) / 4.0)
        rx = max(6, int(dome_r * r_ratio))
        ry = max(4, int(rx * (0.18 + 0.58 * abs(math.sin(t * 5.2 + k * 0.85)))))
        tilt = (k * 23 + t * (190 + (k % 3) * 85) * (1 if k % 2 == 0 else -1)) % 360
        sa = int((t * (260 + k * 45)) % 360)
        col = theme["blade_edge"] if k % 2 == 0 else theme["core_aqua"]
        cv2.ellipse(
            sharp,
            (cx, cy),
            (rx, ry),
            tilt,
            sa,
            sa + 245,
            _scale_color(col, (0.80 if k % 2 == 0 else 0.58) * vis),
            max(1, int(dome_r * 0.011)),
            cv2.LINE_AA,
        )

    cv2.circle(
        sharp,
        (cx, cy),
        dome_r,
        _scale_color(theme["core_rim"], 0.94 * vis),
        max(3, int(dome_r * 0.028)),
        cv2.LINE_AA,
    )

    # Các sợi tia gió sắc bén xé tỏa toàn màn hình (lấy cảm hứng từ F17/F19 trong GIF!)
    for i in range(30):
        ang = rng.uniform(0.0, 2.0 * math.pi) + (0.22 * p if i % 2 == 0 else -0.22 * p)
        r_in = dome_r * rng.uniform(0.35, 0.88)
        r_out = dome_r * (rng.uniform(1.15, 1.85) + 0.30 * p)
        p1 = (int(cx + r_in * math.cos(ang)), int(cy + r_in * math.sin(ang)))
        p2 = (int(cx + r_out * math.cos(ang)), int(cy + r_out * math.sin(ang)))
        col = theme["blade_edge"] if i % 3 == 0 else theme["core_aqua"]
        cv2.line(sharp, p1, p2, _scale_color(col, 0.78 * vis), max(1, 2 if i % 3 == 0 else 1), cv2.LINE_AA)

    for i in range(38):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        spd = rng.uniform(0.85, 1.90)
        dist = dome_r * (0.65 + spd * p * 0.88)
        px = int(cx + dist * math.cos(ang))
        py = int(cy + dist * math.sin(ang))
        if 0 <= px < w and 0 <= py < h:
            pr = max(1, int(rng.uniform(2, 5) * vis))
            cv2.circle(sharp, (px, py), pr, _scale_color(theme["blade_edge"], 0.90 * vis), -1, cv2.LINE_AA)

    glow_bg = _fast_blur(canvas, max(35, int(dome_r * 0.35)), scale=0.25)
    sharp_glow = _fast_blur(sharp, 13, scale=0.5)
    total_exp = cv2.add(glow_bg, cv2.addWeighted(sharp, 0.92, sharp_glow, 0.72, 0))

    f_f = frame.astype(np.float32) / 255.0
    e_f = total_exp.astype(np.float32) / 255.0
    blended = 1.0 - (1.0 - f_f) * (1.0 - e_f)
    blended = blended + (e_f ** 2.2) * 0.32

    if p < 0.18:
        flash = math.sin((p / 0.18) * math.pi) * 0.56
        flash_col = np.array(theme["core_rim"], dtype=np.float32) / 255.0
        blended = blended + flash * flash_col

    frame[:] = (np.clip(blended, 0.0, 1.0) * 255.0).astype(np.uint8)


def draw_hand_skeleton(frame, hand_lms, w, h, finger_open=None, is_open=False, offset=(0, 0)):
    """
    Vẽ đầy đủ 21 điểm hand landmarks & khung xương bàn tay rõ nét (nổi bật trên cả nền sáng và hiệu ứng):
      - Đốt xương viền tối 4px + lõi 2px (xanh ngọc sáng khi đủ ngón mở, bạc xám khi chưa mở).
      - Cổ tay (0): điểm vàng-cyan.
      - Đầu ngón (4, 8, 12, 16, 20): xanh lá sáng khi ngón đó mở duỗi, cam san hô khi đang cụp.
      - Khớp giữa: trắng cyan khi ngón mở, xám dịu khi ngón cụp.
    """
    ox, oy = int(offset[0]), int(offset[1])
    pts = [(int(lm.x * w) + ox, int(lm.y * h) + oy) for lm in hand_lms]
    if finger_open is None:
        finger_open = [is_open] * 5

    bone_color = (255, 235, 95) if is_open else (200, 205, 210)
    for a, b in HAND_CONNECTIONS:
        cv2.line(frame, pts[a], pts[b], (25, 25, 25), 4, cv2.LINE_AA)
        cv2.line(frame, pts[a], pts[b], bone_color, 2, cv2.LINE_AA)

    tips = {4, 8, 12, 16, 20}
    for idx, (px, py) in enumerate(pts):
        if idx == 0:
            cv2.circle(frame, (px, py), 6, (25, 25, 25), -1, cv2.LINE_AA)
            cv2.circle(frame, (px, py), 4, (110, 230, 255), -1, cv2.LINE_AA)
        else:
            f_idx = (idx - 1) // 4
            f_ext = finger_open[f_idx] if 0 <= f_idx < 5 else False
            if idx in tips:
                color = (130, 255, 90) if f_ext else (75, 110, 245)
                cv2.circle(frame, (px, py), 6, (25, 25, 25), -1, cv2.LINE_AA)
                cv2.circle(frame, (px, py), 4, color, -1, cv2.LINE_AA)
            else:
                color = (255, 248, 210) if f_ext else (175, 180, 190)
                cv2.circle(frame, (px, py), 5, (25, 25, 25), -1, cv2.LINE_AA)
                cv2.circle(frame, (px, py), 3, color, -1, cv2.LINE_AA)


# ======================================================================
# CHƯƠNG TRÌNH CHÍNH
# ======================================================================
def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, "hand_landmarker.task")

    model_url = (
        "https://storage.googleapis.com/mediapipe-models/"
        "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    )
    if not os.path.exists(model_path):
        print("Chưa có file model 'hand_landmarker.task', đang tự động tải từ Google MediaPipe (~7.5 MB)...")
        tmp_path = model_path + ".part"
        try:
            urllib.request.urlretrieve(model_url, tmp_path)
            os.replace(tmp_path, model_path)
            print(f"Đã tải xong model: {model_path}")
        except Exception as exc:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            print(f"Không thể tự động tải model ({exc}).")
            print(f"Vui lòng tải thủ công tại:\n  {model_url}\nvà đặt cùng thư mục với file này.")
            return

    BaseOptions = mp.tasks.BaseOptions
    HandLandmarker = mp.tasks.vision.HandLandmarker
    HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
    VisionRunningMode = mp.tasks.vision.RunningMode

    options = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=model_path),
        running_mode=VisionRunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.65,
        min_hand_presence_confidence=0.65,
        min_tracking_confidence=0.65,
    )

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Không thể mở webcam. Hãy kiểm tra quyền truy cập camera.")
        return

    audio = RasenshurikenAudio()
    audio.start()

    hand_states = {
        "Left": {
            "charge": 0.0,
            "center": (0, 0),
            "core_r": 34.0,
            "roll": 0.0,
            "history": deque(maxlen=8),
            "throw_cooldown": 0.0,
        },
        "Right": {
            "charge": 0.0,
            "center": (0, 0),
            "core_r": 34.0,
            "roll": 0.0,
            "history": deque(maxlen=8),
            "throw_cooldown": 0.0,
        },
    }

    projectiles = []
    explosions = []

    current_theme_id = 1
    pitch_deg = 44.0
    show_skeleton = True
    start_time = time.time()
    prev_time = start_time
    last_timestamp_ms = 0

    def spawn_throw(cx, cy, core_r, vx, vy, theme_id, mode="swipe"):
        flight_ang = math.atan2(vy, vx)
        proj_roll = max(-0.55, min(0.55, math.sin(flight_ang) * 0.45))
        projectiles.append(
            {
                "x": float(cx),
                "y": float(cy),
                "vx": float(vx),
                "vy": float(vy),
                "core_r": float(core_r * 1.05),
                "pitch_deg": 68.0 if mode == "swipe" else 56.0,
                "roll_rad": proj_roll,
                "mode": mode,
                "age": 0.0,
                "max_flight": 0.58 if mode == "swipe" else 0.44,
                "trail": deque([(float(cx), float(cy))], maxlen=14),
                "theme_id": theme_id,
            }
        )

    def spawn_explosion(x, y, base_r, theme_id):
        explosions.append(
            {
                "x": float(x),
                "y": float(y),
                "base_r": float(base_r),
                "progress": 0.01,
                "duration": 1.35,
                "theme_id": theme_id,
                "seed": random.randint(1, 999999),
            }
        )

    print("Đang mở camera... Dơ bàn tay mở lên để tụ Fūton: Rasenshuriken (Lõi xanh ngọc + Cánh gió cực đại mờ ảo)!")
    print("Khi đã tụ đầy: VUNG NHANH BÀN TAY hoặc ĐẨY TAY TỚI TRƯỚC (hoặc nhấn SPACE) để NÉM & PHÁT NỔ!")

    try:
        with HandLandmarker.create_from_options(options) as landmarker:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break

                frame = cv2.flip(frame, 1)
                h, w = frame.shape[:2]

                now = time.time()
                dt = max(1e-3, min(0.1, now - prev_time))
                prev_time = now
                t = now - start_time

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                timestamp_ms = int(now * 1000)
                if timestamp_ms <= last_timestamp_ms:
                    timestamp_ms = last_timestamp_ms + 1
                last_timestamp_ms = timestamp_ms

                results = landmarker.detect_for_video(mp_image, timestamp_ms)

                active_labels = set()
                detected_hands_overlay = []
                if results.hand_landmarks:
                    for idx, hand_lms in enumerate(results.hand_landmarks):
                        label = "Right" if idx == 0 else "Left"
                        if results.handedness and idx < len(results.handedness):
                            cat = results.handedness[idx][0].category_name
                            if cat in hand_states:
                                label = cat

                        st = hand_states[label]
                        is_open, finger_open = evaluate_hand_openness(
                            hand_lms, w, h, currently_active=(st["charge"] > 0.08)
                        )
                        detected_hands_overlay.append((hand_lms, finger_open, is_open))

                        if is_open and now >= st["throw_cooldown"]:
                            active_labels.add(label)
                            cx, cy, hand_size, roll_rad = get_hand_pose(hand_lms, w, h)
                            # Quả cầu lõi xanh ngọc rõ đẹp + 4 lưỡi kiếm gió vươn cực đại 7.22x!
                            target_core_r = max(24.0, min(64.0, hand_size * 0.33))

                            if st["charge"] <= 0.05:
                                st["center"] = (cx, cy)
                                st["core_r"] = target_core_r
                                st["roll"] = roll_rad
                                st["history"].clear()
                            else:
                                smooth = 0.45
                                st["center"] = (
                                    int(st["center"][0] * (1.0 - smooth) + cx * smooth),
                                    int(st["center"][1] * (1.0 - smooth) + cy * smooth),
                                )
                                st["core_r"] = st["core_r"] * (1.0 - smooth) + target_core_r * smooth
                                st["roll"] = st["roll"] * (1.0 - smooth) + roll_rad * smooth

                            st["history"].append((now, float(cx), float(cy), float(hand_size)))
                            st["charge"] = min(1.0, st["charge"] + dt * 1.55)

                            if st["charge"] >= 0.68:
                                should_throw, vx, vy, mode = detect_throw_from_history(
                                    st["history"], w, h
                                )
                                if should_throw:
                                    spawn_throw(
                                        st["center"][0],
                                        st["center"][1],
                                        st["core_r"],
                                        vx,
                                        vy,
                                        current_theme_id,
                                        mode=mode,
                                    )
                                    st["charge"] = 0.0
                                    st["history"].clear()
                                    st["throw_cooldown"] = now + 0.70

                max_charge = 0.0
                for label, st in hand_states.items():
                    if label not in active_labels:
                        st["charge"] = max(0.0, st["charge"] - dt * 3.0)
                        if st["charge"] <= 0.02:
                            st["history"].clear()
                    max_charge = max(max_charge, st["charge"])

                max_flight = 0.0
                next_projectiles = []
                margin = 105
                for proj in projectiles:
                    proj["age"] += dt
                    proj["x"] += proj["vx"] * dt
                    proj["y"] += proj["vy"] * dt
                    if proj["mode"] == "forward":
                        proj["core_r"] *= 1.0 + dt * 1.35
                    else:
                        proj["core_r"] *= 1.0 - dt * 0.20

                    proj["trail"].append((proj["x"], proj["y"]))
                    frac_f = min(1.0, proj["age"] / proj["max_flight"])
                    max_flight = max(max_flight, frac_f)

                    hit_edge = (
                        proj["x"] < margin
                        or proj["x"] > w - margin
                        or proj["y"] < margin
                        or proj["y"] > h - margin
                    )
                    if proj["age"] >= proj["max_flight"] or hit_edge:
                        ex = max(margin, min(w - margin, proj["x"]))
                        ey = max(margin, min(h - margin, proj["y"]))
                        spawn_explosion(ex, ey, max(38.0, proj["core_r"] * 1.25), proj["theme_id"])
                    else:
                        next_projectiles.append(proj)
                projectiles = next_projectiles

                max_exp_intensity = 0.0
                next_explosions = []
                for exp in explosions:
                    exp["progress"] += dt / exp["duration"]
                    if exp["progress"] < 1.0:
                        next_explosions.append(exp)
                        max_exp_intensity = max(max_exp_intensity, 1.0 - exp["progress"])
                explosions = next_explosions

                audio.update(max_charge, max_flight, max_exp_intensity)

                shake_amp = 0
                sx_sh, sy_sh = 0, 0
                if max_exp_intensity > 0.10:
                    shake_amp = int(16 * (max_exp_intensity ** 1.4))
                elif max_charge > 0.85:
                    shake_amp = 2
                if shake_amp > 0:
                    sx_sh = random.randint(-shake_amp, shake_amp)
                    sy_sh = random.randint(-shake_amp, shake_amp)
                    M = np.float32([[1, 0, sx_sh], [0, 1, sy_sh]])
                    frame = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REPLICATE)

                theme = THEMES[current_theme_id]
                for st in hand_states.values():
                    if st["charge"] > 0.02:
                        draw_rasenshuriken(
                            frame,
                            st["center"],
                            st["core_r"],
                            st["charge"],
                            t,
                            theme,
                            pitch_deg=pitch_deg,
                            roll_rad=st["roll"],
                        )

                for proj in projectiles:
                    draw_throw_projectile(frame, proj, t)

                for exp in explosions:
                    draw_rasenshuriken_explosion(frame, exp, t)

                if show_skeleton:
                    for hand_lms, finger_open, is_open in detected_hands_overlay:
                        draw_hand_skeleton(
                            frame, hand_lms, w, h, finger_open, is_open, offset=(sx_sh, sy_sh)
                        )

                fps = 1.0 / dt
                sound_txt = "OFF" if (not HAS_AUDIO or audio.muted) else "ON"
                lm_txt = "ON" if show_skeleton else "OFF"
                hud_top = (
                    f"{theme['name']} [1-4] | Throw: Flick/[SPACE] | Boom [E] | "
                    f"Tilt {pitch_deg:.0f}[W/S] | Landmarks:{lm_txt}[H] | Sound:{sound_txt}[M] | FPS:{fps:.0f}"
                )
                cv2.putText(frame, hud_top, (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (0, 0, 0), 4, cv2.LINE_AA)
                cv2.putText(frame, hud_top, (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 250, 235), 1, cv2.LINE_AA)

                if detected_hands_overlay:
                    max_fingers = max(sum(fo) for _, fo, _ in detected_hands_overlay)
                    any_open = any(io for _, _, io in detected_hands_overlay)
                    f_status = f"Fingers: {max_fingers}/5 ({'OPEN - RASENSHURIKEN ON' if any_open else 'Open 5/5 to summon'})"
                    f_col = (130, 255, 90) if any_open else (180, 210, 255)
                    cv2.putText(frame, f_status, (14, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (0, 0, 0), 4, cv2.LINE_AA)
                    cv2.putText(frame, f_status, (14, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.56, f_col, 2, cv2.LINE_AA)
                    ready_y = 86
                else:
                    ready_y = 58

                if max_charge >= 0.68:
                    ready_txt = "READY TO THROW! Vung tay nhanh hoac nhan [SPACE]"
                    cv2.putText(frame, ready_txt, (14, ready_y), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (0, 0, 0), 4, cv2.LINE_AA)
                    cv2.putText(frame, ready_txt, (14, ready_y), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 245, 160), 2, cv2.LINE_AA)

                cv2.imshow("Futon: Rasenshuriken - Buoi 10", frame)

                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):
                    break
                elif key in (ord("1"), ord("2"), ord("3"), ord("4")):
                    current_theme_id = int(chr(key))
                elif key in (ord("w"), ord("W")):
                    pitch_deg = max(0.0, pitch_deg - 6.0)
                elif key in (ord("s"), ord("S")):
                    pitch_deg = min(76.0, pitch_deg + 6.0)
                elif key == ord(" "):
                    launched = False
                    for st in hand_states.values():
                        if st["charge"] > 0.30:
                            dir_x = 1.0 if st["center"][0] < w * 0.5 else -1.0
                            spawn_throw(
                                st["center"][0],
                                st["center"][1],
                                st["core_r"],
                                dir_x * 1150.0,
                                -180.0,
                                current_theme_id,
                                mode="swipe",
                            )
                            st["charge"] = 0.0
                            st["history"].clear()
                            st["throw_cooldown"] = now + 0.55
                            launched = True
                    if not launched:
                        spawn_throw(
                            w * 0.22, h * 0.60, 38.0, 1180.0, -140.0, current_theme_id, mode="swipe"
                        )
                elif key in (ord("e"), ord("E")):
                    spawn_explosion(w * 0.5, h * 0.48, 44.0, current_theme_id)
                elif key in (ord("m"), ord("M")):
                    audio.toggle_mute()
                elif key in (ord("h"), ord("H")):
                    show_skeleton = not show_skeleton
    finally:
        audio.stop()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
