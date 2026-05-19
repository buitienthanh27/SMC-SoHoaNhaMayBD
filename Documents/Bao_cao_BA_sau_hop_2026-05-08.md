# BÁO CÁO PHÂN TÍCH NGHIỆP VỤ
## Sau buổi họp khách hàng SMC ngày 08/05/2026

| | |
|---|---|
| **Dự án** | CPNX-MES — Số hóa nhà máy chế biến cà phê nhân xanh |
| **Khách hàng** | Công ty TNHH MTV XNK 2-9 Đắk Lắk (SMC) |
| **Bên tư vấn** | EcoTech2A |
| **Người soạn** | BA — Bùi Tiến Thanh |
| **Ngày soạn** | 08/05/2026 |
| **Phiên bản** | 1.0 |
| **Trạng thái** | Bản nháp gửi khách xác nhận |
| **Tài liệu liên quan** | SRS_CPNX_MES_v2.0.docx · demo.html · Biên bản họp 08/05/2026 |

---

## 1. TÓM TẮT EXECUTIVE

Buổi họp 08/05/2026 cho thấy **5 thay đổi quan trọng** so với SRS v2.0:

1. **Khoảng trống cốt lõi của khách là "Mã chế biến"** — không phải toàn bộ MES. Trạm cân và kho đã có ERP/phiếu giấy. Chế biến đang Excel thủ công, chưa có mã định danh cho từng mẻ/lô đang chạy. Đây là **trọng tâm MVP**.

2. **Yêu cầu đơn giản hóa** — khách lo công nhân khó adopt nếu giao diện phức tạp. Phải rút gọn từ 8 module v2.0 còn ~4 module ưu tiên cho 2 tháng đầu.

3. **Timeline rút ngắn còn 2 tháng** cho giai đoạn đầu — MVP từ 12 tuần xuống còn 8 tuần. Phải cắt scope: bỏ Cupping chi tiết, bỏ đối soát vệ tinh tự động, hoãn module Chứng nhận sang giai đoạn 2.

4. **Phát sinh 2 yêu cầu mới chưa có trong SRS v2.0:**
   - Mã thứ phẩm (cà mẻ, lọt sàng, hạt nhẹ, phế tay) — cần định danh để bán/tái chế.
   - Đánh giá hiệu suất công nhân — bàn giao ca + giám sát chéo.

5. **Cho phép chốt phế phẩm theo TUẦN** thay vì hàng ngày — khách thừa nhận phế nhỏ, công nhân không đủ động lực ghi mỗi ngày.

### Quyết định cần được phê duyệt

| # | Quyết định | Đề xuất |
|---|---|---|
| Q1 | Phạm vi MVP 8 tuần | Chỉ làm 4 module: Mã chế biến QR + Ghi nhận mẻ + Truy xuất 2 chiều + Đánh giá hiệu suất |
| Q2 | Hoãn module nào | Chứng nhận chi tiết · Đối soát vệ tinh · FMS deep integration · Cupping cảm quan |
| Q3 | Tích hợp ERP | Kế thừa mã vào/ra từ ERP, KHÔNG xây lại WMS · cần ERP team cử người support |
| Q4 | Tần suất báo cáo phế | Mặc định tuần · cho phép cấu hình theo nhà máy |
| Q5 | Mã chế biến cấu trúc | `LOT-YYYYMMDD-NCC-SEQ` thuần Việt · split/merge giữ parent_lot_ids[] |

---

## 2. THÔNG TIN CUỘC HỌP

- **Thời gian**: 08/05/2026
- **Mục đích**: Trình bày đề xuất CPNX-MES v2.0 và lấy phản hồi từ khách
- **Nguồn ghi nhận**: Biên bản nội bộ EcoTech2A (BA Bùi Tiến Thanh)

---

## 3. PHÂN TÍCH HIỆN TRẠNG (AS-IS)

Phỏng theo trao đổi của khách, bức tranh hiện tại tại nhà máy SMC như sau:

### 3.1 Cái đã có

| Hệ thống | Trạng thái | Ghi chú từ khách |
|---|---|---|
| **Trạm cân** | Đã có | Có phiếu xuất kho với mã đầu vào và đầu ra |
| **ERP** | Đã có | Quản lý mã hàng vào, mã hàng xuất · KHÔNG có mã chế biến |
| **Excel thủ công** | Đang dùng | Toàn bộ thao tác KCS, định hình mã, đánh giá hiệu suất |

### 3.2 Cái CHƯA có (pain points)

1. **KHÔNG có mã chế biến** — nhà máy có "mã vào" và "mã xuất" nhưng giữa hai mã đó là **hộp đen**. Không biết chính xác lô nào đang chạy ở máy nào, tại thời điểm nào.

2. **KCS thao tác thủ công** — chưa rõ ràng, chưa số hóa.

3. **Đánh giá hiệu suất nhập thủ công** — không có cơ chế bàn giao ca chuẩn, không có giám sát chéo có hệ thống.

4. **KHÔNG quét QR ở khâu chế biến** — công nhân không biết đang xử lý lô nào của nhà cung cấp nào.

5. **KHÔNG làm theo mẻ/lô** — chỉ tính tổng đầu vào và đầu ra cuối ngày. Khi đưa NL vào dây chuyền KHÔNG đong đếm đầu vào được → không thể tính yield theo mẻ.

6. **Phế phẩm tích lũy 2-3 ngày mới báo cáo** — vì lượng nhỏ, công nhân không đủ động lực ghi.

7. **Nhiều loại hàng tập hợp lô** — phải tính được đầu ra mỗi loại, sinh ra nhiều mã SP con (S18, S16, S13, S12, lọt sàng, cà mẻ, thứ phẩm).

8. **QR code đang tự làm tay** — không có hệ thống định hình thống nhất.

9. **Trường hợp "bóc hàng không đủ 1 xe"** — chưa có quy trình xử lý.

### 3.3 Sơ đồ AS-IS đơn giản

```
[Trạm cân + ERP có mã]
         ↓
   ┌─────────────────────┐
   │   HỘP ĐEN CHẾ BIẾN  │  ← Excel thủ công, không mã, không truy xuất
   │   (KCS thủ công)    │
   └─────────────────────┘
         ↓
[Kho TP + ERP có mã]
```

---

## 4. PHÂN TÍCH MONG MUỐN (TO-BE)

Tổng hợp từ ghi chú "Mong muốn" trong biên bản, sắp xếp theo độ ưu tiên BA đánh giá:

### 4.1 Ưu tiên cao (P0 — phải có trong MVP 2 tháng)

| # | Mong muốn của khách | Diễn giải BA |
|---|---|---|
| P0-1 | "Chế biến cần quét mã QR, lấy được toàn bộ thông tin" | Mỗi lô NL khi vào dây chuyền có 1 mã chế biến + QR. Công nhân quét QR → app hiện thông tin lô (NCC, ngày nhập, kết quả KCS). |
| P0-2 | "Tạo QR code đầu ra từ khâu chế biến · Sinh ra nhiều mã sản phẩm con" | Sau công đoạn split (phân cỡ sàng), sinh nhiều lot con với mã + QR riêng — kế thừa từ lot mẹ. |
| P0-3 | "Khi sản phẩm xuất ra khỏi kho quét mã QR có thể truy xuất ngược lại quá trình chế biến" | Truy xuất xuôi: từ bao TP → đầy đủ chuỗi chế biến → vườn trồng. |
| P0-4 | "Mã ra thứ phẩm" | Cà mẻ, lọt sàng, hạt nhẹ, phế tay đều có mã định danh để bán hoặc tái chế. |
| P0-5 | "Từ mã xuất truy ngược mã chế biến → vườn trồng" | Truy xuất ngược 2 chiều — đã có trong v2.0, giữ nguyên. |
| P0-6 | "Đánh giá hiệu suất (bàn giao ca, giám sát chéo)" | Module mới: theo dõi sản lượng/chất lượng theo công nhân + ca + máy. Có cơ chế bàn giao chính thức. |
| P0-7 | "Đơn giản hóa để có thể sử dụng" | UX must — cắt giảm form, tự động hóa nhập liệu, ít chữ. |
| P0-8 | "Mẫu cần gửi mẫu cho khách hàng để xác định của lô hàng nào" | Mỗi mẫu lưu có mã link với lot · gửi mẫu thì in nhãn có QR + thông tin lot. |

### 4.2 Ưu tiên trung bình (P1 — giai đoạn 2)

| # | Mong muốn |
|---|---|
| P1-1 | "Khi làm 3 nguồn dữ liệu, đi kèm mã hàng và vị trí đang quét mã từng công đoạn" — tracking vị trí quét theo từng GMP |
| P1-2 | "Kế thừa các mã sử dụng ERP" — tích hợp đẩy/lấy mã từ ERP |
| P1-3 | "Trường hợp bóc hàng không đủ 1 xe" — quy trình xử lý lô NL không trọn 1 phiếu cân |
| P1-4 | Có thể chốt số liệu hàng tuần thay vì hàng ngày — cấu hình tần suất báo cáo phế phẩm |

### 4.3 Phân kỳ rõ ràng từ khách

> "Trong 2 tháng — Chia giai đoạn đầu sản xuất → chế biến → chấm công"

BA diễn giải đây là **3 sprint chủ đạo của MVP 2 tháng**:

```
[Sprint 1-2: Sản xuất]   → Mã chế biến + QR + lô NL vào dây chuyền
[Sprint 3-5: Chế biến]   → Ghi nhận mẻ + sinh lot con + truy xuất 2 chiều
[Sprint 6-8: Chấm công]  → Đánh giá hiệu suất công nhân + bàn giao ca
```

---

## 5. GAP ANALYSIS — AS-IS vs TO-BE

| # | Hạng mục | AS-IS hiện tại | TO-BE mong muốn | Gap | Ưu tiên |
|---|---|---|---|---|---|
| G1 | Mã chế biến | Không có (Excel thủ công) | Mã QR thống nhất, kế thừa qua split/merge | **LỚN** — core gap | P0 |
| G2 | Quét QR ở dây chuyền | Không quét | Quét QR mỗi công đoạn | LỚN | P0 |
| G3 | Mã thứ phẩm | Không có | Có mã, có QR, có quản lý | TRUNG BÌNH | P0 |
| G4 | Truy xuất 2 chiều | Không | Bao TP ↔ vườn trồng | LỚN | P0 |
| G5 | Đánh giá hiệu suất | Thủ công, không hệ thống | Tự động theo công nhân/ca/máy + bàn giao chéo | TRUNG BÌNH | P0 |
| G6 | Mẫu lưu link với lô | Có lưu mẫu nhưng không link số | Mẫu có QR, gửi mẫu cho khách → tra ngay lô | NHỎ | P0 |
| G7 | Báo cáo phế phẩm | Tích lũy 2-3 ngày, ad hoc | Cấu hình tần suất tuần · tự động tổng hợp | NHỎ | P1 |
| G8 | Tích hợp ERP | ERP độc lập | Kế thừa mã vào/ra · tránh nhập trùng | TRUNG BÌNH | P1 |
| G9 | Bóc hàng không đủ 1 xe | Không có quy trình | Quy trình xử lý lô NL phân mảnh | NHỎ | P1 |
| G10 | Chứng nhận EUDR/RFA | Chưa số hóa | Đầy đủ minh chứng + đóng gói audit | LỚN | **P2** (hoãn — không vào MVP) |
| G11 | FMS deep integration | — | Sync HarvestEvent realtime | LỚN | **P2** (hoãn) |
| G12 | Đối soát vệ tinh | — | Sentinel-2 tự động | LỚN | **P2** (hoãn) |
| G13 | Cupping cảm quan | — | Score Q-Grade | TRUNG BÌNH | **P2** (hoãn) |

---

## 6. ĐIỀU CHỈNH THIẾT KẾ

Dựa trên 5 takeaway ở mục 1 và Gap analysis ở mục 5, đề xuất các điều chỉnh sau so với SRS v2.0:

### 6.1 Thu hẹp scope MVP — từ 8 module xuống 4 module

| Module v2.0 | MVP 2 tháng | Lý do |
|---|---|---|
| 1. Tiếp nhận xe (3-stage) | **Rút gọn** — chỉ giữ Stage 1 cơ bản (cân + KCS sơ bộ + nhập kho NL). Bỏ RFID, đối soát vệ tinh ra. | Stage 1 đã có ERP/cân hiện hữu — chỉ bổ sung phần còn thiếu là MÃ chế biến |
| 2. Sản xuất (MES core) | **Giữ + nhấn mạnh** — đây là TRỌNG TÂM. Mã chế biến + QR + ghi nhận mẻ + sinh lot con. | Chính là gap lớn nhất G1+G2+G3 |
| 3. KCS / Chất lượng | **Rút gọn** — chỉ KCS sơ bộ tiếp nhận + KCS cuối trước đóng bao. Bỏ Cupping. | Khách cần đơn giản hóa, không bắt buộc Cupping ngay |
| 4. Đóng gói & Xuất hàng | **Giữ** — đóng bao + in nhãn QR + xuất theo PO. | Cần thiết để đóng vòng truy xuất |
| 5. Kho | **Hoãn** — kế thừa từ ERP hiện hữu. | Khách đã có WMS/ERP cho kho |
| 6. Truy xuất nguồn gốc | **Giữ — đây là USP** | Yêu cầu rõ trong P0-3 và P0-5 |
| 7. Báo cáo / BI | **Rút gọn** — chỉ Dashboard cơ bản + báo cáo hao hụt theo TUẦN | Khách chấp nhận tần suất tuần |
| 8. Quản trị hệ thống | **Giữ tối thiểu** — Master data + RBAC | Bắt buộc phải có |
| **MỚI: Đánh giá hiệu suất** | **THÊM VÀO** | Yêu cầu P0-6 |

### 6.2 Bổ sung "Mã chế biến" — entity cốt lõi

Tên gọi nội bộ trong codebase: `production_lot` (giữ tiếng Anh trong DB). UI tiếng Việt: **Mã chế biến**.

**Cấu trúc đề xuất:**

```
PRD-{YYMMDD}-{NCC}-{SEQ3}
ví dụ: PRD-260508-NHO01-007
```

**Ý nghĩa**:
- `PRD` = Production (phân biệt với LOT của ERP cũ)
- `260508` = ngày tạo lệnh sản xuất (ngắn gọn cho công nhân nhớ)
- `NHO01` = mã nông hộ (kế thừa từ ERP)
- `007` = số thứ tự trong ngày

**Khi split**: thêm hậu tố cỡ sàng → `PRD-260508-NHO01-007-S18`, `-S16`, `-S13`, `-S12`, `-LS` (lọt sàng), `-ME` (mẻ), `-NH` (hạt nhẹ).

**Khi merge**: tạo mã mới `PRD-MERGE-260508-001` với `parent_lot_codes[] = ['PRD-260508-NHO01-007', 'PRD-260507-NHO02-003']`.

### 6.3 Bổ sung mã thứ phẩm (P0-4)

Đây là yêu cầu mới chưa có trong v2.0. Đề xuất schema:

```
by_product:
  id, code (BPR-...), source_production_lot_id, type (broken/light/screen_loss/manual_reject),
  qty_kg, gmp_stage_origin, intended_use (sale/recycle/disposal),
  destination_warehouse_id, sold_to (nullable), price_per_kg (nullable)
```

**Mỗi loại thứ phẩm có mã + QR riêng**, có thể bán hoặc tái chế lại line. Đầu ra ERP để xuất hóa đơn.

### 6.4 Module mới: Đánh giá hiệu suất công nhân (P0-6)

| Tiêu chí | Tracked | Cách đo |
|---|---|---|
| Sản lượng/ca | Có | Tổng kg out của các ProcessRun gắn worker_id |
| Yield trung bình | Có | Trung bình yield của ProcessRun trong ca |
| Tỷ lệ phế tay (cho bàn nhặt) | Có | qty_reject_manual / qty_in |
| Sự cố/dừng máy | Có | Đếm từ note "báo sự cố" |
| Bàn giao ca | Có | 1 form bàn giao bắt buộc cuối ca với worker kế tiếp ký số |
| Giám sát chéo | Có | Worker ca sau quét QR worker ca trước → hệ thống ghi nhận đã giám sát |

**View đề xuất**: "Bảng xếp hạng ca" — 5 KPI theo công nhân/máy/ca.

### 6.5 Giảm tần suất báo cáo phế phẩm (P1-4)

- Master data có cấu hình `waste_report_frequency` (daily/weekly/monthly).
- Mặc định: **weekly** theo yêu cầu khách.
- Công nhân vẫn ghi sản lượng phế mỗi mẻ (ít gánh nặng — chỉ 1 ô số), nhưng **không bắt buộc tổng hợp hàng ngày**.
- Hệ thống tự cộng dồn cuối tuần, sinh báo cáo Yield đã trừ phế.

### 6.6 Tích hợp ERP — kế thừa mã (P1-2)

| Hướng | Dữ liệu | Chiến lược MVP |
|---|---|---|
| ERP → CPNX-MES | Mã NCC, mã hàng nguyên liệu, mã SKU thành phẩm | API pull hàng đêm hoặc CSV import |
| CPNX-MES → ERP | Mã chế biến, lệnh nhập kho NL, lệnh nhập kho TP, sản lượng phế | API push real-time |

Hai hệ độc lập về cơ sở dữ liệu — chỉ đồng bộ mã master qua **mapping table**.

### 6.7 Mẫu lưu link với lô (P0-8)

Mỗi mẫu lưu (≥300g, lưu 6 tháng) có:
- Mã `MLU-YYMMDD-{lot_code_short}-{seq}`
- Nhãn QR in dán lên túi mẫu
- Khi gửi mẫu cho khách: ghi chú trong `sample_dispatches` table — khách → lô gốc.
- Khách quét QR mẫu → ra trang truy xuất công khai của lô đó.

---

## 7. PHẠM VI MVP 2 THÁNG (REVISED)

### 7.1 Lộ trình 8 tuần — chia 3 giai đoạn theo khách

| Tuần | Giai đoạn | Backlog | Bàn giao |
|---|---|---|---|
| **W1-W2** | **Sản xuất** | Master data (NCC, máy, kho, SKU, ProcessStageTemplate) · Auth/RBAC · Mã chế biến entity · API tạo Production Lot · In QR cơ bản | Module Master Data + tạo được Mã chế biến từ phiếu cân |
| **W3-W5** | **Chế biến** | Quét QR vào máy · Ghi nhận mẻ (form generic 1 màn) · Split/Merge lot · Sinh mã thứ phẩm · Truy xuất 2 chiều cơ bản | Công nhân quét QR → ghi mẻ · Đầy đủ chuỗi truy xuất |
| **W6-W8** | **Chấm công + UAT** | Đánh giá hiệu suất công nhân · Bàn giao ca · Báo cáo phế tuần · UAT · Đào tạo công nhân | Go-live MVP |

### 7.2 Đặc điểm kỹ thuật MVP

- **Tech stack**: ASP.NET Core 8 MVC + Razor (theo rule EcoTech2A) — KHÔNG SPA
- **Mobile**: PWA cùng codebase, offline-first đơn giản (ServiceWorker cache + sync khi online)
- **Database**: SQL Server + EF Core
- **Auth**: Cookie cho Portal · JWT cho API
- **Tích hợp ERP**: REST API hoặc CSV import (chốt sau khi biết ERP nào)
- **In QR**: Zebra ZPL over TCP/IP

### 7.3 KHÔNG có trong MVP 2 tháng (hoãn sang giai đoạn 2)

- Module Chứng nhận chi tiết (EUDR/RFA/4C/UTZ/Organic/Fair Trade)
- Đối soát vệ tinh tự động Sentinel-2 / WRI GFW
- FMS deep integration (chỉ giữ link supplier_code đơn giản)
- Cupping cảm quan + Q-Grade scoring
- IoT cảm biến sấy + auto-import từ Color Sorter
- Trang QR công khai song ngữ EN
- Multi-tenant
- Mobile native (Flutter/React Native)

---

## 8. RỦI RO & MITIGATION

| # | Rủi ro | Xác suất | Tác động | Mitigation |
|---|---|---|---|---|
| R1 | Công nhân không adopt UI — vẫn ghi tay | Cao | Cao | (1) Onboarding 1 tuần với tablet thật trong tay · (2) UI đơn giản nhất có thể, 1 màn 1 nhiệm vụ · (3) Quản đốc đứng cùng khi đào tạo · (4) Có cơ chế ghi tay backup ngày đầu, KCS nhập sau |
| R2 | ERP team không support tích hợp đúng hạn | Trung bình | Cao | Sprint W1 phải gặp ERP team chốt API/CSV format · Nếu không kịp thì MVP fallback dùng nhập tay master data |
| R3 | "Mã chế biến" chưa unique nếu có 2 nhà máy | Thấp | Trung bình | Schema có tenant_id từ ngày 1 (đã chốt v2.0) · Mã có prefix factory_code trong tương lai |
| R4 | Khách thay đổi yêu cầu giữa chừng | Trung bình | Cao | Giữ scope chặt · mọi change request phải được PM ký phê duyệt · ưu tiên giữ MVP đúng hạn |
| R5 | Thiết bị WiFi/mạng nhà máy không ổn định | Trung bình | Cao | PWA offline-first từ ngày đầu · KHÔNG đặt server on-premise mà chưa khảo sát |
| R6 | Dữ liệu lịch sử Excel không nhập được vào hệ thống | Cao | Thấp | Không nhập lại lịch sử trong MVP · chỉ bắt đầu từ ngày go-live · cung cấp công cụ xem song song |
| R7 | Phế phẩm ghi tuần → bị bỏ sót | Trung bình | Trung bình | Hệ thống tự nhắc vào thứ 2 hàng tuần · KCS leader xác nhận trước khi đóng tuần |

---

## 9. CÂU HỎI CẦN LÀM RÕ (cho buổi họp tiếp)

### 9.1 Về ERP và mã hệ thống
1. ERP đang dùng phần mềm gì cụ thể (Misa, Bravo, Fast, SAP B1, in-house)?
2. ERP có REST API chưa hay chỉ export Excel/CSV?
3. Cấu trúc mã hàng vào / mã hàng ra trong ERP hiện tại là gì? Có ràng buộc gì khi đặt mã chế biến mới?
4. Ai bên ERP làm điểm liên lạc kỹ thuật?

### 9.2 Về quy trình bóc hàng không đủ 1 xe
5. Trường hợp này xảy ra với tần suất bao nhiêu / tháng?
6. Hiện tại nhà máy đang xử lý sao? (Đợi đủ cân? Cân lẻ? Trộn với xe khác?)
7. Khách muốn chia thành nhiều lô con hay gộp vào lô chung?

### 9.3 Về đánh giá hiệu suất công nhân
8. Tiêu chí đánh giá hiệu suất hiện tại là gì? (KPI dùng thưởng/phạt?)
9. Ca làm việc 1 ngày bao nhiêu ca? Mỗi ca bao nhiêu công nhân?
10. Có công nhân chuyên 1 máy hay luân phiên?
11. Bàn giao ca hiện tại làm thế nào? Có biên bản giấy chưa?

### 9.4 Về thứ phẩm
12. Các loại thứ phẩm cụ thể: cà mẻ, lọt sàng, hạt nhẹ, phế tay — loại nào bán được, loại nào tái chế, loại nào hủy?
13. Giá bán thứ phẩm khoảng bao nhiêu / kg? Bán cho ai (cá nhân, công ty thức ăn chăn nuôi)?
14. Ai duyệt việc bán thứ phẩm — kế toán hay quản đốc?

### 9.5 Về mẫu lưu
15. Mẫu lưu hiện đang lưu ở đâu? Ai quản? Túi mẫu có mã chưa?
16. Tần suất gửi mẫu cho khách bao nhiêu / tháng? Quy trình gửi hiện tại như thế nào?

### 9.6 Về phế phẩm tuần
17. Có quy định bao nhiêu phế thì PHẢI báo ngay (không chờ tuần)?
18. Cuối tuần khóa sổ vào ngày nào (CN hay T2 sáng)?

---

## 10. NEXT STEPS

| # | Việc cần làm | Người phụ trách | Hạn |
|---|---|---|---|
| 1 | Gửi báo cáo này cho khách xác nhận lại 5 takeaway | BA | 09/05/2026 |
| 2 | Họp với ERP team SMC chốt giao thức tích hợp | BA + Tech Lead | 12/05/2026 |
| 3 | Trả lời 18 câu hỏi mục 9 (qua email hoặc họp ngắn) | Khách (qua BA) | 14/05/2026 |
| 4 | Cập nhật SRS v2.1 với scope đã hẹp | BA | 16/05/2026 |
| 5 | Đặc tả chi tiết Mã chế biến + thứ phẩm + đánh giá hiệu suất | BA | 16/05/2026 |
| 6 | Cập nhật demo.html giảm phức tạp + thêm Mã chế biến QR + Đánh giá hiệu suất | FE Dev | 19/05/2026 |
| 7 | Demo lần 2 cho khách + ký SoW MVP 2 tháng | PM | 22/05/2026 |
| 8 | Sprint 0 kickoff (W1) | Toàn đội | 26/05/2026 |
| 9 | Go-live MVP | Toàn đội | 21/07/2026 |

---

## 11. PHỤ LỤC — BIÊN BẢN GỐC ĐÃ HỆ THỐNG HÓA

### 11.1 Yêu cầu chính của khách (đã phân loại)

**Yêu cầu chức năng**:
- Mã ra thứ phẩm
- Từ mã xuất truy ngược mã chế biến → vườn trồng
- Đánh giá được hiệu suất (bàn giao ca, giám sát chéo)
- Mẫu cần gửi cho khách → xác định của lô hàng nào
- Chế biến cần quét QR, lấy được toàn bộ thông tin
- Tạo QR đầu ra từ khâu chế biến · sinh nhiều mã sản phẩm con
- Khi sản phẩm xuất kho quét QR truy xuất ngược chế biến
- Khi làm 3 nguồn dữ liệu, đi kèm mã hàng và vị trí đang quét mã từng công đoạn
- Kế thừa các mã sử dụng ERP
- Trường hợp bóc hàng không đủ 1 xe

**Yêu cầu phi chức năng**:
- Đơn giản hóa để có thể sử dụng
- Trong 2 tháng (timeline)
- Có thể chốt số liệu hàng tuần thay vì hàng ngày

**Hiện trạng được khách xác nhận**:
- Đã có trạm cân (phiếu xuất kho có mã đầu vào và đầu ra)
- Đang thao tác thủ công KCS, chưa rõ ràng mã chế biến chưa được đưa vào sử dụng
- Đánh giá hiệu suất vẫn còn nhập thủ công
- Nhà máy nhiều loại hàng tập hợp lô, phải tính được đầu ra bao nhiêu, sinh ra nhiều mã SP con
- Có mã vào và xuất, chưa có mã chế biến — sử dụng Excel thủ công
- Mã QR định hình hiện tại đang tự làm tay
- Không làm theo mẻ theo lô, chỉ tính đầu ra - đầu vào
- Khi đưa vào không đong đếm đầu vào được
- Mỗi ngày chế biến ra lượng phế rất nhỏ, 2-3 ngày dồn lại mới báo cáo

**Khẳng định mục tiêu của khách**:
- Mục đích chính là **sản xuất**

### 11.2 Phân kỳ giai đoạn 2 tháng (theo khách)

> "Trong 2 tháng — Chia giai đoạn đầu sản xuất → chế biến → chấm công"

### 11.3 Nhân sự xác nhận

| | |
|---|---|
| Bên khách (SMC) | (chờ ký) |
| Bên tư vấn (EcoTech2A) | Bùi Tiến Thanh — BA |

---

*— Hết tài liệu —*

*Báo cáo BA · CPNX-MES · v1.0 · 08/05/2026 · Nội bộ*
