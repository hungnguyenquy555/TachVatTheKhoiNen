"""Chương trình tách vật thể khỏi nền sử dụng thuật toán GrabCut (OpenCV truyền thống).

Hỗ trợ:
- Đọc/ghi ảnh với đường dẫn Unicode tiếng Việt trên Windows.
- Thu phóng ảnh tự động khi xử lý để tối ưu tốc độ và hiển thị vừa màn hình.
- Tương tác chọn vùng ROI và tinh chỉnh mặt nạ bằng cọ vẽ (GC_INIT_WITH_MASK).
- Hậu xử lý hình thái học (Opening/Closing) và làm mượt biên (Gaussian Feathering).
- Chế độ dòng lệnh (--no-gui) phục vụ kiểm thử và xử lý hàng loạt.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import os
from pathlib import Path
import sys
import time
from typing import Optional

import cv2
import numpy as np


@dataclass
class GrabCutConfig:
    """Cấu hình tham số cho pipeline tách nền GrabCut."""

    iter_rect: int = 5
    iter_mask: int = 3
    max_work_size: int = 1200
    morph_kernel: int = 3
    feather_ksize: int = 5
    bg_color: tuple[int, int, int] = (255, 255, 255)


def read_image_unicode(path: str) -> Optional[np.ndarray]:
    """Đọc ảnh từ đường dẫn có thể chứa ký tự Unicode (tiếng Việt)."""
    if not path or not os.path.isfile(path):
        return None
    try:
        data = np.fromfile(path, dtype=np.uint8)
        if data.size == 0:
            return None
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except OSError:
        return None


def save_image_unicode(path: str, image: np.ndarray) -> bool:
    """Lưu ảnh ra đường dẫn Unicode bằng cv2.imencode và ghi trực tiếp."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ext = out_path.suffix.lower() or ".png"
    try:
        ok, buf = cv2.imencode(ext, image)
        if not ok:
            return False
        buf.tofile(str(out_path))
        return True
    except OSError:
        return False


def parse_color_bgr(color_str: str) -> tuple[int, int, int]:
    """Chuyển chuỗi 'B,G,R' hoặc '#RRGGBB' sang bộ màu (B, G, R)."""
    text = color_str.strip()
    if text.startswith("#") and len(text) == 7:
        r = int(text[1:3], 16)
        g = int(text[3:5], 16)
        b = int(text[5:7], 16)
        return (b, g, r)
    parts = [int(p.strip()) for p in text.split(",")]
    if len(parts) != 3 or any(p < 0 or p > 255 for p in parts):
        raise ValueError("Màu nền phải có dạng 'B,G,R' (0-255) hoặc '#RRGGBB'.")
    return (parts[0], parts[1], parts[2])


def parse_rect_str(rect_str: str) -> tuple[int, int, int, int]:
    """Phân tích chuỗi 'x,y,w,h' thành tuple 4 số nguyên."""
    parts = [int(p.strip()) for p in rect_str.split(",")]
    if len(parts) != 4:
        raise ValueError("Tham số --rect phải có đúng 4 giá trị: x,y,w,h")
    x, y, w, h = parts
    if w <= 0 or h <= 0:
        raise ValueError("Chiều rộng và chiều cao của ROI phải lớn hơn 0.")
    return (x, y, w, h)


def resolve_input_path(cli_input: Optional[str], no_gui: bool) -> str:
    """Xác định đường dẫn ảnh đầu vào từ CLI, mặc định input.jpg hoặc hộp thoại."""
    if cli_input:
        return cli_input

    default_path = "input.jpg"
    if os.path.isfile(default_path):
        return default_path

    if no_gui:
        print("LỖI: Không tìm thấy ảnh đầu vào (hãy truyền --input hoặc đặt input.jpg).")
        sys.exit(1)

    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        selected = filedialog.askopenfilename(
            title="Chọn ảnh cần tách nền",
            filetypes=[
                ("Tệp ảnh", "*.jpg *.jpeg *.png *.bmp *.webp *.tiff"),
                ("Tất cả tệp", "*.*"),
            ],
        )
        root.destroy()
        if not selected:
            print("Đã hủy chọn ảnh.")
            sys.exit(0)
        return selected
    except Exception as exc:  # pragma: no cover - chỉ xảy ra khi thiếu Tk
        print(f"LỖI: Không thể mở hộp thoại chọn ảnh ({exc}). Hãy truyền --input.")
        sys.exit(1)


def resize_to_max_dim(img: np.ndarray, max_dim: int) -> tuple[np.ndarray, float]:
    """Thu phóng ảnh giữ nguyên tỷ lệ nếu cạnh dài nhất vượt quá max_dim."""
    h, w = img.shape[:2]
    longest = max(h, w)
    if max_dim <= 0 or longest <= max_dim:
        return img.copy(), 1.0
    scale = max_dim / float(longest)
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return resized, scale


def clamp_rect(
    rect: tuple[int, int, int, int], width: int, height: int
) -> tuple[int, int, int, int]:
    """Giới hạn hình chữ nhật ROI nằm gọn trong kích thước ảnh."""
    x, y, rw, rh = rect
    x1 = max(0, min(int(x), width - 2))
    y1 = max(0, min(int(y), height - 2))
    x2 = max(x1 + 1, min(int(x + rw), width - 1))
    y2 = max(y1 + 1, min(int(y + rh), height - 1))
    return (x1, y1, x2 - x1, y2 - y1)


def run_grabcut_rect(
    img: np.ndarray, rect: tuple[int, int, int, int], iter_count: int = 5
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Khởi tạo và chạy GrabCut từ hình chữ nhật ROI (GC_INIT_WITH_RECT)."""
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    bgd_model = np.zeros((1, 65), dtype=np.float64)
    fgd_model = np.zeros((1, 65), dtype=np.float64)
    safe_rect = clamp_rect(rect, w, h)
    cv2.grabCut(
        img,
        mask,
        safe_rect,
        bgd_model,
        fgd_model,
        max(1, int(iter_count)),
        cv2.GC_INIT_WITH_RECT,
    )
    return mask, bgd_model, fgd_model


def run_grabcut_mask(
    img: np.ndarray,
    mask: np.ndarray,
    bgd_model: np.ndarray,
    fgd_model: np.ndarray,
    iter_count: int = 3,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Tinh chỉnh GrabCut dựa trên mặt nạ nét vẽ người dùng (GC_INIT_WITH_MASK)."""
    work_mask = mask.copy()
    has_fg = np.any((work_mask == cv2.GC_FGD) | (work_mask == cv2.GC_PR_FGD))
    has_bg = np.any((work_mask == cv2.GC_BGD) | (work_mask == cv2.GC_PR_BGD))
    if not (has_fg and has_bg):
        return work_mask, bgd_model, fgd_model
    cv2.grabCut(
        img,
        work_mask,
        None,
        bgd_model,
        fgd_model,
        max(1, int(iter_count)),
        cv2.GC_INIT_WITH_MASK,
    )
    return work_mask, bgd_model, fgd_model


def postprocess_mask(
    mask: np.ndarray,
    orig_shape: tuple[int, int],
    morph_kernel: int = 3,
    feather_ksize: int = 5,
) -> tuple[np.ndarray, np.ndarray]:
    """Chuyển đổi mask 4 nhãn thành mask nhị phân sạch và kênh alpha mượt biên."""
    raw_fg = np.where(
        (mask == cv2.GC_BGD) | (mask == cv2.GC_PR_BGD), 0, 255
    ).astype(np.uint8)

    orig_h, orig_w = orig_shape
    if raw_fg.shape[:2] != (orig_h, orig_w):
        upscaled = cv2.resize(raw_fg, (orig_w, orig_h), interpolation=cv2.INTER_LINEAR)
        binary = np.where(upscaled >= 128, 255, 0).astype(np.uint8)
    else:
        binary = raw_fg

    if morph_kernel >= 3:
        k = morph_kernel if morph_kernel % 2 == 1 else morph_kernel + 1
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

    if feather_ksize >= 3:
        fk = feather_ksize if feather_ksize % 2 == 1 else feather_ksize + 1
        alpha_u8 = cv2.GaussianBlur(binary, (fk, fk), sigmaX=0)
    else:
        alpha_u8 = binary.copy()

    return binary, alpha_u8


def compose_outputs(
    orig_img: np.ndarray,
    alpha_u8: np.ndarray,
    bg_bgr: tuple[int, int, int] = (255, 255, 255),
) -> dict[str, np.ndarray]:
    """Tổng hợp ảnh nền đen, ảnh nền màu tùy chỉnh, ảnh RGBA trong suốt và mask."""
    alpha_f = (alpha_u8.astype(np.float32) / 255.0)[:, :, np.newaxis]
    img_f = orig_img.astype(np.float32)

    out_black = np.clip(img_f * alpha_f, 0, 255).astype(np.uint8)

    bg_layer = np.full_like(img_f, bg_bgr, dtype=np.float32)
    out_solid = np.clip(img_f * alpha_f + bg_layer * (1.0 - alpha_f), 0, 255).astype(
        np.uint8
    )

    out_rgba = cv2.cvtColor(orig_img, cv2.COLOR_BGR2BGRA)
    out_rgba[:, :, 3] = alpha_u8

    return {
        "black": out_black,
        "solid": out_solid,
        "rgba": out_rgba,
        "alpha": alpha_u8,
    }


def _fit_tile(img: np.ndarray, tile_w: int, tile_h: int, label: str) -> np.ndarray:
    """Thu phóng ảnh vừa ô lưới và gắn nhãn ở góc trên trái."""
    if img.ndim == 2:
        bgr = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    else:
        bgr = img.copy()

    h, w = bgr.shape[:2]
    scale = min(tile_w / float(w), tile_h / float(h))
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)

    canvas = np.full((tile_h, tile_w, 3), 30, dtype=np.uint8)
    ox = (tile_w - nw) // 2
    oy = (tile_h - nh) // 2
    canvas[oy : oy + nh, ox : ox + nw] = resized

    cv2.rectangle(canvas, (8, 8), (8 + len(label) * 10 + 18, 36), (0, 0, 0), -1)
    cv2.putText(
        canvas,
        label,
        (16, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.58,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )
    return canvas


def build_comparison_grid(
    orig_img: np.ndarray,
    rect_orig: tuple[int, int, int, int],
    alpha_u8: np.ndarray,
    out_black: np.ndarray,
    out_solid: np.ndarray,
    tile_size: tuple[int, int] = (520, 390),
) -> np.ndarray:
    """Tạo ảnh ghép lưới 2x2 đối chiếu kết quả tách nền."""
    orig_with_roi = orig_img.copy()
    x, y, rw, rh = rect_orig
    cv2.rectangle(orig_with_roi, (x, y), (x + rw, y + rh), (0, 220, 0), 2)

    tw, th = tile_size
    t1 = _fit_tile(orig_with_roi, tw, th, "1. Anh goc + ROI")
    t2 = _fit_tile(alpha_u8, tw, th, "2. Mat na Alpha")
    t3 = _fit_tile(out_black, tw, th, "3. Nen den")
    t4 = _fit_tile(out_solid, tw, th, "4. Nen trang / mau")

    top = np.hstack([t1, t2])
    bottom = np.hstack([t3, t4])
    return np.vstack([top, bottom])


def interactive_refine(
    work_img: np.ndarray,
    orig_img: np.ndarray,
    rect_work: tuple[int, int, int, int],
    scale: float,
    cfg: GrabCutConfig,
) -> Optional[tuple[np.ndarray, np.ndarray]]:
    """Cho phép người dùng vẽ nét cọ giữ/xóa và cập nhật GrabCut trực tiếp."""
    base_mask, bgd_model, fgd_model = run_grabcut_rect(
        work_img, rect_work, iter_count=cfg.iter_rect
    )
    mask = base_mask.copy()
    stroke_canvas = work_img.copy()
    brush_radius = max(4, min(work_img.shape[:2]) // 60)

    state = {
        "drawing": False,
        "mode": cv2.GC_FGD,
        "last_pt": None,
        "brush": brush_radius,
        "mask": mask,
        "bgd": bgd_model,
        "fgd": fgd_model,
        "canvas": stroke_canvas,
    }

    def render_preview() -> np.ndarray:
        _, alpha_work = postprocess_mask(
            state["mask"],
            work_img.shape[:2],
            morph_kernel=cfg.morph_kernel,
            feather_ksize=cfg.feather_ksize,
        )
        alpha_f = (alpha_work.astype(np.float32) / 255.0)[:, :, np.newaxis]
        preview_fg = np.clip(
            work_img.astype(np.float32) * alpha_f
            + np.full_like(work_img, (40, 40, 40), dtype=np.float32) * (1.0 - alpha_f),
            0,
            255,
        ).astype(np.uint8)

        combined = np.hstack([state["canvas"], preview_fg])
        info = (
            f"Co: {state['brush']}px | Chuot trai: Giu (Xanh) | Chuot phai: Xoa (Do) | "
            "[g/Space]: Cap nhat | [[]/[]]: Co | [r]: Reset | [s/Enter]: Luu | [q]: Thoat"
        )
        bar = np.zeros((38, combined.shape[1], 3), dtype=np.uint8)
        cv2.putText(
            bar, info, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (235, 235, 235), 1, cv2.LINE_AA
        )
        return np.vstack([bar, combined])

    def on_mouse(event: int, x: int, y: int, flags: int, _param: object) -> None:
        # Bỏ qua phần thanh hướng dẫn phía trên (cao 38px) và nửa bên phải
        img_y = y - 38
        if img_y < 0 or x >= work_img.shape[1]:
            return
        pt = (x, img_y)
        if event == cv2.EVENT_LBUTTONDOWN:
            state["drawing"] = True
            state["mode"] = cv2.GC_FGD
            state["last_pt"] = pt
        elif event == cv2.EVENT_RBUTTONDOWN:
            state["drawing"] = True
            state["mode"] = cv2.GC_BGD
            state["last_pt"] = pt
        elif event == cv2.EVENT_MOUSEMOVE and state["drawing"]:
            color = (0, 255, 0) if state["mode"] == cv2.GC_FGD else (0, 0, 255)
            prev = state["last_pt"] or pt
            cv2.line(state["canvas"], prev, pt, color, state["brush"] * 2)
            cv2.line(
                state["mask"], prev, pt, int(state["mode"]), state["brush"] * 2
            )
            state["last_pt"] = pt
        elif event in (cv2.EVENT_LBUTTONUP, cv2.EVENT_RBUTTONUP):
            if state["drawing"]:
                color = (0, 255, 0) if state["mode"] == cv2.GC_FGD else (0, 0, 255)
                cv2.circle(state["canvas"], pt, state["brush"], color, -1)
                cv2.circle(state["mask"], pt, state["brush"], int(state["mode"]), -1)
            state["drawing"] = False
            state["last_pt"] = None

    win_name = "Tinh chinh tach nen (GrabCut)"
    cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(win_name, on_mouse)

    while True:
        cv2.imshow(win_name, render_preview())
        key = cv2.waitKey(20) & 0xFF
        if key in (ord("q"), 27):  # q hoặc ESC
            cv2.destroyWindow(win_name)
            return None
        if key in (ord("s"), 13):  # s hoặc ENTER
            cv2.destroyWindow(win_name)
            break
        if key in (ord("g"), 32):  # g hoặc SPACE
            m, bgd, fgd = run_grabcut_mask(
                work_img,
                state["mask"],
                state["bgd"],
                state["fgd"],
                iter_count=cfg.iter_mask,
            )
            state["mask"], state["bgd"], state["fgd"] = m, bgd, fgd
        elif key in (ord("r"),):
            state["mask"] = base_mask.copy()
            state["bgd"] = bgd_model.copy()
            state["fgd"] = fgd_model.copy()
            state["canvas"] = work_img.copy()
        elif key in (ord("]"), ord("+"), ord("=")):
            state["brush"] = min(40, state["brush"] + 2)
        elif key in (ord("["), ord("-")):
            state["brush"] = max(2, state["brush"] - 2)

    binary, alpha_u8 = postprocess_mask(
        state["mask"],
        orig_img.shape[:2],
        morph_kernel=cfg.morph_kernel,
        feather_ksize=cfg.feather_ksize,
    )
    return binary, alpha_u8


def save_all_outputs(
    output_dir: str,
    orig_img: np.ndarray,
    rect_orig: tuple[int, int, int, int],
    alpha_u8: np.ndarray,
    cfg: GrabCutConfig,
) -> dict[str, str]:
    """Lưu toàn bộ 5 tệp đầu ra chuẩn hóa vào thư mục đích."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    composed = compose_outputs(orig_img, alpha_u8, bg_bgr=cfg.bg_color)
    grid = build_comparison_grid(
        orig_img, rect_orig, alpha_u8, composed["black"], composed["solid"]
    )

    files = {
        "black": str(out_dir / "output_black.jpg"),
        "solid": str(out_dir / "output_white.jpg"),
        "rgba": str(out_dir / "output_transparent.png"),
        "mask": str(out_dir / "output_mask.png"),
        "comparison": str(out_dir / "output_comparison.jpg"),
    }

    save_image_unicode(files["black"], composed["black"])
    save_image_unicode(files["solid"], composed["solid"])
    save_image_unicode(files["rgba"], composed["rgba"])
    save_image_unicode(files["mask"], composed["alpha"])
    save_image_unicode(files["comparison"], grid)
    return files


def build_arg_parser() -> argparse.ArgumentParser:
    """Khởi tạo bộ phân tích tham số dòng lệnh."""
    parser = argparse.ArgumentParser(
        description="Chương trình tách vật thể khỏi nền bằng thuật toán GrabCut (OpenCV)."
    )
    parser.add_argument("-i", "--input", help="Đường dẫn ảnh đầu vào (mặc định: input.jpg)")
    parser.add_argument(
        "-o", "--output-dir", default=".", help="Thư mục lưu các ảnh kết quả (mặc định: .)"
    )
    parser.add_argument(
        "--rect",
        help="Vùng chọn ROI dạng x,y,w,h theo tọa độ ảnh gốc (bỏ qua bước kéo chuột)",
    )
    parser.add_argument(
        "--iter", type=int, default=5, help="Số vòng lặp GrabCut khởi tạo (mặc định: 5)"
    )
    parser.add_argument(
        "--refine-iter",
        type=int,
        default=3,
        help="Số vòng lặp GrabCut khi tinh chỉnh bằng cọ (mặc định: 3)",
    )
    parser.add_argument(
        "--max-work-size",
        type=int,
        default=1200,
        help="Kích thước cạnh tối đa khi xử lý/hiển thị (mặc định: 1200, 0 = giữ nguyên)",
    )
    parser.add_argument(
        "--morph-kernel",
        type=int,
        default=3,
        help="Kích thước kernel hình thái học khử nhiễu (0 để tắt, mặc định: 3)",
    )
    parser.add_argument(
        "--feather",
        type=int,
        default=5,
        help="Kích thước bộ lọc Gaussian làm mượt viền (0 để tắt, mặc định: 5)",
    )
    parser.add_argument(
        "--bg-color",
        default="255,255,255",
        help="Màu nền thay thế dạng 'B,G,R' hoặc '#RRGGBB' (mặc định: 255,255,255)",
    )
    parser.add_argument(
        "--no-gui",
        action="store_true",
        help="Chạy hoàn toàn không hiển thị cửa sổ (yêu cầu truyền --rect)",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """Điểm vào chính của chương trình."""
    args = build_arg_parser().parse_args(argv)

    cfg = GrabCutConfig(
        iter_rect=args.iter,
        iter_mask=args.refine_iter,
        max_work_size=args.max_work_size,
        morph_kernel=args.morph_kernel,
        feather_ksize=args.feather,
        bg_color=parse_color_bgr(args.bg_color),
    )

    image_path = resolve_input_path(args.input, args.no_gui)
    orig_img = read_image_unicode(image_path)
    if orig_img is None:
        print(f"LỖI: Không tìm thấy hoặc không đọc được ảnh '{image_path}'!")
        return 1

    orig_h, orig_w = orig_img.shape[:2]
    work_img, scale = resize_to_max_dim(orig_img, cfg.max_work_size)

    if args.rect:
        rect_orig = clamp_rect(parse_rect_str(args.rect), orig_w, orig_h)
        rect_work = clamp_rect(
            (
                int(round(rect_orig[0] * scale)),
                int(round(rect_orig[1] * scale)),
                int(round(rect_orig[2] * scale)),
                int(round(rect_orig[3] * scale)),
            ),
            work_img.shape[1],
            work_img.shape[0],
        )
    else:
        if args.no_gui:
            print("LỖI: Chế độ --no-gui bắt buộc phải truyền tham số --rect x,y,w,h.")
            return 1
        print("=== CHƯƠNG TRÌNH TÁCH ĐỐI TƯỢNG KHỎI NỀN (GRABCUT) ===")
        print("1. Dùng chuột khoanh vùng hình chữ nhật chứa đối tượng.")
        print("2. Nhấn ENTER hoặc SPACE để xác nhận.")
        roi_win = "Chon vung doi tuong"
        cv2.namedWindow(roi_win, cv2.WINDOW_NORMAL)
        rect = cv2.selectROI(roi_win, work_img, showCrosshair=True, fromCenter=False)
        cv2.destroyWindow(roi_win)
        x, y, rw, rh = rect
        if rw <= 0 or rh <= 0:
            print("LỖI: Bạn chưa chọn vùng đối tượng!")
            return 1
        rect_work = clamp_rect((int(x), int(y), int(rw), int(rh)), work_img.shape[1], work_img.shape[0])
        rect_orig = clamp_rect(
            (
                int(round(rect_work[0] / scale)),
                int(round(rect_work[1] / scale)),
                int(round(rect_work[2] / scale)),
                int(round(rect_work[3] / scale)),
            ),
            orig_w,
            orig_h,
        )

    t0 = time.perf_counter()
    if args.no_gui:
        mask, _, _ = run_grabcut_rect(work_img, rect_work, iter_count=cfg.iter_rect)
        _, alpha_u8 = postprocess_mask(
            mask,
            (orig_h, orig_w),
            morph_kernel=cfg.morph_kernel,
            feather_ksize=cfg.feather_ksize,
        )
    else:
        print("Đang mở cửa sổ tinh chỉnh... Nhấn [g/Space] để cập nhật, [s/Enter] để lưu.")
        refined = interactive_refine(work_img, orig_img, rect_work, scale, cfg)
        if refined is None:
            print("Người dùng đã hủy lưu kết quả.")
            return 0
        _, alpha_u8 = refined

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    saved = save_all_outputs(args.output_dir, orig_img, rect_orig, alpha_u8, cfg)

    print(f"Tách nền hoàn tất trong {elapsed_ms:.1f} ms (kích thước gốc: {orig_w}x{orig_h}).")
    for key, out_path in saved.items():
        print(f" - [{key}] -> {out_path}")

    if not args.no_gui:
        comp = read_image_unicode(saved["comparison"])
        if comp is not None:
            res_win = "Ket qua doi chieu (Nhan phim bat ky de dong)"
            cv2.namedWindow(res_win, cv2.WINDOW_NORMAL)
            cv2.imshow(res_win, comp)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
