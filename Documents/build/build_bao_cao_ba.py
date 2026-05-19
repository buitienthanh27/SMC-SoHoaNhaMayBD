# -*- coding: utf-8 -*-
"""Build Bao_cao_BA_sau_hop_2026-05-08.docx"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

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
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill_hex)
    tc_pr.append(shd)

def add_h(doc, text, level=1):
    h = doc.add_heading('', level=level)
    r = h.add_run(text)
    r.font.color.rgb = BRAND if level <= 2 else INK_900
    r.font.name = 'Calibri'
    return h

def add_p(doc, text='', *, bold=False, italic=False, size=11, color=None, indent=None, align=None):
    p = doc.add_paragraph()
    if indent: p.paragraph_format.left_indent = Cm(indent)
    if align: p.alignment = align
    if not text: return p
    r = p.add_run(text); set_run(r, size=size, bold=bold, italic=italic, color=color)
    return p

def add_bullet(doc, text, *, level=0):
    p = doc.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    r = p.add_run(text); set_run(r, size=11)
    return p

def add_callout(doc, text, *, kind='info'):
    t = doc.add_table(rows=1, cols=1)
    cell = t.rows[0].cells[0]
    fill = {'info':'EAF1FB','warn':'F7F1E9','success':'E6F5EE','danger':'FDE8E8'}.get(kind,'F7F7F8')
    shade_cell(cell, fill)
    p = cell.paragraphs[0]
    icon = {'info':'ℹ ','warn':'⚠ ','success':'✓ ','danger':'✕ '}.get(kind, '')
    r = p.add_run(icon + text); set_run(r, size=10.5)
    return t

def add_table(doc, headers, rows, *, widths=None):
    t = doc.add_table(rows=1+len(rows), cols=len(headers))
    t.style = 'Light Grid Accent 1'
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ''
        r = c.paragraphs[0].add_run(h); set_run(r, bold=True, size=10, color=RGBColor(0xFF,0xFF,0xFF))
        shade_cell(c, '1454A3')
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]; c.text = ''
            r = c.paragraphs[0].add_run(str(val)); set_run(r, size=10)
            if ri % 2 == 0: shade_cell(c, 'F7F7F8')
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows: row.cells[i].width = Cm(w)
    return t

# ── doc ──
doc = Document()
for s in doc.sections:
    s.left_margin = Cm(2.0); s.right_margin = Cm(2.0); s.top_margin = Cm(1.8); s.bottom_margin = Cm(1.8)
doc.styles['Normal'].font.name = 'Calibri'
doc.styles['Normal'].font.size = Pt(11)

# ═══════ COVER ═══════
add_p(doc, 'BÁO CÁO PHÂN TÍCH NGHIỆP VỤ', bold=True, size=22, color=BRAND, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p(doc, 'Sau buổi họp khách hàng SMC ngày 08/05/2026', size=14, italic=True, color=INK_600, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()

add_table(doc,
    ['Mục', 'Nội dung'],
    [
        ['Dự án', 'CPNX-MES — Số hóa nhà máy chế biến cà phê nhân xanh'],
        ['Khách hàng', 'Công ty TNHH MTV XNK 2-9 Đắk Lắk (SMC)'],
        ['Bên tư vấn', 'EcoTech2A'],
        ['Người soạn', 'BA — Bùi Tiến Thanh'],
        ['Ngày soạn', '08/05/2026'],
        ['Phiên bản', '1.0'],
        ['Trạng thái', 'Bản nháp gửi khách xác nhận'],
        ['Tài liệu liên quan', 'SRS_CPNX_MES_v2.0.docx · demo.html · Biên bản họp 08/05/2026'],
    ], widths=[5.0, 11.0])

doc.add_page_break()

# ═══════ 1. TÓM TẮT EXECUTIVE ═══════
add_h(doc, '1. TÓM TẮT EXECUTIVE', level=1)
add_p(doc, 'Buổi họp 08/05/2026 cho thấy 5 thay đổi quan trọng so với SRS v2.0:')

executive_summary = [
    ('1. Khoảng trống cốt lõi của khách là "Mã chế biến"',
     'không phải toàn bộ MES. Trạm cân và kho đã có ERP/phiếu giấy. Chế biến đang Excel thủ công, '
     'chưa có mã định danh cho từng mẻ/lô đang chạy. Đây là TRỌNG TÂM MVP.'),
    ('2. Yêu cầu đơn giản hóa',
     'khách lo công nhân khó adopt nếu giao diện phức tạp. Phải rút gọn từ 8 module v2.0 còn ~4 module ưu tiên cho 2 tháng đầu.'),
    ('3. Timeline rút ngắn còn 2 tháng cho giai đoạn đầu',
     'MVP từ 12 tuần xuống còn 8 tuần. Phải cắt scope: bỏ Cupping chi tiết, '
     'bỏ đối soát vệ tinh tự động, hoãn module Chứng nhận sang giai đoạn 2.'),
    ('4. Phát sinh 2 yêu cầu mới chưa có trong SRS v2.0',
     '(a) Mã thứ phẩm (cà mẻ, lọt sàng, hạt nhẹ, phế tay) — cần định danh để bán/tái chế. '
     '(b) Đánh giá hiệu suất công nhân — bàn giao ca + giám sát chéo.'),
    ('5. Cho phép chốt phế phẩm theo TUẦN thay vì hàng ngày',
     'khách thừa nhận phế nhỏ, công nhân không đủ động lực ghi mỗi ngày.'),
]
for title, body in executive_summary:
    p = doc.add_paragraph()
    r1 = p.add_run(title + '. '); set_run(r1, bold=True, color=BRAND)
    r2 = p.add_run(body); set_run(r2)

add_p(doc)
add_p(doc, 'Quyết định cần được phê duyệt:', bold=True, size=12)
add_table(doc,
    ['#', 'Quyết định', 'Đề xuất'],
    [
        ['Q1', 'Phạm vi MVP 8 tuần', 'Chỉ làm 4 module: Mã chế biến QR + Ghi nhận mẻ + Truy xuất 2 chiều + Đánh giá hiệu suất'],
        ['Q2', 'Hoãn module nào', 'Chứng nhận chi tiết · Đối soát vệ tinh · FMS deep integration · Cupping cảm quan'],
        ['Q3', 'Tích hợp ERP', 'Kế thừa mã vào/ra từ ERP, KHÔNG xây lại WMS · cần ERP team cử người support'],
        ['Q4', 'Tần suất báo cáo phế', 'Mặc định tuần · cho phép cấu hình theo nhà máy'],
        ['Q5', 'Mã chế biến cấu trúc', 'PRD-YYMMDD-NCC-SEQ thuần Việt · split/merge giữ parent_lot_codes[]'],
    ], widths=[1.0, 5.0, 10.0])

doc.add_page_break()

# ═══════ 2. THÔNG TIN HỌP ═══════
add_h(doc, '2. THÔNG TIN CUỘC HỌP', level=1)
add_bullet(doc, 'Thời gian: 08/05/2026')
add_bullet(doc, 'Mục đích: Trình bày đề xuất CPNX-MES v2.0 và lấy phản hồi từ khách')
add_bullet(doc, 'Nguồn ghi nhận: Biên bản nội bộ EcoTech2A (BA Bùi Tiến Thanh)')

# ═══════ 3. AS-IS ═══════
add_h(doc, '3. PHÂN TÍCH HIỆN TRẠNG (AS-IS)', level=1)

add_h(doc, '3.1 Cái đã có', level=2)
add_table(doc,
    ['Hệ thống', 'Trạng thái', 'Ghi chú từ khách'],
    [
        ['Trạm cân', 'Đã có', 'Có phiếu xuất kho với mã đầu vào và đầu ra'],
        ['ERP', 'Đã có', 'Quản lý mã hàng vào, mã hàng xuất · KHÔNG có mã chế biến'],
        ['Excel thủ công', 'Đang dùng', 'Toàn bộ thao tác KCS, định hình mã, đánh giá hiệu suất'],
    ], widths=[5.0, 4.0, 7.0])

add_h(doc, '3.2 Cái CHƯA có (pain points)', level=2)
asis_pain = [
    ('KHÔNG có mã chế biến', 'nhà máy có "mã vào" và "mã xuất" nhưng giữa hai mã đó là HỘP ĐEN. Không biết chính xác lô nào đang chạy ở máy nào.'),
    ('KCS thao tác thủ công', 'chưa rõ ràng, chưa số hóa.'),
    ('Đánh giá hiệu suất nhập thủ công', 'không có cơ chế bàn giao ca chuẩn, không có giám sát chéo có hệ thống.'),
    ('KHÔNG quét QR ở khâu chế biến', 'công nhân không biết đang xử lý lô nào của nhà cung cấp nào.'),
    ('KHÔNG làm theo mẻ/lô', 'chỉ tính tổng đầu vào và đầu ra cuối ngày. Khi đưa NL vào dây chuyền KHÔNG đong đếm đầu vào → không thể tính yield theo mẻ.'),
    ('Phế phẩm tích lũy 2-3 ngày mới báo cáo', 'vì lượng nhỏ, công nhân không đủ động lực ghi.'),
    ('Nhiều loại hàng tập hợp lô', 'phải tính được đầu ra mỗi loại (S18/S16/S13/S12/lọt sàng/cà mẻ/thứ phẩm).'),
    ('QR code đang tự làm tay', 'không có hệ thống định hình thống nhất.'),
    ('Trường hợp bóc hàng không đủ 1 xe', 'chưa có quy trình xử lý.'),
]
for k,v in asis_pain:
    p = doc.add_paragraph(style='List Bullet')
    r1 = p.add_run(k + ' — '); set_run(r1, bold=True)
    r2 = p.add_run(v); set_run(r2)

add_h(doc, '3.3 Sơ đồ AS-IS đơn giản', level=2)
add_callout(doc,
    'Trạm cân + ERP có mã  →  HỘP ĐEN CHẾ BIẾN (Excel thủ công, không mã, không truy xuất, KCS thủ công)  →  Kho TP + ERP có mã',
    kind='warn')

doc.add_page_break()

# ═══════ 4. TO-BE ═══════
add_h(doc, '4. PHÂN TÍCH MONG MUỐN (TO-BE)', level=1)

add_h(doc, '4.1 Ưu tiên cao (P0 — phải có trong MVP 2 tháng)', level=2)
add_table(doc,
    ['#', 'Mong muốn của khách', 'Diễn giải BA'],
    [
        ['P0-1', 'Chế biến cần quét mã QR, lấy được toàn bộ thông tin',
         'Mỗi lô NL khi vào dây chuyền có 1 mã chế biến + QR. Công nhân quét QR → app hiện thông tin lô (NCC, ngày nhập, kết quả KCS).'],
        ['P0-2', 'Tạo QR code đầu ra từ khâu chế biến · Sinh ra nhiều mã SP con',
         'Sau công đoạn split (phân cỡ sàng), sinh nhiều lot con với mã + QR riêng — kế thừa từ lot mẹ.'],
        ['P0-3', 'Khi sản phẩm xuất ra khỏi kho quét QR có thể truy xuất ngược lại quá trình chế biến',
         'Truy xuất xuôi: từ bao TP → đầy đủ chuỗi chế biến → vườn trồng.'],
        ['P0-4', 'Mã ra thứ phẩm', 'Cà mẻ, lọt sàng, hạt nhẹ, phế tay đều có mã định danh để bán hoặc tái chế.'],
        ['P0-5', 'Từ mã xuất truy ngược mã chế biến → vườn trồng', 'Truy xuất ngược 2 chiều — đã có trong v2.0, giữ nguyên.'],
        ['P0-6', 'Đánh giá hiệu suất (bàn giao ca, giám sát chéo)',
         'Module mới: theo dõi sản lượng/chất lượng theo công nhân + ca + máy. Có cơ chế bàn giao chính thức.'],
        ['P0-7', 'Đơn giản hóa để có thể sử dụng',
         'UX must — cắt giảm form, tự động hóa nhập liệu, ít chữ.'],
        ['P0-8', 'Mẫu cần gửi cho khách hàng để xác định của lô hàng nào',
         'Mỗi mẫu lưu có mã link với lot · gửi mẫu thì in nhãn có QR + thông tin lot.'],
    ], widths=[1.5, 6.0, 8.5])

add_h(doc, '4.2 Ưu tiên trung bình (P1 — giai đoạn 2)', level=2)
add_table(doc,
    ['#', 'Mong muốn'],
    [
        ['P1-1', 'Khi làm 3 nguồn dữ liệu, đi kèm mã hàng và vị trí đang quét mã từng công đoạn'],
        ['P1-2', 'Kế thừa các mã sử dụng ERP'],
        ['P1-3', 'Trường hợp bóc hàng không đủ 1 xe — quy trình xử lý lô NL không trọn 1 phiếu cân'],
        ['P1-4', 'Có thể chốt số liệu hàng tuần thay vì hàng ngày — cấu hình tần suất báo cáo phế phẩm'],
    ], widths=[1.5, 14.5])

add_h(doc, '4.3 Phân kỳ rõ ràng từ khách', level=2)
add_callout(doc,
    'Trong 2 tháng — Chia giai đoạn đầu sản xuất → chế biến → chấm công. '
    'BA diễn giải đây là 3 sprint chủ đạo của MVP 2 tháng.', kind='info')

doc.add_page_break()

# ═══════ 5. GAP ANALYSIS ═══════
add_h(doc, '5. GAP ANALYSIS — AS-IS vs TO-BE', level=1)
add_table(doc,
    ['#', 'Hạng mục', 'AS-IS', 'TO-BE', 'Gap', 'Ưu tiên'],
    [
        ['G1', 'Mã chế biến', 'Không có (Excel)', 'Mã QR thống nhất, kế thừa qua split/merge', 'LỚN — core gap', 'P0'],
        ['G2', 'Quét QR ở dây chuyền', 'Không quét', 'Quét QR mỗi công đoạn', 'LỚN', 'P0'],
        ['G3', 'Mã thứ phẩm', 'Không có', 'Có mã, có QR, có quản lý', 'TRUNG BÌNH', 'P0'],
        ['G4', 'Truy xuất 2 chiều', 'Không', 'Bao TP ↔ vườn trồng', 'LỚN', 'P0'],
        ['G5', 'Đánh giá hiệu suất', 'Thủ công', 'Tự động theo công nhân/ca/máy + bàn giao chéo', 'TRUNG BÌNH', 'P0'],
        ['G6', 'Mẫu lưu link với lô', 'Có lưu mẫu, không link số', 'Mẫu có QR, gửi mẫu → tra ngay lô', 'NHỎ', 'P0'],
        ['G7', 'Báo cáo phế phẩm', 'Tích lũy 2-3 ngày, ad hoc', 'Cấu hình tần suất tuần · tự động tổng hợp', 'NHỎ', 'P1'],
        ['G8', 'Tích hợp ERP', 'ERP độc lập', 'Kế thừa mã vào/ra · tránh nhập trùng', 'TRUNG BÌNH', 'P1'],
        ['G9', 'Bóc hàng không đủ xe', 'Không có quy trình', 'Quy trình xử lý lô phân mảnh', 'NHỎ', 'P1'],
        ['G10', 'Chứng nhận EUDR/RFA', 'Chưa số hóa', 'Đầy đủ minh chứng + đóng gói audit', 'LỚN', 'P2 (hoãn)'],
        ['G11', 'FMS deep integration', '—', 'Sync HarvestEvent realtime', 'LỚN', 'P2 (hoãn)'],
        ['G12', 'Đối soát vệ tinh', '—', 'Sentinel-2 tự động', 'LỚN', 'P2 (hoãn)'],
        ['G13', 'Cupping cảm quan', '—', 'Score Q-Grade', 'TRUNG BÌNH', 'P2 (hoãn)'],
    ], widths=[1.0, 3.5, 3.0, 4.5, 2.0, 1.7])

doc.add_page_break()

# ═══════ 6. ĐIỀU CHỈNH THIẾT KẾ ═══════
add_h(doc, '6. ĐIỀU CHỈNH THIẾT KẾ', level=1)

add_h(doc, '6.1 Thu hẹp scope MVP — từ 8 module xuống 4+1', level=2)
add_table(doc,
    ['Module v2.0', 'MVP 2 tháng', 'Lý do'],
    [
        ['1. Tiếp nhận xe (3-stage)', 'Rút gọn — chỉ Stage 1 cơ bản', 'Trạm cân + ERP đã có · chỉ bổ sung mã chế biến'],
        ['2. Sản xuất (MES core)', 'GIỮ + nhấn mạnh — TRỌNG TÂM MVP', 'Gap lớn nhất G1+G2+G3'],
        ['3. KCS / Chất lượng', 'Rút gọn — KCS tiếp nhận + KCS cuối', 'Khách cần đơn giản, bỏ Cupping'],
        ['4. Đóng gói & Xuất hàng', 'Giữ', 'Cần thiết để đóng vòng truy xuất'],
        ['5. Kho', 'HOÃN — kế thừa từ ERP', 'Khách đã có WMS/ERP'],
        ['6. Truy xuất nguồn gốc', 'Giữ — đây là USP', 'P0-3 và P0-5'],
        ['7. Báo cáo / BI', 'Rút gọn — tuần', 'Khách chấp nhận tuần'],
        ['8. Quản trị hệ thống', 'Tối thiểu — Master + RBAC', 'Bắt buộc'],
        ['MỚI: Đánh giá hiệu suất', 'THÊM VÀO', 'Yêu cầu P0-6'],
    ], widths=[4.5, 5.5, 6.0])

add_h(doc, '6.2 Bổ sung "Mã chế biến" — entity cốt lõi', level=2)
add_p(doc, 'Tên gọi nội bộ trong codebase: production_lot. UI tiếng Việt: "Mã chế biến".')
add_p(doc, 'Cấu trúc đề xuất:', bold=True)
add_callout(doc, 'PRD-{YYMMDD}-{NCC}-{SEQ3}    ví dụ: PRD-260508-NHO01-007', kind='success')
for t in [
    'PRD = Production (phân biệt với LOT của ERP cũ)',
    '260508 = ngày tạo lệnh sản xuất (ngắn cho công nhân nhớ)',
    'NHO01 = mã nông hộ (kế thừa từ ERP)',
    '007 = số thứ tự trong ngày',
    'Khi split: thêm hậu tố cỡ sàng — PRD-260508-NHO01-007-S18, -S16, -S13, -S12, -LS (lọt sàng), -ME (mẻ), -NH (hạt nhẹ)',
    'Khi merge: PRD-MERGE-260508-001 với parent_lot_codes[] = [...]',
]: add_bullet(doc, t)

add_h(doc, '6.3 Bổ sung mã thứ phẩm (P0-4)', level=2)
add_p(doc, 'Đây là yêu cầu mới chưa có trong v2.0.')
add_callout(doc,
    'by_product { id, code (BPR-...), source_production_lot_id, type (broken/light/screen_loss/manual_reject), '
    'qty_kg, gmp_stage_origin, intended_use (sale/recycle/disposal), destination_warehouse_id, sold_to, price_per_kg }',
    kind='info')
add_p(doc, 'Mỗi loại thứ phẩm có mã + QR riêng, có thể bán hoặc tái chế lại line. Đầu ra ERP để xuất hóa đơn.')

add_h(doc, '6.4 Module mới: Đánh giá hiệu suất công nhân (P0-6)', level=2)
add_table(doc,
    ['Tiêu chí', 'Tracked?', 'Cách đo'],
    [
        ['Sản lượng/ca', 'Có', 'Tổng kg out của các ProcessRun gắn worker_id'],
        ['Yield trung bình', 'Có', 'Trung bình yield của ProcessRun trong ca'],
        ['Tỷ lệ phế tay (cho bàn nhặt)', 'Có', 'qty_reject_manual / qty_in'],
        ['Sự cố/dừng máy', 'Có', 'Đếm từ note "báo sự cố"'],
        ['Bàn giao ca', 'Có', '1 form bàn giao bắt buộc cuối ca với worker kế tiếp ký số'],
        ['Giám sát chéo', 'Có', 'Worker ca sau quét QR worker ca trước → hệ thống ghi nhận đã giám sát'],
    ], widths=[5.0, 2.5, 8.5])
add_p(doc, 'View đề xuất: "Bảng xếp hạng ca" — 5 KPI theo công nhân/máy/ca.', italic=True)

add_h(doc, '6.5 Giảm tần suất báo cáo phế phẩm (P1-4)', level=2)
for t in [
    'Master data có cấu hình waste_report_frequency (daily/weekly/monthly).',
    'Mặc định: weekly theo yêu cầu khách.',
    'Công nhân vẫn ghi sản lượng phế mỗi mẻ (1 ô số) nhưng KHÔNG bắt buộc tổng hợp hàng ngày.',
    'Hệ thống tự cộng dồn cuối tuần, sinh báo cáo Yield đã trừ phế.',
]: add_bullet(doc, t)

add_h(doc, '6.6 Tích hợp ERP — kế thừa mã (P1-2)', level=2)
add_table(doc,
    ['Hướng', 'Dữ liệu', 'Chiến lược MVP'],
    [
        ['ERP → CPNX-MES', 'Mã NCC, mã NL, mã SKU TP', 'API pull hàng đêm hoặc CSV import'],
        ['CPNX-MES → ERP', 'Mã chế biến, lệnh nhập kho NL/TP, sản lượng phế', 'API push real-time'],
    ], widths=[5.0, 6.0, 5.0])
add_p(doc, 'Hai hệ độc lập về cơ sở dữ liệu — chỉ đồng bộ mã master qua mapping table.', italic=True)

add_h(doc, '6.7 Mẫu lưu link với lô (P0-8)', level=2)
for t in [
    'Mỗi mẫu lưu (≥300g, lưu 6 tháng) có mã: MLU-YYMMDD-{lot_code_short}-{seq}',
    'Nhãn QR in dán lên túi mẫu',
    'Khi gửi mẫu cho khách: ghi chú trong sample_dispatches table — khách → lô gốc',
    'Khách quét QR mẫu → ra trang truy xuất công khai của lô đó',
]: add_bullet(doc, t)

doc.add_page_break()

# ═══════ 7. PHẠM VI MVP 2 THÁNG ═══════
add_h(doc, '7. PHẠM VI MVP 2 THÁNG (REVISED)', level=1)

add_h(doc, '7.1 Lộ trình 8 tuần — chia 3 giai đoạn theo khách', level=2)
add_table(doc,
    ['Tuần', 'Giai đoạn', 'Backlog', 'Bàn giao'],
    [
        ['W1-W2', 'Sản xuất',
         'Master data · Auth/RBAC · Mã chế biến entity · API tạo Production Lot · In QR cơ bản',
         'Module Master Data + tạo được Mã chế biến từ phiếu cân'],
        ['W3-W5', 'Chế biến',
         'Quét QR vào máy · Ghi nhận mẻ (form generic) · Split/Merge lot · Sinh mã thứ phẩm · Truy xuất 2 chiều cơ bản',
         'Công nhân quét QR → ghi mẻ · Đầy đủ chuỗi truy xuất'],
        ['W6-W8', 'Chấm công + UAT',
         'Đánh giá hiệu suất công nhân · Bàn giao ca · Báo cáo phế tuần · UAT · Đào tạo công nhân',
         'Go-live MVP'],
    ], widths=[1.5, 2.5, 7.5, 5.0])

add_h(doc, '7.2 Đặc điểm kỹ thuật MVP', level=2)
for t in [
    'Tech stack: ASP.NET Core 8 MVC + Razor (theo rule EcoTech2A) — KHÔNG SPA',
    'Mobile: PWA cùng codebase, offline-first đơn giản (ServiceWorker cache + sync)',
    'Database: SQL Server + EF Core',
    'Auth: Cookie cho Portal · JWT cho API',
    'Tích hợp ERP: REST API hoặc CSV import (chốt sau khi biết ERP nào)',
    'In QR: Zebra ZPL over TCP/IP',
]: add_bullet(doc, t)

add_h(doc, '7.3 KHÔNG có trong MVP 2 tháng (hoãn sang giai đoạn 2)', level=2)
for t in [
    'Module Chứng nhận chi tiết (EUDR/RFA/4C/UTZ/Organic/Fair Trade)',
    'Đối soát vệ tinh tự động Sentinel-2 / WRI GFW',
    'FMS deep integration (chỉ giữ link supplier_code đơn giản)',
    'Cupping cảm quan + Q-Grade scoring',
    'IoT cảm biến sấy + auto-import từ Color Sorter',
    'Trang QR công khai song ngữ EN',
    'Multi-tenant',
    'Mobile native (Flutter/React Native)',
]: add_bullet(doc, t)

doc.add_page_break()

# ═══════ 8. RỦI RO ═══════
add_h(doc, '8. RỦI RO & MITIGATION', level=1)
add_table(doc,
    ['#', 'Rủi ro', 'XS', 'TĐ', 'Mitigation'],
    [
        ['R1', 'Công nhân không adopt UI — vẫn ghi tay', 'Cao', 'Cao',
         'Onboarding 1 tuần với tablet thật · UI đơn giản nhất · Quản đốc đứng cùng khi đào tạo · cho phép ghi tay backup ngày đầu'],
        ['R2', 'ERP team không support tích hợp đúng hạn', 'TB', 'Cao',
         'Sprint W1 phải gặp ERP team chốt API/CSV · fallback dùng nhập tay master data'],
        ['R3', 'Mã chế biến chưa unique nếu có 2 nhà máy', 'Thấp', 'TB',
         'Schema có tenant_id từ ngày 1 · prefix factory_code trong tương lai'],
        ['R4', 'Khách thay đổi yêu cầu giữa chừng', 'TB', 'Cao',
         'Giữ scope chặt · change request phải PM ký · ưu tiên giữ MVP đúng hạn'],
        ['R5', 'Thiết bị WiFi/mạng nhà máy không ổn định', 'TB', 'Cao',
         'PWA offline-first ngày đầu · KHÔNG đặt server on-prem chưa khảo sát'],
        ['R6', 'Dữ liệu lịch sử Excel không nhập được', 'Cao', 'Thấp',
         'Không nhập lại lịch sử · chỉ bắt đầu từ ngày go-live · cung cấp công cụ xem song song'],
        ['R7', 'Phế phẩm ghi tuần → bị bỏ sót', 'TB', 'TB',
         'Hệ thống tự nhắc thứ 2 hàng tuần · KCS leader xác nhận trước khi đóng tuần'],
    ], widths=[1.0, 4.5, 1.2, 1.2, 8.1])

doc.add_page_break()

# ═══════ 9. CÂU HỎI ═══════
add_h(doc, '9. CÂU HỎI CẦN LÀM RÕ', level=1)

questions = [
    ('9.1 Về ERP và mã hệ thống', [
        'ERP đang dùng phần mềm gì cụ thể (Misa, Bravo, Fast, SAP B1, in-house)?',
        'ERP có REST API chưa hay chỉ export Excel/CSV?',
        'Cấu trúc mã hàng vào / mã hàng ra trong ERP hiện tại là gì? Có ràng buộc gì khi đặt mã chế biến mới?',
        'Ai bên ERP làm điểm liên lạc kỹ thuật?',
    ]),
    ('9.2 Về quy trình bóc hàng không đủ 1 xe', [
        'Trường hợp này xảy ra với tần suất bao nhiêu / tháng?',
        'Hiện tại nhà máy đang xử lý sao? (Đợi đủ cân? Cân lẻ? Trộn với xe khác?)',
        'Khách muốn chia thành nhiều lô con hay gộp vào lô chung?',
    ]),
    ('9.3 Về đánh giá hiệu suất công nhân', [
        'Tiêu chí đánh giá hiệu suất hiện tại là gì? (KPI dùng thưởng/phạt?)',
        'Ca làm việc 1 ngày bao nhiêu ca? Mỗi ca bao nhiêu công nhân?',
        'Có công nhân chuyên 1 máy hay luân phiên?',
        'Bàn giao ca hiện tại làm thế nào? Có biên bản giấy chưa?',
    ]),
    ('9.4 Về thứ phẩm', [
        'Các loại thứ phẩm cụ thể: cà mẻ, lọt sàng, hạt nhẹ, phế tay — loại nào bán được, loại nào tái chế, loại nào hủy?',
        'Giá bán thứ phẩm khoảng bao nhiêu / kg? Bán cho ai?',
        'Ai duyệt việc bán thứ phẩm — kế toán hay quản đốc?',
    ]),
    ('9.5 Về mẫu lưu', [
        'Mẫu lưu hiện đang lưu ở đâu? Ai quản? Túi mẫu có mã chưa?',
        'Tần suất gửi mẫu cho khách bao nhiêu / tháng? Quy trình gửi hiện tại như thế nào?',
    ]),
    ('9.6 Về phế phẩm tuần', [
        'Có quy định bao nhiêu phế thì PHẢI báo ngay (không chờ tuần)?',
        'Cuối tuần khóa sổ vào ngày nào (CN hay T2 sáng)?',
    ]),
]
n = 1
for sec_title, items in questions:
    add_h(doc, sec_title, level=2)
    for q in items:
        p = doc.add_paragraph(style='List Number')
        r = p.add_run(q); set_run(r, size=11)
        n += 1

# ═══════ 10. NEXT STEPS ═══════
add_h(doc, '10. NEXT STEPS', level=1)
add_table(doc,
    ['#', 'Việc cần làm', 'Người phụ trách', 'Hạn'],
    [
        ['1', 'Gửi báo cáo này cho khách xác nhận lại 5 takeaway', 'BA', '09/05/2026'],
        ['2', 'Họp với ERP team SMC chốt giao thức tích hợp', 'BA + Tech Lead', '12/05/2026'],
        ['3', 'Trả lời 18 câu hỏi mục 9 (qua email hoặc họp ngắn)', 'Khách (qua BA)', '14/05/2026'],
        ['4', 'Cập nhật SRS v2.1 với scope đã hẹp', 'BA', '16/05/2026'],
        ['5', 'Đặc tả chi tiết Mã chế biến + thứ phẩm + đánh giá hiệu suất', 'BA', '16/05/2026'],
        ['6', 'Cập nhật demo.html giảm phức tạp + thêm Mã chế biến QR + Đánh giá hiệu suất', 'FE Dev', '19/05/2026'],
        ['7', 'Demo lần 2 cho khách + ký SoW MVP 2 tháng', 'PM', '22/05/2026'],
        ['8', 'Sprint 0 kickoff (W1)', 'Toàn đội', '26/05/2026'],
        ['9', 'Go-live MVP', 'Toàn đội', '21/07/2026'],
    ], widths=[1.0, 7.5, 4.0, 3.5])

doc.add_page_break()

# ═══════ 11. PHỤ LỤC ═══════
add_h(doc, '11. PHỤ LỤC — BIÊN BẢN GỐC ĐÃ HỆ THỐNG HÓA', level=1)

add_h(doc, '11.1 Yêu cầu chức năng', level=2)
for t in [
    'Mã ra thứ phẩm',
    'Từ mã xuất truy ngược mã chế biến → vườn trồng',
    'Đánh giá được hiệu suất (bàn giao ca, giám sát chéo)',
    'Mẫu cần gửi cho khách → xác định của lô hàng nào',
    'Chế biến cần quét QR, lấy được toàn bộ thông tin',
    'Tạo QR đầu ra từ khâu chế biến · sinh nhiều mã sản phẩm con',
    'Khi sản phẩm xuất kho quét QR truy xuất ngược chế biến',
    'Khi làm 3 nguồn dữ liệu, đi kèm mã hàng và vị trí đang quét mã từng công đoạn',
    'Kế thừa các mã sử dụng ERP',
    'Trường hợp bóc hàng không đủ 1 xe',
]: add_bullet(doc, t)

add_h(doc, '11.2 Yêu cầu phi chức năng', level=2)
for t in [
    'Đơn giản hóa để có thể sử dụng',
    'Trong 2 tháng (timeline)',
    'Có thể chốt số liệu hàng tuần thay vì hàng ngày',
]: add_bullet(doc, t)

add_h(doc, '11.3 Hiện trạng được khách xác nhận', level=2)
for t in [
    'Đã có trạm cân (phiếu xuất kho có mã đầu vào và đầu ra)',
    'Đang thao tác thủ công KCS, chưa rõ ràng mã chế biến chưa được đưa vào sử dụng',
    'Đánh giá hiệu suất vẫn còn nhập thủ công',
    'Nhà máy nhiều loại hàng tập hợp lô, phải tính được đầu ra bao nhiêu, sinh ra nhiều mã SP con',
    'Có mã vào và xuất, chưa có mã chế biến — sử dụng Excel thủ công',
    'Mã QR định hình hiện tại đang tự làm tay',
    'Không làm theo mẻ theo lô, chỉ tính đầu ra - đầu vào',
    'Khi đưa vào không đong đếm đầu vào được',
    'Mỗi ngày chế biến ra lượng phế rất nhỏ, 2-3 ngày dồn lại mới báo cáo',
]: add_bullet(doc, t)

add_h(doc, '11.4 Khẳng định mục tiêu của khách', level=2)
add_callout(doc, 'Mục đích chính là SẢN XUẤT.', kind='success')

add_h(doc, '11.5 Phân kỳ giai đoạn 2 tháng (theo khách)', level=2)
add_callout(doc, 'Trong 2 tháng — Chia giai đoạn đầu sản xuất → chế biến → chấm công', kind='info')

add_h(doc, '11.6 Nhân sự xác nhận', level=2)
add_table(doc,
    ['Bên', 'Người ký', 'Ngày'],
    [['Khách hàng (SMC)', '(chờ ký)', ''], ['Tư vấn (EcoTech2A)', 'Bùi Tiến Thanh — BA', '08/05/2026']],
    widths=[5.0, 8.0, 3.0])

doc.add_paragraph()
add_p(doc, '— Hết tài liệu —', italic=True, color=INK_600, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p(doc, 'Báo cáo BA · CPNX-MES · v1.0 · 08/05/2026 · Nội bộ', size=9, italic=True, color=INK_600, align=WD_ALIGN_PARAGRAPH.CENTER)

# save
out = r'd:/EcoTech2A/SMC-SoHoaNhaMayBD/Documents/Bao_cao_BA_sau_hop_2026-05-08.docx'
doc.save(out)
print(f'OK: {out}')
print(f'Size: {os.path.getsize(out)} bytes')
