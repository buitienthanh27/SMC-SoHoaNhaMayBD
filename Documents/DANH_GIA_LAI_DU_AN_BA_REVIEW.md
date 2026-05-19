# BA Review — Đánh giá lại toàn bộ dự án CPNX-MES

| | |
|---|---|
| **Dự án** | CPNX-MES — Số hóa nhà máy chế biến cà phê nhân xanh |
| **Khách hàng** | Công ty TNHH MTV XNK 2-9 Đắk Lắk (Simexco) — Nhà máy Bình Dương |
| **Loại tài liệu** | BA Critical Review — phản biện thiết kế hiện tại |
| **Người soạn** | BA Review (Claude) — uỷ quyền của quipnp2508 |
| **Ngày** | 19/05/2026 (rev. AMENDMENT v1.1 cùng ngày) |
| **Mục đích** | Trả lời câu hỏi: "Hiện có quá nhiều module không? Đang giải quyết vấn đề hay chỉ port Excel sang web?" |

> **Lưu ý:** Báo cáo này KHÔNG sửa code. Mục đích là review chiến lược cho user quyết định.

---

## ⚠️ AMENDMENT v1.1 — RANH GIỚI TÍCH HỢP (CRITICAL)

**Bổ sung sau review v1.0** từ thông tin user cung cấp:

> *"Phần mềm này sẽ lấy dữ liệu của trạm cân, KCS, thông tin khách hàng và hợp đồng từ nguồn phần mềm khác đang hiện có. Nhưng mấu chốt vẫn là quản lý nhật ký sản xuất."*

Đây là **thay đổi căn bản** kiến trúc, ảnh hưởng đến scope MVP. Reframe:

### A1.1 Nguyên tắc CONSUME vs PRODUCE

| Loại | Định nghĩa | Module trong CPNX-MES |
|------|-----------|-----------------------|
| **CONSUME** (read-only) | Lấy data từ phần mềm khác, MES chỉ hiển thị / link | Trạm cân, KCS, Khách hàng, Hợp đồng |
| **PRODUCE** (core) | Data SINH RA TẠI nhà máy chế biến — KHÔNG có phần mềm nào khác lưu | **Nhật ký sản xuất + dependents** |

### A1.2 Hậu quả

1. **"Phiếu cân xe" (Stage 1 Intake) KHÔNG nên có form CRUD đầy đủ** — chỉ là VIEW + button "Đồng bộ từ PM Cân". Form hiện tại với 18 field (số phiếu, số xe, gross/tare/net, bảng bao bì) là **build trùng** với phần mềm cân hiện có.

2. **"KCS Entry" (Stage 2) KHÔNG nên có form 16 chỉ tiêu** — chỉ là VIEW kết quả từ phần mềm KCS + Link với Lot. Form Stage 2 hiện tại với 30+ field là **build trùng** với phần mềm KCS hiện có.

3. **"Khách hàng (KD)" và "Hợp đồng + Tiêu chuẩn"** đúng là READ-ONLY view + sync — KHÔNG cần CRUD.

4. **Mọi entity sau là PRODUCE TỪ MES** — đây là **lý do tồn tại** của CPNX-MES:
   - `production_orders` (Lệnh SX)
   - `production_order_items` + `blend_formulas`
   - `production_lots` (Mã chế biến)
   - `process_runs` (Nhật ký mẻ)
   - `lot_silo_consumptions` (% blend)
   - `by_products` (Mã thứ phẩm)
   - `machine_wips` (Tồn trên máy)
   - `shift_handovers` (Bàn giao ca)
   - `packaging_runs` + `bag_items` (Đóng bao + QR)
   - `sample_requests` (Yêu cầu mẫu — nếu KCS không có)
   - `sample_logs` (Nhật ký mẫu vụ — file Excel `NHẬT KÝ MẪU VỤ GIÁM ĐỊNH`)
   - `weekly_waste_reports` (Phế tuần)
   - `performance_metrics` (Hiệu suất CN/ca/máy)
   - `inventory_movements` (chỉ phần do MES sinh ra)

### A1.3 Reframe scope MVP

**Trước (28 module):** Build từ A-Z mọi domain nhà máy.
**Sau (≤10 module):** **MES = Production Journal + Integration Hub.** Build CORE journal, plug-in với 3 phần mềm khác.

### A1.4 Câu hỏi MỚI cần làm rõ với khách

| Câu hỏi | Tại sao quan trọng |
|---------|---------------------|
| Phần mềm cân là gì? Có API hay export CSV/SQL? | Quyết định MES dùng API real-time hay batch sync |
| Phần mềm KCS là gì? Lưu chỉ tiêu nào? Có Lot ID không? | Quyết định MES có cần entity `qc_inspections` riêng không hay chỉ FK |
| PM KD là gì? Có API hay chỉ Excel? | Quyết định "Tích hợp PM KD" là REAL-TIME hay manual upload |
| Mẫu (lấy mẫu/gửi mẫu) do KCS hay nhà máy quản lý? | Quyết định `sample_requests`, `sample_logs`, `sample_dispatches` thuộc MES hay KCS |
| Phế phẩm (cà mẻ, lọt sàng) báo cáo trong MES hay phần mềm khác? | Quyết định `by_products`, `weekly_waste_reports` |

> **Các phần dưới đây (Section 0 → 10) viết theo giả định v1.0 — chưa tính đến ranh giới integration.** Đọc Section 11 (Amendment chi tiết) ở cuối file để xem reframe đầy đủ.

---

## 0. TL;DR — Kết luận trong 1 phút

**Câu hỏi 1: UI có quá nhiều module không?**
- **Có. 28 module sidebar / ~55 entity DB là quá nhiều cho MVP.**
- Khách hàng (theo Bao_cao_BA 08/05) chốt **4 module cốt lõi**, nhưng thiết kế hiện tại đã mở rộng thành **6 nhóm × 28 module**.
- Có thể **rút gọn xuống 12-15 module** vẫn đầy đủ chức năng (gộp 3 module cert → 1, gộp 3 module trace → 1, cắt 5-6 module nice-to-have).

**Câu hỏi 2: Giải quyết vấn đề hay port Excel sang web?**
- **Cả hai — nhưng phần "port Excel" đang lớn hơn cần thiết.**
- **Phần giải quyết vấn đề thật** (60% giá trị): Mã chế biến · Truy xuất 2 chiều · Schema-driven form · Split/Merge lot · Sample link lô · By-product entity.
- **Phần port Excel** (40% phình to): Sơ đồ kho 3 cấp · Xuất hàng ước tính · 5 module chứng nhận tách rời · 3 module truy xuất tách rời · Quản lý WIP với UI riêng.

**Khuyến nghị:** Quay về 4 module MVP chốt với khách. Hoãn 60% module hiện tại sang Phase 2.

---

## 1. PHƯƠNG PHÁP REVIEW

Áp dụng 3 lăng kính BA:

1. **Pain-driven analysis** — Đọc lại tất cả tài liệu khách (`Bao_cao_BA_sau_hop`, `GiaiMaHinhAnhKeHoach`, Excel `NHẬT KÝ MẪU VỤ GIÁM ĐỊNH`, 7 ảnh Zalo) để trích pain POINT THẬT, không phải feature đề xuất.
2. **Cross-reference module ↔ entity ↔ pain** — Mỗi module trong sidebar phải trỏ về 1 pain cụ thể. Module không trỏ về pain nào = đáng nghi.
3. **"Solve or Port" test** — Mỗi module hỏi: Cái này giải quyết vấn đề (impossible without software) hay đang số hóa cái Excel đã làm được rồi?

---

## 2. PHẦN A — NỖI ĐAU THẬT CỦA KHÁCH HÀNG

### 2.1 Pain Point P0 (rủi ro / tổn thất hằng ngày)

| Pain | Mô tả ngắn | Trích nguyên văn từ khách | Chỉ giải được nhờ phần mềm? |
|------|-----------|--------------------------|---------------------------|
| **P0-1. Hộp đen chế biến** | ERP có mã vào/ra nhưng GIỮA 2 mốc không có định danh. Không trace được lô NCC nào đang ở máy nào | "Có mã vào và xuất, chưa có mã chế biến — sử dụng Excel thủ công" | ✅ Bắt buộc |
| **P0-2. Không tính yield theo mẻ** | Chỉ tính tổng đầu vào - đầu ra cuối ngày. Mất khả năng so sánh máy/ca | "Không làm theo mẻ theo lô, chỉ tính đầu ra - đầu vào" | ✅ Bắt buộc |
| **P0-3. Zalo + sổ tay = mất dấu** | Lệnh SX nhắn Zalo phức tạp (NM1/NM2, đấu trộn 13XO+16XO+BIST, bắn màu 2 lần), công nhân ghi sổ → quản đốc tổng hợp Excel | Xem ảnh Zalo 14-16/05 + GiaiMa | ✅ Bắt buộc |
| **P0-4. Phế phẩm không mã định danh** | Cà mẻ, lọt sàng, hạt nhẹ có giá bán hoặc tái chế nhưng không có mã → khó hạch toán | "Lượng phế nhỏ, 2-3 ngày dồn báo cáo" | ✅ Bắt buộc |
| **P0-5. Mẫu KHÔNG link lô gốc** | KCS gửi mẫu 2-3kg cho NESTLE/ITOCHU. Khi pass, không chắc xuất đúng lô đó | "Mẫu cần gửi cho khách hàng để xác định của lô hàng nào" | ✅ Bắt buộc |

### 2.2 Pain Point P1 (khó adopt / mất hiệu quả)

| Pain | Mô tả | Phần mềm cần? |
|------|------|--------------|
| P1-6. Đánh giá hiệu suất công nhân thủ công | Bàn giao ca bằng miệng, không quy được loss | ✅ |
| P1-7. QR code làm tay | Mỗi người 1 kiểu, dễ trùng mã | ✅ |
| P1-8. Bóc hàng không đủ xe | Không quy trình chuẩn khi lô NCC < 1 phiếu cân | ⚠️ Cần làm rõ workflow |

### 2.3 Pain Point P2 (compliance / tương lai)

| Pain | Phần mềm cần? |
|------|---------------|
| P2-9. EUDR — truy xuất tới vườn (polygon GPS) | Phase 2 |
| P2-10. ERP rời rạc, nhập trùng master data | Phase 2 (MVP có thể CSV) |

### 2.4 Quan sát: Quy trình AS-IS

Khách đang dùng **5 công cụ song song**:
1. ✅ Trạm cân + ERP (đã ổn — KHÔNG cần xây lại)
2. ⚠️ Zalo điều phối ngày (4 nhóm lệnh: NM1, NM2, MẪU, TỊNH-XUẤT)
3. ❌ Excel thủ công (KCS, hiệu suất, mã chế biến)
4. ❌ Sổ giấy "Nhật ký ca trực"
5. ❌ QR code tự làm tay

**Bottleneck:** **Khâu chế biến** — toàn bộ pain ở đây. Trạm cân & kho đã có hệ thống.

---

## 3. PHẦN B — MAP MODULE ↔ ENTITY ↔ PAIN

### 3.1 28 Module sidebar hiện tại

| Section | Module | Entity | Pain giải quyết | Đánh giá |
|---------|--------|--------|-----------------|----------|
| **TỔNG QUAN** | Dashboard | (read multiple) | Tổng hợp | ✅ Giữ |
| | Bản đồ truy xuất | `bag_items`, `production_lots` | P2-9 | ✅ Giữ |
| | Nhật ký SX Tổng hợp | (view, no entity) | — | ⚠️ Trùng `shopfloor`? |
| **TÍCH HỢP PM KD** | Khách hàng (KD) | `customers` | (foundation) | ⚠️ Có module rồi cần module riêng? |
| | Hợp đồng + Tiêu chuẩn | `contracts`, `contract_items`, `quality_standards` | (foundation) | ✅ Giữ (nếu KH muốn sync) |
| | Kế hoạch chế biến (KD) | `kd_processing_plans`, `production_orders` | P0-3 | ⚠️ Phụ thuộc PM KD có API |
| | Đối chiếu Mẫu vs TP | `sample_product_reconciliations` | P0-5 | ✅ Giữ |
| **SẢN XUẤT** | Tiếp nhận xe | `truck_receipts` | (foundation) | ✅ Giữ |
| | Kế hoạch ca · SX | `production_orders`, `production_order_items`, `blend_formulas` | P0-3 | ✅ Giữ (CORE) |
| | Nhật ký mẻ | `process_runs`, `production_lots` | P0-1, P0-2 | ✅ Giữ (CORE) |
| | Quản lý WIP | `machine_wips` | P1-6 (clear cuối ca) | ⚠️ Có UI riêng có cần? |
| | Worklist KCS | `qc_work_items`, `qc_inspections` | (foundation) | ✅ Giữ |
| | Đóng bao & In nhãn | `packaging_runs`, `bag_items` | P1-7 | ✅ Giữ |
| | Xuất hàng ước tính | (report from existing) | (workflow gap) | ❌ Nghi vấn — port Excel |
| | Lô xuất hàng | `cargo_lists`, `containers`, `bookings` | (foundation) | ⚠️ Lớn — có cần MVP? |
| **KHO & TRUY XUẤT** | Sơ đồ vị trí kho | `storage_locations` | (gold-plating?) | ❌ Khách chưa yêu cầu rõ |
| | Silo & Kho NL | `silos`, `silo_batches` | (foundation) | ✅ Giữ |
| | Kho thành phẩm | `inventory_movements`, `bag_items` | (foundation) | ✅ Giữ |
| | Chuyển kho nội bộ | `inventory_movements` (type=transfer) | — | ❌ Sub-action, không cần module |
| | Đối chiếu tồn kho | `lot_reconciliations` | (workflow gap) | ⚠️ Khách chưa kêu pain |
| | Truy xuôi (bao→xe) | (view query) | P2-9 | ⚠️ Gộp |
| | Truy ngược (xe→bao) | (view query) | (recall) | ⚠️ Gộp |
| | Phả hệ lô | (view query) | P0-1 | ⚠️ Gộp |
| | Quét QR công khai | (public view) | P2-9 | ⚠️ KH yêu cầu chưa? |
| **CHẤT LƯỢNG & CHỨNG NHẬN** | Nhật ký mẫu vụ | `sample_logs` | P0-5 (mở rộng) | ✅ Giữ |
| | Kho minh chứng | `evidences` | P2-9 | ✅ Giữ |
| | Trạng thái chứng nhận | `evidences` + tags | P2-9 | ⚠️ Gộp cert-vault |
| | EUDR · Đối soát vệ tinh | `plots`, `evidences` (geo/sat) | P2-9 | ❌ Phase 2 — phụ thuộc FMS |
| | Hồ sơ Audit / Xuất gói | `audit_logs`, `evidences` | (compliance) | ⚠️ Gộp cert-vault |
| **QUẢN TRỊ** | Hợp đồng xuất khẩu | `contracts`, `contract_items` | (foundation) | ❌ Trùng `kd-contracts` |
| | Hao hụt & Yield | `performance_metrics`, `weekly_waste_reports` | P0-2, P1-6 | ✅ Giữ |
| | Master data & Cấu hình | (multi) | (foundation) | ✅ Giữ |

### 3.2 Phân loại module

| Phân loại | Số lượng | Module |
|-----------|---------|--------|
| ✅ **CORE — giải quyết P0** | 8 | Dashboard, Trace map, Intake, Planning, Shopfloor, QC, Packing, Reports |
| ✅ **CORE — giải quyết P0 mới (Sprint 3-4)** | 3 | Sample log, Sample-vs-TP recon, Master data |
| ✅ **Foundation cần thiết** | 4 | Silo, Inventory, Cert vault, Customers KD |
| ⚠️ **Gộp được** | 7 | Trace forward + backward + tree → 1; Cert status + EUDR + audit → 1; KD-contracts + contracts → 1 |
| ❌ **Nghi vấn / overscope** | 6 | Storage-map, Estimate-out, Transfer, WIP riêng, Reconciliation tồn kho, QR public, Daily journal |

---

## 4. PHẦN C — SOLVE PROBLEM vs PORT EXCEL

### 4.1 Phần GIẢI QUYẾT VẤN ĐỀ thật (high value — keep)

| Concept | Lý do là abstraction đúng |
|---------|---------------------------|
| **`production_lot.parent_lot_codes[]`** | Model hóa được split/merge thực tế (18XO → 18WP + LSWP → tái chế thành 16WP). Excel không làm được điều này. |
| **`process_stage_templates` (schema-driven)** | Worker check-in máy → form tự render. Excel: 1 sheet phải fit mọi máy → công nhân khó dùng. |
| **Mã `PRD-YYMMDD-NCC-SEQ`** | Có ngữ nghĩa, ngắn, dễ nhớ. Excel: thường dùng số tăng dần không ngữ nghĩa. |
| **`sample_requests` (mới Sprint 3)** | Workflow PENDING→SAMPLING→SENT→APPROVED/REJECTED. Excel chỉ có cột "đạt/không đạt". |
| **`by_products` với `intended_use`** | sale/recycle/disposal — đúng quy trình LSWP tái chế. Excel: chỉ có cột "phế phẩm". |
| **`blend_formulas` (mới Sprint 3)** | Lưu tỷ lệ % cho 13XO+16XO+BIST. Zalo viết tên thành phần, không lưu tỷ lệ → tái lập mẻ không được. |
| **Audit trail tự động qua `audit_logs`** | Excel: ai sửa lúc nào không biết. |

### 4.2 Phần PORT EXCEL (low value — should question)

| Module / Concept | Dấu hiệu là port Excel | Giải pháp tốt hơn? |
|------------------|------------------------|--------------------|
| **"Xuất hàng ước tính"** | Mô tả "công nhân đếm 25 bao → phiếu ước tính 1.500 kg" — copy nguyên Excel hiện tại | **Root cause:** Tại sao không cân chính xác? Có thể đặt cân điện tử ở điểm xuất bulk không? Nếu không, tại sao MES phải bù pain operational này? |
| **"Sơ đồ vị trí kho" cây phân cấp Kho→Khu→Dãy→Ô** | KH KHÔNG đề cập trong họp 08/05. Đây là feature designer thêm. | Hỏi KH: list `storage_locations` đơn giản có đủ không? Visual map có ROI? |
| **"Chuyển kho nội bộ"** | Không thấy KH kêu pain này. Khả năng cao là copy concept WMS chuẩn | Chỉ là `inventory_movement` với type=transfer → là sub-action, không cần module riêng. |
| **5 module Chứng nhận** (vault, status, EUDR, audit, sample log) tách thành 5 menu | Excel hiện không có khái niệm "Evidence Vault" — đây là thiết kế chuẩn nhưng overengineering cho MVP | Gộp 4 module (vault, status, audit, EUDR) thành 1 module "Chứng nhận" với 4 tab. Sample log riêng vì là daily operation. |
| **3 module Truy xuất** (forward, backward, lot-tree) | Cùng 1 chuỗi data nhưng 3 màn | Gộp thành 1 module "Truy xuất" với toggle 2 chiều + phả hệ. |
| **"Đối chiếu tồn kho"** (`lot_reconciliations`) | KH không kêu pain "kiểm kê chênh lệch" cụ thể | Nice-to-have. Phase 2. |
| **"Quản lý WIP" với UI riêng** | `machine_wips` là entity tốt, nhưng có cần UI module riêng không? | Có thể là widget trong Shopfloor (nhật ký mẻ). |
| **Hồ sơ Audit / Xuất gói** | Tốt cho compliance nhưng MVP có cần ngay không? | Phase 2 khi có chứng chỉ thực sự cần xuất. |

### 4.3 Triết lý thiết kế — chẩn đoán

**Có dấu hiệu thiết kế bị lệch khỏi pain của khách:**

1. **`MO_TA_CHUC_NANG_MODULE_CPNX_MES.md` có 25 module** nhưng `Bao_cao_BA_sau_hop_2026-05-08.md` chốt MVP **4 module cốt lõi**.
   → File mô tả chức năng đã **mở rộng 6x scope** so với báo cáo họp.

2. **`BA_DANH_GIA_DATA_FLOW_MES.md` chấm 8.1/10** — đánh giá dựa trên **ISA-95 compliance** (chuẩn kỹ thuật MES quốc tế), KHÔNG dựa trên "% pain P0 được giải quyết".
   → Có thiên hướng "đẹp về kỹ thuật" hơn "giải đúng pain".

3. **Sidebar 11 section ban đầu** (đã rút xuống 6 nhưng vẫn 28 module) — vượt xa Miller's Law (7±2) cho operator UI.
   → Operator nhà máy (1 quản đốc + 6 công nhân/ca) không cần 28 menu.

---

## 5. PHẦN D — MODULE OVERSCOPE: ĐỀ XUẤT CẮT / MERGE

### 5.1 Đề xuất merge (giảm 28 → 18 module)

| Hiện tại | Đề xuất | Lý do |
|----------|---------|-------|
| Trace forward + backward + Phả hệ lô | **1 module "Truy xuất"** với toggle hướng + tree view | Cùng 1 nguồn data, 3 view trong cùng nghiệp vụ |
| Cert vault + Cert status + Cert audit + EUDR | **1 module "Chứng nhận"** với 4 tab | Cùng entity `evidences` |
| KD-contracts + Contracts | **1 module** | Trùng entity `contracts` |
| Nhật ký SX tổng hợp + Shopfloor | **1 module "Shopfloor"** | Trùng |
| Silo + Inventory + Storage-map + Transfer + Reconciliation tồn | **1 module "Kho"** với tab NL/TP/Sơ đồ/Chuyển/Đối chiếu | Cùng domain kho |

### 5.2 Đề xuất CẮT cho MVP (hoãn Phase 2)

| Module | Lý do hoãn |
|--------|-----------|
| **EUDR · Đối soát vệ tinh** | Phụ thuộc tích hợp FMS + ảnh vệ tinh — chi phí cao, EU yêu cầu áp dụng từ 2027 |
| **Quét QR công khai** | Portal public — chưa rõ KH có yêu cầu chưa |
| **Xuất hàng ước tính** | Là báo cáo, không phải workflow. Có thể là chart trong Dashboard |
| **Sơ đồ vị trí kho (visual map)** | KH chưa xác nhận cần visual. Bắt đầu với list đơn giản |
| **Đối chiếu tồn kho (lot_reconciliations)** | KH không kêu pain này. Phase 2 |
| **Hợp đồng xuất khẩu (contracts cũ)** | Trùng `kd-contracts` — bỏ |
| **Sample dispatches** (entity riêng) | Có thể gộp vào sample_log như 1 status |

### 5.3 Đề xuất KEEP cho MVP

**12 module core:**

1. Dashboard
2. Truy xuất (merge 3 → 1)
3. **Tiếp nhận xe** (intake)
4. **Kế hoạch SX** (planning + production_orders)
5. **Nhật ký mẻ** (shopfloor + WIP widget)
6. **Worklist KCS** (qc + sample_request)
7. **Nhật ký mẫu vụ** (sample log)
8. **Đóng bao & In QR** (packing)
9. **Kho** (merge silo + inventory + transfer)
10. **Lô xuất hàng** (dispatch — nếu KH có nhu cầu CargoList ngay)
11. **Chứng nhận** (merge 4 → 1)
12. **Báo cáo Hao hụt & Yield**
+ Master data (cấu hình)

---

## 6. PHẦN E — MODULE THIẾU / CHƯA RÕ

### 6.1 Thiếu — cần bổ sung

| Module thiếu | Pain liên quan |
|--------------|---------------|
| **Bàn giao ca** | P1-6 — Hiện chỉ có entity `shift_handovers` nhưng không có UI module |
| **Phế tuần** (weekly waste report) | P0-4 — Có entity `weekly_waste_reports` nhưng gộp vào reports |
| **Cấu hình ERP integration** | P2-10 — Có entity `erp_mappings` nhưng không UI |
| **Notification center** | Có entity `notifications` nhưng không UI |
| **RBAC / Phân quyền** | Có 4 entity RBAC nhưng không UI riêng (gộp master-data) |

### 6.2 Chưa rõ — cần validate với KH

- "Bóc hàng không đủ 1 xe" → workflow nào? (P1-8)
- KH có muốn portal public "Quét QR" cho khách hàng cuối không?
- KH có cần visual storage map hay list location đủ?
- KD có API thực sự không? Nếu không, làm CSV/Excel import là đủ.

---

## 7. PHẦN F — KIẾN TRÚC ĐỀ XUẤT (rút gọn)

### 7.1 Sidebar MVP — 12 module / 5 section

```
TỔNG QUAN
  ▸ Dashboard
  ▸ Truy xuất (tab xuôi/ngược/phả hệ)

SẢN XUẤT (core 6 module)
  ▸ Tiếp nhận xe
  ▸ Kế hoạch SX
  ▸ Nhật ký mẻ
  ▸ Worklist KCS
  ▸ Nhật ký mẫu vụ
  ▸ Đóng bao & In QR

KHO & XUẤT (gộp)
  ▸ Kho (tab Silo / TP / Sơ đồ / Chuyển kho)
  ▸ Lô xuất hàng

CHẤT LƯỢNG & CHỨNG NHẬN
  ▸ Chứng nhận (tab Vault / Status / EUDR / Audit)

QUẢN TRỊ
  ▸ Hao hụt & Yield
  ▸ Master data & Cấu hình

[footer] Reset demo
```

### 7.2 Phase plan đề xuất

| Phase | Thời gian | Module | Mục tiêu |
|-------|-----------|--------|----------|
| **Phase 1 (MVP — 2 tháng)** | Sprint 1-8 | 4 module CORE đã chốt với KH: Sản xuất (mã chế biến + ghi mẻ) · Chế biến (split/merge + by-product + sample link) · Chấm công (hiệu suất + bàn giao ca) · Truy xuất 2 chiều | Đóng kín "hộp đen", giải P0-1→P0-5 |
| **Phase 1.5 (Sprint 9-12)** | 1 tháng | Sample log + Sample vs TP reconciliation + Đóng bao QR + Kho cơ bản | Số hóa file Excel `NHẬT KÝ MẪU VỤ GIÁM ĐỊNH` + đóng bao |
| **Phase 2 (T8-T10)** | 3 tháng | Tích hợp ERP/PM KD · EUDR DDS · CargoList xuất khẩu · OEE Dashboard | Compliance & ERP integration |
| **Phase 3 (T11+)** | open | EUDR vệ tinh · QR public portal · Sơ đồ kho visual · Maintenance management | Nice-to-have |

---

## 8. PHẦN G — KHUYẾN NGHỊ RA QUYẾT ĐỊNH

### 8.1 Câu hỏi mà USER cần quyết định

| Câu hỏi | Lý do quan trọng |
|---------|------------------|
| **1. Quay về 4 module MVP chốt với khách (Phase 1) hay tiếp tục mở rộng?** | Quyết định ngân sách + thời gian |
| **2. Gộp 28 → 12 module có làm mất gì với stakeholder không?** | Demo lực với stakeholder cần "show breadth", nhưng user vận hành cần "show focus" |
| **3. EUDR có phải MVP ngay không, hay Phase 2?** | EU yêu cầu áp dụng từ 12/2027 — có thời gian |
| **4. KH có thật sự cần "Xuất hàng ước tính" không, hay chỉ là port Excel?** | Cần validate trực tiếp với KH |
| **5. Sơ đồ kho visual có cần không hay list đủ?** | Visual tốn dev 1-2 tuần — có ROI? |
| **6. PM KD có API thật không? Nếu không, CSV import có đủ?** | Quyết định 3 module DEMO trong section TÍCH HỢP PM KD |

### 8.2 Phản biện cuối — "Bạn đang xây cho ai?"

| Stakeholder | Câu hỏi |
|-------------|---------|
| **Quản đốc Bình Dương** (user thật) | Có dùng được 28 menu không? Hay chỉ click 4-5 menu hằng ngày? |
| **Công nhân ca** (user thật) | Quét QR rồi điền form — có cần đi qua menu nào không? |
| **Giám đốc Simexco** (sponsor) | Quan tâm số liệu tổng + truy xuất — dashboard + cert vault là đủ? |
| **Sales Simexco** | Sample request + EUDR — 2 module này là chính |
| **Đối tác audit (RFA, 4C, Nestle)** | Truy xuất + Evidence pack — quan tâm export báo cáo |
| **Khách EU (Acme, Hamburg)** | Quét QR công khai từ bao TP — cần portal |

**Quan sát:** Mỗi stakeholder chỉ cần 3-5 module. **28 module là union của tất cả nhu cầu** — nhưng KHÔNG có 1 user nào cần đủ 28.

### 8.3 Khuyến nghị cuối

1. **Cắt 28 → 12 module** cho MVP. Hoãn 16 module sang Phase 2-3.
2. **Đánh dấu module bằng "WHO USES THIS?"** thay vì badge LIVE/DEMO. Dễ hơn cho stakeholder hiểu.
3. **Validate lại 5-6 module nghi vấn với KH** trước khi build:
   - Xuất hàng ước tính
   - Sơ đồ kho visual
   - QR công khai
   - Chuyển kho nội bộ (sub-action?)
   - Đối chiếu tồn kho
   - EUDR vệ tinh
4. **Quay về tài liệu nguồn**: `Bao_cao_BA_sau_hop_2026-05-08.md` chốt MVP 4 module. **Phải có lý do tốt mới được mở rộng.**
5. **Mỗi module mới phải trả lời 3 câu hỏi:**
   - User nào dùng? (operator/quản đốc/giám đốc/audit/khách)
   - Pain P0/P1/P2 nào?
   - Excel hiện tại có làm được không? Nếu có, tại sao MES tốt hơn?
6. **Đo lường thành công theo "% pain P0 giải quyết"** thay vì "% feature complete".

---

## 9. LỊCH SỬ THAY ĐỔI

| Ngày | Người | Nội dung |
|------|-------|----------|
| 19/05/2026 | BA Review (Claude) | Khởi tạo báo cáo critical review |

---

## 10. PHỤ LỤC — DANH SÁCH TÀI LIỆU NGUỒN ĐÃ THAM CHIẾU

**File khách hàng (source of truth):**
- `Documents/NHẬT KÝ MẪU VỤ GIÁM ĐỊNH 2025_2026.xlsx` — Excel nhật ký mẫu (7 sheet, ~1.3k dòng)
- `Documents/Piture/photo_2026-05-17_*.jpg` — 7 ảnh kế hoạch Zalo NM1/NM2
- `Documents/Piture/photo_2026-05-19_11-16-*.jpg` — 3 ảnh form KCS + Phiếu cân thực tế
- `Documents/Piture/GiaiMaHinhAnhKeHoach.md` — Giải mã ảnh Zalo + ghi âm anh Huỳnh
- `Documents/HACCP CÀ PHÊ NHÂN-CNBD.docx` — HACCP nội bộ SMC

**Tài liệu BA team đã làm:**
- `Documents/Bao_cao_BA_sau_hop_2026-05-08.md` — Báo cáo BA sau họp khách (đã chốt MVP 4 module)
- `Documents/MO_TA_CHUC_NANG_MODULE_CPNX_MES.md` — Mô tả 25 module (mở rộng từ 4)
- `Documents/BA_DANH_GIA_DATA_FLOW_MES.md` — Đánh giá data flow 8.1/10
- `Documents/Thiet_ke_He_thong_CPNX_MES_MVP.md v1.4` — Thiết kế hệ thống (55 entity)
- `Documents/SRS_CPNX_MES_v2.1.docx` — SRS phiên bản 2.1
- `Documents/UI_Design_Spec_MVP_CPNX-MES.md` — Spec UI MVP
- `Documents/KE_HOACH_TRIEN_KHAI_TRUY_XUAT_EUDR.md` — Kế hoạch EUDR
- `Documents/KE_HOACH_TRIEN_KHAI_DATA_FLOW_GAPS.md` — Kế hoạch Sprint 3-4

**Code đã có:**
- `index.html` — UI demo 28 module / 5 entity localStorage

---

## 11. AMENDMENT CHI TIẾT — RE-FRAME THEO RANH GIỚI INTEGRATION

### 11.1 Lại từ đầu — CPNX-MES là gì?

**Định nghĩa mới (sau khi user clarify):**

> CPNX-MES = **Hệ thống quản lý NHẬT KÝ SẢN XUẤT** + **Integration Hub** với 3 phần mềm bên ngoài.

```
[PM Cân hiện có]      [PM KCS hiện có]      [PM KD hiện có]
       │                      │                      │
       │ truck_receipts       │ qc_inspections       │ customers
       │ (read-only sync)     │ (read-only sync)     │ contracts
       │                      │                      │ quality_specs
       ▼                      ▼                      ▼
┌─────────────────────────────────────────────────────────┐
│              CPNX-MES (Production Journal)              │
│  ─────────────────────────────────────────────────────  │
│  PRODUCE (core):                                         │
│  • Production Orders + Items + Blend Formulas           │
│  • Production Lots (Mã chế biến)                        │
│  • Process Runs (Nhật ký mẻ)                            │
│  • By-products (Thứ phẩm)                               │
│  • Machine WIP (Tồn trên máy)                           │
│  • Shift Handovers (Bàn giao ca)                        │
│  • Sample Requests + Sample Logs + Dispatches           │
│  • Packaging Runs + Bag Items (QR)                      │
│  • Performance Metrics + Weekly Waste                   │
│  • Audit Logs + Evidences (truy xuất, EUDR)             │
│                                                          │
│  Output:                                                 │
│  • Truy xuất 2 chiều (Bao TP ↔ Vườn)                    │
│  • Báo cáo Yield / Hiệu suất / Phế                      │
│  • QR public cho khách EU                               │
│  • Sync ngược về ERP (số lượng đóng bao)                │
└─────────────────────────────────────────────────────────┘
```

### 11.2 Module BUILD vs CONSUME (chi tiết)

#### 11.2.1 Module thuộc MES (BUILD — CORE)

| Module | Entity sinh ra | Pain giải quyết |
|--------|----------------|-----------------|
| **Lệnh Sản Xuất** | `production_orders`, `_items`, `blend_formulas` | P0-3: Zalo → số hóa |
| **Nhật ký Mẻ** | `process_runs`, `production_lots`, `lot_silo_consumptions` | **P0-1: Hộp đen** + P0-2: Yield/mẻ |
| **Quản lý Thứ phẩm** | `by_products` (theo Run / theo loại) | P0-4: Phế không mã |
| **WIP + Bàn giao ca** | `machine_wips`, `shift_handovers` | P1-6: Loss không quy được |
| **Mẫu vụ + Yêu cầu mẫu** | `sample_requests`, `sample_logs`, `sample_dispatches` | P0-5: Mẫu không link lô |
| **Đóng bao + QR** | `packaging_runs`, `bag_items` | P1-7: QR làm tay |
| **Truy xuất 2 chiều** | (view: bag_items → lots → silo → truck) | P2-9: EUDR + recall |
| **Hiệu suất + Phế tuần** | `performance_metrics`, `weekly_waste_reports` | P1-6 + P0-4 |
| **Master data nhà máy** | `machines`, `process_stage_templates`, `silos`, `bag_types`, `product_codes` | (cấu hình) |

**= 9 module BUILD**

#### 11.2.2 Module READ-ONLY (CONSUME từ phần mềm khác)

| Module | Nguồn data | Kiểu sync | Hành động trong MES |
|--------|-----------|-----------|---------------------|
| **Phiếu cân xe** | PM Cân | API / Excel daily | View danh sách, link với Production Lot |
| **KCS Entry** | PM KCS | API / Excel daily | View kết quả QC, gắn Lot ID, đưa quyết định PASS/FAIL vào MES workflow |
| **Khách hàng** | PM KD | API / sync nightly | View, không CRUD |
| **Hợp đồng + Specs** | PM KD | API / sync nightly | View, **dùng specs để validate sample/finished product** |

**= 4 module READ-ONLY**

> ⚠️ **Quan trọng:** Module READ-ONLY KHÔNG có form CRUD đầy đủ. Hiện tại UI demo `index.html` đã build form 18-field cho Phiếu cân và 30-field cho KCS — đây là **lãng phí dev effort** và **trùng phần mềm hiện có**.

#### 11.2.3 Module nghi vấn (cần validate sau khi clarify integration)

| Module | Vấn đề | Cần KH xác nhận |
|--------|--------|-----------------|
| **Worklist KCS** | Nếu PM KCS đã có worklist → MES không cần | KCS hiện đang dùng app gì? Có worklist không? |
| **Lô xuất hàng (CargoList)** | Nếu PM KD đã quản lý CargoList → MES chỉ link bag_items vào | PM KD có CargoList management không? |
| **Hợp đồng xuất khẩu** (view-contracts cũ) | Trùng PM KD | Xác nhận PM KD quản lý hợp đồng xuất khẩu |
| **Đối chiếu Mẫu vs TP** | Nếu KCS quản lý mẫu → đối chiếu thuộc KCS | Đối chiếu mẫu vs TP là nghiệp vụ ai? |

#### 11.2.4 Module CẮT hoàn toàn

| Module | Lý do cắt |
|--------|-----------|
| **"Sơ đồ vị trí kho"** | Gold-plating, KH chưa yêu cầu |
| **"Chuyển kho nội bộ"** | Sub-action — không cần module |
| **"Đối chiếu tồn kho"** | Phase 2 |
| **"Xuất hàng ước tính"** | Là report, không phải workflow |
| **"EUDR vệ tinh"** | Phase 3 |
| **"QR công khai"** | Phase 2 portal |

### 11.3 Sidebar MVP đề xuất (REVISED — 10 module)

```
TỔNG QUAN
  ▸ Dashboard
  ▸ Truy xuất 2 chiều (Bao ↔ Vườn)

NHẬT KÝ SẢN XUẤT  ← CORE của MES
  ▸ Lệnh SX (Production Orders + Blend Formula)
  ▸ Nhật ký Mẻ (Process Runs)
  ▸ Thứ phẩm + Phế tuần (By-products)
  ▸ Bàn giao ca + WIP

MẪU & ĐÓNG BAO
  ▸ Mẫu vụ Giám định (Sample Log + Requests + Dispatches)
  ▸ Đóng bao & In QR

DỮ LIỆU TÍCH HỢP  ← READ-ONLY từ PM khác
  ▸ Phiếu cân (sync từ PM Cân)
  ▸ KCS (sync từ PM KCS)
  ▸ Khách hàng + Hợp đồng (sync từ PM KD)

BÁO CÁO & CẤU HÌNH
  ▸ Hiệu suất + Yield + Phế
  ▸ Chứng nhận (Vault / EUDR / Audit pack)
  ▸ Master data nhà máy (Machines / Stage templates / Bag types)

[footer] Reset demo
```

**= 9-10 module trong sidebar** (gọn hơn nhiều so với 28).

### 11.4 Hậu quả với code hiện tại (index.html)

| Module hiện tại | Hành động đề xuất |
|-----------------|-------------------|
| Stage 1 "Phiếu cân" form 18 field (Photo 38 Simexco) | **Đổi thành READ-ONLY view + button "Sync từ PM Cân"** — bỏ form CRUD |
| Stage 2 "KCS" form 30 field (Photo 37) | **Đổi thành READ-ONLY view kết quả KCS + Lot binding** — bỏ form CRUD |
| `saveTruckReceipt()` JS handler | Đổi thành `syncFromWeighSystem()` (stub gọi API) |
| Modal "Yêu cầu mẫu" | GIỮ — nếu KCS không quản lý mẫu, hoặc MES tạo request rồi gửi sang KCS |
| Sidebar 28 module | Cắt còn 10 module theo 11.3 |
| Section "TÍCH HỢP PM KD" hiện có | **Đổi thành section "DỮ LIỆU TÍCH HỢP"** với 3 sub-module Cân/KCS/KD |

### 11.5 Câu hỏi DECISION cập nhật

> **Trạng thái sau đối thoại 19/05:**
> - Q1, Q2, Q3 (API Cân/KCS/KD): **TẠM GÁC** — sẽ hỏi sau khi xác định nhà cung cấp 3 phần mềm
> - Q4, Q5 (Mẫu vụ / Phế phẩm): **CHỜ KH** — user sẽ hỏi lại trong cuộc họp tới
> - Q6, Q7: **VIẾT LẠI** (chi tiết bên dưới)

#### Câu 1-5 (giữ nguyên, theo trạng thái)

| # | Câu hỏi | Trạng thái | Tác động khi có trả lời |
|---|---------|-----------|------------------------|
| 1 | Phần mềm Cân tên gì? API/CSV export? | 🕓 Tạm gác | Quyết định kiểu sync (real-time/batch) |
| 2 | Phần mềm KCS tên gì? Có Lot ID không? | 🕓 Tạm gác | MES có cần `qc_inspections` riêng |
| 3 | PM KD tên gì? Có API? Có CargoList? | 🕓 Tạm gác | Scope module dispatch |
| 4 | Mẫu vụ giám định (file Excel `NHẬT KÝ MẪU VỤ GIÁM ĐỊNH`) — KCS hay nhà máy quản lý? | 📅 Sẽ hỏi KH | `sample_logs` thuộc MES hay là VIEW từ PM KCS |
| 5 | Phế phẩm (cà mẻ, lọt sàng, LSWP) — báo cáo trong MES hay phần mềm khác (ERP)? | 📅 Sẽ hỏi KH | `by_products`, `weekly_waste_reports` thuộc MES |

#### Câu 6 — Đóng bao + In nhãn QR (VIẾT LẠI)

**Bối cảnh:** Khâu cuối của dây chuyền — TP đóng vào bao (JBA70 đay 70kg / BBB1.0 jumbo 1 tấn / Bulk). Mỗi bao có nhãn QR riêng để truy xuất ngược về Lot → Silo → Phiếu cân → Vườn. Hiện KH làm thủ công (in nhãn QR tự tạo, không thống nhất — pain P1-7).

**Câu hỏi tách thành 3 sub-question:**

| Q6a | Khâu đóng bao có **phần mềm nào** đang chạy không? | (Tương tự Q1-3: nếu đã có hệ thống đóng bao, MES chỉ READ; nếu chưa có → MES build) |
|-----|----|----|
| **Q6b** | Việc **in nhãn QR + cấp BagItem ID** ai làm hiện tại? Cần dán QR lên từng bao 60kg/jumbo/bao đay 70kg không? | (Quyết định MES có module `packaging_runs` + `bag_items` hay không) |
| **Q6c** | **Lý do** muốn MES sinh QR là gì? — (a) Tự động hóa thay vì tự in tay / (b) Truy xuất Bao→Lot cho khách EU / (c) Phòng làm giả? | (Quyết định feature scope: chỉ encode QR vs full traceability portal) |

**Tác động:**
- Nếu Q6a có phần mềm khác → cắt module "Đóng bao + QR" trong MES, chỉ link FK
- Nếu Q6a chưa có + Q6b cần làm → MES BUILD module này (~Sprint 5-6)
- Q6c lý do (b) truy xuất → bắt buộc có entity `bag_items` với chain link đến `production_lots`

---

#### Câu 7 — Truy xuất 2 chiều (VIẾT LẠI)

**Bối cảnh:** Truy xuất nguồn gốc là USP với khách EU (Acme NL, Hamburg DE). EU áp dụng **EUDR** (EU Deforestation Regulation) từ **30/12/2025** — yêu cầu mọi lô cà phê xuất EU phải có DDS (Due Diligence Statement) với polygon GPS vườn trồng + ảnh vệ tinh xác nhận không phá rừng.

**Câu hỏi tách thành 3 sub-question:**

| Q7a | KH hiện tại của Simexco — **có khách EU nào yêu cầu DDS hiện tại** chưa? Nếu có, đang xử lý DDS bằng cách nào (thủ công Excel + ảnh đính kèm)? | (Quyết định EUDR là MUST hay SHOULD trong Phase 1) |
|-----|----|----|
| **Q7b** | **Khách Việt + khách châu Á** (NESTRADE, MARUBENI, ITOCHU, NHẬT QUANG, UCC) có yêu cầu truy xuất Bao TP → Vườn không? Hay chỉ EU yêu cầu? | (Quyết định traceability là EUDR-only hay universal feature) |
| **Q7c** | Khi khách hàng **claim/khiếu nại** (ví dụ bao này bị mốc), Simexco hiện tra cứu nguồn gốc thế nào? Mất bao lâu? | (Đo pain hiện tại — nếu mất 2-3 ngày tra Excel/sổ tay → MUST HAVE) |

**Tác động:**
- Q7a (a) đã có khách EU yêu cầu → Truy xuất + Evidence Vault là **MUST Phase 1**, không thể hoãn
- Q7a (b) chưa có khách EU nhưng đang ký → **SHOULD Phase 1.5** (2026 Q3)
- Q7a (c) chưa có khách EU → **COULD Phase 2** (làm future-proof)
- Q7c claim recall thường xuyên → cần Truy xuất ngược (lot → bao đã xuất cho ai)

---

#### Tóm tắt trạng thái 7 câu

| Câu | Trạng thái | Ngày dự kiến trả lời |
|-----|-----------|---------------------|
| Q1-3 | 🕓 Tạm gác | Khi xác định nhà cung cấp PM |
| Q4-5 | 📅 Chờ KH (cuộc họp tới) | TBD |
| **Q6 (a/b/c)** | 📅 Chờ KH | TBD — câu này cũng nên hỏi cùng |
| **Q7 (a/b/c)** | 📅 Chờ KH | TBD — đặc biệt Q7a quan trọng (deadline EUDR 12/2025) |

**Đề xuất danh sách câu hỏi gom thành 1 buổi họp với KH:**
1. (Q4) Excel `NHẬT KÝ MẪU VỤ GIÁM ĐỊNH` đang do bộ phận nào quản lý (KCS / Nhà máy / Sales)?
2. (Q5) Phế phẩm hằng ngày được báo cáo ở đâu — sổ tay, Excel, ERP?
3. (Q6a) Có phần mềm nào đang phục vụ khâu đóng bao + in QR không?
4. (Q6b) Cần dán QR lên từng bao TP để khách quét không?
5. (Q6c) Lý do muốn QR — tự động hóa, truy xuất EUDR, hay phòng giả?
6. (Q7a) Hiện đã có khách EU nào yêu cầu DDS theo EUDR chưa?
7. (Q7b) Khách Việt/Á (NESTRADE, MARUBENI...) có yêu cầu truy xuất nguồn gốc không?
8. (Q7c) Khi khách claim/khiếu nại, Simexco hiện tra nguồn gốc bao bị lỗi mất bao lâu?

### 11.6 Khuyến nghị cuối (REVISED)

1. **Reframe project description:** Đổi "Số hóa nhà máy chế biến" → "**Quản lý nhật ký sản xuất + Integration hub**". Title rõ ràng giúp tránh scope creep.

2. **Re-prioritize MVP scope:**
   - **Sprint 1-4 (MUST):** Production Orders, Process Runs, Production Lots, By-products, Sample requests/log
   - **Sprint 5-6 (SHOULD):** Packaging + QR, Shift handover + WIP, Performance metrics
   - **Sprint 7-8 (COULD):** Truy xuất 2 chiều, Báo cáo Yield/Phế
   - **Out of MVP:** Tất cả module CONSUME (Cân, KCS, KD) chỉ là READ-ONLY view, ưu tiên thấp khi PM kia chưa có API

3. **Loại bỏ noise trong code hiện tại:** Form Phiếu cân 18 field + KCS 30 field nên được **giản lược** thành read-only view. Đây là build trùng với PM khác.

4. **Tăng đầu tư vào CORE (Nhật ký SX):** Hiện tại Nhật ký mẻ chỉ có badge "View" — đây chính là CORE của MES nhưng UI chưa được đầu tư đúng mức. **Đảo ngược ưu tiên:** Nhật ký mẻ phải là LIVE đầu tiên, Phiếu cân/KCS là READ-ONLY sau cùng.

5. **Define integration contracts trước khi build:** Trước Sprint 1, BA phải làm việc với khách để xác định 3 API/CSV contract:
   - Weigh System → MES (truck_receipts)
   - KCS System → MES (qc_inspections)
   - KD System → MES (customers, contracts, quality_specs)
   - **Không có contract = không build module CONSUME, chỉ build MOCK data**

6. **Đo lường thành công bằng dữ liệu Production Journal:**
   - % mẻ được ghi nhận đầy đủ qua MES (không qua sổ tay)
   - % lot có traceability đầy đủ Vườn → Bao
   - % mẫu có link Lot gốc
   - % phế phẩm có mã định danh

### 11.7 So sánh v1.0 vs v1.1

| Khía cạnh | Review v1.0 | Amendment v1.1 |
|-----------|-------------|-----------------|
| **Câu hỏi gốc** | "Quá nhiều module?" | + "Cái gì thuộc MES, cái gì thuộc PM khác?" |
| **Số module đề xuất MVP** | 12 module | **9-10 module** |
| **Module form CRUD nặng nhất** | Phiếu cân (18 field), KCS (30 field) — coi là CORE | **READ-ONLY** — không build CRUD |
| **Lý do "Solve vs Port Excel"** | Nhiều module là port Excel | **Phần Cân/KCS/KD là build trùng PM khác** — còn nguy hiểm hơn port Excel |
| **Architecture** | Monolithic build mọi domain | **Integration hub** + core journal |
| **Effort tiết kiệm** | -57% module | **-65% module + -80% form CRUD** trong vùng integration |

---

## LỊCH SỬ THAY ĐỔI (cập nhật)

| Ngày | Người | Nội dung |
|------|-------|----------|
| 19/05/2026 | BA Review (Claude) | v1.0 — Khởi tạo báo cáo critical review |
| 19/05/2026 | BA Review (Claude) | **v1.1 — AMENDMENT: Reframe theo ranh giới integration (Cân/KCS/KD = CONSUME, Production Journal = CORE)** |

---

*— Hết báo cáo BA Review (v1.1) —*
