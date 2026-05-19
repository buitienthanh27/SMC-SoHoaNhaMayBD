# -*- coding: utf-8 -*-
"""Build SRS_CPNX_MES_v2.0.docx from the design discussion."""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── style helpers ──────────────────────────────────────────────────
BRAND = RGBColor(0x14, 0x54, 0xA3)
INK_900 = RGBColor(0x0A, 0x01, 0x01)
INK_600 = RGBColor(0x4B, 0x55, 0x63)
GREEN = RGBColor(0x13, 0x8A, 0x4A)
RED = RGBColor(0xDB, 0x22, 0x22)
GOLD = RGBColor(0xBE, 0x9C, 0x79)

def set_run(run, *, size=11, bold=False, italic=False, color=None, font='Calibri'):
    run.font.name = font
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color

def shade_cell(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tc_pr.append(shd)

def add_h(doc, text, level=1):
    h = doc.add_heading('', level=level)
    r = h.add_run(text)
    r.font.color.rgb = BRAND if level <= 2 else INK_900
    r.font.name = 'Calibri'
    return h

def add_p(doc, text='', *, bold=False, italic=False, size=11, color=None, indent=None):
    p = doc.add_paragraph()
    if indent: p.paragraph_format.left_indent = Cm(indent)
    if not text:
        return p
    r = p.add_run(text)
    set_run(r, size=size, bold=bold, italic=italic, color=color)
    return p

def add_kv(doc, label, value, *, label_w=4.5):
    p = doc.add_paragraph()
    r1 = p.add_run(f'{label}: ')
    set_run(r1, bold=True, size=11)
    r2 = p.add_run(str(value))
    set_run(r2, size=11)
    return p

def add_bullet(doc, text, *, level=0, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        set_run(r1, bold=True)
        r2 = p.add_run(text)
        set_run(r2)
    else:
        r = p.add_run(text)
        set_run(r)
    return p

def add_callout(doc, text, *, kind='info'):
    """Boxed callout via single-cell table"""
    t = doc.add_table(rows=1, cols=1)
    t.autofit = True
    cell = t.rows[0].cells[0]
    fill = {'info':'EAF1FB','warn':'F7F1E9','success':'E6F5EE','danger':'FDE8E8'}.get(kind,'F7F7F8')
    shade_cell(cell, fill)
    p = cell.paragraphs[0]
    icon = {'info':'ℹ ','warn':'⚠ ','success':'✓ ','danger':'✕ '}.get(kind, '')
    r = p.add_run(icon + text)
    set_run(r, size=10.5)
    return t

def add_table(doc, headers, rows, *, widths=None):
    t = doc.add_table(rows=1+len(rows), cols=len(headers))
    t.style = 'Light Grid Accent 1'
    # header
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ''
        p = c.paragraphs[0]
        r = p.add_run(h)
        set_run(r, bold=True, size=10, color=RGBColor(0xFF,0xFF,0xFF))
        shade_cell(c, '1454A3')
    # rows
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]
            c.text = ''
            p = c.paragraphs[0]
            r = p.add_run(str(val))
            set_run(r, size=10)
            if ri % 2 == 0:
                shade_cell(c, 'F7F7F8')
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    return t

# ── doc init ──────────────────────────────────────────────────────
doc = Document()
# margins
for section in doc.sections:
    section.left_margin = Cm(2.0); section.right_margin = Cm(2.0)
    section.top_margin = Cm(1.8); section.bottom_margin = Cm(1.8)

# default style
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

# ═══════════════════════════════════════════════════════════════════
# COVER
# ═══════════════════════════════════════════════════════════════════
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('CÔNG TY TNHH MTV XUẤT NHẬP KHẨU 2-9 ĐẮK LẮK')
set_run(r, size=12, bold=True, color=INK_600)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Sản phẩm: Cà phê nhân xanh (Green Coffee Bean)')
set_run(r, size=11, italic=True, color=INK_600)

doc.add_paragraph()

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('ĐẶC TẢ YÊU CẦU HỆ THỐNG')
set_run(r, size=20, bold=True, color=BRAND)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Software Requirements Specification (SRS)')
set_run(r, size=12, italic=True, color=INK_600)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Hệ thống Quản lý Sản xuất Cà phê Nhân xanh — CPNX-MES')
set_run(r, size=14, bold=True, color=INK_900)

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Phiên bản 2.0  |  Ngày 07/05/2026  |  Trạng thái: Bản nháp đã thống nhất với khách')
set_run(r, size=11, color=INK_600)

doc.add_paragraph()
add_callout(doc,
    'Phiên bản 2.0 cập nhật so với 1.0 dựa trên các phiên thảo luận với khách hàng SMC ngày 07/05/2026. '
    'Những thay đổi quan trọng: (1) bổ sung entity SiloBatch và HarvestEvent, (2) mở rộng truy xuất tới mức vườn/lô thửa, '
    '(3) thiết kế hệ thống thu thập minh chứng cho chứng nhận EUDR/RFA/4C/UTZ/Organic/Fair Trade, '
    '(4) chuyển từ mô hình 16 form GMP sang 8 module nghiệp vụ schema-driven, '
    '(5) bổ sung công đoạn Nhặt tay (Hand-picking) và Cupping cuối, '
    '(6) chuẩn hóa luồng tiếp nhận theo 3 stage (Trạm cân → QC Entry → Lưu kho), '
    '(7) áp dụng Simexco Design System cho UI.', kind='info')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 0. TÓM TẮT THAY ĐỔI v1.0 → v2.0
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '0. TÓM TẮT THAY ĐỔI SO VỚI v1.0', level=1)
add_p(doc, 'Bảng tóm tắt nhanh các điểm khác biệt giữa SRS v1.0 (28/04/2026) và v2.0 (07/05/2026):')

add_table(doc,
    ['#', 'Hạng mục', 'v1.0', 'v2.0', 'Lý do'],
    [
        ['1', 'Schema truy xuất', 'IntakeReceipt → Lot', 'HarvestEvent → TruckReceipt → SiloBatch → Lot → ProcessRun → BagItem',
         'Khách yêu cầu truy xuất 2 chiều xe ↔ thành phẩm + tới vườn/lô thửa'],
        ['2', 'Tích hợp FMS', 'Không đề cập', 'Pull HarvestEvent qua REST/Webhook',
         'Khách có phần mềm canh tác triển khai song song'],
        ['3', 'UI nhập liệu', '16 form theo GMP01-16', '1 form generic schema-driven (ProcessStageTemplate)',
         'Worker nghĩ theo "máy + lot", không nghĩ theo GMP'],
        ['4', 'Sidebar app', '16 entry GMP', '8 module nghiệp vụ + 4 module chứng nhận',
         'Mô hình BA chuẩn: Actor → UC → Module'],
        ['5', 'Chứng nhận', 'Đề cập EUDR ngắn', 'Module CertificationVault — thu thập minh chứng cho 6 tiêu chuẩn + đối soát vệ tinh',
         'Khách nhấn mạnh: phần mềm là CÔNG CỤ thu thập minh chứng'],
        ['6', 'Công đoạn', 'GMP01-16', 'Bổ sung GMP13b Nhặt tay + QC-Cup Cupping cuối',
         'Đối chiếu infographic Lưu kho & Phân loại của khách'],
        ['7', 'Cổng cân', 'Cân + Kett', 'Bổ sung RFID, Camera OCR, push ERP/WMS tự động',
         'Đối chiếu infographic Quy trình tiếp nhận của khách'],
        ['8', 'Lệnh sản xuất', 'Không có', 'Production Order — quản đốc khởi tạo từ kho NL',
         'Section 1 infographic Lưu kho'],
        ['9', 'Tone UI', 'Chưa định', 'Light theme + navy #1454A3 (Simexco Design System)',
         'Khách chốt rules FE từ dự án Simexco B2B'],
        ['10', 'Ngôn ngữ UI', 'EN/VI mix', 'Thuần tiếng Việt (giữ thuật ngữ ngành)',
         'Người dùng cuối là công nhân/KCS Việt Nam'],
        ['11', 'Tech stack', 'Vue/React + Node', 'ASP.NET Core 8 MVC + WEB_UiBasic (theo rule EcoTech2A)',
         'Tận dụng template nội bộ, đồng bộ với hệ sinh thái EcoTech2A'],
    ],
    widths=[1.0, 3.5, 3.5, 4.5, 4.0])

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 1. TỔNG QUAN HỆ THỐNG & KIẾN TRÚC
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '1. TỔNG QUAN HỆ THỐNG & KIẾN TRÚC', level=1)

add_h(doc, '1.1 Bối cảnh & Mục tiêu', level=2)
add_p(doc,
    'Khách hàng là Công ty TNHH MTV XNK 2-9 Đắk Lắk, vận hành nhà máy chế biến cà phê nhân xanh '
    'theo tiêu chuẩn HACCP. Toàn bộ ghi chép hiện đang thủ công (sổ tay KCS, nhật ký chế biến, '
    'thẻ kho giấy), dẫn đến các vấn đề sau:')
for t in [
    'Không kiểm soát được hao hụt tức thời ở từng công đoạn sản xuất.',
    'Không truy xuất được nguồn gốc nhanh tới vườn/lô thửa khi khách hàng/cơ quan kiểm tra yêu cầu.',
    'Tồn kho không cập nhật thời gian thực; số liệu lệch giữa kho và kế toán.',
    'Nguy cơ mất chứng nhận xuất khẩu (EUDR áp dụng từ 12/2025, Rainforest Alliance, 4C, UTZ) do thiếu hồ sơ số hóa.',
    'Khó tổng hợp gói minh chứng khi đoàn audit yêu cầu — phải đi gom thủ công từ nhiều phòng ban.',
]: add_bullet(doc, t)

add_p(doc, 'Hệ thống CPNX-MES v2.0 cần đạt các mục tiêu cốt lõi sau:', bold=True)
for t in [
    'Số hóa toàn bộ vòng đời lô hàng từ vườn cây → tiếp nhận → chế biến → đóng gói → xuất kho.',
    'Tính toán và cảnh báo tự động tỷ lệ hao hụt/thu hồi ở mỗi công đoạn.',
    'Truy xuất nguồn gốc 2 chiều cấp vườn/lô thửa: từ bao thành phẩm → vườn cây và ngược lại.',
    'Cập nhật tồn kho thời gian thực theo từng loại hàng, từng vị trí kho/silo/pallet.',
    'Tuân thủ HACCP-CNBD: kiểm soát CCP-0/1/2/3/4 và lưu hồ sơ đầy đủ.',
    'Là CÔNG CỤ THU THẬP MINH CHỨNG cho chứng nhận: mọi minh chứng sinh tự động khi vận hành, '
    'đến khi cần xin/duy trì chứng nhận hệ thống tự đóng gói hồ sơ.',
    'Đối soát vệ tinh tự động (Sentinel-2 / WRI Global Forest Watch) cho EUDR.',
]: add_bullet(doc, t)

add_h(doc, '1.2 Kiến trúc Hệ thống', level=2)
add_p(doc, 'Kiến trúc Monolith Modular 3 tier, có khả năng tách microservices khi mở rộng đa nhà máy. Tech stack chốt theo rule nội bộ EcoTech2A:')

add_table(doc,
    ['Tầng', 'Thành phần', 'Công nghệ', 'Ghi chú'],
    [
        ['Presentation', 'Web App văn phòng + tablet', 'ASP.NET Core 8 MVC + Razor + WEB_UiBasic template',
         'Theo rule .agents/rules/tech-stack.md — KHÔNG dùng Vue/React'],
        ['', 'Mobile/Tablet KCS', 'PWA (Progressive Web App, offline-first)',
         'Cùng codebase Razor MVC, ServiceWorker cache'],
        ['', 'Trang QR công khai', 'Razor + cache CDN', 'Không cần đăng nhập'],
        ['Application', 'REST API', 'ASP.NET Core 8 Web API + Service pattern thuần',
         'KHÔNG MediatR/CQRS · KHÔNG FluentValidation'],
        ['', 'Authentication', 'Cookie (Portal) + JWT (API)',
         'AccessToken truyền qua header khi gọi API backend'],
        ['', 'Real-time', 'SignalR', 'Cảnh báo, đồng bộ trạng thái lot'],
        ['', 'Background worker', 'Hosted Service', 'Job đối soát vệ tinh, tính yield, đẩy ERP/WMS'],
        ['Data', 'CSDL chính', 'SQL Server + EF Core', 'Lots, QC, Inventory, ProcessRun'],
        ['', 'Time-series', 'TimescaleDB (giai đoạn 3)', 'Drying logs, IoT sensors'],
        ['', 'Object storage', 'MinIO (on-prem) / S3', 'Ảnh mẫu, hồ sơ lô, ảnh hái, ảnh vệ tinh'],
        ['', 'Search/Audit', 'Elasticsearch (giai đoạn 4)', 'Audit log full-text search'],
        ['Hardware', 'Cân điện tử', 'Mettler / Ohaus · RS232 hoặc Modbus TCP',
         'Tự động đọc Gross/Tare/Net'],
        ['', 'Máy đo độ ẩm', 'Kett · RS232 9600 baud', 'Đọc số đọc Kett, quy đổi sang % ẩm'],
        ['', 'Camera cổng cân', 'IP camera + OCR biển số', 'Auto-fill BSX vào phiếu cân'],
        ['', 'Đầu đọc RFID', 'RFID UHF · WiFi/Ethernet', 'Auto-detect xe/NCC nếu có thẻ'],
        ['', 'Color Sorter', 'CSV export / OPC-UA', 'Tự động import log cuối ca'],
        ['', 'Máy in nhãn', 'Zebra · ZPL over TCP/IP', 'In QR cho bao NL + bao TP'],
        ['', 'Tablet KCS', 'iPad / Android tablet', 'Worklist + form sampling'],
        ['Tích hợp', 'FMS (Farm Mgmt System)', 'REST API / Webhook',
         'Pull HarvestEvent, GPS polygon, ảnh hái'],
        ['', 'EUDR satellite', 'Sentinel-2 / WRI GFW API', 'Job hàng tháng — đối soát mất rừng'],
        ['', 'ERP/WMS hiện hữu', 'REST API / file CSV', 'Đẩy phiếu cân, tồn kho, doanh số'],
        ['', 'Lab ngoài', 'Manual upload + email parser', 'Test Ochratoxin A, dư lượng BVTV'],
    ], widths=[2.5, 3.2, 5.5, 4.5])

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 2. MÔ HÌNH BA: ACTOR → USE CASE → MODULE
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '2. MÔ HÌNH BA: ACTOR → USE CASE → MODULE', level=1)

add_callout(doc,
    'Quan điểm thiết kế thay đổi so với v1.0: tài liệu HACCP-CNBD là tài liệu kiểm soát chất lượng, '
    'KHÔNG phải đặc tả phần mềm. Worker không nghĩ "tôi đang ở GMP06" mà nghĩ "tôi vào máy KT-12 đang chạy lot X". '
    'Vì vậy v2.0 mô hình hóa lại theo Actor → Use Case → Module, với 1 form Nhật ký mẻ duy nhất schema-driven '
    'render theo template stage thay vì 16 form riêng.', kind='info')

add_h(doc, '2.1 Danh sách Actor', level=2)
add_table(doc,
    ['Actor', 'Thiết bị', 'Mật độ thông tin', 'Use case chính'],
    [
        ['Bảo vệ / NV cổng cân', 'Tablet + cân/Kett/RFID/Camera', 'Ít, 1 luồng',
         'UC-01 Tiếp nhận xe (3-stage)'],
        ['Quản đốc / Điều phối SX', 'PC + tablet', 'Cao, dashboard',
         'UC-10 Lập kế hoạch ca · UC-11 Gán lot vào máy · UC-12 Phê duyệt split/merge · UC-13 Tạo Production Order'],
        ['Công nhân vận hành máy', 'Tablet/Mobile (offline)', 'Trung bình, 1 form',
         'UC-20 Check-in máy · UC-21 Ghi mẻ (form generic) · UC-22 Báo sự cố · UC-23 Bàn giao ca'],
        ['KCS', 'Tablet + PC', 'Cao, worklist + form',
         'UC-30 Worklist · UC-31 Lấy mẫu (CCP-0..4 + Cupping) · UC-32 Quyết định lot · UC-33 Mẫu lưu'],
        ['Nhân viên đóng bao', 'PC trạm đóng + máy in', 'Trung bình',
         'UC-40 Tạo lệnh đóng · UC-41 In nhãn QR · UC-42 Cân tịnh từng bao'],
        ['NV nhặt tay', 'Tablet', 'Ít',
         'UC-43 Check-in bàn nhặt · UC-44 Ghi sản lượng nhặt + phế tay'],
        ['Kế toán kho', 'PC', 'Cao, bin card',
         'UC-50 Lệnh xuất theo PO · UC-51 Picking · UC-52 Kiểm kê'],
        ['Trưởng QC / Compliance', 'PC', 'Cao, audit',
         'UC-60 Quản lý chứng nhận · UC-61 Đóng gói hồ sơ audit · UC-62 Theo dõi đối soát vệ tinh'],
        ['Giám đốc', 'PC + mobile', 'Tổng quan',
         'UC-70 Dashboard · UC-71 Báo cáo · UC-72 Phê duyệt cấu hình ngưỡng'],
        ['Khách hàng / Audit', 'Web public', 'Ít',
         'UC-80 Quét QR công khai · UC-81 Tải hồ sơ truy xuất'],
    ], widths=[3.5, 3.5, 3.0, 7.0])

add_h(doc, '2.2 Decomposition theo Module (8 module nghiệp vụ + 4 module chứng nhận)', level=2)
add_p(doc, 'Thay vì 16 form GMP rời rạc trong sidebar, hệ thống tổ chức theo 8 module nghiệp vụ chính '
           'và 4 module chứng nhận:', bold=False)

modules = [
    ('1. TIẾP NHẬN', 'Cổng cân — 3-stage (Trạm cân → QC Entry → Lưu kho/Chế biến sơ cấp)',
     'View Tiếp nhận xe', 'UC-01'),
    ('2. SẢN XUẤT (MES core)', 'Kế hoạch ca · Production Order · Nhật ký mẻ (form generic) · Quản lý lô',
     'planning + shopfloor + lot-tree', 'UC-10..23'),
    ('3. KCS / CHẤT LƯỢNG', 'Worklist KCS · Phiếu kiểm mẫu (template-driven theo CCP) · Cupping cuối · Mẫu lưu',
     'qc', 'UC-30..33'),
    ('4. ĐÓNG GÓI & XUẤT HÀNG', 'Lệnh đóng bao · In nhãn QR + cấp BagItem ID · Lệnh xuất theo PO · Chứng từ XK',
     'packing + dispatch', 'UC-40..50'),
    ('5. KHO', 'Silo & Kho NL (visualization) · Kho thành phẩm (Bin card) · Kiểm kê',
     'silo + inventory', 'UC-51..52'),
    ('6. TRUY XUẤT NGUỒN GỐC', 'Truy xuất xuôi (bao→vườn) · Truy xuất ngược (vườn→bao) · Phả hệ lô · Trang QR công khai',
     'trace-hero + trace-forward + trace-backward + lot-tree + qr-public', 'UC-71..81'),
    ('7. BÁO CÁO / BI', 'Dashboard điều hành · Hao hụt & Yield · KCS trends · Tồn kho',
     'dashboard + reports', 'UC-70..72'),
    ('8. QUẢN TRỊ HỆ THỐNG', 'Master data (NCC, vùng, máy, SKU, kho, ProcessStageTemplate) · RBAC · Cấu hình ngưỡng · Audit log',
     'master-data', '—'),
]
for code, desc, view, uc in modules:
    add_p(doc, code, bold=True, color=BRAND, size=12)
    add_p(doc, desc, indent=0.5)
    add_p(doc, f'View tham chiếu: {view}  |  Use Case: {uc}', indent=0.5, italic=True, color=INK_600, size=10)

add_p(doc)
add_p(doc, 'Module chứng nhận (mới — section riêng):', bold=True, color=BRAND)
cert_modules = [
    ('A. KHO MINH CHỨNG', 'Bảng yêu cầu minh chứng × tiêu chuẩn (EUDR/RFA/4C/UTZ/Organic/Fair Trade) — '
     'gắn với Lot/HarvestEvent/Process · trạng thái đầy/thiếu', 'cert-vault', 'UC-60'),
    ('B. TRẠNG THÁI CHỨNG NHẬN', 'Tỷ lệ % sẵn sàng từng tiêu chuẩn toàn nhà máy · việc cần làm để đầy đủ',
     'cert-status', 'UC-60'),
    ('C. ĐỐI SOÁT VỆ TINH (EUDR)', 'Bản đồ plot cảnh báo deforestation · block tự động lot xuất EU · '
     'cross-check Sentinel-2 / WRI GFW', 'cert-eudr', 'UC-62'),
    ('D. HỒ SƠ AUDIT / XUẤT GÓI', 'Một click → ZIP minh chứng + audit log + ảnh vệ tinh + PDF mục lục có ký số PAdES',
     'cert-audit', 'UC-61'),
]
for code, desc, view, uc in cert_modules:
    add_p(doc, code, bold=True, color=GREEN, size=12)
    add_p(doc, desc, indent=0.5)
    add_p(doc, f'View tham chiếu: {view}  |  Use Case: {uc}', indent=0.5, italic=True, color=INK_600, size=10)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 3. SƠ ĐỒ QUY TRÌNH
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '3. SƠ ĐỒ QUY TRÌNH NGHIỆP VỤ', level=1)

add_h(doc, '3.1 Sơ đồ tổng thể — chuỗi 8 chặng truy xuất', level=2)
add_p(doc, 'Mọi kg cà phê phải có chuỗi định danh không đứt đoạn:')
add_callout(doc,
    'HarvestEvent (vườn/lô thửa)  →  TruckReceipt (xe cân)  →  SiloBatch (mẻ silo)  →  '
    'Lot gốc  →  ProcessRun (công đoạn)  →  Lot con (split/merge)  →  BagItem (bao QR)  →  SalesOrder (khách)',
    kind='success')

add_h(doc, '3.2 Quy trình tiếp nhận — 3 stage (theo infographic SMC)', level=2)
add_p(doc, 'Stage 1 — Trạm cân (Tiếp nhận sơ bộ):', bold=True)
for t in [
    'Camera cổng OCR biển số → auto-fill BSX vào phiếu cân.',
    'Đầu đọc RFID xe (nếu có thẻ) → auto-detect NCC.',
    'Cân điện tử RS232 → auto-fill Gross.',
    'Auto-fill HarvestEvent từ FMS (1 hoặc nhiều — xe gom HTX).',
    'Tự động đẩy Gross/Tare/Net sang ERP/WMS ngay khi cân ổn định.',
]: add_bullet(doc, t)

add_p(doc, 'Stage 2 — QC Entry trên Tablet (gắn Lot ID lên bao 60kg):', bold=True)
for t in [
    'KCS lấy mẫu 100% bao, nhập trực tiếp trên Tablet ngay tại điểm cân.',
    'Lot ID gắn kết với phiếu cân Stage 1 → mọi đo đạc QC sau này đều trỏ về cùng Lot.',
    'Nhập: Ẩm Kett (auto từ máy), Đen vỡ, Mốc, Lọt sàng, Hạt khác loài.',
    'Tạp chất phân loại chi tiết: Rác/vỏ cà/cành — Đá/sỏi — Que/cuống.',
    'Đính 2+ ảnh mẫu, ghi mã mẫu lưu MLU-... (≥300g, lưu 6 tháng).',
]: add_bullet(doc, t)

add_p(doc, 'Stage 3 — Lưu kho & Chế biến sơ cấp:', bold=True)
for t in [
    '3 phương án định tuyến: ① Sàng rung tạp → Silo (sấy chung); ② Trực tiếp pallet kho NL; ③ Cách ly chờ duyệt.',
    'Cảnh báo trộn lô (blend warning) khi silo chứa NL từ nhiều NCC khác grade/cert.',
    'Tạo SiloBatch (entity mới — bảo toàn link xe khi silo nhiều xe).',
    'In nhãn QR cho từng bao 60kg với 4 trường BẮT BUỘC theo infographic SMC: '
    'Nhà cung cấp · Ngày nhập · Trọng lượng NET · Kết quả QC.',
    'Đẩy ERP/WMS lệnh nhập kho.',
]: add_bullet(doc, t)

add_h(doc, '3.3 Quy trình lưu kho & phân loại (theo infographic SMC)', level=2)

add_p(doc, 'Section 1 — Kho NL:', bold=True)
add_bullet(doc, 'Bao 60kg / pallet / silo có QR scan để theo dõi tồn kho real-time.')
add_bullet(doc, 'Production Order do quản đốc khởi tạo: NL từ silo X → dây chuyền Y → SKU đầu ra Z, dự kiến yield W.')
add_bullet(doc, 'Theo dõi hao hụt qua từng công đoạn (kết nối MES/ERP/WMS).')

add_p(doc, 'Section 2 — Dây chuyền phân loại:', bold=True)
add_table(doc,
    ['#', 'Công đoạn', 'GMP', 'Máy', 'Schema params (ProcessStageTemplate)'],
    [
        ['1', 'Đánh bóng (Polishing)', 'GMP11', 'POL-01..n', 'duration_min, polish_grade_pct, broken_pct'],
        ['2', 'Sàng phân size (Screens)', 'GMP06/12', 'KT-12', 'qty_S18, qty_S16, qty_S13, qty_S12, qty_lot_sang (tổng=qty_in ±0.1%)'],
        ['3', 'Bàn tỷ trọng (Gravity)', 'GMP08', 'GRA-01..n', 'qty_heavy, qty_light, light_pct'],
        ['4', 'Máy bắn màu (Color Sorter)', 'GMP10/13', 'CS-01..n', 'pass_count, qty_in, qty_out, qty_reject_black_brown, csv_log_url'],
        ['5', 'Nhặt tay (Hand-picking) — MỚI', 'GMP13b', 'HPK-01..n', 'pickers_count[], duration_h, qty_in, qty_reject_manual'],
    ], widths=[1.0, 4.5, 2.0, 2.5, 6.5])

add_p(doc, 'Section 3 — QC & Đóng gói:', bold=True)
for t in [
    'Cupping cuối (QC-Cup, MỚI) — kiểm tra cảm quan: density, defect, score (Q-Grade ≥ 80, R-Grade ≥ 75).',
    'Đóng bao + dán nhãn QR mới (định Grade thành phẩm, ready for export).',
    'Nhập kho thành phẩm WMS — real-time inventory, FIFO/FEFO.',
    'Điểm số chất lượng (Score) đẩy về MES dashboard.',
]: add_bullet(doc, t)

add_h(doc, '3.4 Bản đồ HACCP-CNBD (giữ nguyên 16 GMP + bổ sung)', level=2)
add_p(doc, 'Tài liệu nội bộ HACCP-CNBD vẫn giữ thứ tự GMP01-16. Hệ thống lưu đúng stage_code cho audit, '
           'nhưng UI nghiệp vụ KHÔNG dùng làm xương sống. Bổ sung:')
add_bullet(doc, 'GMP13b — Nhặt tay (Hand-picking, không CCP, là Final Visual QC).')
add_bullet(doc, 'QC-Cup — Cupping cuối (không phải CCP HACCP, nhưng là decision-critical cho định Grade và ready-for-export).')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 4. CƠ SỞ DỮ LIỆU - SCHEMA
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '4. THIẾT KẾ CƠ SỞ DỮ LIỆU', level=1)

add_h(doc, '4.1 Master Data', level=2)
add_table(doc,
    ['Entity', 'Trường chính', 'Ghi chú v2.0'],
    [
        ['suppliers', 'id, name, tax_code, cccd, address, certifications[], status', 'Bỏ gps_polygon ra entity Plot'],
        ['plots (MỚI)', 'id, supplier_id, code (FRM01-B03), area_ha, gps_polygon, variety, planted_year, certifications[]',
         'Sync từ FMS, source-of-truth là FMS'],
        ['varieties', 'id, name, species (Arabica/Robusta), description', ''],
        ['warehouses', 'id, name, type (raw/wip/finished/silo), capacity_ton, location', ''],
        ['silos (MỚI)', 'id, code (S-01), capacity_kg, type (R1/R2/Arabica/Pre-dry/empty), is_active',
         'Tách ra để rõ ràng hơn warehouses'],
        ['machines', 'id, name, type (dryer/screen/magnet/stoner/size_sorter/gravity/color_sorter/polisher/hand_picking_table), line_no, capacity_per_hour, last_pm',
         'Bổ sung type=hand_picking_table'],
        ['employees', 'id, name, role, shift, signature_image', 'Có ảnh chữ ký số cho audit'],
        ['quality_standards', 'id, name, parameters (JSON), effective_date', 'TCVN 4193, HACCP CCP limits, tiêu chuẩn riêng nhà nhập khẩu'],
        ['skus', 'id, grade, screen_size, process_method, bag_type, weight_per_bag, certifications[]', ''],
        ['process_stage_templates (MỚI)', 'id, stage_code (GMP01..16, GMP13b, QC-Cup), display_name, ccp_level, machine_types[], parameters (JSON schema), yield_formula, yield_warn_below, evidence_required[]',
         'Source của form generic schema-driven trong UI'],
        ['certification_standards (MỚI)', 'id, code (EUDR/RFA/4C/UTZ/ORGANIC/FAIR_TRADE), name, scope, evidence_checklist (JSON), audit_cycle_months, is_active',
         'Cấu hình minh chứng yêu cầu cho từng tiêu chuẩn'],
    ], widths=[4.5, 6.5, 5.0])

add_h(doc, '4.2 Transactional Data — Chuỗi truy xuất', level=2)
add_table(doc,
    ['Entity', 'Trường chính', 'Ghi chú v2.0'],
    [
        ['harvest_events (MỚI)', 'id, code (HRV-...), plot_id, supplier_id, harvest_date, qty_kg, photos[], variety, weather, harvested_by',
         'PULL từ FMS qua REST/Webhook · không nhập tay trong CPNX-MES'],
        ['truck_receipts', 'id, receipt_code (CAN-...), bsx, driver, harvest_event_ids[], gross_kg, tare_kg, net_kg, gate_camera_image, rfid_tag, datetime, status, kcs_id, erp_pushed_at',
         'Bổ sung field rfid_tag, gate_camera_image, harvest_event_ids[] (mảng vì xe gom)'],
        ['silo_batches (MỚI)', 'id, code (SB-S01-2026-007), silo_id, truck_receipt_id, qty_kg_in, qty_kg_remaining, dumped_at',
         'Mỗi xe đổ silo tạo 1 batch · giữ link xe khi silo có nhiều xe'],
        ['lots', 'id, lot_code, parent_lot_ids[], silo_batch_consumption[] (MỚI), current_stage, current_qty_kg, process_method, screen_size, certifications[], status, warehouse_id, pallet_id, created_at',
         'silo_batch_consumption[] = [{batch_id, qty_kg}] tính theo FIFO khi rút silo'],
        ['process_runs', 'id, lot_id, stage_code, machine_id, line_no, operator_id, shift_id, start_time, end_time, qty_in_kg, qty_out_kg, waste_kg, parameters (JSON từ template), yield_pct, notes, photos[]',
         'parameters tuân theo schema của ProcessStageTemplate'],
        ['hand_picking_runs (MỚI)', 'id, process_run_id, picker_employee_ids[], qty_picked_per_picker[], qty_reject_manual',
         'Detail của ProcessRun cho stage GMP13b · đánh giá năng suất từng người'],
        ['drying_logs', 'id, lot_id, process_run_id, recorded_at, moisture_pct, moisture_kett, temp_celsius, turning_count, recorded_by',
         'Time-series · giai đoạn 3 chuyển sang TimescaleDB'],
        ['qc_inspections', 'id, lot_id, stage_code, inspection_type (intake/in-process/final/cupping), measurements (JSON), decision (PASS/REWORK/REJECT/DOWNGRADE), inspector_id, inspected_at, notes, photo_urls[], sample_id',
         'measurements bao gồm impurity_breakdown {trash, stone, stick}'],
        ['cupping_scores (MỚI)', 'id, lot_id, qc_inspection_id, density, defect_count, fragrance, flavor, aftertaste, acidity, body, balance, total_score, cupper_id, cupping_date, notes',
         'Cảm quan SCAA · score ≥ 80 cho specialty grade'],
        ['production_orders (MỚI)', 'id, code (PO-2026-...), created_by, source_silo_id_or_pallet, target_line, target_skus[], expected_yield_pct, status (planned/running/done/cancelled), started_at, finished_at',
         'Quản đốc khởi tạo · gán automatic vào ProcessRun'],
        ['packaging_runs', 'id, production_order_id, lot_id, sku_id, bag_count, weight_per_bag_kg, bag_type, label_printed, packed_at, operator_id', ''],
        ['bag_items', 'id, packaging_run_id, bag_code (QR), weight_kg, pallet_id, warehouse_id, status', ''],
        ['inventory_movements', 'id, lot_id, sku_id, warehouse_id, pallet_id, movement_type (IN/OUT/ADJUST), qty_kg, reference_doc, datetime, operator_id', ''],
        ['sales_orders', 'id, order_code, customer_id, contract_id, items[] (lot_id, sku_id, qty_kg), status, export_docs[], shipped_at, evidence_package_id (MỚI)',
         'evidence_package_id link tới ZIP đã đóng gói cho khách'],
    ], widths=[4.0, 7.5, 5.0])

add_h(doc, '4.3 Evidence Storage — Kho minh chứng', level=2)
add_table(doc,
    ['Entity', 'Trường chính', 'Ghi chú'],
    [
        ['evidences (MỚI)', 'id, type (photo/doc/log/sat/geo/audit/lab), entity_type (Plot/HarvestEvent/TruckReceipt/Lot/ProcessRun/QCInspection), entity_id, file_url (MinIO), file_hash_sha256, generated_by, generated_at, certification_tags[]',
         'Một-cho-nhiều link tới các tiêu chuẩn áp dụng'],
        ['satellite_checks (MỚI)', 'id, plot_id, source (Sentinel-2/WRI), check_date, status (clean/warning/loss), loss_area_ha, image_url, raw_data_url',
         'Job hàng tháng tự động chạy'],
        ['evidence_packages (MỚI)', 'id, code (PKG-...), standard_code, scope_description, scope_filter (JSON), files_included[], total_size_bytes, pdf_index_url, zip_url, signature_pades, hash_sha256, created_by, created_at, sent_to',
         'ZIP đóng gói cho audit/khách'],
        ['audit_logs', 'id, entity_type, entity_id, user_id, action, old_value (JSON), new_value (JSON), ip_address, user_agent, occurred_at',
         'Bắt buộc HACCP · retention ≥ 7 năm cho compliance EU'],
    ], widths=[4.5, 8.5, 4.0])

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 5. TRUY XUẤT NGUỒN GỐC 2 CHIỀU
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '5. TRUY XUẤT NGUỒN GỐC 2 CHIỀU', level=1)

add_h(doc, '5.1 Truy xuất xuôi (Forward — bao TP → vườn)', level=2)
for t in [
    'Quét QR trên bao thành phẩm hoặc nhập BagItem ID.',
    'Hệ thống trả về toàn bộ chuỗi 8 chặng: HarvestEvent (vườn) → TruckReceipt → SiloBatch → Lot gốc → ProcessRun → Lot con → BagItem → SalesOrder.',
    'Hiển thị % nguồn gốc theo từng vườn (từ silo_batch_consumption[]).',
    'Hiển thị toàn bộ minh chứng KCS đã pass tại 5 CCP.',
    'Hiển thị bản đồ vùng trồng (GPS polygon EUDR) + ảnh đối soát vệ tinh gần nhất.',
    'Export PDF hồ sơ truy xuất gửi cho khách.',
]: add_bullet(doc, t)

add_h(doc, '5.2 Truy xuất ngược (Backward — vườn → bao)', level=2)
for t in [
    'Input từ vườn/lô thửa (FRM01-B03), HarvestEvent ID, phiếu cân, hoặc nông hộ/vùng.',
    'Trả về tất cả lot kế thừa (split/merge) → tất cả bao đã đóng + % origin từng bao.',
    'Phục vụ thu hồi: khi phát hiện lô NL/vườn lỗi, tìm ngay toàn bộ thành phẩm liên quan.',
    'Cấp độ vườn/lô thửa giúp khoanh vùng thu hồi chính xác hơn nhiều so với cấp supplier.',
]: add_bullet(doc, t)

add_h(doc, '5.3 Trang truy xuất công khai (theo mockup Simexco)', level=2)
add_p(doc, 'Khi khách hàng/audit quét QR trên bao TP, hệ thống mở trang web không cần đăng nhập, song ngữ VI/EN, hiển thị:')
for t in [
    'LÔ HÀNG: SMC-ROB-2026-007-S18',
    'Nguồn gốc: Krông Búk, Đắk Lắk · Lô thửa B03 (kèm link bản đồ vùng trồng polygon).',
    'Tiêu chuẩn: Robusta R1, Screen 18 · TCVN 4193:2014.',
    'EUDR: ✓ Đạt yêu cầu (đã đối soát dữ liệu vệ tinh).',
    'Chứng nhận: RFA Certified · 4C · UTZ.',
    'Hương vị: Đậm đà, hậu vị ngọt, hương chocolate (từ Cupping Score).',
    'Hành trình rút gọn 8 chặng dạng timeline.',
    'Nút tải PDF hồ sơ truy xuất đầy đủ.',
]: add_bullet(doc, t)

add_h(doc, '5.4 Quy tắc rút silo lên line (FIFO)', level=2)
add_callout(doc,
    'Khi ProcessRun rút NL từ silo: (1) Theo FIFO — rút batch cũ trước. '
    '(2) Nếu rút vượt batch cũ → split sang batch tiếp theo. '
    '(3) Lưu vào ProcessRun.silo_batch_consumption[] = [{batch_id, qty_kg}] '
    'để khi truy xuất ngược tính chính xác % nguồn gốc cho từng bao TP.', kind='success')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 6. QUẢN LÝ CHỨNG NHẬN & MINH CHỨNG (NEW)
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '6. QUẢN LÝ CHỨNG NHẬN & MINH CHỨNG', level=1)

add_callout(doc,
    'Triết lý đảo chiều: thay vì "xin chứng nhận → cập nhật vào hệ thống", '
    'hệ thống đặt mục tiêu "vận hành sinh tự động minh chứng → đến khi cần xin/duy trì chứng nhận hệ thống tự đóng gói". '
    'Đây là khác biệt cốt lõi của CPNX-MES so với hệ thống MES thông thường — phần mềm này KHÔNG CHỈ là MES '
    'mà còn là EVIDENCE SYSTEM cho compliance.', kind='info')

add_h(doc, '6.1 Tiêu chuẩn áp dụng', level=2)
add_table(doc,
    ['Tiêu chuẩn', 'Bắt buộc khi', 'Audit cycle', 'Đặc điểm chính'],
    [
        ['EUDR (EU Reg 2023/1115)', 'Mọi lô xuất EU từ 12/2025', 'Continuous',
         'GPS polygon + đối soát vệ tinh không deforestation'],
        ['Rainforest Alliance', 'Khách yêu cầu RFA Certified', 'Niên vụ',
         'Đào tạo nông hộ + lab Ochratoxin A + dư lượng BVTV'],
        ['4C', 'Khách yêu cầu', 'Niên vụ', 'Common Code · cơ bản'],
        ['UTZ', 'Khách yêu cầu (đang gộp với RFA)', 'Niên vụ', 'Sẽ thay thế bởi RFA từ 2026'],
        ['Organic', 'Có khách hàng đăng ký', 'Niên vụ', 'Test dư lượng BVTV nghiêm ngặt'],
        ['Fair Trade', 'Khách yêu cầu', 'Niên vụ', 'Bằng chứng giá thu mua công bằng + đào tạo'],
    ], widths=[4.0, 4.5, 2.5, 6.0])

add_h(doc, '6.2 Bảng minh chứng yêu cầu × tiêu chuẩn', level=2)
add_p(doc, 'Cấu hình trong CertificationStandard.evidence_checklist (master data) — admin chỉnh được không cần redeploy:')
add_table(doc,
    ['Loại minh chứng', 'Đối tượng', 'Sinh khi', 'EUDR', 'RFA', '4C', 'UTZ', 'ORG', 'FT'],
    [
        ['GPS polygon vùng trồng', 'Plot', 'Sync FMS', '✓','✓','✓','—','✓','—'],
        ['Đối soát vệ tinh (Sentinel-2)', 'Plot', 'Job tháng', '✓','—','—','—','—','—'],
        ['Phiếu hái + ảnh tại vườn', 'HarvestEvent', 'Mobile farmer (FMS)', '—','✓','✓','✓','✓','✓'],
        ['Hợp đồng mua + Phiếu cân', 'TruckReceipt', 'GMP01', '✓','✓','✓','✓','—','✓'],
        ['Kết quả KCS + ảnh mẫu', 'QCInspection', 'Mỗi CCP', '—','✓','✓','✓','✓','—'],
        ['Test dư lượng BVTV', 'Lot', 'Lab · 6 tháng/lần', '—','✓','—','—','✓','—'],
        ['Test Ochratoxin A', 'Lot', 'Lab · trước XK', '—','✓','✓','—','✓','—'],
        ['Log nhiệt độ sấy', 'ProcessRun GMP03', 'IoT auto', '—','✓','✓','✓','—','—'],
        ['Log Color Sorter (CSV)', 'ProcessRun GMP10/13', 'CSV import', '—','✓','—','✓','—','—'],
        ['Audit log toàn hệ thống', 'system', 'Tự động', '✓','✓','✓','✓','✓','✓'],
        ['Bằng chứng giá thu mua', 'TruckReceipt', 'GMP01 + so giá thị trường', '—','—','—','—','—','✓'],
        ['Bằng chứng đào tạo nông hộ', 'Supplier', 'Sự kiện FMS', '—','✓','✓','✓','✓','✓'],
        ['Cupping Score', 'Lot', 'QC-Cup', '—','—','—','—','—','—'],
    ], widths=[4.0, 2.5, 3.5, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9])

add_h(doc, '6.3 EUDR — Đối soát vệ tinh', level=2)
for t in [
    'Job nền chạy hàng tháng (cron 1st 03:00 UTC) cho tất cả Plot active.',
    'Source dữ liệu: Sentinel-2 L2A (ESA) hoặc WRI Global Forest Watch API.',
    'Output: SatelliteCheck record với status (clean/warning/loss), loss_area_ha, image_url.',
    'Plot có status=loss tự động đánh dấu — mọi Lot xuất phát từ plot đó BLOCK xuất EU cho đến khi giải trình xong.',
    'Cảnh báo realtime cho compliance officer + email Trưởng QC.',
    'Lưu raw data làm minh chứng audit khi đoàn EU yêu cầu.',
]: add_bullet(doc, t)

add_h(doc, '6.4 Đóng gói hồ sơ audit (Evidence Package)', level=2)
add_p(doc, 'Một click → hệ thống tự thu thập theo CertificationStandard.evidence_checklist:')
for t in [
    'Tất cả minh chứng sinh trong scope (1 lot / 1 PO / 1 niên vụ / 1 supplier).',
    'Audit log toàn bộ thao tác trong scope.',
    'Đối soát vệ tinh các plot liên quan.',
    'Sinh PDF mục lục với hyperlink tới từng file.',
    'Ký số PAdES (đảm bảo legal validity tại EU).',
    'ZIP file có hash SHA-256 verify integrity.',
    'Lưu reference vào EvidencePackage entity để tracing — biết đã gửi cho audit nào, ngày nào.',
]: add_bullet(doc, t)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 7. UI/UX SCHEMA-DRIVEN
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '7. UI/UX — SCHEMA-DRIVEN', level=1)

add_h(doc, '7.1 Form Nhật ký mẻ generic', level=2)
add_p(doc, 'Worker check-in 1 máy đầu ca → app tự nhận diện stage qua machine.type → '
           'load ProcessStageTemplate → render đúng trường cần nhập. Đổi máy = đổi schema, không đổi code.')

add_callout(doc,
    'Ví dụ: Worker check-in DRY-02 → machine.type=dryer → load Template GMP03 → '
    'render trường Nhiệt độ buồng (60-100°C), Thời gian (phút), Số lần đảo, Ẩm Kett đầu, Ẩm Kett cuối. '
    'Khi worker đổi sang KT-12 (size_sorter) → app tự load Template GMP06 với 5 ô khối lượng cỡ sàng.', kind='info')

add_h(doc, '7.2 Worklist KCS', level=2)
add_p(doc, 'KCS không mở từng form GMP. Họ thấy 1 worklist các CCP/Cupping cần kiểm — '
           'click việc cần làm → form sampling render template tương ứng:')
for t in [
    'CCP-0 (Tiếp nhận): Ẩm Kett, Tạp chất breakdown, Đen vỡ, Mốc, Hạt khác loài.',
    'CCP-1 (Sau sấy): Ẩm Kett đầu/cuối.',
    'CCP-2 (Tách KL/đá): Test nam châm, Test đá đầu/cuối ca.',
    'CCP-3 (Color sorter): Hạt đen, Hạt nâu, Hạt xanh non, Quyết định.',
    'CCP-4 (Sau bóng): Tương tự CCP-3.',
    'Cupping cuối: Density, Defect count, Fragrance, Flavor, Aftertaste, Acidity, Body, Balance, Total Score.',
]: add_bullet(doc, t)

add_h(doc, '7.3 Tone màu & Design System (Simexco)', level=2)
add_p(doc, 'Áp dụng Simexco Design System (D:/EcoTech2A/Simexco/Simexco B2B/.claude/rules/) cho UI:')
for t in [
    'Light theme — main background trắng, surface alt #F7F7F8.',
    'Primary color: navy #1454A3 (brand-500). Hover: #10448A. Tint: #EAF1FB.',
    'Success: #138A4A. Warning/Premium: #BE9C79. Danger: #DB2222.',
    'Text: ink-900 #0A0101 (heading), ink-600 #4B5563 (body), ink-500 #6B7280 (muted).',
    'Topbar dark navy #0E1B2C (chrome utility bar).',
    'Font: Montserrat (display+sans), JetBrains Mono (số/code).',
    'Component patterns: card 12px radius + shadow nhẹ, pill rounded-full, button 4px radius UPPERCASE, table sticky header eyebrow tracking 0.18em.',
]: add_bullet(doc, t)

add_h(doc, '7.4 Ngôn ngữ UI', level=2)
add_p(doc, 'Thuần tiếng Việt cho người dùng nội bộ. Giữ thuật ngữ ngành/kỹ thuật:')
for t in [
    'Coffee terms: Robusta, Arabica, Cherry, Parchment, Natural, Wet Polished.',
    'Quality grade: Grade R1/R2, Screen 12/13/16/18.',
    'Compliance: EUDR, HACCP, RFA, 4C, UTZ, Organic, Fair Trade, ICO, Phyto, FOB, CIF.',
    'Process: GMP01-16, GMP13b, QC-Cup, CCP-0/1/2/3/4, MES, ERP.',
    'Tech: Lot, Yield, Pallet, SKU, FIFO, FEFO, MinIO, Sentinel-2, OPC-UA, Modbus, RS232, IoT.',
]: add_bullet(doc, t)

add_p(doc, 'Trang QR công khai song ngữ VI/EN. Nhãn xuất khẩu Zebra ZPL in song ngữ VI/EN.')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 8. TÍCH HỢP THIẾT BỊ & HỆ THỐNG NGOÀI
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '8. TÍCH HỢP THIẾT BỊ & HỆ THỐNG NGOÀI', level=1)

add_h(doc, '8.1 Thiết bị tại cổng cân (Stage 1)', level=2)
add_table(doc,
    ['Thiết bị', 'Giao thức', 'Dữ liệu', 'Bắt buộc?'],
    [
        ['Cân điện tử Mettler / Ohaus', 'RS232 hoặc Modbus TCP', 'Gross/Tare/Net (kg)', 'Bắt buộc'],
        ['Máy đo độ ẩm Kett', 'RS232 9600 baud', 'Số đọc Kett → quy đổi % ẩm', 'Bắt buộc'],
        ['Camera cổng', 'IP/RTSP + OCR', 'BSX biển số xe', 'Bắt buộc'],
        ['Đầu đọc RFID', 'TCP/IP', 'Thẻ xe → NCC', 'Tùy chọn (có/không tùy NCC trang bị thẻ)'],
        ['Tablet KCS', 'WiFi · iPad/Android', 'Form Stage 2 QC Entry', 'Bắt buộc'],
        ['Máy in nhãn Zebra', 'ZPL over TCP/IP', 'In QR cho bao 60kg', 'Bắt buộc'],
    ], widths=[4.5, 4.0, 4.0, 3.0])

add_h(doc, '8.2 Thiết bị dây chuyền sản xuất', level=2)
add_table(doc,
    ['Thiết bị', 'Stage', 'Giao thức', 'Dữ liệu thu thập'],
    [
        ['Máy sấy công nghiệp', 'GMP03/07', 'Modbus TCP / IoT sensor', 'Nhiệt độ buồng (°C), thời gian'],
        ['Sàng tách tạp chất', 'GMP04', 'Manual', 'Khối lượng vào/ra/phế'],
        ['Máy tách KL & đá', 'GMP05/09', 'Manual + Test log', 'Test nam châm/đá đầu/cuối ca'],
        ['Sàng phân cỡ', 'GMP06/12', 'Manual', 'Khối lượng từng cỡ S18/S16/S13/S12'],
        ['Bàn tỷ trọng (Gravity)', 'GMP08', 'Manual', 'Khối lượng nặng/nhẹ'],
        ['Color Sorter', 'GMP10/13', 'CSV export hoặc OPC-UA (tùy model)', 'Qty in/out/reject + log đen/nâu'],
        ['Máy đánh bóng', 'GMP11', 'Manual', 'Độ bóng %, khối lượng mẻ'],
        ['Bàn nhặt tay', 'GMP13b', 'Tablet input', 'Số người, sản lượng/người, phế tay'],
    ], widths=[4.0, 2.0, 4.5, 5.5])

add_h(doc, '8.3 Hệ thống ngoài', level=2)
add_table(doc,
    ['Hệ thống', 'Hướng dữ liệu', 'Giao thức', 'Tần suất'],
    [
        ['FMS (Farm Management)', 'CPNX-MES ← FMS (pull HarvestEvent, Plot, Supplier)', 'REST API + Webhook', 'Real-time + sync 1h'],
        ['', 'CPNX-MES → FMS (push Yield xuất xưởng, Reject feedback)', 'REST API', 'Daily'],
        ['Sentinel-2 (ESA)', 'CPNX-MES ← API', 'OAuth2 + REST', 'Job tháng'],
        ['WRI Global Forest Watch', 'CPNX-MES ← API', 'API key + REST', 'Job tháng'],
        ['ERP/WMS hiện hữu', 'CPNX-MES → ERP (phiếu nhập, đơn xuất, tồn kho)', 'REST API hoặc CSV/Excel', 'Real-time hoặc EOD'],
        ['Lab ngoài (Eurofins...)', 'CPNX-MES ← Lab (kết quả test)', 'Email parser hoặc manual upload', 'Per-test'],
        ['Email/SMS', 'CPNX-MES → User (cảnh báo CCP, EUDR alert)', 'SMTP / Twilio', 'Real-time'],
    ], widths=[4.0, 6.5, 3.5, 2.5])

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 9. YÊU CẦU PHI CHỨC NĂNG
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '9. YÊU CẦU PHI CHỨC NĂNG', level=1)

add_h(doc, '9.1 Hiệu năng', level=2)
for t in [
    'API response < 500ms cho 95% request bình thường.',
    'Dashboard load < 3s.',
    'Truy xuất QR < 500ms tới full chain 8 chặng.',
    'Hỗ trợ ≥ 50 user đồng thời online.',
    'Job đối soát vệ tinh xử lý ≥ 1.000 plot/giờ.',
]: add_bullet(doc, t)

add_h(doc, '9.2 Độ tin cậy & Khả dụng', level=2)
for t in [
    'Uptime ≥ 99.5% giờ sản xuất (6:00–22:00).',
    'PWA offline-first cho Tablet KCS — đồng bộ tự động khi có mạng.',
    'Conflict resolution offline: dùng strategy "Last-Write-Wins per field" + audit log đầy đủ; '
    'KCS leader có quyền resolve thủ công nếu phát hiện conflict.',
    'Backup tự động hàng ngày, retention ≥ 90 ngày + backup tháng retention 7 năm cho audit.',
    'Restore time objective ≤ 4 giờ.',
]: add_bullet(doc, t)

add_h(doc, '9.3 Bảo mật & Audit', level=2)
for t in [
    'JWT cho API + Cookie (HttpOnly, Secure, SameSite=Lax) cho Portal.',
    'RBAC theo ma trận 7 vai trò × 38 permission (mục 2.1).',
    'Audit log mọi thay đổi trên Lot/QC/Inventory/Evidence — IMMUTABLE (write-once).',
    'Retention audit log ≥ 7 năm theo yêu cầu EU compliance.',
    'HTTPS bắt buộc, password bcrypt, sensitive data mã hóa AES-256.',
    'Multi-factor authentication cho role Compliance Officer + Giám đốc.',
    'IP rate limit configured per role.',
]: add_bullet(doc, t)

add_h(doc, '9.4 Khả năng mở rộng & Multi-tenant', level=2)
for t in [
    'Schema có tenant_id từ ngày 1 (rẻ về sau, đắt nếu migrate).',
    'Modular architecture cho phép thêm module IoT / accounting / mobile mà không ảnh hưởng module cũ.',
    'Hỗ trợ thêm nhà máy/chi nhánh trong giai đoạn 4.',
]: add_bullet(doc, t)

add_h(doc, '9.5 Đa ngôn ngữ', level=2)
for t in [
    'UI nội bộ: Tiếng Việt mặc định.',
    'Trang QR công khai: VI/EN toggle.',
    'Nhãn xuất khẩu Zebra ZPL: VI/EN song ngữ.',
    'Email cảnh báo: theo locale của user.',
]: add_bullet(doc, t)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 10. LỘ TRÌNH PHÁT TRIỂN
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '10. LỘ TRÌNH PHÁT TRIỂN', level=1)
add_p(doc, 'Lộ trình 4 giai đoạn × 3 tháng. MVP đặt mục tiêu thay sổ tay + thẻ kho giấy + truy xuất 2 chiều cấp vườn.')

add_table(doc,
    ['Giai đoạn', 'Thời gian', 'Phạm vi', 'Bàn giao'],
    [
        ['MVP (GĐ1)', 'T1–T3 (12 tuần)',
         'Master data + Auth/RBAC. Tích hợp FMS pull HarvestEvent. '
         'Tiếp nhận 3-stage (cân + Kett + Camera + RFID + ERP push). '
         'SiloBatch + Lot lifecycle. Nhật ký mẻ generic schema-driven cho GMP03→13. '
         'KCS Worklist (CCP-0..4). Đóng bao + nhãn QR. Truy xuất 2 chiều xe ↔ bao. Trang QR công khai cơ bản.',
         'Thay thế hoàn toàn sổ tay + thẻ kho giấy. Truy xuất end-to-end.'],
        ['GĐ2', 'T4–T6',
         'Production Order. Hand-picking (GMP13b). Cupping cuối (QC-Cup). '
         'Dashboard điều hành + Báo cáo Yield/Hao hụt + Tồn kho. Audit log đầy đủ. '
         'Xuất Excel/PDF/CSV. Bắt đầu CertificationVault module.',
         'KPI Yield tự động. Hồ sơ HACCP số hóa hoàn toàn.'],
        ['GĐ3', 'T7–T9',
         'Mobile/PWA offline-first cho công nhân + KCS. IoT sensor sấy + Color sorter CSV import. '
         'TimescaleDB cho drying logs. CertificationVault hoàn thiện cho EUDR/RFA/4C. '
         'Đối soát vệ tinh Sentinel-2/WRI tự động. Đóng gói Evidence Package.',
         'Sẵn sàng audit RFA/4C. Khách EU tự quét QR kiểm.'],
        ['GĐ4', 'T10–T12',
         'EUDR compliance hoàn thiện. Multi-tenant ready. UTZ/Organic/Fair Trade modules. '
         'Tích hợp ERP/WMS hiện hữu. Đa ngôn ngữ. Hardening security.',
         'Sẵn sàng thị trường EU. Mở rộng quy mô.'],
    ], widths=[2.5, 2.5, 8.5, 4.5])

add_h(doc, '10.1 Đội hình đề xuất', level=2)
add_table(doc,
    ['Vai trò', 'FTE', 'Ghi chú'],
    [
        ['PM/BA', '0.5', 'Bám sàn 2 tuần đầu mỗi GĐ'],
        ['Tech Lead/Architect', '0.5', ''],
        ['Backend (.NET)', '2.0', ''],
        ['Frontend (Razor + JS)', '1.5', ''],
        ['Mobile/PWA', '0.5 (GĐ1) → 1.0 (GĐ3)', ''],
        ['QA', '1.0', ''],
        ['DevOps', '0.3', ''],
        ['Nhân sự nhà máy', '1.0 dedicated', 'KCS/Quản đốc đóng vai Product Owner thực tế'],
    ], widths=[5.0, 3.5, 9.0])

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 11. PHỤ LỤC
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '11. PHỤ LỤC', level=1)

add_h(doc, '11.1 Tiêu chuẩn & Quy định áp dụng', level=2)
add_table(doc,
    ['Tiêu chuẩn / Quy định', 'Nội dung'],
    [
        ['QCVN 01-06:2009/BNNPTNT', 'Cơ sở chế biến cà phê — vệ sinh, ATTP'],
        ['QCVN 01-26:2010/BNNPTNT', 'Cà phê nhân — Chỉ tiêu vệ sinh ATTP'],
        ['TCVN 4193:2014', 'Cà phê nhân — Yêu cầu kỹ thuật'],
        ['TCVN 7032:2007', 'Bảng tham chiếu khuyết tật'],
        ['TCVN 4808:1989 (ISO 4149)', 'Phương pháp kiểm tra ngoại quan, tạp chất, khuyết tật'],
        ['TCVN 6602:2013', 'Bảo quản và vận chuyển cà phê đóng bao'],
        ['QCVN 8-1:2011/BYT', 'Giới hạn ô nhiễm độc vi nấm (Ochratoxin A)'],
        ['QCVN 8-2:2011/BYT', 'Giới hạn ô nhiễm kim loại nặng'],
        ['Thông tư 50/2016/TT-BYT', 'Giới hạn dư lượng thuốc BVTV'],
        ['Nghị định 43/2017/NĐ-CP & 111/2021/NĐ-CP', 'Ghi nhãn hàng hóa'],
        ['EUDR (EU Reg 2023/1115)', 'Truy xuất GPS polygon vùng trồng — áp dụng từ 12/2025'],
        ['HACCP (Codex Alimentarius)', 'Phân tích mối nguy & kiểm soát điểm tới hạn'],
        ['Rainforest Alliance Sustainable Agriculture Standard', 'Tiêu chuẩn nông nghiệp bền vững'],
        ['4C Coffee Code', 'Common Code for the Coffee Community'],
        ['UTZ (đang gộp với RFA)', 'Sustainable farming certification'],
        ['Fair Trade Certified', 'Giá thu mua công bằng + đào tạo'],
    ], widths=[6.5, 9.5])

add_h(doc, '11.2 Quy đổi Kett → % Ẩm thực tế', level=2)
add_table(doc,
    ['Số đọc Kett', '% Ẩm thực tế', 'Quyết định hệ thống'],
    [
        ['≤ 150', '≤ 13%', 'Đạt — Tiếp nhận / Chế biến'],
        ['151 – 165', '13.1% – 14.2%', 'Cảnh báo — Sấy ngay'],
        ['166 – 180', '14.3% – 15.2%', 'Giới hạn — Cần phê duyệt đặc biệt'],
        ['> 180', '> 15.2%', 'Từ chối — Khóa phiếu nhập'],
        ['< 140 (sấy bán xô)', '< 12.5%', 'Chuẩn xuất khẩu'],
    ], widths=[4.5, 4.5, 7.0])

add_h(doc, '11.3 Glossary — Thuật ngữ', level=2)
glossary = [
    ('CPNX-MES', 'Coffee Processing — MES (hệ thống đặc tả ở tài liệu này)'),
    ('FMS', 'Farm Management System — phần mềm canh tác triển khai song song'),
    ('HarvestEvent', 'Sự kiện hái 1 lần ở 1 plot, sync từ FMS'),
    ('TruckReceipt', 'Phiếu cân khi xe vào cổng — entity gốc của truy xuất'),
    ('SiloBatch', 'Mẻ NL từ 1 xe đổ vào silo — bảo toàn link xe khi silo blend'),
    ('Lot', 'Đơn vị theo dõi sản xuất — split/merge qua các công đoạn'),
    ('ProcessRun', 'Một mẻ xử lý của 1 lot trên 1 máy ở 1 stage'),
    ('BagItem', 'Một bao thành phẩm — có QR riêng'),
    ('CCP', 'Critical Control Point (HACCP) — 5 điểm: CCP-0..4'),
    ('GMP', 'Good Manufacturing Practice — 16 công đoạn HACCP-CNBD + GMP13b Nhặt tay'),
    ('Yield', 'Tỷ lệ thu hồi: qty_out / qty_in × 100%'),
    ('EUDR', 'EU Deforestation Regulation 2023/1115 — bắt buộc từ 12/2025'),
    ('Sentinel-2', 'Vệ tinh ESA chụp ảnh đa phổ — dùng đối soát mất rừng'),
    ('WRI GFW', 'World Resources Institute — Global Forest Watch'),
    ('Cupping', 'Đánh giá cảm quan cà phê theo SCAA — score 0-100'),
    ('Q-Grade', 'Specialty grade với cupping score ≥ 80'),
    ('R-Grade', 'Robusta grade với cupping score ≥ 75'),
    ('PAdES', 'PDF Advanced Electronic Signature — chuẩn ký số EU'),
    ('Evidence Package', 'ZIP đóng gói minh chứng cho audit'),
]
add_table(doc, ['Term', 'Giải thích'], glossary, widths=[4.0, 12.0])

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('— Hết tài liệu —')
set_run(r, italic=True, color=INK_600)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('SRS v2.0 | Hệ thống CPNX-MES | Bảo mật: Nội bộ | 07/05/2026')
set_run(r, size=9, italic=True, color=INK_600)

# ═══════════════════════════════════════════════════════════════════
# 12. MA TRẬN PHÂN QUYỀN (RBAC)
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '12. MA TRẬN PHÂN QUYỀN (RBAC)', level=1)
add_p(doc, 'Phân quyền dựa trên vai trò (Role-based Access Control). Ma trận dưới đây định nghĩa quyền truy cập/thao tác trên các module chính:')

rbac_headers = ['Module / Chức năng', 'G.Đốc', 'Q.Đốc', 'KCS', 'Cổng', 'Worker', 'Kho', 'Compliance']
rbac_rows = [
    ['Dashboard / Báo cáo tổng hợp', 'Xem', 'Xem', 'Xem', '—', '—', '—', 'Xem'],
    ['Tiếp nhận xe (Stage 1 & 3)', 'Xem', 'Duyệt', '—', 'Ghi', '—', '—', '—'],
    ['QC Entry (Stage 2)', 'Xem', 'Xem', 'Ghi', '—', '—', '—', '—'],
    ['Lập kế hoạch ca / Production Order', 'Duyệt', 'Ghi', '—', '—', '—', '—', '—'],
    ['Ghi mẻ sản xuất (Nhật ký mẻ)', 'Xem', 'Xem', '—', '—', 'Ghi', '—', '—'],
    ['Quyết định chuyển stage / Rework', 'Duyệt', 'Duyệt', 'Duyệt', '—', '—', '—', '—'],
    ['QC / Cupping chuyên sâu', 'Xem', 'Xem', 'Ghi', '—', '—', '—', '—'],
    ['Đóng bao / In nhãn QR', 'Xem', 'Xem', '—', '—', '—', 'Ghi', '—'],
    ['Xuất hàng / Picking', 'Duyệt', 'Xem', '—', '—', '—', 'Ghi', '—'],
    ['Quản lý minh chứng (Vault)', 'Xem', 'Xem', 'Ghi', '—', '—', '—', 'Ghi'],
    ['Đối soát vệ tinh / Block Lot', 'Duyệt', 'Xem', '—', '—', '—', '—', 'Ghi'],
    ['Cấu hình hệ thống / Ngưỡng Yield', 'Ghi', '—', '—', '—', '—', '—', '—'],
]
add_table(doc, rbac_headers, rbac_rows, widths=[4.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 2.0])

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
# 13. CÁC QUY TẮC NGHIỆP VỤ (BUSINESS RULES) CỐT LÕI
# ═══════════════════════════════════════════════════════════════════
add_h(doc, '13. CÁC QUY TẮC NGHIỆP VỤ (BUSINESS RULES) CỐT LÕI', level=1)

add_p(doc, 'Hệ thống phải thực thi các ràng buộc (Hard Constraints) sau đây để đảm bảo tuân thủ HACCP và chất lượng xuất khẩu:', bold=True)

br_rules = [
    ('BR-01: Khóa độ ẩm (Moisture Lock)', 
     'Lot có moisture > 12.5% (theo kết quả QC cuối) KHÔNG ĐƯỢC PHÉP đóng bao xuất khẩu hoặc tạo lệnh xuất hàng.'),
    ('BR-02: Chặn stage (Stage Gate)', 
     'Không cho phép tạo ProcessRun cho stage tiếp theo nếu Lot chưa đạt trạng thái PASS ở kết quả QC của stage hiện tại (tùy cấu hình template).'),
    ('BR-03: Bảo toàn Traceability khi Split/Merge', 
     'Mọi Lot con (sau khi split) hoặc Lot gộp (sau khi merge) phải kế thừa đầy đủ danh sách parent_lot_ids và silo_batch_consumption từ các Lot nguồn.'),
    ('BR-04: Tự động tính Yield & Cảnh báo', 
     'Hệ thống tự động tính Yield = (qty_out / qty_in) * 100. Nếu Yield nằm ngoài ngưỡng [Min, Max] quy định trong ProcessStageTemplate, hệ thống phải yêu cầu Quản đốc phê duyệt (Override) mới cho phép lưu mẻ.'),
    ('BR-05: Mẫu lưu đối chứng (Sample Retention)', 
     'Mọi lô thành phẩm xuất khẩu phải có bản ghi MLU (Mẫu lưu) gắn kèm với khối lượng ≥ 300g và vị trí lưu kho mẫu. Thời hạn lưu mặc định 6 tháng.'),
    ('BR-06: Mất chứng nhận do trộn lô', 
     'Nếu một Lot được trộn (Merge) từ các Lot nguồn có chứng nhận khác nhau (vd: Organic + Thường), Lot kết quả sẽ tự động mất chứng nhận cao nhất (Organic) và chỉ giữ lại chứng nhận chung nhất.'),
    ('BR-07: EUDR Block', 
     'Nếu kết quả đối soát vệ tinh hàng tháng trả về status=loss (mất rừng), toàn bộ các Lot có nguồn gốc từ Plot đó sẽ bị hệ thống tự động khóa trạng thái "Ready for EU" và không cho phép gán vào đơn hàng xuất EU.'),
    ('BR-08: Định danh bao duy nhất (Unique Bag ID)', 
     'Mỗi bao 60kg sau khi đóng phải có 1 BagItem ID và QR Code duy nhất toàn cầu trong hệ thống. Không được phép tái sử dụng mã QR đã xuất kho.'),
]

for title, content in br_rules:
    add_p(doc, title, bold=True, color=BRAND)
    add_p(doc, content, indent=0.5)

# ── save ──────────────────────────────────────────────────────────
out = r'd:/EcoTech2A/SMC-SoHoaNhaMayBD/Documents/SRS_CPNX_MES_v2.0.docx'
doc.save(out)
print(f'OK: {out}')
print(f'Size: {os.path.getsize(out)} bytes')
