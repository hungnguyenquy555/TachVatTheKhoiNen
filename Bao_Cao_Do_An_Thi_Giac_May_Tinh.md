<div align="center">

**TRƯỜNG ĐẠI HỌC VINH**  
**TRƯỜNG KỸ THUẬT VÀ CÔNG NGHỆ**  
**KHOA CÔNG NGHỆ THÔNG TIN**

---

# ĐỒ ÁN HỌC PHẦN  
# THỊ GIÁC MÁY TÍNH

## ĐỀ TÀI:  
## TÁCH VẬT THỂ KHỎI NỀN BẰNG THUẬT TOÁN GRABCUT SỬ DỤNG THƯ VIỆN OPENCV

**LỚP:** LT_03 - **NHÓM:** 21

| Vai trò | Họ và tên / Mã sinh viên |
| :--- | :--- |
| **GVHD:** | TS. Nguyễn Thị Minh Tâm |
| **SVTH:** | Lê Xuân Anh, 235746020110233 (NT) |
| | Nguyễn Quý Hùng, 235748020110305 |

*Nghệ An, 12/2026*

</div>

---

## MỞ ĐẦU

Trong lĩnh vực xử lý ảnh và thị giác máy tính, phân đoạn ảnh (Image Segmentation) giữ vai trò nền tảng cho nhiều bài toán ứng dụng thực tế như nhận dạng đối tượng, chỉnh sửa ảnh tự động, thương mại điện tử, thiết kế đồ họa và tiền xử lý dữ liệu cho các hệ thống phân tích thị giác. Trong đó, bài toán tách vật thể khỏi nền (Foreground/Background Segmentation) đặt mục tiêu phân tách chính xác vùng điểm ảnh thuộc về đối tượng quan tâm (Foreground) ra khỏi phần nền xung quanh (Background), từ đó tạo mặt nạ nhị phân hoặc kênh trong suốt (Alpha Channel) phục vụ ghép cảnh và lưu trữ.

Thực tế, nhiều giải pháp tách nền hiện nay hoặc đòi hỏi thao tác cắt ghép thủ công tốn nhiều thời gian trên các phần mềm đồ họa, hoặc phụ thuộc vào các mô hình học sâu (Deep Learning) có dung lượng lớn và yêu cầu phần cứng GPU để đạt tốc độ cao. Với các bài toán giáo dục, ứng dụng máy tính cá nhân gọn nhẹ hoặc tình huống cần sự kiểm soát trực tiếp của người dùng lên vùng biên đối tượng, phương pháp thị giác máy tính truyền thống vẫn có giá trị thực tiễn cao nhờ tính minh bạch về mặt toán học, không cần huấn luyện trước và khả năng chạy mượt trên CPU.

Xuất phát từ yêu cầu đó, nhóm thực hiện đề tài **"Tách vật thể khỏi nền bằng thuật toán GrabCut sử dụng thư viện OpenCV"**. Chương trình được phát triển bằng ngôn ngữ Python kết hợp OpenCV và NumPy theo hướng xử lý ảnh truyền thống: khởi tạo vùng chọn hình chữ nhật (ROI), phân đoạn lặp bằng mô hình hỗn hợp Gaussian (GMM) kết hợp tối ưu đồ thị Graph Cut, cho phép người dùng tinh chỉnh trực tiếp bằng nét vẽ cọ giữ/xóa, và áp dụng hậu xử lý hình thái học (Opening/Closing) cùng làm mượt biên (Gaussian Feathering) trước khi xuất ra nhiều định dạng ảnh đầu ra.

Báo cáo gồm ba chương:
- **Chương 1** trình bày tổng quan bài toán tách vật thể khỏi nền, khảo sát một số phương pháp và công cụ liên quan, đồng thời xác định yêu cầu chức năng, phi chức năng và phạm vi của hệ thống.
- **Chương 2** trình bày cơ sở lý thuyết của thuật toán GrabCut, các kỹ thuật hậu xử lý truyền thống và thiết kế kiến trúc chương trình, giao diện tương tác.
- **Chương 3** trình bày môi trường phát triển, các cải tiến từ mã nguồn cơ bản lên phiên bản hoàn thiện, phân tích các đoạn mã xử lý cốt lõi, kết quả kiểm thử – thực nghiệm định lượng và hướng phát triển tiếp theo.

Do thời gian và kinh nghiệm còn hạn chế, sản phẩm khó tránh khỏi những thiếu sót, nhóm rất mong nhận được ý kiến đóng góp của thầy cô để hoàn thiện đề tài hơn.

---

## LỜI CẢM ƠN

Để hoàn thành đồ án học phần Thị giác máy tính với đề tài *"Tách vật thể khỏi nền bằng thuật toán GrabCut sử dụng thư viện OpenCV"*, nhóm chúng em đã nhận được nhiều sự quan tâm, chỉ bảo và hỗ trợ quý báu.

Trước hết, nhóm em xin gửi lời cảm ơn chân thành đến giảng viên hướng dẫn học phần đã tận tình truyền đạt kiến thức nền tảng về xử lý ảnh, thuật toán phân đoạn đồ thị và định hướng cách triển khai, kiểm thử cũng như trình bày báo cáo khoa học.

Nhóm em xin cảm ơn quý thầy cô Khoa Công nghệ Thông tin, Trường Kỹ thuật và Công nghệ, Trường Đại học Vinh đã trang bị cho chúng em kiến thức lập trình Python, cấu trúc dữ liệu, đại số tuyến tính và thị giác máy tính làm cơ sở để nhóm hoàn thành đồ án này.

Cuối cùng, các thành viên trong nhóm xin cảm ơn sự phối hợp, tinh thần trách nhiệm và hỗ trợ lẫn nhau trong suốt quá trình xây dựng mã nguồn, chạy thực nghiệm và hoàn thiện báo cáo. Nhóm em rất mong nhận được những nhận xét, góp ý của thầy cô để sản phẩm ngày càng hoàn thiện hơn.

Nhóm em xin chân thành cảm ơn!

---

## DANH MỤC CÁC HÌNH

- Hình 2.1. Kiến trúc và luồng xử lý hệ thống tách vật thể khỏi nền (GrabCut)
- Hình 3.1. Kết quả thực nghiệm tách vật thể khỏi nền trên 3 mẫu kiểm thử
- Hình 3.2. Ảnh lưới đối chiếu 2×2 kết quả tách nền (`output_comparison.jpg`)

---

## DANH MỤC CÁC BẢNG

- Bảng 1.1. So sánh các phương pháp tách vật thể khỏi nền phổ biến
- Bảng 1.2. Yêu cầu chức năng của hệ thống
- Bảng 1.3. Yêu cầu phi chức năng của hệ thống
- Bảng 2.1. Ý nghĩa 4 nhãn điểm ảnh trong mặt nạ GrabCut của OpenCV
- Bảng 2.2. Các mô-đun chức năng trong `tach_nen_grabcut.py`
- Bảng 2.3. Bảng điều khiển chuột và phím tắt trong chế độ tinh chỉnh tương tác
- Bảng 3.1. Công nghệ và công cụ phát triển
- Bảng 3.2. So sánh cải tiến giữa mã nguồn ban đầu và phiên bản hoàn thiện
- Bảng 3.3. Kịch bản kiểm thử chức năng của hệ thống
- Bảng 3.4. Kết quả đo lường thực nghiệm định lượng trên 3 ảnh mẫu

---

## MỤC LỤC

- MỞ ĐẦU
- LỜI CẢM ƠN
- DANH MỤC CÁC HÌNH
- DANH MỤC CÁC BẢNG
- MỤC LỤC
- **CHƯƠNG 1. TỔNG QUAN BÀI TOÁN TÁCH VẬT THỂ KHỎI NỀN**
  - 1.1. Mô tả tổng quan bài toán
  - 1.2. Khó khăn và hạn chế khi tách nền thủ công hoặc theo ngưỡng đơn giản
  - 1.3. Khảo sát một số phương pháp và công cụ liên quan
  - 1.4. Các yêu cầu của hệ thống và phạm vi đề tài
- **CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ THIẾT KẾ HỆ THỐNG**
  - 2.1. Luồng xử lý tổng thể của hệ thống
  - 2.2. Cơ sở lý thuyết thuật toán GrabCut
  - 2.3. Các kỹ thuật hậu xử lý ảnh truyền thống
  - 2.4. Thiết kế mô-đun chương trình và giao diện tương tác
- **CHƯƠNG 3. CÀI ĐẶT, THỰC NGHIỆM VÀ ĐÁNH GIÁ KẾT QUẢ**
  - 3.1. Môi trường phát triển
  - 3.2. Nâng cấp từ mã nguồn ban đầu lên phiên bản hoàn thiện
  - 3.3. Cài đặt các thành phần xử lý cốt lõi
  - 3.4. Kiểm thử chức năng và kết quả thực nghiệm
  - 3.5. Đánh giá và hướng phát triển
- TÀI LIỆU THAM KHẢO

---

## CHƯƠNG 1. TỔNG QUAN BÀI TOÁN TÁCH VẬT THỂ KHỎI NỀN

Trong xử lý ảnh số, việc phân tách đối tượng chính khỏi hậu cảnh là thao tác tiền xử lý quan trọng trước khi thực hiện nhận dạng, đo đạc hình học hay tổng hợp ảnh mới. Chương 1 trình bày bản chất bài toán tách vật thể khỏi nền, chỉ ra hạn chế của cách tiếp cận thủ công và ngưỡng màu đơn giản, khảo sát các hướng tiếp cận hiện nay và xác định bộ yêu cầu kỹ thuật cho hệ thống xây dựng bằng OpenCV truyền thống.

### 1.1. Mô tả tổng quan bài toán

Cho một ảnh màu đầu vào $I$ có kích thước $H \times W$ gồm 3 kênh màu (BGR trong OpenCV). Mỗi điểm ảnh $p$ tại tọa độ $(x, y)$ mang giá trị màu $\mathbf{z}_p \in \mathbb{R}^3$. Bài toán tách vật thể khỏi nền yêu cầu gán cho mỗi điểm ảnh một nhãn $\alpha_p \in \{0, 1\}$ (hoặc giá trị mờ mềm $\alpha_p \in [0, 255]$ ở kênh Alpha), trong đó:
- $\alpha_p = 1$ (hoặc $255$): điểm ảnh thuộc về **đối tượng (Foreground)**.
- $\alpha_p = 0$: điểm ảnh thuộc về **nền (Background)**.

Từ mặt nạ $\alpha$, hệ thống có thể sinh ra ảnh tách nền đen, ảnh ghép lên nền màu mới (như nền trắng làm ảnh thẻ/sản phẩm) hoặc ảnh PNG 4 kênh BGRA hỗ trợ độ trong suốt.

### 1.2. Khó khăn và hạn chế khi tách nền thủ công hoặc theo ngưỡng đơn giản

Nếu tách nền bằng công cụ đồ họa thủ công (vẽ đường bao Lasso/Pen Tool từng điểm), người thực hiện mất nhiều thời gian, kết quả phụ thuộc vào sự khéo léo và khó xử lý hàng loạt. Ngược lại, nếu dùng các phép toán lọc ngưỡng cường độ sáng đơn giản (Thresholding) hoặc tách phông xanh (Chroma Key):
- **Phụ thuộc đồng nhất màu nền:** Chỉ hiệu quả khi nền trơn một màu (ví dụ phông xanh/trắng studio), dễ thất bại trên ảnh chụp tự nhiên có ánh sáng loang hoặc nền gradient.
- **Nhiễu hạt và lỗ hổng bên trong vật thể:** Các vùng bóng đổ hoặc điểm ảnh có màu tương đồng nhẹ với nền dễ tạo đốm trắng rời rạc ngoài nền hoặc lỗ đen bên trong đối tượng.
- **Biên ảnh răng cưa:** Mặt nạ nhị phân cứng ($0$ và $255$) làm viền đối tượng bị gắt, lộ đường viền nền cũ khi ghép sang nền mới.

### 1.3. Khảo sát một số phương pháp và công cụ liên quan

| Phương pháp / Công cụ | Nguyên lý hoạt động | Ưu điểm | Hạn chế |
| :--- | :--- | :--- | :--- |
| **Thresholding / Otsu** | Phân ngưỡng theo mức xám hoặc không gian màu HSV | Rất nhanh, dễ cài đặt | Không xử lý được nền phức tạp nhiều màu |
| **Watershed** | Mô hình hóa ảnh như địa hình và làm ngập từ các điểm đánh dấu | Tách tốt các vật thể dính nhau | Nhạy với nhiễu, cần đánh dấu hạt giống chặt chẽ |
| **GrabCut (OpenCV)** | Mô hình hỗn hợp Gaussian (GMM) + cắt đồ thị Min-Cut/Max-Flow | Chạy nhẹ trên CPU, chỉ cần khoanh khung chữ nhật và cho phép tô cọ tinh chỉnh | Chưa tự động hoàn toàn; hạn chế với tóc mảnh hoặc vật liệu bán trong suốt |
| **Deep Learning (U²-Net / SAM)** | Mạng nơ-ron tích chập / Transformer học đặc trưng ngữ nghĩa | Tự động hoàn toàn, tách tốt chi tiết phức tạp | Kích thước model lớn, tốn RAM/GPU, khó phân tích trực tiếp quy trình toán học truyền thống |

*Bảng 1.1. So sánh các phương pháp tách vật thể khỏi nền phổ biến*

Từ khảo sát trong Bảng 1.1, đề tài lựa chọn thuật toán **GrabCut trên nền OpenCV truyền thống** làm giải pháp cốt lõi: vừa đảm bảo độ chính xác cao trên ảnh thực tế nhờ sự kết hợp giữa thông tin màu sắc và ràng buộc lân cận không gian, vừa gọn nhẹ, chạy trực tiếp bằng CPU mà không cần tải trọng số mạng nơ-ron bên ngoài.

### 1.4. Các yêu cầu của hệ thống và phạm vi đề tài

#### 1.4.1. Yêu cầu chức năng

| Mã | Nội dung yêu cầu | Mô tả |
| :--- | :--- | :--- |
| **FR01** | Đọc ảnh đầu vào linh hoạt | Hỗ trợ truyền đường dẫn qua tham số `--input`, tự tìm `input.jpg`, hoặc mở hộp thoại chọn tệp; đọc được đường dẫn tiếng Việt có dấu trên Windows. |
| **FR02** | Chọn vùng đối tượng (ROI) | Cho phép dùng chuột kéo khung chữ nhật quanh đối tượng (`cv2.selectROI`) hoặc truyền tọa độ `--rect x,y,w,h`. |
| **FR03** | Phân đoạn GrabCut ban đầu | Chạy thuật toán `cv2.grabCut` ở chế độ `GC_INIT_WITH_RECT` để tách sơ bộ đối tượng khỏi nền. |
| **FR04** | Tinh chỉnh mặt nạ bằng cọ vẽ | Cho phép tô nét giữ vật thể (chuột trái) và xóa nền (chuột phải), sau đó cập nhật lại bằng `GC_INIT_WITH_MASK`. |
| **FR05** | Hậu xử lý truyền thống | Khử nhiễu hình thái học (Opening/Closing) và làm mượt biên bằng lọc Gaussian. |
| **FR06** | Xuất đa dạng định dạng kết quả | Lưu đồng thời 5 tệp: nền đen (`output_black.jpg`), nền màu/trắng (`output_white.jpg`), nền trong suốt 4 kênh (`output_transparent.png`), mặt nạ (`output_mask.png`) và lưới đối chiếu (`output_comparison.jpg`). |
| **FR07** | Chế độ dòng lệnh không giao diện | Hỗ trợ cờ `--no-gui` kết hợp `--rect` để chạy tự động và kiểm thử định lượng. |

*Bảng 1.2. Yêu cầu chức năng của hệ thống*

#### 1.4.2. Yêu cầu phi chức năng

| Mã | Yêu cầu | Mô tả |
| :--- | :--- | :--- |
| **NFR01** | Tương thích môi trường | Chỉ sử dụng Python chuẩn cùng `opencv-python` và `numpy`; không phụ thuộc GPU hay framework Deep Learning. |
| **NFR02** | Hiệu năng xử lý | Tự động thu phóng ảnh độ phân giải lớn theo `--max-work-size` để cửa sổ vừa màn hình và thời gian GrabCut nhanh, sau đó ánh xạ mặt nạ về đúng kích thước gốc. |
| **NFR03** | An toàn và xử lý lỗi | Kiểm tra tệp tồn tại, kích thước ROI hợp lệ, giới hạn tọa độ trong biên ảnh và thoát sạch khi người dùng hủy thao tác. |
| **NFR04** | Khả năng kiểm chứng | Có bộ kiểm thử tự động (`test_grabcut.py`) đo chỉ số IoU, Dice và thời gian chạy trên nhiều kịch bản ảnh mẫu. |

*Bảng 1.3. Yêu cầu phi chức năng của hệ thống*

#### 1.4.3. Phạm vi đề tài

Chương trình tập trung vào tách một hoặc cụm đối tượng chính nằm trong khung chọn trên ảnh tĩnh bằng thuật toán OpenCV truyền thống. Các tính năng tách nền video theo thời gian thực hoặc sử dụng mô hình trí tuệ nhân tạo (AI) nằm ngoài phạm vi bản đồ án này và được đề xuất ở phần hướng phát triển.

---

## CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ THIẾT KẾ HỆ THỐNG

Chương 2 trình bày cơ sở toán học của thuật toán GrabCut, các phép toán hậu xử lý ảnh nhị phân truyền thống và thiết kế cấu trúc phần mềm trong tệp `tach_nen_grabcut.py`.

### 2.1. Luồng xử lý tổng thể của hệ thống

Hệ thống được thiết kế theo quy trình 6 bước khép kín, từ khâu đọc ảnh an toàn (hỗ trợ Unicode), chuẩn hóa kích thước làm việc, phân đoạn GrabCut hai giai đoạn (ROI và cọ vẽ tinh chỉnh), đến hậu xử lý và xuất đồng bộ 5 sản phẩm đầu ra. Luồng xử lý tổng thể được minh họa trong Hình 2.1.

![Hình 2.1. Kiến trúc và luồng xử lý hệ thống tách vật thể khỏi nền (GrabCut)](report_images/hinh_2_1_kien_truc_pipeline.png)

*Hình 2.1. Kiến trúc và luồng xử lý hệ thống tách vật thể khỏi nền (GrabCut)*

### 2.2. Cơ sở lý thuyết thuật toán GrabCut

Thuật toán **GrabCut** (Rother, Kolmogorov & Blake, 2004) là sự mở rộng của phương pháp Graph Cut (Boykov & Jolly, 2001) dành cho ảnh màu. Thay vì chỉ dùng biểu đồ tần suất màu đơn giản trên ảnh xám, GrabCut mô hình hóa phân bố màu của đối tượng và nền bằng **Mô hình hỗn hợp Gaussian (GMM)** và tối ưu hóa lặp.

#### 2.2.1. Mô hình hóa bằng trường ngẫu nhiên Markov và hàm năng lượng Gibbs

Gọi $\mathbf{z} = (z_1, \dots, z_N)$ là mảng các điểm ảnh RGB/BGR và $\boldsymbol{\alpha} = (\alpha_1, \dots, \alpha_N)$ với $\alpha_n \in \{0, 1\}$ là nhãn nền/vật thể cần tìm. GrabCut tìm cấu hình nhãn $\boldsymbol{\alpha}$ sao cho cực tiểu hóa hàm năng lượng Gibbs:

$$E(\boldsymbol{\alpha}, \mathbf{k}, \boldsymbol{\theta}, \mathbf{z}) = U(\boldsymbol{\alpha}, \mathbf{k}, \boldsymbol{\theta}, \mathbf{z}) + V(\boldsymbol{\alpha}, \mathbf{z})$$

Trong đó:
1. **Thành phần dữ liệu $U(\boldsymbol{\alpha}, \mathbf{k}, \boldsymbol{\theta}, \mathbf{z})$:** Đánh giá mức độ phù hợp về màu sắc của điểm ảnh $z_n$ với mô hình GMM của nền ($\alpha_n = 0$) hoặc vật thể ($\alpha_n = 1$). Mỗi GMM mặc định gồm $K = 5$ thành phần Gaussian đa biến trong không gian màu 3 chiều (trong OpenCV, mảng `bgdModel` và `fgdModel` có kích thước `(1, 65)` kiểu `float64` để lưu trọng số, vector trung bình 3 chiều và ma trận hiệp phương sai $3 \times 3$ cho 5 cụm: $5 \times (1 + 3 + 9) = 65$ phần tử).
2. **Thành phần trơn biên $V(\boldsymbol{\alpha}, \mathbf{z})$:** Phạt các cặp điểm ảnh lân cận $(m, n)$ bị gán nhãn khác nhau nếu màu sắc của chúng tương đồng:

$$V(\boldsymbol{\alpha}, \mathbf{z}) = \gamma \sum_{(m, n) \in C} [\alpha_m \neq \alpha_n] \exp(-\beta \| z_m - z_n \|^2)$$

Nhờ thành phần $V$, đường cắt tối ưu có xu hướng đi qua các vị trí có độ tương phản màu sắc mạnh (biên thực sự của vật thể) và hạn chế tạo các điểm nhiễu cô lập.

#### 2.2.2. Quy trình tối ưu lặp và thuật toán Min-Cut / Max-Flow

1. **Khởi tạo:** Người dùng chỉ cần khoanh vùng hình chữ nhật $T_U$. Mọi điểm ảnh bên ngoài $T_U$ được gán nhãn chắc chắn là nền (`GC_BGD`), bên trong $T_U$ tạm gán là có thể là vật thể (`GC_PR_FGD`).
2. **Gán cụm GMM:** Với mỗi điểm ảnh, xác định thành phần Gaussian $k_n$ phù hợp nhất trong GMM tương ứng với nhãn hiện tại.
3. **Cập nhật tham số GMM ($\boldsymbol{\theta}$):** Tính lại trọng số, trung bình và hiệp phương sai của từng cụm Gaussian từ các điểm ảnh vừa gán.
4. **Cắt đồ thị (Graph Cut):** Xây dựng đồ thị gồm tập nút điểm ảnh nối với 2 nút cực (Source = Foreground, Sink = Background) với trọng số cạnh dựa trên $U$ và trọng số cạnh nối lân cận dựa trên $V$. Thuật toán Min-Cut/Max-Flow tìm vết cắt có tổng chi phí nhỏ nhất để cập nhật nhãn $\boldsymbol{\alpha}$.
5. **Lặp lại:** Các bước 2–4 được lặp lại (mặc định `iter_rect = 5` lần) cho đến khi hội tụ hoặc đạt số vòng lặp quy định.

#### 2.2.3. Hệ thống 4 nhãn mặt nạ và 2 chế độ khởi tạo trong OpenCV

Trong OpenCV, mặt nạ `mask` kiểu `uint8` biểu diễn 4 trạng thái như Bảng 2.1:

| Hằng số OpenCV | Giá trị | Ý nghĩa | Khả năng thay đổi khi chạy GrabCut |
| :--- | :---: | :--- | :--- |
| `cv2.GC_BGD` | 0 | Chắc chắn là nền | Cố định (vùng ngoài ROI hoặc nét cọ đỏ) |
| `cv2.GC_FGD` | 1 | Chắc chắn là vật thể | Cố định (vùng nét cọ xanh lá) |
| `cv2.GC_PR_BGD` | 2 | Có thể là nền | Có thể chuyển đổi qua lại sau mỗi vòng lặp |
| `cv2.GC_PR_FGD` | 3 | Có thể là vật thể | Có thể chuyển đổi qua lại sau mỗi vòng lặp |

*Bảng 2.1. Ý nghĩa 4 nhãn điểm ảnh trong mặt nạ GrabCut của OpenCV*

Chương trình tận dụng cả hai chế độ của `cv2.grabCut`:
- `cv2.GC_INIT_WITH_RECT`: chạy lần đầu từ khung hình chữ nhật do người dùng chọn.
- `cv2.GC_INIT_WITH_MASK`: chạy tinh chỉnh khi người dùng dùng chuột vẽ thêm các nét cọ `GC_FGD` / `GC_BGD` lên những chi tiết chưa tách chuẩn.

### 2.3. Các kỹ thuật hậu xử lý ảnh truyền thống

Mặt nạ thô thu được trực tiếp từ GrabCut là mặt nạ nhị phân cứng ở độ phân giải làm việc. Để nâng cao chất lượng thị giác khi xuất ảnh, chương trình áp dụng tuần tự 3 kỹ thuật truyền thống:

1. **Ánh xạ kích thước gốc:** Khi ảnh đầu vào lớn hơn `max_work_size`, mặt nạ nhị phân được phóng ngược lại kích thước $(W_{\text{gốc}}, H_{\text{gốc}})$ bằng nội suy tuyến tính (`cv2.INTER_LINEAR`) và phân ngưỡng tại mức $128$.
2. **Phép toán hình thái học (Morphological Filtering):** Dùng phần tử cấu trúc hình elip (`cv2.MORPH_ELLIPSE`) kích thước $k \times k$ (mặc định $k = 3$):
   - **Opening** (`cv2.MORPH_OPEN` = Co rồi Giãn): loại bỏ các đốm trắng nhiễu nhỏ còn sót lại ở vùng nền.
   - **Closing** (`cv2.MORPH_CLOSE` = Giãn rồi Co): lấp đầy các lỗ đen nhỏ li ti bên trong thân đối tượng.
3. **Làm mượt biên (Gaussian Feathering) & Alpha Blending:** Áp dụng lọc Gaussian `cv2.GaussianBlur` với nhân $5 \times 5$ lên mặt nạ nhị phân để tạo chuyển tiếp mềm (Anti-aliasing) tại vùng biên đối tượng. Ảnh ghép trên nền màu $\mathbf{B}$ được tính theo công thức trộn Alpha:

$$I_{\text{out}}(x, y) = \alpha(x, y) \cdot I(x, y) + (1 - \alpha(x, y)) \cdot \mathbf{B}$$

với $\alpha(x, y) = \frac{\text{alpha\_u8}(x, y)}{255.0} \in [0, 1]$.

### 2.4. Thiết kế mô-đun chương trình và giao diện tương tác

Chương trình được tổ chức thành các hàm đơn nhiệm rõ ràng trong `tach_nen_grabcut.py` như Bảng 2.2:

| Thành phần / Hàm | Vai trò chức năng |
| :--- | :--- |
| `GrabCutConfig` | Lớp dữ liệu lưu cấu hình số vòng lặp, kích thước làm việc tối đa, kernel hình thái học, độ mờ viền và màu nền. |
| `read_image_unicode`, `save_image_unicode` | Đọc/ghi ảnh bằng `np.fromfile` và `cv2.imencode` khắc phục lỗi đường dẫn tiếng Việt trên Windows. |
| `resolve_input_path` | Lấy đường dẫn từ `--input`, tệp mặc định `input.jpg` hoặc hộp thoại `tkinter.filedialog`. |
| `resize_to_max_dim`, `clamp_rect` | Thu phóng giữ tỷ lệ và giới hạn khung ROI an toàn trong biên ảnh. |
| `run_grabcut_rect`, `run_grabcut_mask` | Thực thi hai giai đoạn phân đoạn GrabCut (`GC_INIT_WITH_RECT` và `GC_INIT_WITH_MASK`). |
| `postprocess_mask` | Chuyển đổi 4 nhãn sang nhị phân, phóng ngược kích thước gốc, lọc Opening/Closing và làm mượt Gaussian. |
| `compose_outputs`, `build_comparison_grid` | Tổng hợp ảnh nền đen, nền trắng/màu, BGRA trong suốt, mặt nạ Alpha và lưới đối chiếu 2×2. |
| `interactive_refine` | Quản lý cửa sổ tương tác hai khung (trái: vẽ cọ, phải: xem trước kết quả) qua `cv2.setMouseCallback`. |

*Bảng 2.2. Các mô-đun chức năng trong `tach_nen_grabcut.py`*

Trong chế độ giao diện tương tác (`interactive_refine`), người dùng thao tác trực tiếp bằng chuột và bàn phím theo quy ước ở Bảng 2.3:

| Thao tác chuột / Phím tắt | Chức năng |
| :--- | :--- |
| **Kéo chuột trái** | Đánh dấu nét màu xanh lá – chắc chắn là vật thể (`cv2.GC_FGD`) |
| **Kéo chuột phải** | Đánh dấu nét màu đỏ – chắc chắn là nền (`cv2.GC_BGD`) |
| **Phím `g` hoặc `SPACE`** | Chạy lại GrabCut (`GC_INIT_WITH_MASK`) và cập nhật ảnh xem trước |
| **Phím `]` / `[` (hoặc `+` / `-`)** | Tăng / giảm bán kính nét cọ (từ `2px` đến `40px`) |
| **Phím `r`** | Đặt lại mặt nạ và nét vẽ về kết quả ROI ban đầu |
| **Phím `s` hoặc `ENTER`** | Xác nhận hoàn tất và lưu toàn bộ 5 tệp đầu ra |
| **Phím `q` hoặc `ESC`** | Hủy thao tác và thoát chương trình |

*Bảng 2.3. Bảng điều khiển chuột và phím tắt trong chế độ tinh chỉnh tương tác*

---

## CHƯƠNG 3. CÀI ĐẶT, THỰC NGHIỆM VÀ ĐÁNH GIÁ KẾT QUẢ

Chương 3 trình bày chi tiết môi trường phát triển, các điểm nâng cấp so với đoạn mã khởi đầu, phần cài đặt các hàm xử lý chính, kết quả kiểm thử tự động cũng như số liệu thực nghiệm định lượng trên các ảnh mẫu.

### 3.1. Môi trường phát triển

| Công nghệ / Công cụ | Phiên bản / Vai trò trong dự án |
| :--- | :--- |
| **Hệ điều hành** | Windows (64-bit) |
| **Python** | Python 3.14.6 (Anaconda) – Ngôn ngữ lập trình chính |
| **OpenCV (`cv2`)** | Thực thi `cv2.grabCut`, chọn ROI, xử lý hình thái học, làm mượt Gaussian, mã hóa/giải mã ảnh và giao diện tương tác |
| **NumPy** | Xử lý mảng đa chiều, mặt nạ nhị phân, tính toán Alpha Blending và đo chỉ số IoU/Dice |
| **Matplotlib** | Vẽ sơ đồ kiến trúc và tổng hợp biểu đồ kết quả thực nghiệm cho báo cáo |
| **Tkinter** | Hộp thoại chọn tệp đồ họa chuẩn của Python khi không truyền `--input` |

*Bảng 3.1. Công nghệ và công cụ phát triển*

### 3.2. Nâng cấp từ mã nguồn ban đầu lên phiên bản hoàn thiện

So với đoạn mã nguồn ban đầu chỉ gồm khoảng 80 dòng chạy một lần cố định trên `input.jpg`, phiên bản hoàn thiện `tach_nen_grabcut.py` đã khắc phục triệt để các lỗi và bổ sung nhiều tính năng quan trọng theo hướng OpenCV truyền thống (Bảng 3.2).

| Hạng mục | Mã nguồn ban đầu | Phiên bản hoàn thiện (`tach_nen_grabcut.py`) |
| :--- | :--- | :--- |
| **Cú pháp & cấu trúc** | Bị lỗi thụt lề ở hai khối `if`; import thừa `os`; viết dạng script tuần tự | Chuẩn hóa cú pháp, chia hàm đơn nhiệm, bổ sung `dataclass` cấu hình và docstring |
| **Đường dẫn Unicode** | Dùng `cv2.imread`/`imwrite` dễ lỗi khi đường dẫn có dấu tiếng Việt | Dùng `np.fromfile` + `cv2.imdecode` và `cv2.imencode` + `tofile` |
| **Chọn ảnh đầu vào** | Viết cứng `"input.jpg"` | Hỗ trợ `--input`, tự động nhận `input.jpg`, hoặc mở hộp thoại chọn ảnh |
| **Ảnh độ phân giải cao** | Xử lý và hiển thị ở kích thước gốc gây chậm và tràn màn hình | Thu phóng tối ưu theo `--max-work-size` (1200px) và cửa sổ `WINDOW_NORMAL` |
| **Tinh chỉnh kết quả** | Chỉ chạy 1 lần `GC_INIT_WITH_RECT` | Bổ sung giao diện vẽ cọ giữ/xóa, cập nhật tức thì bằng `GC_INIT_WITH_MASK` |
| **Chất lượng biên tách** | Mặt nạ nhị phân cứng `0`/`1`, viền bị răng cưa | Hậu xử lý `MORPH_OPEN` + `MORPH_CLOSE` + `GaussianBlur` làm mượt biên |
| **Đầu ra & tự động hóa** | Xuất 2 tệp (`output_black.jpg`, `output_transparent.png`) | Xuất 5 tệp (thêm `output_white.jpg`, `output_mask.png`, `output_comparison.jpg`) và hỗ trợ `--no-gui` |

*Bảng 3.2. So sánh cải tiến giữa mã nguồn ban đầu và phiên bản hoàn thiện*

### 3.3. Cài đặt các thành phần xử lý cốt lõi

#### 3.3.1. Đọc và ghi ảnh hỗ trợ đường dẫn Unicode tiếng Việt

Trên Windows, các hàm `cv2.imread` và `cv2.imwrite` truyền thống của OpenCV gặp hạn chế với đường dẫn chứa ký tự Unicode (ví dụ tên thư mục `Tách vật thể khỏi nền` hoặc tên tệp tiếng Việt có dấu). Chương trình giải quyết bằng cách đọc/ghi luồng byte qua NumPy:

```python
def read_image_unicode(path: str) -> Optional[np.ndarray]:
    if not path or not os.path.isfile(path):
        return None
    try:
        data = np.fromfile(path, dtype=np.uint8)
        if data.size == 0:
            return None
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except OSError:
        return None
```

#### 3.3.2. Tách nền hai giai đoạn và hậu xử lý mặt nạ

Hàm `postprocess_mask` tiếp nhận mặt nạ 4 nhãn từ GrabCut, quy về nhị phân đối tượng (`255`) và nền (`0`), phóng ngược về đúng độ phân giải gốc nếu ảnh đã được thu nhỏ, rồi thực hiện lọc hình thái học và làm mượt biên Gaussian:

```python
def postprocess_mask(
    mask: np.ndarray,
    orig_shape: tuple[int, int],
    morph_kernel: int = 3,
    feather_ksize: int = 5,
) -> tuple[np.ndarray, np.ndarray]:
    raw_fg = np.where((mask == cv2.GC_BGD) | (mask == cv2.GC_PR_BGD), 0, 255).astype(np.uint8)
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
```

#### 3.3.3. Tổng hợp ảnh đầu ra bằng Alpha Blending

Hàm `compose_outputs` sử dụng mặt nạ `alpha_u8` để trộn mượt mà giữa ảnh gốc và màu nền đen hoặc màu nền tùy chỉnh (`--bg-color`), đồng thời tạo ảnh 4 kênh `BGRA` để lưu tệp PNG có độ trong suốt chính xác.

### 3.4. Kiểm thử chức năng và kết quả thực nghiệm

#### 3.4.1. Kiểm thử chức năng tự động

Nhóm xây dựng kịch bản kiểm thử tự động trong tệp `test_grabcut.py` để kiểm tra toàn diện các yêu cầu đề ra. Toàn bộ các kiểm thử đều đạt (Bảng 3.3).

| Mã | Nội dung kiểm thử | Kết quả mong đợi | Kết quả thực tế |
| :--- | :--- | :--- | :--- |
| **TC01** | Kiểm tra cú pháp toàn bộ mã nguồn (`py_compile`) | Không có lỗi cú pháp / thụt lề | Đạt |
| **TC02** | Đọc và ghi ảnh với tên tệp tiếng Việt có dấu (`samples/ảnh_tiếng_việt_có_dấu.jpg`) | Đọc lại đúng kích thước, không trả về `None` | Đạt (`[PASS]`) |
| **TC03** | Tinh chỉnh mặt nạ bằng `run_grabcut_mask` (`GC_INIT_WITH_MASK`) | Cải thiện vùng gán nhãn, không lỗi hội tụ | Đạt (`IoU = 0.9998`) |
| **TC04** | Thực thi CLI `--no-gui --rect` trên 3 ảnh mẫu | Exit code 0, sinh đủ 5 tệp đầu ra, ảnh PNG đủ 4 kênh BGRA | Đạt |
| **TC05** | Hiển thị hướng dẫn tham số dòng lệnh (`--help`) | In đầy đủ các tùy chọn CLI không lỗi mã hóa | Đạt |

*Bảng 3.3. Kịch bản kiểm thử chức năng của hệ thống*

#### 3.4.2. Thực nghiệm định lượng với chỉ số IoU và Dice

Để đánh giá độ chính xác tách nền một cách khách quan, bộ kiểm thử tạo 3 ảnh chuẩn kích thước $640 \times 480$ kèm mặt nạ chuẩn (Ground Truth) và đo hai chỉ số phân đoạn chuẩn trong Thị giác máy tính:
- **IoU (Intersection over Union / Jaccard Index):**
  $$\text{IoU} = \frac{|P \cap G|}{|P \cup G|}$$
- **Hệ số Dice (F1-score):**
  $$\text{Dice} = \frac{2|P \cap G|}{|P| + |G|}$$

Trong đó $P$ là tập điểm ảnh dự đoán thuộc vật thể ($\alpha \ge 128$) và $G$ là tập điểm ảnh chuẩn (Ground Truth). Lưu ý: trên ảnh tổng hợp có nền trơn tuyệt đối, quá trình nén JPEG tạo nhiễu vòng DCT $8 \times 8$ quanh biên khiến ma trận hiệp phương sai của cụm nền bị suy biến nếu nền không có độ biến thiên tự nhiên; do đó các mẫu thử được bổ sung nhiễu cảm biến nhẹ ($\sigma = 2.5$ đến $6.0$) mô phỏng ảnh chụp thực tế. Kết quả đo thực nghiệm được tổng hợp trong Bảng 3.4 và minh họa trực quan trong Hình 3.1.

| Mẫu ảnh thực nghiệm | Kích thước | Chỉ số IoU | Chỉ số Dice | Thời gian thuật toán (ms) | Thời gian chạy CLI (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Mẫu 1 (Nền trơn, tương phản cao)** | 640×480 | 0.9703 | 0.9849 | 525.8 | 962.9 |
| **Mẫu 2 (Nền gradient + nhiễu Gaussian)** | 640×480 | 0.9820 | 0.9909 | 521.6 | 954.1 |
| **Mẫu 3 (Đường dẫn Unicode tiếng Việt)** | 640×480 | 0.9877 | 0.9938 | 523.4 | 977.3 |

*Bảng 3.4. Kết quả đo lường thực nghiệm định lượng trên 3 ảnh mẫu*

![Hình 3.1. Kết quả thực nghiệm tách vật thể khỏi nền trên 3 mẫu kiểm thử](report_images/hinh_3_1_ket_qua_thuc_nghiem.png)

*Hình 3.1. Kết quả thực nghiệm tách vật thể khỏi nền trên 3 mẫu kiểm thử*

Kết quả lưới đối chiếu 2×2 tự động xuất ra từ chương trình cho Mẫu 1 được thể hiện ở Hình 3.2, cho thấy vùng chọn ROI, mặt nạ Alpha mượt viền cùng hai phiên bản ghép nền đen và nền trắng sạch sẽ, không còn đốm nhiễu xung quanh.

![Hình 3.2. Ảnh lưới đối chiếu 2x2 kết quả tách nền](report_images/output_comparison.jpg)

*Hình 3.2. Ảnh lưới đối chiếu 2×2 kết quả tách nền (`output_comparison.jpg`)*

### 3.5. Đánh giá và hướng phát triển

#### 3.5.1. Kết quả đạt được

Hệ thống đã hoàn thiện đầy đủ quy trình tách vật thể khỏi nền theo hướng OpenCV truyền thống: sửa hoàn toàn lỗi mã nguồn gốc, hỗ trợ đường dẫn tiếng Việt trên Windows, tự động tối ưu kích thước xử lý, bổ sung giao diện vẽ cọ tinh chỉnh tương tác trực quan, áp dụng hậu xử lý hình thái học và làm mượt biên Gaussian. Qua thực nghiệm định lượng trên 3 bộ mẫu kiểm thử, thuật toán đạt độ chính xác cao (**IoU từ 0.9703 đến 0.9877**, **Dice trên 0.984**, và đạt **0.9998** khi có thêm nét cọ tinh chỉnh) với thời gian xử lý trung bình khoảng **0.6 – 0.7 giây/ảnh** trên CPU.

#### 3.5.2. Hạn chế và hướng phát triển

Do bản chất thuật toán GrabCut dựa trên mô hình thống kê màu GMM và đường cắt rời rạc trên đồ thị, phương pháp vẫn gặp khó khăn với:
1. Vật thể có màu sắc trùng khớp gần hoàn toàn với nền ở vùng biên.
2. Chi tiết cực mảnh như sợi tóc bay, lông thú hoặc vật liệu bán trong suốt (thủy tinh, khói).
3. Vẫn cần người dùng khoanh vùng ROI hoặc truyền tọa độ `--rect` thay vì nhận diện đối tượng tự động.

Trong giai đoạn tiếp theo, đề tài có thể mở rộng theo các hướng:
- Kết hợp **tách siêu điểm ảnh (SLIC Superpixels)** hoặc ước lượng bản đồ nổi (**Saliency Map**) theo hướng xử lý ảnh truyền thống để gợi ý ROI tự động mà không cần khoanh chuột.
- Bổ sung thuật toán **Closed-Form Matting** hoặc **KNN Matting** để ước lượng độ mờ alpha mịn hơn cho vùng tóc và vật bán trong suốt.
- Xây dựng giao diện đồ họa hoàn chỉnh (PyQt/Tkinter) hỗ trợ kéo-thả ảnh, thanh trượt điều chỉnh trực tiếp tham số `--morph-kernel`, `--feather` và xử lý hàng loạt thư mục ảnh.

---

## TÀI LIỆU THAM KHẢO

[1] Carsten Rother, Vladimir Kolmogorov, Andrew Blake, *"GrabCut: Interactive Foreground Extraction using Iterated Graph Cuts"*, ACM Transactions on Graphics (SIGGRAPH), Vol. 23, No. 3, pp. 309–314, 2004.

[2] Yuri Y. Boykov, Marie-Pierre Jolly, *"Interactive Graph Cuts for Optimal Boundary & Region Segmentation of Objects in N-D Images"*, Proceedings of the IEEE International Conference on Computer Vision (ICCV), Vol. 1, pp. 105–112, 2001.

[3] Rafael C. Gonzalez, Richard E. Woods, *Digital Image Processing*, Fourth Edition, Pearson, 2018.

[4] Gary Bradski, Adrian Kaehler, *Learning OpenCV 3: Computer Vision in C++ with the OpenCV Library*, O'Reilly Media, 2016.

[5] OpenCV Documentation, *Interactive Foreground Extraction using GrabCut Algorithm*, https://docs.opencv.org/4.x/d8/d83/tutorial_py_grabcut.html, truy cập 12/2026.

[6] OpenCV Reference Manual, *cv::grabCut & Morphological Transformations*, https://docs.opencv.org/4.x/d3/d47/group__imgproc__segmentation.html, truy cập 12/2026.
