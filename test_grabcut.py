"""Bộ kiểm thử tự động và thực nghiệm đo lường cho chương trình tách nền GrabCut."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

from tach_nen_grabcut import (
    compose_outputs,
    postprocess_mask,
    read_image_unicode,
    run_grabcut_mask,
    run_grabcut_rect,
    save_image_unicode,
)

BASE_DIR = Path(__file__).resolve().parent
SAMPLES_DIR = BASE_DIR / "samples"
REPORT_IMG_DIR = BASE_DIR / "report_images"


def compute_metrics(pred_alpha: np.ndarray, gt_mask: np.ndarray) -> tuple[float, float]:
    """Tính chỉ số IoU và Dice (F1-score) giữa mặt nạ dự đoán và ground truth."""
    pred_bin = pred_alpha >= 128
    gt_bin = gt_mask >= 128
    intersection = float(np.logical_and(pred_bin, gt_bin).sum())
    union = float(np.logical_or(pred_bin, gt_bin).sum())
    iou = intersection / union if union > 0 else 0.0
    denom = float(pred_bin.sum() + gt_bin.sum())
    dice = (2.0 * intersection) / denom if denom > 0 else 0.0
    return iou, dice


def create_sample_1(width: int = 640, height: int = 480) -> tuple[np.ndarray, np.ndarray, tuple[int, int, int, int]]:
    """Mẫu 1: Vật thể màu rực rỡ trên nền trơn tương phản cao (có nhiễu cảm biến nhẹ)."""
    img = np.full((height, width, 3), (235, 228, 215), dtype=np.uint8)
    gt = np.zeros((height, width), dtype=np.uint8)

    # Vẽ vật thể dạng quả táo / bình cách điệu nhiều vùng màu tương phản với nền
    cv2.ellipse(img, (320, 260), (110, 125), 0, 0, 360, (35, 55, 210), -1)
    cv2.ellipse(gt, (320, 260), (110, 125), 0, 0, 360, 255, -1)

    cv2.ellipse(img, (290, 220), (38, 60), -20, 0, 360, (70, 95, 240), -1)
    # Cuống lá xanh
    leaf = np.array([[320, 138], [355, 95], [395, 110], [360, 145]], dtype=np.int32)
    cv2.fillPoly(img, [leaf], (45, 165, 55))
    cv2.fillPoly(gt, [leaf], 255)
    cv2.rectangle(img, (314, 108), (326, 145), (30, 75, 115), -1)
    cv2.rectangle(gt, (314, 108), (326, 145), 255, -1)

    # Thêm nhiễu cảm biến nhẹ để tránh suy biến hiệp phương sai GMM trên ảnh nén JPEG
    rng = np.random.default_rng(7)
    img = np.clip(img.astype(np.float32) + rng.normal(0, 2.5, img.shape), 0, 255).astype(np.uint8)

    roi = (180, 75, 280, 335)
    return img, gt, roi


def create_sample_2(width: int = 640, height: int = 480) -> tuple[np.ndarray, np.ndarray, tuple[int, int, int, int]]:
    """Mẫu 2: Vật thể phức tạp trên nền gradient có nhiễu Gaussian nhẹ."""
    x_grad = np.linspace(180, 240, width, dtype=np.float32)
    y_grad = np.linspace(195, 235, height, dtype=np.float32)[:, None]
    bg_b = np.clip(0.5 * x_grad + 0.5 * y_grad, 0, 255)
    bg_g = np.clip(0.6 * x_grad + 0.3 * y_grad, 0, 255)
    bg_r = np.clip(0.4 * x_grad + 0.4 * y_grad, 0, 255)
    img = np.stack([bg_b, bg_g, bg_r], axis=-1).astype(np.uint8)

    rng = np.random.default_rng(42)
    noise = rng.normal(0, 6.0, img.shape)
    img = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)

    gt = np.zeros((height, width), dtype=np.uint8)

    # Vẽ hình robot / cúp công nghiệp đa khối sắc nét
    cv2.rectangle(img, (240, 175), (400, 345), (165, 85, 30), -1)
    cv2.rectangle(gt, (240, 175), (400, 345), 255, -1)
    cv2.circle(img, (320, 130), (52), (40, 135, 225), -1)
    cv2.circle(gt, (320, 130), (52), 255, -1)
    cv2.rectangle(img, (205, 210), (240, 290), (55, 60, 185), -1)
    cv2.rectangle(gt, (205, 210), (240, 290), 255, -1)
    cv2.rectangle(img, (400, 210), (435, 290), (55, 60, 185), -1)
    cv2.rectangle(gt, (400, 210), (435, 290), 255, -1)
    # Chi tiết trang trí bên trong vật thể
    cv2.circle(img, (300, 125), 9, (245, 245, 245), -1)
    cv2.circle(img, (340, 125), 9, (245, 245, 245), -1)
    cv2.rectangle(img, (275, 225), (365, 285), (25, 185, 195), -1)

    roi = (180, 60, 280, 315)
    return img, gt, roi


def create_sample_3_unicode(width: int = 640, height: int = 480) -> tuple[np.ndarray, np.ndarray, tuple[int, int, int, int]]:
    """Mẫu 3: Kiểm tra đọc/ghi đường dẫn tiếng Việt có dấu."""
    img = np.full((height, width, 3), (225, 235, 220), dtype=np.uint8)
    gt = np.zeros((height, width), dtype=np.uint8)

    pts = np.array([[320, 95], [440, 235], [385, 385], [255, 385], [200, 235]], dtype=np.int32)
    cv2.fillPoly(img, [pts], (145, 45, 135))
    cv2.fillPoly(gt, [pts], 255)
    cv2.circle(img, (320, 250), 48, (40, 195, 235), -1)

    rng = np.random.default_rng(13)
    img = np.clip(img.astype(np.float32) + rng.normal(0, 2.5, img.shape), 0, 255).astype(np.uint8)

    roi = (175, 70, 290, 340)
    return img, gt, roi


def generate_pipeline_diagram(out_path: Path) -> None:
    """Vẽ sơ đồ kiến trúc và luồng xử lý 6 bước bằng matplotlib."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=180)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(
        6.0,
        5.82,
        "KIẾN TRÚC VÀ LUỒNG XỬ LÝ HỆ THỐNG TÁCH VẬT THỂ KHỎI NỀN (GRABCUT)",
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color="#1a365d",
    )

    boxes = [
        (0.5, 3.6, 3.1, 1.5, "#ebf4ff", "#2b6cb0", "1. Đọc & Chuẩn hóa ảnh\n- Hỗ trợ đường dẫn Unicode\n- Thu phóng theo cạnh tối đa"),
        (4.45, 3.6, 3.1, 1.5, "#ebf8ff", "#2c7a7b", "2. Chọn vùng đối tượng\n- Chuột selectROI / --rect\n- Khởi tạo mask 4 nhãn"),
        (8.4, 3.6, 3.1, 1.5, "#f0fff4", "#2f855a", "3. Phân đoạn GrabCut (Rect)\n- Mô hình GMM (fgd/bgdModel)\n- Tối ưu đồ thị Graph Cut"),
        (8.4, 1.1, 3.1, 1.5, "#fffaf0", "#c05621", "4. Tinh chỉnh cọ vẽ (Tùy chọn)\n- Chuột trái/phải (FGD / BGD)\n- Chạy lại GC_INIT_WITH_MASK"),
        (4.45, 1.1, 3.1, 1.5, "#faf5ff", "#6b46c1", "5. Hậu xử lý truyền thống\n- Phóng ngược mask kích thước gốc\n- Opening/Closing + Gaussian"),
        (0.5, 1.1, 3.1, 1.5, "#fff5f5", "#c53030", "6. Tổng hợp & Xuất 5 tệp\n- Nền đen, nền trắng, RGBA PNG\n- Mặt nạ Alpha & lưới đối chiếu"),
    ]

    for x, y, w, h, fc, ec, text in boxes:
        rect = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            linewidth=1.8,
            edgecolor=ec,
            facecolor=fc,
        )
        ax.add_patch(rect)
        lines = text.split("\n")
        ax.text(
            x + w / 2,
            y + h - 0.33,
            lines[0],
            ha="center",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color=ec,
        )
        ax.text(
            x + 0.14,
            y + h / 2 - 0.18,
            "\n".join(lines[1:]),
            ha="left",
            va="center",
            fontsize=8.3,
            color="#2d3748",
            linespacing=1.4,
        )

    arrow_kw = dict(arrowstyle="-|>,head_length=0.5,head_width=0.28", lw=1.8, color="#4a5568")
    # 1 -> 2 -> 3
    ax.annotate("", xy=(4.37, 4.35), xytext=(3.68, 4.35), arrowprops=arrow_kw)
    ax.annotate("", xy=(8.32, 4.35), xytext=(7.63, 4.35), arrowprops=arrow_kw)
    # 3 -> 4
    ax.annotate("", xy=(9.95, 2.70), xytext=(9.95, 3.52), arrowprops=arrow_kw)
    # 4 -> 5 -> 6
    ax.annotate("", xy=(7.63, 1.85), xytext=(8.32, 1.85), arrowprops=arrow_kw)
    ax.annotate("", xy=(3.68, 1.85), xytext=(4.37, 1.85), arrowprops=arrow_kw)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def generate_experiment_figure(
    results: list[dict], out_path: Path
) -> None:
    """Tạo ảnh minh họa kết quả thực nghiệm trên các mẫu chuẩn kèm chỉ số IoU."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    rows = len(results)
    fig, axes = plt.subplots(rows, 4, figsize=(13, 3.4 * rows), dpi=160)
    if rows == 1:
        axes = np.expand_dims(axes, axis=0)

    col_titles = ["Ảnh gốc + Khung ROI", "Mặt nạ Ground Truth", "Mặt nạ Alpha (GrabCut)", "Kết quả nền đen"]
    for idx, item in enumerate(results):
        roi_img = item["orig"].copy()
        x, y, w, h = item["roi"]
        cv2.rectangle(roi_img, (x, y), (x + w, y + h), (0, 220, 0), 3)

        panels = [
            cv2.cvtColor(roi_img, cv2.COLOR_BGR2RGB),
            item["gt"],
            item["alpha"],
            cv2.cvtColor(item["black"], cv2.COLOR_BGR2RGB),
        ]
        for col, panel in enumerate(panels):
            ax = axes[idx, col]
            if panel.ndim == 2:
                ax.imshow(panel, cmap="gray")
            else:
                ax.imshow(panel)
            ax.set_xticks([])
            ax.set_yticks([])
            if idx == 0:
                ax.set_title(col_titles[col], fontsize=10.5, fontweight="bold", pad=8)
            if col == 0:
                ax.set_ylabel(
                    f"{item['label']}\nIoU={item['iou']:.3f} | Dice={item['dice']:.3f}\n{item['time_ms']:.1f} ms",
                    fontsize=9,
                    fontweight="bold",
                    color="#1a365d",
                )

    fig.suptitle(
        "KẾT QUẢ THỰC NGHIỆM TÁCH VẬT THỂ KHỎI NỀN BẰNG GRABCUT (OPENCV)",
        fontsize=12.5,
        fontweight="bold",
        color="#1a365d",
        y=0.995,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def run_all_tests() -> int:
    """Chạy toàn bộ kiểm thử đơn vị, kiểm thử CLI và thực nghiệm đo lường."""
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_IMG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Tạo ảnh mẫu thực nghiệm
    samples = [
        ("Mẫu 1 (Nền trơn)", SAMPLES_DIR / "mau_1_tuong_phan_cao.jpg", *create_sample_1()),
        ("Mẫu 2 (Gradient+Nhiễu)", SAMPLES_DIR / "mau_2_nen_chuyen_sac.jpg", *create_sample_2()),
        ("Mẫu 3 (Unicode)", SAMPLES_DIR / "ảnh_tiếng_việt_có_dấu.jpg", *create_sample_3_unicode()),
    ]

    for _, path, img, _, _ in samples:
        assert save_image_unicode(str(path), img), f"Không lưu được ảnh mẫu: {path}"
        reloaded = read_image_unicode(str(path))
        assert reloaded is not None and reloaded.shape == img.shape, f"Lỗi đọc Unicode: {path}"

    print("[PASS] Kiểm thử đọc/ghi ảnh đường dẫn Unicode tiếng Việt.")

    # 2. Kiểm thử hàm tinh chỉnh cọ (GC_INIT_WITH_MASK) trên dữ liệu tổng hợp
    img1, gt1, roi1 = samples[0][2], samples[0][3], samples[0][4]
    m_rect, bgd, fgd = run_grabcut_rect(img1, roi1, iter_count=5)
    cv2.circle(m_rect, (320, 260), 15, int(cv2.GC_FGD), -1)
    cv2.circle(m_rect, (25, 25), 15, int(cv2.GC_BGD), -1)
    m_refined, _, _ = run_grabcut_mask(img1, m_rect, bgd, fgd, iter_count=3)
    _, alpha_refined = postprocess_mask(m_refined, img1.shape[:2])
    iou_refined, _ = compute_metrics(alpha_refined, gt1)
    assert iou_refined >= 0.90, f"IoU sau tinh chỉnh cọ quá thấp: {iou_refined:.4f}"
    print(f"[PASS] Kiểm thử tinh chỉnh mặt nạ GC_INIT_WITH_MASK (IoU = {iou_refined:.4f}).")

    # 3. Kiểm thử thực thi CLI chế độ --no-gui và đo lường trên 3 mẫu
    exp_results = []
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_root = Path(tmp_dir)
        for idx, (label, path, img, gt, roi) in enumerate(samples, start=1):
            out_dir = tmp_root / f"case_{idx}"
            rect_str = ",".join(str(v) for v in roi)
            cmd = [
                sys.executable,
                str(BASE_DIR / "tach_nen_grabcut.py"),
                "--input",
                str(path),
                "--output-dir",
                str(out_dir),
                "--rect",
                rect_str,
                "--no-gui",
            ]
            t0 = time.perf_counter()
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            assert proc.returncode == 0, f"CLI thất bại với {path.name}: {proc.stderr}"

            expected_files = [
                "output_black.jpg",
                "output_white.jpg",
                "output_transparent.png",
                "output_mask.png",
                "output_comparison.jpg",
            ]
            for fname in expected_files:
                fpath = out_dir / fname
                assert fpath.is_file() and fpath.stat().st_size > 0, f"Thiếu tệp đầu ra: {fpath}"

            alpha = cv2.imdecode(np.fromfile(str(out_dir / "output_mask.png"), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
            rgba = cv2.imdecode(np.fromfile(str(out_dir / "output_transparent.png"), dtype=np.uint8), cv2.IMREAD_UNCHANGED)
            black = read_image_unicode(str(out_dir / "output_black.jpg"))
            assert rgba is not None and rgba.shape[2] == 4, "Ảnh RGBA không có 4 kênh."
            assert alpha is not None and black is not None

            iou, dice = compute_metrics(alpha, gt)
            assert iou >= 0.88, f"{label} có IoU = {iou:.4f} < 0.88"

            # Đo thời gian thuần thuật toán GrabCut + hậu xử lý
            t_algo_0 = time.perf_counter()
            m_algo, _, _ = run_grabcut_rect(img, roi, iter_count=5)
            _, alpha_algo = postprocess_mask(m_algo, img.shape[:2], morph_kernel=3, feather_ksize=5)
            _ = compose_outputs(img, alpha_algo)
            algo_ms = (time.perf_counter() - t_algo_0) * 1000.0

            if idx == 1:
                shutil.copy2(out_dir / "output_comparison.jpg", REPORT_IMG_DIR / "output_comparison.jpg")

            exp_results.append(
                {
                    "label": label,
                    "filename": path.name,
                    "orig": img,
                    "roi": roi,
                    "gt": gt,
                    "alpha": alpha,
                    "black": black,
                    "iou": iou,
                    "dice": dice,
                    "time_ms": algo_ms,
                    "cli_ms": elapsed_ms,
                }
            )

    print("\n=== BẢNG KẾT QUẢ THỰC NGHIỆM ===")
    print(f"{'Mẫu ảnh':<24} | {'Kích thước':<10} | {'IoU':>7} | {'Dice':>7} | {'Thuật toán (ms)':>15} | {'CLI (ms)':>10}")
    print("-" * 86)
    for r in exp_results:
        h, w = r["orig"].shape[:2]
        print(
            f"{r['label']:<24} | {f'{w}x{h}':<10} | {r['iou']:>7.4f} | {r['dice']:>7.4f} | {r['time_ms']:>15.1f} | {r['cli_ms']:>10.1f}"
        )

    # 4. Tạo các hình minh họa cho báo cáo
    generate_pipeline_diagram(REPORT_IMG_DIR / "hinh_2_1_kien_truc_pipeline.png")
    generate_experiment_figure(exp_results, REPORT_IMG_DIR / "hinh_3_1_ket_qua_thuc_nghiem.png")
    print("\n[PASS] Đã tạo hình minh họa báo cáo trong thư mục report_images/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_all_tests())
