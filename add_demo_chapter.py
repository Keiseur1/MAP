"""
Crop anh demo va them vao file Word bao cao
Chuong 7: Demo He Thong - Minh hoa tung chuc nang
"""
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image, ImageDraw, ImageFont
import os, io

# ===================== PATHS =====================
WORD_PATH  = r"C:\Workspace\DUT\Ki5\PBL2\MAP\BaoCao_PBL2_BanDoDaNang.docx"
IMG_DIR    = r"C:\Workspace\DUT\Ki5\PBL2\MAP\demo_images"
CROP_DIR   = r"C:\Workspace\DUT\Ki5\PBL2\MAP\demo_images\cropped"
os.makedirs(CROP_DIR, exist_ok=True)

# ===================== CROP ảnh (cắt bỏ taskbar và viền) =====================
# Vùng app: bỏ taskbar dưới, bỏ viền Windows title bar nếu cần
# App window nằm ở khoảng (0, 0) đến (1393, 800) trên màn hình 1920x1080
# Title bar + toolbar: ~80px trên, taskbar: ~40px dưới
APP_CROP = (0, 0, 940, 800)   # Chỉ lấy phần bản đồ (không có panel phải)
FULL_CROP = (0, 0, 1393, 800) # Toàn bộ app (bao gồm panel phải)

def crop_save(src_name, dest_name, box=None, label=None):
    src = os.path.join(IMG_DIR, src_name)
    dst = os.path.join(CROP_DIR, dest_name)
    if not os.path.exists(src):
        print(f"  [!] Not found: {src_name}")
        return dst
    img = Image.open(src)
    if box:
        img = img.crop(box)
    # Resize nếu quá lớn (max width 1200px để không chiếm quá nhiều trong Word)
    if img.width > 1200:
        ratio = 1200 / img.width
        img = img.resize((1200, int(img.height * ratio)), Image.LANCZOS)
    img.save(dst, quality=92)
    print(f"  Cropped: {dest_name} -> {img.size}")
    return dst

print("=== Cropping screenshots ===")
# Toàn bộ app window (không lấy taskbar)
crop_save("01_ban_do_tong_the.png",  "c1_tong_the.png",    box=(0, 0, 940, 800))
crop_save("02_zoom_trung_tam.png",   "c2_zoom.png",         box=(0, 0, 1393, 800))
crop_save("03_hover_tooltip.png",    "c3_tooltip.png",      box=(0, 0, 940, 800))
crop_save("04_dark_mode.png",        "c4_dark.png",         box=(0, 0, 940, 800))
crop_save("05_dark_mode_zoom.png",   "c5_dark_zoom.png",    box=(0, 0, 940, 800))
crop_save("06_light_mode_reset.png", "c6_reset.png",        box=(0, 0, 940, 800))

# Panel bên phải chỉ (ETA + danh sách chặng)
crop_save("01_ban_do_tong_the.png",  "c7_panel_eta.png",    box=(960, 80, 1393, 800))
crop_save("01_ban_do_tong_the.png",  "c8_banner_route.png", box=(350, 90, 820, 140))
crop_save("02_zoom_trung_tam.png",   "c9_traffic_colors.png", box=(0, 150, 940, 600))

print("\n=== Done cropping ===\n")

# ===================== HELPER FUNCTIONS =====================
def set_font(run, name='Times New Roman', size=13, bold=False, italic=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_heading(doc, text, level=1, numbering=None, center=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after  = Pt(6)
    full = f"{numbering} {text}" if numbering else text
    run = p.add_run(full)
    if level == 1:
        set_font(run, 'Times New Roman', 14, bold=True)
    elif level == 2:
        set_font(run, 'Times New Roman', 13, bold=True)
    else:
        set_font(run, 'Times New Roman', 13, italic=True)
    return p

def add_body(doc, text, indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(5)
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.27)
    run = p.add_run(text)
    set_font(run, 'Times New Roman', 13)
    return p

def add_bullet(doc, text, level=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.left_indent      = Cm(1.27 + level * 0.63)
    p.paragraph_format.first_line_indent = Cm(-0.63)
    run = p.add_run("• " + text)
    set_font(run, 'Times New Roman', 13)
    return p

def add_image(doc, img_path, caption=None, width_cm=14.0):
    """Thêm ảnh vào Word với caption bên dưới"""
    if not os.path.exists(img_path):
        p = doc.add_paragraph()
        run = p.add_run(f"[Ảnh không tìm thấy: {img_path}]")
        set_font(run, 'Times New Roman', 11, italic=True, color=(150, 0, 0))
        return
    # Thêm ảnh
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after  = Pt(2)
    run = p_img.add_run()
    run.add_picture(img_path, width=Cm(width_cm))
    # Caption
    if caption:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after  = Pt(10)
        run_cap = p_cap.add_run(caption)
        set_font(run_cap, 'Times New Roman', 11, italic=True, color=(80, 80, 80))

def add_page_break(doc):
    doc.add_page_break()

def add_divider(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run("─" * 60)
    set_font(run, 'Times New Roman', 9, color=(180, 180, 180))
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ===================== MỞ FILE WORD HIỆN TẠI =====================
print("Opening existing Word file...")
doc = Document(WORD_PATH)

# Thêm page break trước chương mới
add_page_break(doc)

# ===================== CHƯƠNG 7: DEMO HỆ THỐNG =====================
add_heading(doc, "DEMO HỆ THỐNG – MINH HỌA CÁC CHỨC NĂNG", level=1,
            numbering="CHƯƠNG 7.", center=False)

add_body(doc,
    "Chương này trình bày minh họa trực quan các chức năng của ứng dụng Bản đồ Đà Nẵng "
    "thông qua các ảnh chụp màn hình (screenshots) thực tế từ hệ thống đang chạy. "
    "Mỗi mục mô tả một nhóm chức năng kèm theo hình ảnh minh họa cụ thể.")

# ─────────────────────────────────────────────
# 7.1  Màn hình tổng quan ban đầu
# ─────────────────────────────────────────────
add_heading(doc, "Màn hình tổng quan – Bản đồ Đà Nẵng", level=2, numbering="7.1.")

add_body(doc,
    "Khi khởi động, ứng dụng hiển thị toàn cảnh bản đồ TP. Đà Nẵng với mạng lưới đường "
    "được tô màu theo mật độ giao thông thời gian thực. Bên phải là panel \"Chỉ đường Google Maps\" "
    "cho phép chọn điểm xuất phát (A) và điểm đến (B). Phía trên là thanh công cụ chính và "
    "thanh chip danh mục để lọc nhanh địa điểm theo loại (Nhà hàng, Khách sạn, Bãi biển, v.v.).")

add_body(doc,
    "Hệ thống tự động tính toán và hiển thị tuyến đường tối ưu ngay khi người dùng "
    "xác nhận hai điểm A và B. Màu sắc trên các đoạn đường phản ánh mật độ giao thông: "
    "xanh (thông thoáng), vàng (đông vừa), cam (ùn ứ), đỏ (tắc đường).")

add_image(doc,
    os.path.join(CROP_DIR, "c1_tong_the.png"),
    "Hình 7.1 – Màn hình tổng quan bản đồ Đà Nẵng khi khởi động ứng dụng")

# ─────────────────────────────────────────────
# 7.2  Chức năng tìm đường A*
# ─────────────────────────────────────────────
add_heading(doc, "Chức năng tìm đường tối ưu (Thuật toán A*)", level=2, numbering="7.2.")

add_body(doc,
    "Đây là chức năng cốt lõi của hệ thống. Người dùng chọn điểm A (điểm xuất phát) và "
    "điểm B (điểm đến) bằng cách nhấp chuột trực tiếp trên bản đồ hoặc chọn từ danh sách "
    "dropdown trong panel bên phải. Hệ thống tức thì tính toán và hiển thị:")
add_bullet(doc, "Tuyến đường tối ưu (màu xanh đậm) vẽ trực tiếp trên bản đồ")
add_bullet(doc, "ETA (thời gian ước tính) hiển thị nổi bật ở panel bên phải (vd: \"10 phút\")")
add_bullet(doc, "Tổng khoảng cách (vd: \"2921 m\") và thời gian dự kiến đến")
add_bullet(doc, "Banner tuyến đường nổi phía trên bản đồ: thời gian + khoảng cách + nút Mô phỏng")
add_bullet(doc, "Danh sách chi tiết các chặng di chuyển: tên đường, khoảng cách, thời gian từng đoạn")
add_bullet(doc, "So sánh hai phương án: Nhanh nhất (A* theo thời gian) và Ngắn nhất (A* theo khoảng cách)")

add_body(doc,
    "Ví dụ minh họa: Tuyến đường từ Cảng Hàng không Quốc tế Đà Nẵng → Cầu Rồng (Vòm Rồng Vàng) "
    "theo chế độ ô tô. Thuật toán A* tìm được tuyến nhanh nhất (10 phút, 2921 m) đi qua các "
    "trục đường Nguyễn Văn Linh → Nguyễn Tri Phương → Phan Thanh → Điện Biên Phủ, và tuyến "
    "ngắn nhất (11 phút, 2676 m) đi theo hướng khác. Hệ thống cảnh báo \"Có đoạn ùn ứ\" "
    "khi phát hiện giao thông đông trên tuyến.")

add_image(doc,
    os.path.join(CROP_DIR, "c2_zoom.png"),
    "Hình 7.2 – Tìm đường từ Sân bay Đà Nẵng đến Cầu Rồng: tuyến đường A* hiển thị trực tiếp trên bản đồ")

# Panel ETA
add_body(doc,
    "Panel bên phải hiển thị đầy đủ thông tin: ETA (10 phút), tổng khoảng cách (2921 m), "
    "thời gian dự kiến đến, trạng thái giao thông (\"Có đoạn ùn ứ\"), và hai nút để chuyển "
    "đổi giữa tuyến \"Nhanh nhất\" (10 ph – 2921 m) và \"Ngắn nhất\" (11 ph – 2676 m).")

add_image(doc,
    os.path.join(CROP_DIR, "c7_panel_eta.png"),
    "Hình 7.3 – Panel thông tin ETA và danh sách các chặng di chuyển chi tiết")

# ─────────────────────────────────────────────
# 7.3  Mô phỏng giao thông & màu sắc
# ─────────────────────────────────────────────
add_heading(doc, "Mô phỏng giao thông và hiển thị màu sắc", level=2, numbering="7.3.")

add_body(doc,
    "Hệ thống mô phỏng mật độ giao thông động trên toàn bộ mạng lưới đường bộ Đà Nẵng. "
    "Mỗi đoạn đường được tô màu theo hệ số tắc nghẽn thời gian thực, cập nhật liên tục "
    "mỗi 2.5 giây để phản ánh biến động giao thông trong ngày.")

add_body(doc,
    "Hệ thống phân biệt rõ ràng các khu vực và tuyến đường có đặc điểm giao thông khác nhau:")
add_bullet(doc, "Màu xanh lá: Đường thông thoáng – hệ số ≤ 1.25 (vd: đường nội khu dân cư lúc sáng sớm)")
add_bullet(doc, "Màu vàng: Mật độ trung bình – hệ số 1.25–1.7 (vd: các trục đường lớn ban ngày)")
add_bullet(doc, "Màu cam: Đông đúc, ùn ứ – hệ số 1.7–2.2 (vd: giờ cao điểm sáng và chiều)")
add_bullet(doc, "Màu đỏ: Tắc đường – hệ số > 2.2 (vd: cầu Rồng lúc 7-9h, 17-19h)")

add_image(doc,
    os.path.join(CROP_DIR, "c9_traffic_colors.png"),
    "Hình 7.4 – Mạng lưới đường Đà Nẵng với màu sắc giao thông động: xanh, vàng, cam, đỏ")

add_body(doc,
    "Widget \"Giao thông theo thời gian thực\" ở góc dưới bản đồ cho phép người dùng chuyển "
    "đổi giữa hai chế độ: Giao thông thực (dựa theo giờ hệ thống) và Giao thông điển hình "
    "(mô phỏng pattern giao thông theo ngày/giờ tùy chọn, tương tự tính năng \"Dự kiến giao thông\" của Google Maps).")

# ─────────────────────────────────────────────
# 7.4  Tìm kiếm và Chip danh mục
# ─────────────────────────────────────────────
add_heading(doc, "Chức năng tìm kiếm và bộ lọc danh mục", level=2, numbering="7.4.")

add_body(doc,
    "Thanh tìm kiếm nổi (Floating Search Bar) ở góc trên bên trái cho phép người dùng tìm kiếm "
    "địa điểm theo tên với gợi ý tự động (autocomplete). Khi nhập từ khóa, hệ thống lọc và "
    "gợi ý các địa điểm phù hợp trong cơ sở dữ liệu hơn 310 nút. Nhấn Enter hoặc chọn gợi ý "
    "sẽ zoom bản đồ đến vị trí địa điểm đó với hiệu ứng flash nhận biết.")

add_body(doc,
    "Phía dưới thanh tìm kiếm là thanh chip danh mục với các bộ lọc nhanh:")
add_bullet(doc, "🍴 Nhà hàng: Mộc Quán Seafood, Bếp Cuốn Michelin, Pizza 4P's...")
add_bullet(doc, "🏨 Khách sạn: Mường Thanh Luxury, Four Points by Sheraton...")
add_bullet(doc, "🏖️ Bãi biển: Bãi Mỹ Khê, Bãi tắm Phạm Văn Đồng...")
add_bullet(doc, "🏰 Bà Nà Hills: Sun World Ba Na Hills, Cầu Vàng Bàn Tay Phật")
add_bullet(doc, "🛕 Linh Ứng, 🗿 Ngũ Hành Sơn, ⛰️ Hải Vân, 🎡 Sun Wheel, 🚌 Bến Xe...")

add_image(doc,
    os.path.join(CROP_DIR, "c8_banner_route.png"),
    "Hình 7.5 – Banner tuyến đường nổi: hiển thị ETA, khoảng cách và trạng thái giao thông")

# ─────────────────────────────────────────────
# 7.5  Zoom và điều hướng bản đồ
# ─────────────────────────────────────────────
add_heading(doc, "Điều hướng và phóng to / thu nhỏ bản đồ", level=2, numbering="7.5.")

add_body(doc,
    "Bản đồ hỗ trợ đầy đủ các thao tác điều hướng quen thuộc:")
add_bullet(doc, "Zoom: Cuộn chuột để phóng to / thu nhỏ. Double-click để zoom nhanh. Nút +/− ở góc dưới phải.")
add_bullet(doc, "Pan (kéo bản đồ): Giữ và kéo chuột trái để di chuyển vùng hiển thị.")
add_bullet(doc, "La bàn tương tác: Nhấp vào la bàn góc trên phải để về trung tâm Đà Nẵng.")
add_bullet(doc, "Phím tắt: R (reset về trung tâm), F (fit toàn cảnh), +/- (zoom), Esc (xóa tuyến).")
add_bullet(doc, "Thước đo tỉ lệ: Góc dưới trái, cập nhật tự động theo mức zoom (100m / 200m / 500m / 1km).")

add_body(doc,
    "Khi zoom vào đủ gần, nhãn tên đường xuất hiện rõ ràng trên từng đoạn đường. "
    "Các biểu tượng địa danh (emoji) và nhãn địa điểm cũng được hiển thị theo lớp. "
    "Tooltip card nổi xuất hiện khi di chuột qua nút hoặc cạnh đường, cung cấp thông tin "
    "chi tiết: tên địa điểm, loại địa điểm, số kết nối, tốc độ hiện tại và trạng thái giao thông.")

add_image(doc,
    os.path.join(CROP_DIR, "c5_dark_zoom.png"),
    "Hình 7.6 – Bản đồ được zoom vào khu vực phía Nam với tên đường và điểm du lịch hiển thị rõ")

# ─────────────────────────────────────────────
# 7.6  Bộ lọc nâng cao
# ─────────────────────────────────────────────
add_heading(doc, "Các bộ lọc tuyến đường nâng cao", level=2, numbering="7.6.")

add_body(doc,
    "Thanh công cụ dưới cùng cung cấp các tùy chọn nâng cao để cá nhân hóa tuyến đường:")

add_bullet(doc, "Tránh Cầu Rồng: Khi tích chọn, thuật toán A* sẽ loại bỏ hoàn toàn nút Cầu Rồng "
           "khỏi đồ thị, buộc tìm tuyến thay thế qua các cầu khác (Sông Hàn, Trần Thị Lý, Thuận Phước).")
add_bullet(doc, "Tránh điểm kẹt xe: Loại bỏ các cạnh có hệ số giao thông vượt ngưỡng (≥ 2.0) "
           "khỏi đồ thị tìm kiếm, ưu tiên đường thoáng hơn dù có thể đi xa hơn.")
add_bullet(doc, "So sánh lộ trình: Hiển thị đồng thời tuyến thay thế (màu xám mờ) trên bản đồ "
           "để người dùng so sánh trực quan với tuyến tối ưu.")
add_bullet(doc, "Dùng mét / km: Chuyển đổi đơn vị hiển thị khoảng cách trong toàn bộ giao diện.")
add_bullet(doc, "Lưới tọa độ: Hiển thị lưới tọa độ pixel để tham khảo vị trí trong quá trình phát triển.")

add_body(doc,
    "Ba chế độ phương tiện được hỗ trợ với tốc độ cơ sở khác nhau: "
    "🚗 Ô tô (40 km/h), 🛵 Xe máy (35 km/h), 🚶 Đi bộ (5 km/h). "
    "Mỗi chế độ sẽ tính lại ETA và thứ tự ưu tiên đường phù hợp với loại phương tiện.")

# ─────────────────────────────────────────────
# 7.7  Mô phỏng điều hướng GPS
# ─────────────────────────────────────────────
add_heading(doc, "Mô phỏng điều hướng GPS (Navigation Simulation)", level=2, numbering="7.7.")

add_body(doc,
    "Chức năng \"Mô phỏng GPS\" cho phép người dùng xem mô phỏng di chuyển của phương tiện "
    "theo tuyến đường đã tìm. Khi nhấn nút \"▶ Mô phỏng\" trên banner tuyến đường:")
add_bullet(doc, "Một icon phương tiện xuất hiện tại điểm A và di chuyển mượt mà dọc theo tuyến đường.")
add_bullet(doc, "Animation sử dụng phép nội suy tuyến tính giữa các điểm, tốc độ mô phỏng "
           "tương ứng với tốc độ thực tế của phương tiện được chọn.")
add_bullet(doc, "Icon phương tiện tự động xoay theo hướng di chuyển để tăng tính chân thực.")
add_bullet(doc, "Có thể nhấn nút để dừng hoặc khởi động lại mô phỏng bất kỳ lúc nào.")

add_body(doc,
    "Tính năng này hữu ích để kiểm tra trực quan tính hợp lệ của tuyến đường trước khi "
    "thực hiện hành trình thực tế, và tạo trải nghiệm người dùng sinh động, trực quan.")

add_image(doc,
    os.path.join(CROP_DIR, "c6_reset.png"),
    "Hình 7.7 – Chế độ xem toàn cảnh bản đồ Đà Nẵng với tuyến đường A* và mật độ giao thông")

# ─────────────────────────────────────────────
# 7.8  Các tính năng bổ sung
# ─────────────────────────────────────────────
add_heading(doc, "Các tính năng tiện ích bổ sung", level=2, numbering="7.8.")

add_body(doc,
    "Ngoài các chức năng chính, hệ thống còn cung cấp các tính năng tiện ích:")

add_body(doc, "a) Đảo chiều A⇄B:", indent=False)
add_body(doc,
    "Nút \"⇄ Đảo A↔B\" trên toolbar hoán đổi điểm xuất phát và điểm đến, "
    "thuật toán lập tức tính lại tuyến đường theo chiều ngược lại.", indent=False)

add_body(doc, "b) Copy lộ trình:", indent=False)
add_body(doc,
    "Nút \"Copy lộ trình\" xuất toàn bộ hướng dẫn di chuyển dạng văn bản vào clipboard, "
    "bao gồm danh sách các chặng, khoảng cách, thời gian và tổng hợp toàn tuyến.", indent=False)

add_body(doc, "c) Lưu ảnh bản đồ:", indent=False)
add_body(doc,
    "Nút \"Lưu ảnh\" cho phép xuất bản đồ hiện tại (cùng với tuyến đường đang hiển thị) "
    "ra file PNG với chất lượng cao để lưu trữ hoặc chia sẻ.", indent=False)

add_body(doc, "d) Danh mục địa điểm (416 entries):", indent=False)
add_body(doc,
    "Hộp thoại \"Danh mục địa điểm\" liệt kê toàn bộ 416 nút trong đồ thị dạng bảng "
    "với ID, tên địa điểm, tọa độ, và bậc (số kết nối) của mỗi nút, "
    "hỗ trợ tra cứu và kiểm tra dữ liệu đồ thị.", indent=False)

add_body(doc, "e) Lớp hiển thị (Map Layers):", indent=False)
add_body(doc,
    "Menu \"🥞 Lớp\" trên thanh tìm kiếm cho phép bật/tắt độc lập ba lớp: "
    "lớp giao thông (màu sắc mật độ), lớp địa danh & POI, và lớp nhãn tên đường.", indent=False)

# ─────────────────────────────────────────────
# Tổng kết chương
# ─────────────────────────────────────────────
add_divider(doc)
add_body(doc,
    "Tóm lại, ứng dụng Bản đồ Đà Nẵng đã hiện thực thành công một hệ thống tìm đường "
    "tương tác đầy đủ tính năng, từ thuật toán tối ưu (A*) đến giao diện người dùng "
    "trực quan theo phong cách Google Maps. Hệ thống đáp ứng tốt tất cả yêu cầu chức năng "
    "đề ra ban đầu và mở ra nhiều hướng phát triển thú vị trong tương lai.")

# ===================== LƯU FILE =====================
print("Saving updated Word file...")
doc.save(WORD_PATH)
print(f"Done! File saved: {WORD_PATH}")
print(f"File size: {os.path.getsize(WORD_PATH):,} bytes")
