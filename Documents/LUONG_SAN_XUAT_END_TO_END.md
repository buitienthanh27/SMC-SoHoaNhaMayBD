# Luồng Sản Xuất End-to-End — CPNX-MES

| | |
|---|---|
| **Dự án** | CPNX-MES — Số hóa nhà máy chế biến cà phê |
| **Tài liệu** | Mô tả luồng dữ liệu từ Tiếp nhận → Lưu kho → Chế biến → Thành phẩm → Xuất khẩu |
| **Ngày** | 19/05/2026 |
| **Mục đích** | Hiểu rõ data flow + cách MES hiển thị luồng sản xuất |

---

## 1. SƠ ĐỒ TỔNG QUAN (10 bước)

```
┌────────────────────────────────────────────────────────────────────────────────┐
│                          PHẦN MỀM KHÁC (read-only)                              │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐                                  │
│  │ PM CÂN   │    │ PM KCS   │    │ PM KD    │                                  │
│  └────┬─────┘    └────┬─────┘    └────┬─────┘                                  │
└───────┼───────────────┼───────────────┼─────────────────────────────────────────┘
        │ truck_receipt │ qc_inspection │ customers, contracts
        ▼               ▼               ▼
┌────────────────────────────────────────────────────────────────────────────────┐
│                                 CPNX-MES                                         │
│                                                                                  │
│  [1] SYNC dữ liệu  ── Module "DỮ LIỆU TÍCH HỢP" (Phiếu cân / KCS / KD)         │
│                                                                                  │
│  [2] LƯU KHO NL ← CORE         Module "Tiếp nhận NL → Tạo Lot"                  │
│      truck + KCS → Production Lot (Mã chế biến PRD-YYMMDD-NCC-SEQ)              │
│      ↓ Routing: Silo / Pallet / In QR                                            │
│      production_lot.status = IN_STORAGE                                          │
│                                                                                  │
│  [3] LỆNH SX                   Module "Lệnh SX"                                  │
│      Quản đốc tạo PO theo dây chuyền NM1/NM2 + Blend formula                    │
│      production_order.status = RELEASED                                          │
│                                                                                  │
│  [4] CHẠY MẺ ── lặp lại        Module "Nhật ký Mẻ"                              │
│      Worker quét QR Lot → form schema-driven theo máy                            │
│      Sấy → Sàng → Đánh bóng → Bắn màu                                            │
│      Split: 18XO → 18WP (chính) + 18LSWP (phế tái chế)                          │
│      production_lot.status: IN_PROCESS → READY_FOR_PACKING                      │
│                                                                                  │
│  [5] THỨ PHẨM                  Module "Thứ phẩm + Bàn giao ca"                   │
│      Cà mẻ, lọt sàng → by_product (sale/recycle/disposal)                       │
│                                                                                  │
│  [6] BÀN GIAO CA               Cuối ca: tồn máy + ký số chéo                    │
│      machine_wip + shift_handover                                                │
│                                                                                  │
│  [7] LẤY MẪU GỬI KHÁCH         Module "Mẫu vụ Giám định"                        │
│      sample_request: PENDING → SAMPLING → SENT → APPROVED                       │
│                                                                                  │
│  [8] ĐÓNG BAO + IN QR          Module "Đóng bao & In QR"                        │
│      Lot PASS + Sample APPROVED → packaging_run + bag_items                     │
│      Mỗi bao 60kg / jumbo / đay 70kg có QR riêng                                 │
│                                                                                  │
│  [9] LÔ XUẤT HÀNG              Module "Lô xuất hàng"                            │
│      cargo_list + container + booking + EUDR DDS                                 │
│                                                                                  │
│ [10] TRUY XUẤT NGƯỢC           Module "Truy xuất 2 chiều"                       │
│      Khách EU quét QR bao → vườn (polygon GPS)                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. CHI TIẾT TỪNG BƯỚC

### Bước 1: TIẾP NHẬN DỮ LIỆU (read-only)

**Module MES:** `DỮ LIỆU TÍCH HỢP` → Phiếu cân · KCS · Khách hàng · Hợp đồng

**Quy trình thực tế:**

| Sub-bước | Phần mềm | Action | Entity sync vào MES |
|---------|---------|--------|---------------------|
| 1a | **PM Cân** | Xe đến → cân tổng → trừ bì → ra Phiếu cân `3PC10.25/008` | `truck_receipt` (số xe, NCC, Gross, Tare, Net, tên hàng, bảng bao bì) |
| 1b | **PM KCS** | KCS lấy mẫu trên Tablet → nhập Ẩm/Tạp/Đen vỡ/Mốc/Sàng | `qc_inspection` (16 chỉ tiêu cafe, KCS1+KCS2, decision PASS/REWORK/REJECT) |
| 1c | **PM KD** | Tham chiếu master | `customers`, `contracts`, `quality_specs` |

**MES KHÔNG nhập tay 3 nhóm trên** — chỉ sync và hiển thị. Để chỉnh sửa, vào PM gốc.

---

### Bước 2: LƯU KHO NL → TẠO MÃ CHẾ BIẾN (CORE đầu tiên)

**Module MES:** `Tiếp nhận NL → Tạo Lot` (đã LIVE)

**Đây là điểm KÍCH HOẠT chuỗi sản xuất:**

```
INPUT (từ bước 1):
  truck_receipt: 3PC10.25/006 · NHO02 · 12.180 kg
  qc_inspection: 3KT05.26/230 · PASS · Ẩm 14.5%

ACTION trong MES:
  ① Sinh Mã Lot: PRD-251019-NHO02-001
  ② Quyết định Routing:
     - Option A: Sàng tạp chất → Silo S-01 (sấy chung)
     - Option B: Trực tiếp → Pallet P-NL-2026-014
     - Option C: Cách ly chờ duyệt (blend khác supplier)
  ③ Cảnh báo blend: "S-01 đã có NHO01" → KCS xác nhận
  ④ In QR: 203 nhãn cho 203 bao 60kg

OUTPUT:
  production_lot {
    code: "PRD-251019-NHO02-001",
    truck_receipt_code: "3PC10.25/006",   ← FK PM Cân
    qc_inspection_code: "3KT05.26/230",   ← FK PM KCS
    silo_id: "S-01", pallet_id: "P-NL-2026-014",
    status: "IN_STORAGE",
    bag_count: 203
  }
```

**Đây là chỗ "hộp đen" được đóng kín lần đầu** — mã Lot duy nhất cho phép trace toàn bộ chuỗi sau này.

---

### Bước 3: LẬP LỆNH SẢN XUẤT

**Module MES:** `Lệnh SX` (đã LIVE)

**Quản đốc nhận kế hoạch từ KD (hoặc Zalo) → tạo Production Order:**

```
Ví dụ PO-20260514-001 (theo Zalo SMC):

NM1 (Dây chuyền 1 — bắn màu đa sắc):
  Item 1: 18XO/NM1 → NẠP WP → 18WP-BB1200
  Item 2: 16XO/NM1 → BẮN MÀU 2 LẦN → 16CL-BBB1.0-UCC
  Item 3: 18XO → BẮN MÀU 2 LẦN → 18CL-BBA1.3-ALJAWHARA-260T

NM2 (Dây chuyền 2 — bắn màu đơn sắc):
  Item 1 BLEND: 13XO + 16XO + BIST → R2NE-BBB1.0-NESTRADE-100T
    blend_formula: { 13XO: 40%, 16XO: 35%, BIST: 25% }  ← TỔNG = 100%
  Item 2: R4ST → R4ST-BBB1.0-NHẬT QUANG-60T

MẪU: 16CL→ITOCHU·4 lot, R2NE→NE/ETG·6 lot
TỊNH-XUẤT: 16CL→MARUBENI·59.76T, 18CL→EFICO·19.2T

production_order.status = RELEASED → các item sẵn sàng cho mẻ chạy
```

---

### Bước 4: CHẠY MẺ THỰC TẾ (Process Run)

**Module MES:** `Nhật ký Mẻ` (chưa LIVE, là roadmap CORE)

**Mỗi mẻ = 1 `process_run` ghi nhận:**

```
Worker check-in máy DRY-02:
  ├─ Quét QR Lot input: PRD-251019-NHO02-001
  ├─ Form template "GMP03-Sấy" auto render:
  │   • Nhiệt độ sấy (°C): 95
  │   • Thời gian (phút): 240
  │   • % Ẩm vào: 14.5
  │   • % Ẩm ra: 12.8 (theo Kett)
  │   • Yield = qty_out / qty_in
  └─ Save process_run {
       production_order_item_id: ...,
       production_lot_id: ...,
       machine_id: "DRY-02",
       operator: "Nguyễn Văn Thành",
       shift: "morning",
       qty_in_kg: 12180, qty_out_kg: 11942, waste_kg: 238,
       yield_pct: 98.05,
       parameters_json: { temp: 95, time_min: 240, moisture_in: 14.5, moisture_out: 12.8 }
     }
```

**Split / Merge lot — đặc thù chế biến cà phê:**

```
18XO (1 Lot vào) → đánh bóng WP
  ├─ 18WP (1 Lot chính ra)             ← production_lot mới, parent: 18XO
  └─ 18LSWP (1 Lot phế lọt sàng)       ← production_lot mới, parent: 18XO
       └─ Tái chế qua sàng nhỏ → 16WP   ← lại sinh process_run mới

Mỗi lot mới đều có:
  parent_lot_codes: ["PRD-251019-NHO02-001"]
  split_type: "screen_size"
  screen_size: "S18" / "LS"
```

---

### Bước 5: SINH THỨ PHẨM (By-product)

**Module MES:** `Thứ phẩm + Bàn giao ca` (chưa LIVE)

**Trong mỗi process_run, ngoài sản phẩm chính còn sinh phế phẩm:**

```
by_product {
  code: "BPR-251019-NHO02-001-LSWP",
  source_process_run_id: ...,
  source_production_lot_id: ...,
  by_product_type: "LSWP" (Lọt sàng đánh bóng),
  qty_kg: 1.250,
  intended_use:
    ├─ "sale"     → Bán cho cơ sở thức ăn chăn nuôi
    ├─ "recycle"  → Tái chế thành 16WP (process_run mới)
    └─ "disposal" → Hủy bỏ
}
```

5 loại by_product chính trong nhà máy cafe:
- Cà mẻ (broken)
- Lọt sàng WP (LSWP)
- Hạt nhẹ (low density)
- Hạt nâu (brown)
- Hạt đen (black — từ color sorter)

---

### Bước 6: BÀN GIAO CA + WIP

**Module MES:** `Thứ phẩm + Bàn giao ca` (chưa LIVE)

**Cuối ca:**

```
shift_handover {
  shift_out_employee: "Nguyễn Văn Thành",
  shift_in_employee: "Phạm Hoàng",
  cross_signed_at: ...,        ← Ký số chéo
  machine_wips: [
    { machine_id: "DRY-02", lot_id: "PRD-...", qty_on_machine_kg: 2.450 },
    { machine_id: "CS-01", lot_id: "PRD-...", qty_on_machine_kg: 1.080 }
  ],
  notes: "WP-02 còn 2.45T, đợi sấy xong ca chiều"
}
```

**Loss quy được trách nhiệm:** Nếu Yield ca sáng = 95%, ca chiều cùng máy = 88% → biết ngay vấn đề ở ca chiều.

---

### Bước 7: LẤY MẪU GỬI KHÁCH

**Module MES:** `Mẫu vụ Giám định` (đã LIVE)

**Workflow Sample Request (P0-5 trong BA review):**

```
Sales gửi yêu cầu: "Lấy 4 mẫu 16CL gửi ITOCHU"
  ↓
sample_request {
  customer_name: "ITOCHU",
  product_code: "16CL",
  linked_lot_ids: ["LOT-001", "LOT-002", "LOT-003", "LOT-004"],   ← Mẫu link Lot
  status: PENDING → SAMPLING → SENT → APPROVED
}
  ↓
KCS lấy mẫu 3kg/lot → tạo sample (link production_lot)
  ↓
Gửi DHL → sample_dispatch (tracking number)
  ↓
Khách phản hồi → status APPROVED → cho phép TỊNH-XUẤT chính lô đó
```

**Mâu chốt:** Mẫu PASS phải khớp lô gốc khi xuất, tránh "xuất nhầm cây hàng".

---

### Bước 8: ĐÓNG BAO + IN QR

**Module MES:** `Đóng bao & In QR` (chưa LIVE)

**Chỉ khi Lot PASS CCP-4 + Sample APPROVED:**

```
packaging_run {
  code: "PKG-20260507-001",
  production_lot_id: "PRD-...",
  sku_id: "R1-S18-WP-60kg-day" (đay 70kg/jumbo/bulk),
  bag_count: 29,
  weight_per_bag_kg: 60.00,
  total_net_kg: 1.740,
  pallet_code: "P-A-12"
}
  ↓
Sinh 29 bag_items, mỗi item:
  bag_item {
    bag_item_code: "BAG-20260507-001423",
    qr_url: "https://simexcodl.com.vn/qr/BAG-20260507-001423",
    packaging_run_id: ...,
    production_lot_id: ...,
    sku_id: ...
  }
  ↓
In nhãn Zebra ZPL/TCP → dán lên từng bao 60kg
```

---

### Bước 9: LÔ XUẤT HÀNG (CargoList)

**Module MES:** `Lô xuất hàng` (chưa LIVE)

```
cargo_list {
  code: "CL-2026-05-19-001",
  customer_id: "NESTRADE",
  contract_id: "2000053076",
  booking_id: "MSCU-78912",
  containers: [
    { container_no: "MSCU1234567", seal: "S-...", bag_items: [...] }
  ],
  total_kg: 19.200,        // 1 container đay 70kg
  invoice_no, bl_no, co_no, phyto_no,
  eudr_dds: { ... },        ← Auto-generate từ chain truy xuất
  status: "STUFFED" → "DEPARTED"
}
```

---

### Bước 10: TRUY XUẤT NGƯỢC

**Module MES:** `Truy xuất 2 chiều` (chưa LIVE, là CORE feature)

**Khách EU/audit quét QR bao:**

```
bag_item(BAG-20260507-001423)
  ↓ FK
packaging_run(PKG-20260507-001)
  ↓ FK
production_lot(PRD-251019-NHO02-001)
  ↓ FK qua process_runs[]
parent_lots[] qua split/merge:
  ├─ 18WP — process_run "Đánh bóng"
  ├─ 18LSWP — process_run "Sàng tạp"
  ↓
silo_batch(NHO02-Silo01)
  ↓ FK truck_receipt
truck_receipt(3PC10.25/006)
  ↓ FK supplier + harvest_event
supplier(NHO02) + plot(FRM02-B05) + polygon GPS
```

**Output:** Trang public hiển thị Vườn (GPS) → NCC → Phiếu cân → KCS → Mẻ chạy → Đóng bao.

---

## 3. ENTITY CHAIN (DATA LINK)

```
PM Cân (read-only)              PM KCS (read-only)
       │                                │
       ▼                                ▼
truck_receipt              qc_inspection
       │                                │
       └────────────┬───────────────────┘
                    ▼
              production_lot ◄────────── parent (split/merge)
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
   process_runs[]  by_products[]  samples[]
        │                          │
        ▼                          ▼
   parent_lot/                sample_requests
   recycle process_run             │
        │                          ▼
        ▼                     sample_dispatches
   ready_for_packing               │
        │                          │
        ▼                          ▼
   packaging_run ──────► bag_items[] ──► QR
                              │
                              ▼
                         cargo_list_items
                              │
                              ▼
                         cargo_list / container / booking
                              │
                              ▼
                         EUDR DDS auto-generate
```

---

## 4. STATUS TRANSITION

### production_lot.status

```
CREATED → IN_STORAGE → QUEUED_FOR_PROCESS → IN_PROCESS → READY_FOR_PACKING → PACKED → SHIPPED → DEPLETED
                                                          ↘ QC_HOLD ↗
                                                          ↘ CANCELLED
```

### production_order.status

```
DRAFT → RELEASED → IN_PROGRESS → COMPLETED
                              ↘ CANCELLED
```

### sample_request.status

```
PENDING → SAMPLING → SENT → APPROVED  → cho phép TỊNH-XUẤT
                          ↘ REJECTED → Lot phải xử lý lại / hạ grade
                          ↘ CANCELLED
```

### qc_inspection.decision (từ PM KCS)

```
PASS     → Cho phép sang stage tiếp
REWORK   → Tái chế (color sorter lần 2)
DOWNGRADE → Hạ grade (16CL → 16ST)
REJECT   → Loại bỏ (về kho phế)
```

---

## 5. CÁCH MES HIỂN THỊ LUỒNG SẢN XUẤT

### 5.1 Sidebar phản ánh đúng luồng

```
TỔNG QUAN
  ▸ Dashboard         ← KPI tổng + chart yield
  ▸ Truy xuất 2 chiều ← Bước [10] (visual chain)

DỮ LIỆU TÍCH HỢP  ← Bước [1] (read-only)
  ▸ Phiếu cân (PM Cân)
  ▸ KCS (PM KCS)
  ▸ Khách hàng / Hợp đồng (PM KD)

NHẬT KÝ SẢN XUẤT  ← CORE — bước [2][3][4][5][6]
  ▸ Tiếp nhận NL → Tạo Lot     [bước 2 LIVE]
  ▸ Lệnh SX                     [bước 3 LIVE]
  ▸ Nhật ký Mẻ                  [bước 4 ROADMAP]
  ▸ Thứ phẩm + Bàn giao ca     [bước 5+6 ROADMAP]

MẪU & ĐÓNG BAO  ← bước [7][8]
  ▸ Mẫu vụ Giám định           [bước 7 LIVE]
  ▸ Đóng bao & In QR           [bước 8 ROADMAP]

KHO HÀNG  ← bước [9]
  ▸ Silo & Kho NL
  ▸ Kho thành phẩm
  ▸ Lô xuất hàng               [bước 9 ROADMAP]
```

### 5.2 Cách trực quan hóa luồng — 3 góc nhìn

**A. Dashboard "Pipeline" view** (đề xuất bổ sung):

```
[NL VÀO]    [LƯU KHO]   [SX MẺ]     [ĐÓNG BAO]   [XUẤT]
  14 xe  →  87.5T   →   23 lot   →   142 bao  →   3 container
                          ↓
                       2.4T phế tuần
```

**B. Trang "Truy xuất 2 chiều"** (bước 10):
- Quét QR bao → render swimlane đầy đủ chain xuôi/ngược
- Mỗi mắt xích là 1 node click được → mở chi tiết entity

**C. "Phả hệ Lot"** (`lot-tree`):
- Cây tree:
  ```
  PRD-001 (18XO) →┬→ 18WP-001 → 16CL-001 → PKG-001 → BAG-001..029
                  └→ 18LSWP-001 → tái chế → 16WP-002
  ```

### 5.3 KPI thể hiện luồng

| Module | KPI thể hiện luồng |
|--------|---------------------|
| Dashboard | Xe nhập / Lot in_process / Yield / HOLD / Tồn TP / Phế tuần |
| Tiếp nhận NL | Phiếu chưa link Lot · Lot đã tạo · Tổng KL nhập |
| Lệnh SX | PO Released · % completed · Variance KH vs TT |
| Nhật ký Mẻ | Mẻ đang chạy · Yield TB · Mẻ HOLD |
| Mẫu vụ | Pending → Sampling → Sent → Approved · % theo khách |
| Đóng bao | Bao đã đóng hôm nay · Pallet đầy · QR đã in |
| Lô xuất | Container đang stuffing · Đã xuất tháng |
| Truy xuất | Số lot có chain đầy đủ (xanh) · Mất link (đỏ) |

---

## 6. LUỒNG ĐẶC THÙ CHẾ BIẾN CAFE (không có ở MES generic)

### 6.1 Split/Merge Lot (cốt lõi)

```
Khi vào sàng phân kích thước:
  18XO (10T) → 18WP (8T)  ← chính
            → 18LSWP (1.5T) ← phế
            → Hao hụt (0.5T)

Sàng lại 18LSWP:
  18LSWP (1.5T) → 16WP (1T)  ← tái chế!
                → Phế hủy (0.5T)

→ MES phải lưu parent_lot_codes[] để trace
```

### 6.2 Bắn màu 2 lần (đặc thù NM1)

```
16XO → CS-01 lần 1 → 16CL lần 1 (đen còn 5%)
                   → Hạt đen (phế)

16CL lần 1 → CS-01 lần 2 → 16CL final (đen còn 0.5%)
                         → Hạt đen (phế thêm)

→ Mỗi lần là process_run riêng, parent_lot không đổi
```

### 6.3 Blend đa thành phần (NM2)

```
13XO (4T) + 16XO (3.5T) + BIST (2.5T) = R2NE (10T)
         40%         35%        25%
                  ↓
         blend_formula entity với CHECK sum = 100%
```

### 6.4 Đường về phế đa cấp

```
Phế cấp 1 (LSWP) → tái chế thành sản phẩm cấp thấp hơn
Phế cấp 2 (cà mẻ) → bán cho thức ăn chăn nuôi
Phế cấp 3 (rác/đá) → disposal

→ by_product.intended_use phân loại 3 cấp này
```

---

## 7. PAIN POINT GIẢI QUYẾT NHỜ LUỒNG SỐ HÓA

| Trước MES | Sau MES |
|-----------|---------|
| Excel ghi tay riêng từng khâu, không link | Chain entity FK xuyên suốt 10 bước |
| Phế phẩm 2-3 ngày dồn báo cáo | by_product tạo ngay trong process_run |
| Mẻ blend ghi tay tỷ lệ → tái lập không được | blend_formula CHECK sum=100% |
| Mẫu pass nhưng xuất nhầm lô | sample_request link production_lot |
| Cuối ca tổng hợp 30-60 phút | shift_handover ký số tự động tính tồn |
| Audit yêu cầu trace → tra 2-3 ngày sổ tay | 1 click QR → swimlane đầy đủ |
| Khiếu nại khách EU → không có DDS | EUDR DDS auto-generate từ chain |

---

## 8. BƯỚC TIẾP THEO ĐỀ XUẤT

| Sprint | Module ưu tiên LIVE | Lý do |
|--------|---------------------|-------|
| **Sprint 1-2** | Nhật ký Mẻ + Split/Merge Lot (bước 4) | Đây là **CORE CHƯA LÀM** — toàn bộ trace phụ thuộc vào đây |
| **Sprint 3** | Thứ phẩm (by_product) + Bàn giao ca (bước 5+6) | Đóng kín loss tracking |
| **Sprint 4** | Đóng bao + In QR (bước 8) | Sinh QR là vật lý hóa traceability |
| **Sprint 5** | Truy xuất 2 chiều (bước 10) | USP với EU, đóng vòng tròn |
| **Sprint 6** | Lô xuất hàng + EUDR DDS (bước 9) | Compliance khi có khách EU |

Hiện đã LIVE: bước 2 (Tiếp nhận NL → Tạo Lot), bước 3 (Lệnh SX), bước 7 (Mẫu vụ).

---

*— Hết tài liệu mô tả luồng end-to-end —*
