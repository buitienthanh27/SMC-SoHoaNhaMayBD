# ĐÁNH GIÁ BA — LUỒNG DỮ LIỆU & THIẾT KẾ NGHIỆP VỤ CPNX-MES

**Ngày đánh giá:** 19/05/2026  
**Người đánh giá:** BA — Bùi Tiến Thanh  
**Phiên bản:** 1.0  
**Phạm vi:** Toàn bộ 25 module trong index.html + Thiết kế DB + Use Case

---

## 1. MA TRẬN LIÊN KẾT DỮ LIỆU GIỮA CÁC MODULE

### 1.1 Sơ đồ luồng dữ liệu tổng quan

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                              CPNX-MES DATA FLOW MAP                                  │
├─────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                      │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐       │
│  │  FMS     │───▶│ Tiếp     │───▶│  Silo    │───▶│ Kế hoạch │───▶│ Nhật ký  │       │
│  │ (Plot)   │    │ nhận xe  │    │  & Kho   │    │  ca SX   │    │   mẻ     │       │
│  └──────────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘       │
│       │               │               │               │               │              │
│       │         TruckReceipt    SiloBatch      ProductionOrder   ProcessRun         │
│       │               │               │               │               │              │
│       ▼               ▼               ▼               ▼               ▼              │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐       │
│  │ Supplier │    │   QC     │    │Production│    │   WIP    │    │ Worklist │       │
│  │  Plot    │    │Inspection│    │   Lot    │    │  Mgmt    │    │   KCS    │       │
│  └──────────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘       │
│                       │               │               │               │              │
│                       ▼               ▼               ▼               ▼              │
│                  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐       │
│                  │  Đóng    │───▶│  Bag     │───▶│   Kho    │───▶│ Lô xuất  │       │
│                  │  bao     │    │  Item    │    │   TP     │    │  hàng    │       │
│                  └──────────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘       │
│                                       │               │               │              │
│                                       ▼               ▼               ▼              │
│                                  ┌──────────┐    ┌──────────┐    ┌──────────┐       │
│                                  │  Truy    │    │  Báo     │    │  EUDR    │       │
│                                  │  xuất    │    │  cáo     │    │  DDS     │       │
│                                  └──────────┘    └──────────┘    └──────────┘       │
│                                                                                      │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Ma trận liên kết chi tiết

| Module Nguồn | Entity Output | Module Đích | Entity Input | Trạng thái |
|--------------|---------------|-------------|--------------|------------|
| FMS (External) | Plot, HarvestEvent | Tiếp nhận xe | plot_id trong TruckReceipt | ✅ Đã thiết kế |
| Tiếp nhận xe | TruckReceipt | Silo & Kho NL | SiloBatch | ✅ Đã thiết kế |
| Tiếp nhận xe | QCInspection (GMP01) | Worklist KCS | qc_work_items | ✅ Đã thiết kế |
| Silo & Kho NL | SiloBatch | Kế hoạch ca | lot_silo_consumptions | ✅ Đã thiết kế |
| Kế hoạch ca | ProductionOrder | Nhật ký mẻ | ProcessRun.production_order_id | ⚠️ **Thiếu FK** |
| Nhật ký mẻ | ProcessRun | Worklist KCS | qc_work_items (CCP) | ✅ Đã thiết kế |
| Nhật ký mẻ | ProcessRun | WIP Mgmt | machine_wips | ✅ Đã thiết kế |
| Nhật ký mẻ | by_products | Báo cáo phế | weekly_waste_reports | ✅ Đã thiết kế |
| Worklist KCS | QCInspection | ProductionLot | lot_status (PASS/REWORK/REJECT) | ✅ Đã thiết kế |
| WIP Mgmt | MachineWIP | Đối chiếu TK | lot_reconciliations | ✅ Đã thiết kế |
| ProductionLot (PASS) | production_lots | Đóng bao | packaging_runs | ✅ Đã thiết kế |
| Đóng bao | BagItem | Kho TP | inventory_movements | ✅ Đã thiết kế |
| Đóng bao | BagItem | Truy xuất | bag_items → trace chain | ✅ Đã thiết kế |
| Kho TP | inventory_movements | Lô xuất hàng | cargo_list_bag_items | ✅ Đã thiết kế |
| Hợp đồng | contracts | Lô xuất hàng | cargo_lists.contract_id | ✅ Đã thiết kế |
| Lô xuất hàng | cargo_lists | EUDR DDS | status_eudr | ✅ Đã thiết kế |
| Xuất hàng ước tính | EstimateOutTicket | Đối chiếu TK | lot_reconciliations | ⚠️ **Thiếu link** |
| Chuyển kho | inventory_movements | Sơ đồ vị trí | lot_locations | ✅ Đã thiết kế |

### 1.3 Các liên kết CÒN THIẾU hoặc YẾU

| # | Gap | Mô tả | Impact | Đề xuất |
|---|-----|-------|--------|---------|
| 1 | **ProductionOrder → ProcessRun** | Không có FK từ ProcessRun về ProductionOrder | Không biết mẻ nào thuộc lệnh SX nào | Thêm `production_order_id` vào `process_runs` |
| 2 | **EstimateOut → Reconciliation** | Phiếu xuất ước tính không link với đối chiếu | Không tự động so sánh ước tính vs thực tế | Thêm `estimate_ticket_id` vào `lot_reconciliations` |
| 3 | **MẪU (Sample Request) Entity** | Không có entity riêng cho yêu cầu lấy mẫu | Không track được danh sách mẫu gửi khách | Tạo `sample_requests` table |
| 4 | **TỊNH-XUẤT → CargoList** | Lệnh tịnh-xuất từ Zalo chưa có entity | Không số hóa được lệnh đóng gói | Tạo `packing_orders` hoặc dùng `cargo_list_items` |
| 5 | **Blend Formula** | Công thức trộn (13XO+16XO+BIST) chưa có entity | Không lưu tỷ lệ trộn chi tiết | Thêm `blend_formulas` hoặc JSON trong ProductionOrder |

---

## 2. ĐÁNH GIÁ THEO CHUẨN MES (ISA-95)

### 2.1 ISA-95 Functional Hierarchy

| Level | ISA-95 Function | CPNX-MES Module | Coverage |
|-------|-----------------|-----------------|----------|
| **Level 4** | Business Planning & Logistics | Hợp đồng, Lô xuất hàng | ✅ 80% |
| **Level 3** | Manufacturing Operations Management | | |
| 3.1 | Production Operations | Kế hoạch ca, Nhật ký mẻ, WIP | ✅ 90% |
| 3.2 | Quality Operations | Worklist KCS, EUDR, Chứng nhận | ✅ 85% |
| 3.3 | Inventory Operations | Silo, Kho TP, Chuyển kho, Đối chiếu | ✅ 85% |
| 3.4 | Maintenance Operations | ❌ Chưa có | ⚠️ 0% |
| **Level 2** | Control Systems | IoT (Cân, Kett, Camera) | ✅ 70% |
| **Level 1** | Sensors & Actuators | Thiết bị vật lý | ✅ External |

### 2.2 ISA-95 Object Model Mapping

| ISA-95 Object | CPNX-MES Entity | Match |
|---------------|-----------------|-------|
| Personnel | employees | ✅ |
| Equipment | machines, silos, storage_locations | ✅ |
| Physical Asset | (chưa có) | ⚠️ Thiếu |
| Material | production_lots, bag_items, skus | ✅ |
| Material Lot | production_lots | ✅ |
| Material Sublot | lot_silo_consumptions, parent_lot_codes | ✅ |
| Process Segment | process_stage_templates | ✅ |
| Production Schedule | production_orders (cần bổ sung) | ⚠️ Yếu |
| Production Performance | process_runs, yield metrics | ✅ |
| Operations Definition | process_stage_templates | ✅ |

### 2.3 Điểm mạnh so với ISA-95

1. **Truy xuất nguồn gốc xuất sắc** — 8 chặng từ vườn đến khách hàng
2. **Schema-driven forms** — Linh hoạt như Operations Definition
3. **Multi-tenant ready** — Có tenant_id từ ngày đầu
4. **Audit trail** — audit_logs immutable cho compliance

### 2.4 Điểm cần bổ sung

1. **Maintenance Management** — Chưa có quản lý bảo trì thiết bị
2. **Production Schedule** — Cần entity `production_orders` mạnh hơn
3. **Physical Asset** — Thiếu quản lý tài sản vật lý (không chỉ máy)
4. **OEE Metrics** — Chưa tính Availability, Performance, Quality

---

## 3. ĐÁNH GIÁ NGHIỆP VỤ THEO LUỒNG SẢN XUẤT CÀ PHÊ

### 3.1 Luồng nghiệp vụ thực tế vs Thiết kế

```
THỰC TẾ (Zalo + Sổ tay)              CPNX-MES DESIGN                 MATCH
─────────────────────────────────────────────────────────────────────────────
1. KẾ HOẠCH NGÀY                     ProductionOrder                  ⚠️ 70%
   - NM1: 18XO→WP, 16XO→CL           - Có lệnh SX nhưng chưa có
   - NM2: R2NE, R4ST                   format NM1/NM2 chi tiết
   - MẪU: 4 lot, 6 lot               - THIẾU Sample Request entity
   - TỊNH-XUẤT: JBA70-MARUBENI       - Có CargoList nhưng chưa link

2. GHI NHẬT KÝ CA                    ProcessRun + ProcessStage        ✅ 90%
   - Nạp liệu vào (kg)               - qty_in
   - Thành phẩm (kg)                 - qty_out_main
   - Thứ phẩm (kg)                   - by_products
   - Độ ẩm, chất lượng               - params_json

3. PHÂN LOẠI SÀNG                    ProductionLot.split              ✅ 85%
   - 18, 16, 13, Bi, LS              - parent_lot_codes[]
                                     - lot con tự động tạo

4. BẮN MÀU                           ProcessRun (GMP10, GMP13)        ✅ 90%
   - 1 lần / 2 lần                   - Có thể ghi 2 ProcessRun
   - NU<2%, Lỗi<6.5%                 - ngưỡng trong template

5. ĐÁNH BÓNG WP                      ProcessRun (GMP11)               ✅ 90%
   - LSWP (lọt sàng)                 - by_products type

6. LẤY MẪU GỬI KHÁCH                 ???                              ❌ 0%
   - R2NE -NESTRADE- 10 LOT          - THIẾU entity Sample Request
   - 16CL -ITOCHU- 4 LOT             - Chỉ có QC nội bộ

7. TỊNH - XUẤT                       CargoList + PackagingRun         ⚠️ 75%
   - Đóng bao JBA70, BB1200          - Có bag_type
   - Container MSCU-xxx              - Có export_containers
   - Khách: MARUBENI, EFICO          - Có customers
   - THIẾU: Link từ kế hoạch → xuất

8. ĐỐI CHIẾU CUỐI CA                 lot_reconciliations              ✅ 85%
   - Sổ sách vs thực tế              - book_qty vs actual_qty
   - Chênh lệch ≤2%                  - auto_approve rule
```

### 3.2 Gap Analysis theo nghiệp vụ

| Nghiệp vụ | Hiện trạng CPNX-MES | Gap | Priority |
|-----------|---------------------|-----|----------|
| **Kế hoạch Zalo** | Có form tạo Production Order nhưng chưa có format NM1/NM2/MẪU/TỊNH-XUẤT | Thiếu structure | **P1** |
| **Công thức trộn** | parent_lot_codes[] chỉ lưu ID, không lưu tỷ lệ % | Thiếu blend ratio | **P2** |
| **Lấy mẫu gửi khách** | Chỉ có QCInspection cho KCS nội bộ | Thiếu entity | **P1** |
| **Xử lý LSWP** | by_products có nhưng chưa có quy trình tái chế | Thiếu workflow | **P2** |
| **Chỉ tiêu TC/ĐV/g/l** | Có thể lưu params_json nhưng chưa có standard | Thiếu validation | **P3** |
| **QR giữa SX** | Đúng: Không in QR giữa SX | Match | ✅ |
| **WIP cuối ca = 0** | Đúng: Chạy hết hàng trên máy | Match | ✅ |

---

## 4. ĐỀ XUẤT CẢI THIỆN

### 4.1 Database Schema Additions

```sql
-- 1. Production Orders (Lệnh SX theo format Zalo)
CREATE TABLE production_orders (
    id BIGINT IDENTITY PRIMARY KEY,
    tenant_id INT NOT NULL,
    code NVARCHAR(40) UNIQUE NOT NULL,      -- 'PO-20260514-001'
    plan_date DATE NOT NULL,
    shift_id INT REFERENCES shift_definitions(id),
    status NVARCHAR(20) NOT NULL,           -- DRAFT/PUBLISHED/IN_PROGRESS/COMPLETED
    created_by_employee_id INT NOT NULL,
    created_at DATETIME2 NOT NULL,
    published_at DATETIME2,
    completed_at DATETIME2
);

-- 2. Production Order Items (Chi tiết lệnh theo dây chuyền)
CREATE TABLE production_order_items (
    id BIGINT IDENTITY PRIMARY KEY,
    production_order_id BIGINT REFERENCES production_orders(id),
    line_code NVARCHAR(10) NOT NULL,        -- 'NM1', 'NM2'
    sequence_no INT NOT NULL,
    input_material NVARCHAR(50),            -- '18XO', '13XO+16XO+BIST'
    process_type NVARCHAR(50),              -- 'NẠP WP', 'BẮN MÀU 2 LẦN'
    output_product NVARCHAR(20),            -- '18WP', 'R2NE'
    bag_type NVARCHAR(20),                  -- 'BB1200', 'BBB1.0'
    customer NVARCHAR(100),                 -- 'UCC', 'NESTRADE'
    target_qty_kg DECIMAL(14,2),
    quality_specs NVARCHAR(500),            -- 'NU<2%, LỖI<6.5%'
    status NVARCHAR(20) NOT NULL
);

-- 3. Sample Requests (Lệnh lấy mẫu gửi khách)
CREATE TABLE sample_requests (
    id BIGINT IDENTITY PRIMARY KEY,
    tenant_id INT NOT NULL,
    code NVARCHAR(40) UNIQUE NOT NULL,      -- 'SAM-20260514-001'
    production_order_id BIGINT REFERENCES production_orders(id),
    product_code NVARCHAR(20) NOT NULL,     -- '16CL', 'R2NE'
    customer NVARCHAR(100) NOT NULL,        -- 'ITOCHU', 'NESTRADE'
    lot_count INT NOT NULL,                 -- 4, 6, 10
    sample_weight_kg DECIMAL(8,2),          -- 2kg, 3kg
    status NVARCHAR(20) NOT NULL,           -- PENDING/SAMPLING/SENT/APPROVED/REJECTED
    sent_date DATE,
    result_date DATE,
    result_note NVARCHAR(500),
    created_at DATETIME2 NOT NULL
);

-- 4. Blend Formulas (Công thức trộn)
CREATE TABLE blend_formulas (
    id BIGINT IDENTITY PRIMARY KEY,
    production_order_item_id BIGINT REFERENCES production_order_items(id),
    component_lot_id BIGINT REFERENCES production_lots(id),
    component_material NVARCHAR(20),        -- '13XO', '16XO', 'BIST'
    ratio_percent DECIMAL(5,2),             -- 40.5, 35.0, 24.5
    qty_kg DECIMAL(12,2)
);

-- 5. Add FK to process_runs
ALTER TABLE process_runs ADD 
    production_order_item_id BIGINT REFERENCES production_order_items(id);
```

### 4.2 UI/UX Improvements

| Module | Cải thiện | Priority |
|--------|-----------|----------|
| **Kế hoạch ca** | Đã update format NM1/NM2/MẪU/TỊNH-XUẤT | ✅ Done |
| **Kế hoạch ca** | Thêm form tạo Production Order theo format Zalo | P1 |
| **Kế hoạch ca** | Thêm section MẪU với Sample Request CRUD | P1 |
| **Nhật ký mẻ** | Hiển thị Production Order Item đang thực hiện | P2 |
| **Lô xuất hàng** | Link ngược về Production Order (TỊNH-XUẤT) | P2 |
| **Báo cáo** | Dashboard so sánh Kế hoạch vs Thực tế | P3 |

### 4.3 Business Rules cần bổ sung

```javascript
// 1. Validate công thức trộn
if (production_order_item.input_material.includes('+')) {
    // Phải có blend_formulas
    // Tổng ratio_percent = 100%
}

// 2. Validate bắn màu 2 lần
if (production_order_item.process_type === 'BẮN MÀU 2 LẦN') {
    // Phải có 2 ProcessRun với stage_code = 'GMP10' hoặc 'GMP13'
}

// 3. Validate Sample Request trước khi TỊNH-XUẤT
if (cargo_list.contract.requires_sample_approval) {
    // Phải có sample_requests với status = 'APPROVED'
}

// 4. Validate chỉ tiêu kỹ thuật
const qualitySpecs = parseQualitySpecs(item.quality_specs);
// { NU: { max: 2 }, LOI: { max: 6.5 }, TC: 7, DV: '35-80/13-90/11', GL: 610 }
```

---

## 5. KẾT LUẬN

### 5.1 Điểm số đánh giá

| Tiêu chí | Điểm (1-10) | Ghi chú |
|----------|-------------|---------|
| **Data Flow Integrity** | 8/10 | Tốt, cần bổ sung vài FK |
| **ISA-95 Compliance** | 7/10 | Thiếu Maintenance, OEE |
| **Business Match** | 7.5/10 | Thiếu Sample Request, Blend Formula |
| **Traceability** | 9.5/10 | Xuất sắc |
| **UI/UX Match** | 8/10 | Đã update theo Zalo format |
| **Scalability** | 8.5/10 | Multi-tenant ready |
| **TỔNG** | **8.1/10** | Đạt yêu cầu MVP, cần bổ sung |

### 5.2 Roadmap đề xuất

```
SPRINT 1-2 (Hiện tại):
├── ✅ Core entities (TruckReceipt → Lot → BagItem)
├── ✅ Traceability 8 chặng
└── ✅ UI theo Zalo format

SPRINT 3 (Bổ sung):
├── [ ] Production Order entity + items
├── [ ] Sample Request entity
├── [ ] Link ProcessRun → ProductionOrderItem

SPRINT 4 (Nâng cao):
├── [ ] Blend Formula tracking
├── [ ] Quality Specs validation
├── [ ] Dashboard Kế hoạch vs Thực tế

POST-MVP (Phase 2):
├── [ ] Maintenance Management
├── [ ] OEE Dashboard
├── [ ] Physical Asset Management
```

---

**Ký duyệt:**

| Vai trò | Họ tên | Ngày | Chữ ký |
|---------|--------|------|--------|
| BA | Bùi Tiến Thanh | 19/05/2026 | _______ |
| Tech Lead | | | _______ |
| Product Owner | | | _______ |
