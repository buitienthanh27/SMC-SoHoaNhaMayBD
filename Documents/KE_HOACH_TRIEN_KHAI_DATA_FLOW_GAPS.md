# KẾ HOẠCH TRIỂN KHAI — BỔ SUNG DATA FLOW GAPS

**Dự án:** CPNX-MES — Số hóa Nhà máy Chế biến Cà phê Nhân Xanh  
**Phiên bản:** 1.2  
**Ngày tạo:** 19/05/2026  
**Cập nhật:**
- 19/05/2026 — v1.1: Bổ sung tích hợp PM SMC KD + Sổ Ghi Mẫu mở rộng + Đối chiếu Mẫu vs TP
- 19/05/2026 — v1.2: Bổ sung Cân Xe + KCS NL theo phiếu thực tế + Master Data KH/HĐ + Quality Specs theo HĐ + Nhật Ký SX Tổng Hợp (theo yêu cầu KH 19/05/2026)

**Dựa trên:**
- BA_DANH_GIA_DATA_FLOW_MES.md (đánh giá 8.1/10)
- File Excel NHẬT KÝ MẪU VỤ GIÁM ĐỊNH 2025_2026
- Phiếu Cân Xe thực tế SMC (3PC10.25/008) — Image 38
- Phiếu KCS Hàng Nhập SMC (3KT05.26/229) — Image 39
- Form PM KCS hiện tại SMC (3 tab Cafe/Tiêu/Cân xe) — Image 37

**Người tạo:** BA — Bùi Tiến Thanh  

---

## 1. TÓM TẮT ĐÁNH GIÁ

### 1.1 Điểm mạnh hiện tại
| Tiêu chí | Điểm | Ghi chú |
|----------|------|---------|
| Traceability | 9.5/10 | 8 chặng từ vườn đến khách hàng |
| Data Flow Integrity | 8/10 | Tốt, cần bổ sung vài FK |
| ISA-95 Compliance | 7/10 | Thiếu Maintenance, OEE |
| Business Match | 7.5/10 | Thiếu Sample Request, Blend Formula |
| **TỔNG** | **8.1/10** | Đạt MVP, cần bổ sung |

### 1.2 Các GAP cần xử lý

| # | Gap | Impact | Priority |
|---|-----|--------|----------|
| GAP-1 | ProcessRun → ProductionOrder (thiếu FK) | Không biết mẻ nào thuộc lệnh SX nào | **P1** |
| GAP-2 | Sample Request entity | Không track được mẫu gửi khách | **P1** |
| GAP-3 | Blend Formula tracking | Không lưu tỷ lệ trộn chi tiết | **P2** |
| GAP-4 | EstimateOut → Reconciliation link | Không tự động so sánh ước tính vs thực tế | **P2** |
| GAP-5 | Packing Orders (TỊNH-XUẤT) entity | Không số hóa lệnh đóng gói từ Zalo | **P2** |
| GAP-6 | Maintenance Management | Thiếu quản lý bảo trì thiết bị (ISA-95 Level 3.4) | **P3** |
| GAP-7 | OEE Metrics | Chưa tính Availability, Performance, Quality | **P3** |
| GAP-8 | **Tích hợp PM SMC KD** | Chưa có API tích hợp với PM Kinh Doanh | **P1** |
| GAP-9 | **Sổ Ghi Mẫu mở rộng** | Chưa có entity lưu nhật ký gửi mẫu theo format Excel | **P1** |
| GAP-10 | **Đối chiếu Mẫu vs TP** | Chưa có logic so sánh kết quả mẫu với thành phẩm | **P2** |
| GAP-11 | **Cân Xe Enhancement** | `truck_receipts` chưa link Mã hàng + Kho nhập + Số HĐ cân theo phiếu thực tế | **P1** |
| GAP-12 | **KCS Nguyên Liệu Enhancement** | `qc_inspections` chưa đủ 14 chỉ tiêu theo phiếu KCS NL thực tế + đơn vị giám định | **P1** |
| GAP-13 | **Master Data Sync KH/HĐ từ PM KD** | Sample Log chỉ có text customer_name, contract_code — chưa có FK về master | **P1** |
| GAP-14 | **Quality Specs theo Hợp Đồng** | Specs hiện chỉ theo SKU template, chưa theo từng HĐ (1 HĐ có specs riêng) | **P1** |
| GAP-15 | **Nhật Ký SX Tổng Hợp** | Cân Xe + KCS NL + Lịch CB + Mẫu rời rạc, KH muốn 1 màn hình thống nhất | **P1** |

---

## 2. ROADMAP TRIỂN KHAI

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        CPNX-MES ENHANCEMENT ROADMAP                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  SPRINT 3 (Tuần 1-2)                    SPRINT 4 (Tuần 3-4)                │
│  ┌─────────────────────┐                ┌─────────────────────┐            │
│  │ ✓ Production Order  │                │ ✓ Blend Formula     │            │
│  │ ✓ Sample Request    │───────────────▶│ ✓ Quality Specs     │            │
│  │ ✓ FK ProcessRun     │                │ ✓ Dashboard KH vs TT│            │
│  └─────────────────────┘                └─────────────────────┘            │
│           │                                      │                          │
│           ▼                                      ▼                          │
│  POST-MVP (Phase 2)                                                        │
│  ┌─────────────────────────────────────────────────────────────┐          │
│  │ • Maintenance Management (CMMS)                              │          │
│  │ • OEE Dashboard (Availability × Performance × Quality)       │          │
│  │ • Physical Asset Management                                  │          │
│  │ • EstimateOut → Reconciliation link                          │          │
│  └─────────────────────────────────────────────────────────────┘          │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. SPRINT 3 — PRODUCTION ORDER & SAMPLE REQUEST

### 3.1 Mục tiêu Sprint
- Hoàn thiện entity Production Order theo format Zalo (NM1/NM2/MẪU/TỊNH-XUẤT)
- Thêm Sample Request entity cho yêu cầu lấy mẫu gửi khách
- Link FK từ ProcessRun về ProductionOrderItem

### 3.2 Database Schema

```sql
-- ═══════════════════════════════════════════════════════════════
-- SPRINT 3.1: Production Orders (Lệnh SX theo format Zalo)
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE production_orders (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    code NVARCHAR(40) NOT NULL,              -- 'PO-20260514-001'
    plan_date DATE NOT NULL,
    shift_id INT NULL,                        -- FK → shift_definitions
    status NVARCHAR(20) NOT NULL DEFAULT 'DRAFT',
    -- DRAFT → PUBLISHED → IN_PROGRESS → COMPLETED / CANCELLED
    notes NVARCHAR(500) NULL,
    created_by INT NOT NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    published_at DATETIME2 NULL,
    completed_at DATETIME2 NULL,
    updated_at DATETIME2 NULL,
    updated_by INT NULL,
    
    CONSTRAINT UQ_production_orders_code UNIQUE (tenant_id, code),
    INDEX IX_production_orders_date (tenant_id, plan_date),
    INDEX IX_production_orders_status (tenant_id, status)
);

-- ═══════════════════════════════════════════════════════════════
-- SPRINT 3.2: Production Order Items (Chi tiết theo dây chuyền)
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE production_order_items (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    production_order_id BIGINT NOT NULL,
    line_code NVARCHAR(10) NOT NULL,          -- 'NM1', 'NM2', 'MẪU', 'TỊNH-XUẤT'
    sequence_no INT NOT NULL DEFAULT 1,
    
    -- Input
    input_material NVARCHAR(100) NULL,        -- '18XO', '13XO+16XO+BIST'
    input_lot_ids NVARCHAR(500) NULL,         -- JSON array: [123, 456, 789]
    
    -- Process
    process_type NVARCHAR(50) NULL,           -- 'NẠP WP', 'BẮN MÀU 2 LẦN', 'ĐÁNH BÓNG'
    machine_ids NVARCHAR(200) NULL,           -- JSON array: [1, 2]
    
    -- Output
    output_product NVARCHAR(50) NULL,         -- '18WP', 'R2NE', '16CL'
    bag_type NVARCHAR(20) NULL,               -- 'BB1200', 'JBA70', 'BBB1.0'
    target_qty_kg DECIMAL(14,2) NULL,
    
    -- Customer (cho TỊNH-XUẤT)
    customer_id BIGINT NULL,                  -- FK → customers
    customer_name NVARCHAR(100) NULL,         -- 'MARUBENI', 'EFICO', 'UCC'
    contract_id BIGINT NULL,                  -- FK → contracts
    
    -- Quality specs
    quality_specs NVARCHAR(500) NULL,         -- 'NU<2%, LỖI<6.5%' hoặc JSON
    
    -- Status
    status NVARCHAR(20) NOT NULL DEFAULT 'PENDING',
    -- PENDING → IN_PROGRESS → COMPLETED / SKIPPED
    actual_qty_kg DECIMAL(14,2) NULL,
    completed_at DATETIME2 NULL,
    
    CONSTRAINT FK_poi_production_order FOREIGN KEY (production_order_id) 
        REFERENCES production_orders(id),
    INDEX IX_poi_order_line (production_order_id, line_code)
);

-- ═══════════════════════════════════════════════════════════════
-- SPRINT 3.3: Sample Requests (Lệnh lấy mẫu gửi khách)
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE sample_requests (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    code NVARCHAR(40) NOT NULL,               -- 'SAM-20260514-001'
    production_order_id BIGINT NULL,          -- FK → production_orders (optional)
    production_order_item_id BIGINT NULL,     -- FK → production_order_items
    
    -- Sample info
    product_code NVARCHAR(50) NOT NULL,       -- '16CL', 'R2NE', '18WP'
    lot_ids NVARCHAR(500) NULL,               -- JSON array of production_lot IDs
    lot_count INT NOT NULL DEFAULT 1,         -- 4, 6, 10 lots
    sample_weight_kg DECIMAL(8,2) NULL,       -- 2kg, 3kg per sample
    
    -- Customer
    customer_id BIGINT NULL,
    customer_name NVARCHAR(100) NOT NULL,     -- 'ITOCHU', 'NESTRADE', 'UCC'
    contact_person NVARCHAR(100) NULL,
    contact_email NVARCHAR(200) NULL,
    
    -- Status workflow
    status NVARCHAR(20) NOT NULL DEFAULT 'PENDING',
    -- PENDING → SAMPLING → SENT → APPROVED / REJECTED / EXPIRED
    
    -- Dates
    requested_date DATE NOT NULL DEFAULT CAST(GETUTCDATE() AS DATE),
    sampling_date DATE NULL,
    sent_date DATE NULL,
    expected_result_date DATE NULL,
    result_date DATE NULL,
    
    -- Result
    result_status NVARCHAR(20) NULL,          -- APPROVED / REJECTED / CONDITIONAL
    result_note NVARCHAR(1000) NULL,
    
    -- Audit
    created_by INT NOT NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    updated_at DATETIME2 NULL,
    updated_by INT NULL,
    
    CONSTRAINT UQ_sample_requests_code UNIQUE (tenant_id, code),
    INDEX IX_sample_requests_status (tenant_id, status),
    INDEX IX_sample_requests_customer (tenant_id, customer_name)
);

-- ═══════════════════════════════════════════════════════════════
-- SPRINT 3.4: Add FK to process_runs
-- ═══════════════════════════════════════════════════════════════

ALTER TABLE process_runs ADD 
    production_order_item_id BIGINT NULL;

ALTER TABLE process_runs ADD CONSTRAINT 
    FK_process_runs_poi FOREIGN KEY (production_order_item_id) 
    REFERENCES production_order_items(id);

CREATE INDEX IX_process_runs_poi ON process_runs(production_order_item_id);
```

### 3.3 API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| POST | `/ProductionOrder/Create` | Tạo lệnh SX mới |
| PUT | `/ProductionOrder/Publish/{id}` | Phát hành lệnh (DRAFT → PUBLISHED) |
| PUT | `/ProductionOrder/Complete/{id}` | Hoàn thành lệnh |
| GET | `/ProductionOrder/GetByDate` | Lấy lệnh theo ngày |
| GET | `/ProductionOrder/GetById/{id}` | Chi tiết lệnh + items |
| POST | `/SampleRequest/Create` | Tạo yêu cầu lấy mẫu |
| PUT | `/SampleRequest/UpdateStatus/{id}` | Cập nhật trạng thái (SAMPLING/SENT/APPROVED) |
| GET | `/SampleRequest/GetListByCustomer` | Danh sách theo khách hàng |
| GET | `/SampleRequest/GetPending` | Danh sách chờ xử lý |

### 3.4 UI Tasks

| Task | Mô tả | Est. |
|------|-------|------|
| UI-3.1 | Form tạo Production Order với format NM1/NM2/MẪU/TỊNH-XUẤT | 8h |
| UI-3.2 | Grid hiển thị lệnh SX theo ngày với status badges | 4h |
| UI-3.3 | Modal chi tiết lệnh với danh sách items | 4h |
| UI-3.4 | Section "MẪU" trong Kế hoạch ca với Sample Request CRUD | 6h |
| UI-3.5 | Hiển thị Production Order Item đang thực hiện trong Nhật ký mẻ | 4h |
| | **Tổng Sprint 3** | **26h** |

### 3.5 Business Rules

```javascript
// BR-3.1: Validate Production Order trước khi Publish
function validateBeforePublish(order) {
    const errors = [];
    
    // Phải có ít nhất 1 item
    if (!order.items || order.items.length === 0) {
        errors.push('Lệnh SX phải có ít nhất 1 dòng công việc');
    }
    
    // Mỗi item phải có input_material hoặc input_lot_ids
    order.items.forEach((item, idx) => {
        if (!item.input_material && !item.input_lot_ids) {
            errors.push(`Dòng ${idx + 1}: Phải có nguyên liệu đầu vào`);
        }
    });
    
    return errors;
}

// BR-3.2: Validate Sample Request trước khi gửi (SENT)
function validateBeforeSent(request) {
    const errors = [];
    
    // Phải có lot_ids
    if (!request.lot_ids || JSON.parse(request.lot_ids).length === 0) {
        errors.push('Phải chọn các lot để lấy mẫu');
    }
    
    // Lot count phải khớp
    const lotCount = JSON.parse(request.lot_ids).length;
    if (lotCount !== request.lot_count) {
        errors.push(`Số lot đã chọn (${lotCount}) không khớp với yêu cầu (${request.lot_count})`);
    }
    
    return errors;
}

// BR-3.3: Auto-link ProcessRun với ProductionOrderItem
function linkProcessRunToOrderItem(processRun, productionOrderId) {
    // Tìm item phù hợp dựa trên machine_id và input material
    const matchingItem = findMatchingOrderItem(
        productionOrderId,
        processRun.machine_id,
        processRun.lot_id
    );
    
    if (matchingItem) {
        processRun.production_order_item_id = matchingItem.id;
    }
}
```

---

## 4. SPRINT 4 — BLEND FORMULA & QUALITY SPECS

### 4.1 Mục tiêu Sprint
- Thêm Blend Formula tracking cho công thức trộn
- Validation Quality Specs (NU, LỖI, TC, ĐV, g/l)
- Dashboard so sánh Kế hoạch vs Thực tế

### 4.2 Database Schema

```sql
-- ═══════════════════════════════════════════════════════════════
-- SPRINT 4.1: Blend Formulas (Công thức trộn)
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE blend_formulas (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    production_order_item_id BIGINT NOT NULL,
    
    -- Component
    component_lot_id BIGINT NULL,             -- FK → production_lots
    component_material NVARCHAR(20) NOT NULL, -- '13XO', '16XO', 'BIST'
    
    -- Ratio
    ratio_percent DECIMAL(5,2) NOT NULL,      -- 40.5, 35.0, 24.5
    target_qty_kg DECIMAL(12,2) NULL,
    actual_qty_kg DECIMAL(12,2) NULL,
    
    -- Audit
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    CONSTRAINT FK_blend_component_poi FOREIGN KEY (production_order_item_id) 
        REFERENCES production_order_items(id),
    CONSTRAINT FK_blend_component_lot FOREIGN KEY (component_lot_id) 
        REFERENCES production_lots(id),
    CONSTRAINT CK_blend_ratio CHECK (ratio_percent > 0 AND ratio_percent <= 100),
    INDEX IX_blend_poi (production_order_item_id)
);

-- ═══════════════════════════════════════════════════════════════
-- SPRINT 4.2: Quality Spec Templates
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE quality_spec_templates (
    id INT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    code NVARCHAR(20) NOT NULL,               -- 'R2NE', '16CL', '18WP'
    name NVARCHAR(100) NOT NULL,
    
    -- Specs as JSON for flexibility
    specs_json NVARCHAR(MAX) NOT NULL,
    /*
    {
        "NU": { "max": 2, "unit": "%" },
        "LOI": { "max": 6.5, "unit": "%" },
        "TC": { "value": 7, "unit": "count" },
        "DV": { "pattern": "35-80/13-90/11", "unit": "screen" },
        "GL": { "min": 600, "max": 620, "unit": "g/l" }
    }
    */
    
    is_active BIT NOT NULL DEFAULT 1,
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    CONSTRAINT UQ_quality_spec_code UNIQUE (tenant_id, code)
);
```

### 4.3 UI Tasks

| Task | Mô tả | Est. |
|------|-------|------|
| UI-4.1 | Form Blend Formula khi input_material có dấu '+' | 6h |
| UI-4.2 | Validation realtime Quality Specs theo template | 4h |
| UI-4.3 | Dashboard Kế hoạch vs Thực tế (chart + table) | 8h |
| UI-4.4 | Report xuất Excel so sánh plan/actual | 4h |
| | **Tổng Sprint 4** | **22h** |

### 4.4 Business Rules

```javascript
// BR-4.1: Validate công thức trộn
function validateBlendFormula(orderItem) {
    const errors = [];
    
    // Nếu có dấu '+' trong input_material → phải có blend_formulas
    if (orderItem.input_material && orderItem.input_material.includes('+')) {
        if (!orderItem.blend_formulas || orderItem.blend_formulas.length === 0) {
            errors.push('Công thức trộn phải có chi tiết các thành phần');
        } else {
            // Tổng ratio_percent phải = 100%
            const totalRatio = orderItem.blend_formulas.reduce(
                (sum, bf) => sum + bf.ratio_percent, 0
            );
            if (Math.abs(totalRatio - 100) > 0.01) {
                errors.push(`Tổng tỷ lệ trộn phải = 100% (hiện tại: ${totalRatio}%)`);
            }
        }
    }
    
    return errors;
}

// BR-4.2: Validate quality specs từ process run
function validateQualitySpecs(processRun, specTemplate) {
    const results = [];
    const params = JSON.parse(processRun.params_json);
    const specs = JSON.parse(specTemplate.specs_json);
    
    for (const [key, spec] of Object.entries(specs)) {
        const actual = params[key];
        if (actual === undefined) continue;
        
        let pass = true;
        if (spec.max !== undefined && actual > spec.max) pass = false;
        if (spec.min !== undefined && actual < spec.min) pass = false;
        
        results.push({
            param: key,
            spec: spec,
            actual: actual,
            pass: pass
        });
    }
    
    return results;
}

// BR-4.3: Validate bắn màu 2 lần
function validateDoubleColorSort(orderItem, processRuns) {
    if (orderItem.process_type !== 'BẮN MÀU 2 LẦN') return null;
    
    const colorSortRuns = processRuns.filter(
        pr => pr.production_order_item_id === orderItem.id &&
              ['GMP10', 'GMP13'].includes(pr.stage_code)
    );
    
    if (colorSortRuns.length < 2) {
        return {
            valid: false,
            message: `Bắn màu 2 lần yêu cầu 2 ProcessRun (hiện có: ${colorSortRuns.length})`
        };
    }
    
    return { valid: true };
}
```

---

## 5. POST-MVP (PHASE 2)

### 5.1 Maintenance Management (ISA-95 Level 3.4)

| Feature | Mô tả | Priority |
|---------|-------|----------|
| Equipment Registry | Danh mục thiết bị với thông số kỹ thuật | P3 |
| Maintenance Schedule | Lịch bảo trì định kỳ | P3 |
| Work Orders | Lệnh công việc bảo trì | P3 |
| Spare Parts | Quản lý phụ tùng thay thế | P4 |
| Downtime Tracking | Theo dõi thời gian dừng máy | P3 |

### 5.2 OEE Dashboard

```
OEE = Availability × Performance × Quality

┌─────────────────────────────────────────────────────────────┐
│                    OEE DASHBOARD                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Availability          Performance          Quality         │
│  ┌─────────┐           ┌─────────┐         ┌─────────┐     │
│  │  85.2%  │           │  92.1%  │         │  98.5%  │     │
│  │ ████████│           │█████████│         │█████████│     │
│  └─────────┘           └─────────┘         └─────────┘     │
│                                                             │
│  Overall OEE: 77.3%  [████████░░] Target: 80%              │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Machine     Avail.   Perf.   Quality   OEE          │   │
│  │ DRY-01      88%      95%     99%       82.8%   ✅   │   │
│  │ DRY-02      82%      91%     98%       73.1%   ⚠️   │   │
│  │ SORT-01     90%      88%     97%       76.8%   ⚠️   │   │
│  │ POLISH-01   85%      94%     99%       79.1%   ⚠️   │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Formulas:**
- **Availability** = (Planned Production Time - Downtime) / Planned Production Time
- **Performance** = (Actual Output / Planned Output) × 100
- **Quality** = (Good Output / Total Output) × 100

### 5.3 EstimateOut → Reconciliation Link

```sql
ALTER TABLE lot_reconciliations ADD 
    estimate_ticket_id BIGINT NULL;

ALTER TABLE lot_reconciliations ADD CONSTRAINT 
    FK_reconciliation_estimate FOREIGN KEY (estimate_ticket_id) 
    REFERENCES estimate_out_tickets(id);

-- View so sánh ước tính vs thực tế
CREATE VIEW v_estimate_vs_actual AS
SELECT 
    e.id AS estimate_id,
    e.code AS estimate_code,
    e.estimated_qty_kg,
    r.actual_qty AS actual_qty_kg,
    r.actual_qty - e.estimated_qty_kg AS variance_kg,
    CASE 
        WHEN e.estimated_qty_kg > 0 
        THEN ((r.actual_qty - e.estimated_qty_kg) / e.estimated_qty_kg) * 100
        ELSE 0 
    END AS variance_percent
FROM estimate_out_tickets e
LEFT JOIN lot_reconciliations r ON r.estimate_ticket_id = e.id;
```

---

## 6. TIMELINE TỔNG HỢP

```
┌─────────────────────────────────────────────────────────────────────────┐
│ TUẦN        1    2    3    4    5    6    7    8    9   10   11   12   │
├─────────────────────────────────────────────────────────────────────────┤
│ SPRINT 3    ████████████████                                            │
│ (PO + Sample)    DB   API  UI   Test                                   │
│                                                                         │
│ SPRINT 4                   ████████████████                             │
│ (Blend + QC)                    DB   API  UI   Test                    │
│                                                                         │
│ POST-MVP                                      ████████████████████████ │
│ (Maint + OEE)                                      Phase 2             │
└─────────────────────────────────────────────────────────────────────────┘

MILESTONES:
├── Tuần 2:  Production Order entity + API ready
├── Tuần 3:  Sample Request + UI Kế hoạch ca updated
├── Tuần 4:  Sprint 3 complete, UAT
├── Tuần 6:  Blend Formula + Quality Specs
├── Tuần 8:  Sprint 4 complete, Dashboard KH vs TT
└── Tuần 12: Phase 2 kickoff (Maintenance + OEE)
```

---

## 7. RISK & MITIGATION

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| User adoption Zalo format | High | Medium | Training video + template mẫu |
| Sample workflow phức tạp | Medium | Medium | Simplify status: PENDING → SENT → DONE |
| Blend ratio nhập sai | Medium | Low | Auto-calculate remaining % |
| Quality specs không đồng nhất | High | Medium | Tạo template cho từng SKU |
| OEE data không đủ | Medium | High | Bắt đầu thu thập downtime từ bây giờ |

---

## 8. CHECKLIST TRIỂN KHAI

### Sprint 3 Checklist
- [ ] Migration: Tạo bảng `production_orders`
- [ ] Migration: Tạo bảng `production_order_items`
- [ ] Migration: Tạo bảng `sample_requests`
- [ ] Migration: Thêm FK `production_order_item_id` vào `process_runs`
- [ ] Entity: `ProductionOrder.cs`, `ProductionOrderItem.cs`
- [ ] Entity: `SampleRequest.cs`
- [ ] Service: `S_ProductionOrder.cs`
- [ ] Service: `S_SampleRequest.cs`
- [ ] Controller: `ProductionOrderController.cs`
- [ ] Controller: `SampleRequestController.cs`
- [ ] UI: Form tạo Production Order
- [ ] UI: Grid lệnh SX theo ngày
- [ ] UI: Section MẪU trong Kế hoạch ca
- [ ] UI: Hiển thị PO Item trong Nhật ký mẻ
- [ ] Test: Unit test business rules
- [ ] Test: Integration test API
- [ ] Doc: Update API_REFERENCE.md
- [ ] Doc: Update DATABASE_SCHEMA.md

### Sprint 4 Checklist
- [ ] Migration: Tạo bảng `blend_formulas`
- [ ] Migration: Tạo bảng `quality_spec_templates`
- [ ] Entity: `BlendFormula.cs`, `QualitySpecTemplate.cs`
- [ ] Service: Update `S_ProductionOrder` cho blend
- [ ] Service: `S_QualitySpec.cs`
- [ ] UI: Form Blend Formula
- [ ] UI: Quality Specs validation
- [ ] UI: Dashboard Kế hoạch vs Thực tế
- [ ] UI: Export Excel report
- [ ] Test: Validate blend ratio = 100%
- [ ] Test: Quality specs validation
- [ ] Doc: Update documentation

---

**Ký duyệt:**

| Vai trò | Họ tên | Ngày | Chữ ký |
|---------|--------|------|--------|
| System Architect | | 19/05/2026 | _______ |
| Tech Lead | | | _______ |
| BA | Bùi Tiến Thanh | | _______ |
| Product Owner | | | _______ |

---

## 9. TÍCH HỢP API VỚI PM SMC KD (GAP-8)

### 9.1 Tổng quan

Phần mềm Kinh Doanh (PM SMC KD) là hệ thống quản lý hợp đồng và khách hàng hiện có của SMC. CPNX-MES cần tích hợp để:
- **Pull**: Lấy danh sách khách hàng, hợp đồng, tiêu chuẩn chất lượng, kế hoạch chế biến
- **Push**: Gửi kết quả mẫu, cập nhật tiến độ, xác nhận đóng hàng
- **Webhook**: Nhận thông báo khi có kế hoạch chế biến mới, lệnh xuất hàng, phản hồi khách

### 9.2 Luồng dữ liệu tích hợp

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    LUỒNG TÍCH HỢP PM KD ↔ CPNX-MES                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  PM SMC KD                                              CPNX-MES            │
│  ─────────                                              ─────────           │
│  ① Tạo HĐ + KH chế biến ─────────────────────────────▶ Lưu + Hiển thị      │
│                                                         Lên kế hoạch SX     │
│                                                                              │
│  ② Nhận kết quả mẫu ◀─────────────────────────────────  Gửi mẫu + KCS      │
│                                                                              │
│  ③ Phản hồi khách (Đạt/Reject) ──────────────────────▶ Cập nhật trạng thái │
│                                                                              │
│  ④ Tạo lệnh xuất hàng ───────────────────────────────▶ Thực hiện đóng hàng │
│                                                                              │
│  ⑤ Nhận xác nhận đóng hàng ◀─────────────────────────  Xác nhận VGM/Seal   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 9.3 Database Schema

```sql
-- ═══════════════════════════════════════════════════════════════
-- GAP-8.1: Bảng mapping với PM KD
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE kd_integration_mappings (
    id INT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    entity_type NVARCHAR(50) NOT NULL,    -- 'customer', 'contract', 'processing_plan'
    local_id BIGINT NOT NULL,
    kd_id NVARCHAR(50) NOT NULL,
    kd_code NVARCHAR(50) NULL,
    last_synced_at DATETIME2 NULL,
    sync_status NVARCHAR(20) DEFAULT 'SYNCED',
    sync_error NVARCHAR(500) NULL,
    
    CONSTRAINT UQ_kd_mapping_local UNIQUE (tenant_id, entity_type, local_id),
    CONSTRAINT UQ_kd_mapping_kd UNIQUE (tenant_id, entity_type, kd_id)
);

-- ═══════════════════════════════════════════════════════════════
-- GAP-8.2: Kế hoạch chế biến từ PM KD
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE kd_processing_plans (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    kd_id NVARCHAR(50) NOT NULL,
    code NVARCHAR(40) NOT NULL,           -- 'KCB26051902'
    
    -- Thông tin từ PM KD
    contract_code NVARCHAR(40) NULL,
    buyer_code NVARCHAR(40) NULL,
    customer_name NVARCHAR(200) NULL,
    product_code NVARCHAR(20) NULL,       -- 'R116CL', 'R213NE'
    factory_code NVARCHAR(20) NULL,
    
    -- Kế hoạch
    target_weight_kg DECIMAL(14,2) NULL,
    export_month NVARCHAR(10) NULL,       -- '02/2026'
    lot_code NVARCHAR(50) NULL,
    remark NVARCHAR(500) NULL,
    
    -- Tiến độ
    progress_weight_kg DECIMAL(14,2) DEFAULT 0,
    linked_lot_codes NVARCHAR(MAX) NULL,  -- JSON array
    
    -- Trạng thái
    status NVARCHAR(20) NOT NULL DEFAULT 'PENDING',
    -- PENDING → IN_PROGRESS → COMPLETED
    
    -- Audit
    received_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    last_progress_at DATETIME2 NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    CONSTRAINT UQ_kd_pp_code UNIQUE (tenant_id, code),
    INDEX IX_kd_pp_status (tenant_id, status),
    INDEX IX_kd_pp_contract (contract_code)
);

-- ═══════════════════════════════════════════════════════════════
-- GAP-8.3: Log webhook events
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE kd_webhook_logs (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    event_type NVARCHAR(50) NOT NULL,
    payload NVARCHAR(MAX) NOT NULL,
    processed_at DATETIME2 NULL,
    process_status NVARCHAR(20) DEFAULT 'PENDING',
    error_message NVARCHAR(500) NULL,
    received_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    INDEX IX_kd_webhook_status (process_status, received_at)
);
```

### 9.4 API Endpoints

#### A. Pull APIs (CPNX-MES gọi PM KD)

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/api/kd/customers` | Danh sách khách hàng |
| GET | `/api/kd/contracts?status=ACTIVE` | Hợp đồng đang hiệu lực |
| GET | `/api/kd/contracts/{id}/quality-specs` | Tiêu chuẩn CL theo HĐ |
| GET | `/api/kd/processing-plans?factory=BD` | Kế hoạch chế biến |
| GET | `/api/kd/cargo-lists?status=PENDING` | Lệnh xuất hàng chờ |

#### B. Push APIs (CPNX-MES gửi PM KD)

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| PUT | `/api/kd/processing-plans/{id}/progress` | Cập nhật tiến độ |
| POST | `/api/kd/sample-results` | Gửi kết quả mẫu |
| POST | `/api/kd/cargo-lists/{id}/confirm-stuffing` | Xác nhận đóng hàng |

#### C. Webhook Handlers (PM KD gọi CPNX-MES)

| Event | Endpoint | Trigger |
|-------|----------|---------|
| `PROCESSING_PLAN_CREATED` | `/webhook/kd/processing-plan` | Có KH chế biến mới |
| `CARGO_LIST_CREATED` | `/webhook/kd/cargo-list` | Có lệnh xuất mới |
| `SAMPLE_FEEDBACK_RECEIVED` | `/webhook/kd/sample-feedback` | Khách phản hồi mẫu |

---

## 10. SỔ GHI MẪU MỞ RỘNG (GAP-9)

### 10.1 Phân tích từ Excel hiện tại

Cấu trúc file **NHẬT KÝ MẪU VỤ GIÁM ĐỊNH 2025_2026.xlsx**:

| Cột Excel | Ý nghĩa | DB Field |
|-----------|---------|----------|
| NGÀY | Ngày gửi mẫu | `send_date` |
| KHÁCH HÀNG | Tên KH (NESTLE/PORTUGAL) | `customer_name` |
| HỢP ĐỒNG | Số HĐ (2000048034) | `contract_code` |
| LOẠI HÀNG | Mã hàng (R116CL, R213NE) | `product_code` |
| SỐ LOT | Mã lot (SBD0001) | `lot_code` |
| SỐ LƯỢNG | Khối lượng (21.6T) | `lot_weight_kg` |
| VỊ TRÍ | Vị trí kho (BA1, BB1) | `storage_location_code` |
| LOT CB | Số lot chế biến (1, 2, 3...) | `processing_lot_no` |
| ĐẠT | Đánh dấu đạt | `is_approved` |
| KO ĐẠT | Đánh dấu không đạt | `is_rejected` |
| GỞI MẪU | Khách gửi (NESTLE) | `sent_to` |

**Thống kê mẫu:**
- Tổng: 86 mẫu, Đạt: 64 (74%), Không đạt: 23 (26%)

### 10.2 Database Schema

```sql
-- ═══════════════════════════════════════════════════════════════
-- GAP-9.1: Sổ Ghi Mẫu (Sample Logs)
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE sample_logs (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    code NVARCHAR(40) NOT NULL,           -- 'SBD0001' hoặc 'SL-20260519-001'
    
    -- Link PM KD
    kd_processing_plan_id BIGINT NULL,    -- FK → kd_processing_plans
    contract_id BIGINT NULL,              -- FK → contracts
    contract_code NVARCHAR(40) NULL,
    
    -- Khách hàng
    customer_id INT NULL,                 -- FK → customers
    customer_name NVARCHAR(200) NOT NULL, -- NESTLE/PORTUGAL
    
    -- Sản phẩm
    product_code_id INT NULL,             -- FK → product_codes
    product_code NVARCHAR(20) NOT NULL,   -- R116CL, R213NE
    
    -- Lot thông tin
    lot_code NVARCHAR(50) NULL,           -- SBD0001
    lot_weight_kg DECIMAL(12,2) NULL,     -- 21600 (21.6T)
    storage_location_id INT NULL,         -- FK → storage_locations
    storage_location_code NVARCHAR(30) NULL, -- BA1, BB1
    processing_lot_no INT NULL,           -- 1, 2, 3... (LOT CB)
    
    -- Thông tin mẫu
    sample_weight_g INT DEFAULT 500,
    sample_count INT DEFAULT 1,
    
    -- Trạng thái
    status NVARCHAR(20) NOT NULL DEFAULT 'PENDING',
    -- PENDING → SAMPLING → SENT → WAITING_FEEDBACK → APPROVED/REJECTED
    
    -- Ngày tháng
    request_date DATE NOT NULL DEFAULT CAST(GETUTCDATE() AS DATE),
    send_date DATE NULL,
    feedback_date DATE NULL,
    
    -- Kết quả
    is_approved BIT NULL,
    is_rejected BIT NULL,
    sent_to NVARCHAR(100) NULL,           -- NESTLE, MARUBENI
    
    -- Phản hồi khách
    feedback_note NVARCHAR(MAX) NULL,
    feedback_by NVARCHAR(100) NULL,       -- "Mr. Thieu - SMC KD"
    
    -- Link entities
    sample_request_id BIGINT NULL,        -- FK → sample_requests
    sample_id BIGINT NULL,                -- FK → samples
    
    -- Tiêu chuẩn CL
    quality_specs_json NVARCHAR(MAX) NULL,
    
    -- Kết quả KCS
    kcs_measurements_json NVARCHAR(MAX) NULL,
    kcs_inspector_id INT NULL,            -- FK → employees
    kcs_inspected_at DATETIME2 NULL,
    
    -- Audit
    created_by_employee_id INT NOT NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    updated_at DATETIME2 NULL,
    
    CONSTRAINT UQ_sample_logs_code UNIQUE (tenant_id, code),
    INDEX IX_sample_logs_status (tenant_id, status),
    INDEX IX_sample_logs_customer (customer_name),
    INDEX IX_sample_logs_contract (contract_code),
    INDEX IX_sample_logs_date (request_date)
);

-- View thống kê theo khách hàng
CREATE VIEW v_sample_log_summary AS
SELECT 
    tenant_id,
    customer_name,
    COUNT(*) as total_samples,
    SUM(CASE WHEN is_approved = 1 THEN 1 ELSE 0 END) as approved_count,
    SUM(CASE WHEN is_rejected = 1 THEN 1 ELSE 0 END) as rejected_count,
    SUM(CASE WHEN status = 'WAITING_FEEDBACK' THEN 1 ELSE 0 END) as pending_count,
    CAST(SUM(CASE WHEN is_approved = 1 THEN 1 ELSE 0 END) * 100.0 / 
         NULLIF(COUNT(*), 0) AS DECIMAL(5,2)) as approval_rate
FROM sample_logs
WHERE status NOT IN ('PENDING', 'CANCELLED')
GROUP BY tenant_id, customer_name;
```

### 10.3 Workflow Sổ Ghi Mẫu

```
PENDING ─(KCS lấy mẫu)→ SAMPLING ─(Gửi đi)→ SENT ─(Chờ)→ WAITING_FEEDBACK
                                                              │
                                               ┌──────────────┼──────────────┐
                                               ▼              │              ▼
                                          APPROVED            │          REJECTED
```

### 10.4 UI Components

| Component | Mô tả | Priority |
|-----------|-------|----------|
| DataTable Sổ Ghi Mẫu | Filter theo KH, HĐ, trạng thái | P1 |
| Modal Thêm mẫu | Import từ Processing Plan PM KD | P1 |
| Form KCS | Ghi nhận kết quả kiểm tra | P1 |
| Form Phản hồi | Cập nhật Đạt/Không đạt | P1 |
| Dashboard Thống kê | Chart theo KH, tỷ lệ đạt | P2 |

---

## 11. ĐỐI CHIẾU MẪU VS THÀNH PHẨM (GAP-10)

### 11.1 Mục đích

So sánh kết quả KCS của **mẫu gửi khách** với **thành phẩm thực tế** để:
- Phát hiện chênh lệch trước khi xuất hàng
- Cảnh báo nếu thành phẩm không khớp mẫu đã được khách duyệt
- Tránh tranh chấp chất lượng sau xuất

### 11.2 Database Schema

```sql
-- ═══════════════════════════════════════════════════════════════
-- GAP-10: Đối chiếu Mẫu vs Thành Phẩm
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE sample_product_reconciliations (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    sample_log_id BIGINT NOT NULL,        -- FK → sample_logs
    production_lot_id BIGINT NOT NULL,    -- FK → production_lots
    
    -- Kết quả mẫu
    sample_moisture DECIMAL(5,2) NULL,
    sample_defect DECIMAL(5,2) NULL,
    sample_screen DECIMAL(5,2) NULL,
    sample_density DECIMAL(6,2) NULL,
    
    -- Kết quả thành phẩm
    finished_moisture DECIMAL(5,2) NULL,
    finished_defect DECIMAL(5,2) NULL,
    finished_screen DECIMAL(5,2) NULL,
    finished_density DECIMAL(6,2) NULL,
    
    -- Chênh lệch
    variance_moisture DECIMAL(5,2) NULL,
    variance_defect DECIMAL(5,2) NULL,
    variance_screen DECIMAL(5,2) NULL,
    variance_density DECIMAL(6,2) NULL,
    
    -- Đánh giá
    overall_status NVARCHAR(20) NOT NULL, -- 'MATCH', 'WARNING', 'MISMATCH'
    warning_fields NVARCHAR(200) NULL,    -- CSV: 'moisture,defect'
    
    -- Hành động
    action_taken NVARCHAR(20) NULL,       -- 'NONE', 'RETEST', 'ADJUST', 'HOLD'
    action_note NVARCHAR(500) NULL,
    
    -- Audit
    reconciled_by_employee_id INT NOT NULL,
    reconciled_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    CONSTRAINT UQ_spr_sample_lot UNIQUE (sample_log_id, production_lot_id),
    CONSTRAINT FK_spr_sample FOREIGN KEY (sample_log_id) 
        REFERENCES sample_logs(id),
    CONSTRAINT FK_spr_lot FOREIGN KEY (production_lot_id) 
        REFERENCES production_lots(id),
    INDEX IX_spr_status (overall_status)
);
```

### 11.3 Business Rules

```javascript
// BR-10.1: Ngưỡng cảnh báo chênh lệch
const VARIANCE_THRESHOLDS = {
    moisture: 0.5,    // Chênh > 0.5% → WARNING
    defect: 1.0,      // Chênh > 1.0% → WARNING
    screen: 2.0,      // Chênh > 2.0% → WARNING
    density: 10       // Chênh > 10 g/l → WARNING
};

// BR-10.2: Logic đối chiếu
function reconcileSampleVsProduct(sampleLog, productionLot, finishedQC) {
    const result = {
        warningFields: [],
        overallStatus: 'MATCH'
    };
    
    const sampleMeasures = JSON.parse(sampleLog.kcs_measurements_json);
    const finishedMeasures = finishedQC.measurements_json;
    
    // So sánh từng chỉ tiêu
    for (const [field, threshold] of Object.entries(VARIANCE_THRESHOLDS)) {
        const sampleValue = sampleMeasures[field];
        const finishedValue = finishedMeasures[field];
        
        if (sampleValue != null && finishedValue != null) {
            const variance = Math.abs(finishedValue - sampleValue);
            
            if (variance > threshold) {
                result.warningFields.push(field);
                result.overallStatus = 'WARNING';
            }
        }
    }
    
    // Nếu >2 fields warning → MISMATCH
    if (result.warningFields.length > 2) {
        result.overallStatus = 'MISMATCH';
    }
    
    return result;
}
```

### 11.4 UI Components

| Component | Mô tả | Trigger |
|-----------|-------|---------|
| So sánh Panel | Bảng so sánh Mẫu vs TP | Khi QC final lot đã có mẫu approved |
| Alert Badge | Warning khi có chênh lệch | Realtime |
| Action Buttons | Retest / Adjust / Hold | KCS quyết định |
| Report | Báo cáo reconciliation | Export Excel/PDF |

---

## 12. KẾ HOẠCH TRIỂN KHAI BỔ SUNG

### 12.1 Sprint 5 — Tích hợp PM KD + Sổ Ghi Mẫu

| Task | Mô tả | Est. |
|------|-------|------|
| DB-5.1 | Migration: kd_integration_mappings | 2h |
| DB-5.2 | Migration: kd_processing_plans | 2h |
| DB-5.3 | Migration: kd_webhook_logs | 1h |
| DB-5.4 | Migration: sample_logs | 3h |
| API-5.1 | Webhook handlers (3 events) | 8h |
| API-5.2 | Pull APIs client (5 endpoints) | 6h |
| API-5.3 | Push APIs (3 endpoints) | 4h |
| SVC-5.1 | S_KDIntegration service | 8h |
| SVC-5.2 | S_SampleLog service | 6h |
| UI-5.1 | Sổ Ghi Mẫu DataTable + CRUD | 8h |
| UI-5.2 | Import từ Processing Plan | 4h |
| UI-5.3 | Hiển thị KH chế biến từ PM KD | 4h |
| | **Tổng Sprint 5** | **56h** |

### 12.2 Sprint 6 — Đối chiếu Mẫu vs TP

| Task | Mô tả | Est. |
|------|-------|------|
| DB-6.1 | Migration: sample_product_reconciliations | 2h |
| SVC-6.1 | S_SampleReconciliation service | 6h |
| API-6.1 | Reconciliation endpoints | 4h |
| UI-6.1 | So sánh Panel | 6h |
| UI-6.2 | Alert + Action buttons | 4h |
| UI-6.3 | Report export | 4h |
| | **Tổng Sprint 6** | **26h** |

### 12.3 Timeline tổng hợp

```
TUẦN        1    2    3    4    5    6    7    8
────────────────────────────────────────────────────
Sprint 3    ████████          (PO + Sample Request)
Sprint 4              ████████ (Blend + Quality)
Sprint 5                      ████████ (PM KD + Sổ Ghi Mẫu)
Sprint 6                              ████████ (Đối chiếu)

MILESTONES:
├── Tuần 4: Sprint 3+4 complete
├── Tuần 6: PM KD integration live
├── Tuần 8: Full sample workflow complete
└── Tuần 9: UAT đối chiếu Mẫu vs TP
```

---

## PHỤ LỤC

### A. Mapping PM KD → CPNX-MES

| PM KD Field | CPNX-MES Field | Transform |
|-------------|----------------|-----------|
| `ContractCode` | `contracts.code` | Direct |
| `BuyerCode` | `contracts.buyer_contract_ref` | Direct |
| `CustomerName` | `customers.name` | Lookup/Create |
| `ProductCode` | `product_codes.code` | Direct |
| `FactoryCode` | `tenants.code` | Map: "Simexco Tân Hoà" → "SMC-TH" |
| `Weight` | `target_weight_kg` | × 1000 (T → kg) |
| `ExportMonth` | `export_month` | Direct (MM/YYYY) |

### B. Quality Specs JSON Format

```json
{
  "moisture": { "max": 12.5, "unit": "%" },
  "defect_total": { "max": 6.5, "unit": "%" },
  "defect_breakdown": {
    "NU": { "max": 2, "label": "Hạt nâu" },
    "DEN": { "max": 3, "label": "Hạt đen" }
  },
  "screen": { "min": 85, "unit": "%" },
  "density": { "min": 610, "unit": "g/l" }
}
```

### C. Liên hệ Integration

| Người | Vai trò | Phụ trách |
|-------|---------|-----------|
| Mr. Thieu | PM SMC KD | API specs, feedback khách |
| BA Thanh | CPNX-MES | Integration design |

---

## 13. CÂN XE ENHANCEMENT (GAP-11)

### 13.1 Bối cảnh

Hiện tại `truck_receipts` đã có ở MVP cũ với các trường cơ bản (BSX, gross/tare/net, harvest_event_ids). Tuy nhiên, phiếu Cân Xe thực tế của SMC (mã 3PC10.25/008 — Image 38) yêu cầu thêm:

| Trường trên phiếu | Mô tả | Trạng thái |
|---|---|---|
| Số phiếu (3PC10.25/008) | Số phiếu theo format SMC | ⚠️ Cần generator |
| Tên khách hàng (Chi nhánh Hòa Phú) | Có thể là chi nhánh nội bộ hoặc NCC | ⚠️ Cần FK |
| Tên hàng (Robusta Loại 1, sàng 16, đánh bóng) | **Mã hàng + đặc tả** | ❌ Thiếu link |
| Tên kho (Chi Nhánh Bình Dương) | Kho đích nhập NL | ❌ Thiếu link |
| Kiểu cân (Hàng nhập) | enum: Hàng nhập / Hàng xuất / Nội bộ | ❌ Thiếu |
| Loại bao + Số bao + TL bao | Chi tiết đóng gói NL khi nhập | ❌ Thiếu |
| Trọng lượng thực hàng (sau trừ bì) | gross - tare - (số_bao × tl_bao) | ⚠️ Cần tính lại |
| Số HĐ cân (Sample Form Image 37 — "Số hợp đồng cân") | Link với Contract của PM KD | ❌ Thiếu |
| 4 chữ ký (Lái xe, Thủ kho, Bảo vệ, NV cân) | Audit chữ ký giấy | ❌ Thiếu |

### 13.2 Database Schema bổ sung

```sql
-- ═══════════════════════════════════════════════════════════════
-- GAP-11.1: Mở rộng truck_receipts theo phiếu thực tế SMC
-- ═══════════════════════════════════════════════════════════════

ALTER TABLE truck_receipts ADD
    -- Liên kết Mã hàng + Kho
    product_code_id INT NULL,                 -- FK → product_codes (mã hàng NL)
    product_description NVARCHAR(200) NULL,   -- 'Robusta Loại 1, sàng 16, đánh bóng'
    storage_location_id INT NULL,             -- FK → storage_locations (kho nhập)
    storage_location_name NVARCHAR(200) NULL, -- 'Chi Nhánh Bình Dương'
    
    -- Loại phiếu
    weighing_type NVARCHAR(20) NOT NULL DEFAULT 'INBOUND',
    -- INBOUND (hàng nhập) / OUTBOUND (hàng xuất) / INTERNAL (nội bộ)
    
    -- Khách hàng (có thể là chi nhánh nội bộ hoặc NCC)
    counterparty_type NVARCHAR(20) NULL,      -- 'SUPPLIER', 'BRANCH', 'CUSTOMER'
    counterparty_id INT NULL,
    counterparty_name NVARCHAR(200) NULL,     -- 'Chi nhánh Hòa Phú'
    
    -- Bao bì chi tiết
    bag_type NVARCHAR(20) NULL,               -- 'BBB1.0', 'PPA60', 'JBA70'
    bag_count INT NULL,                       -- 32
    bag_unit_weight_g DECIMAL(10,2) NULL,     -- 2500.00 (g/bao)
    actual_goods_weight_kg DECIMAL(14,2) NULL,-- 33330 (sau trừ bì chi tiết)
    
    -- HĐ + thời gian
    weighing_contract_no NVARCHAR(40) NULL,   -- 'Số HĐ cân' từ PM KD
    contract_id BIGINT NULL,                  -- FK → kd_contracts
    gate_in_at DATETIME2 NULL,                -- 02/10/2025 14:11
    gate_out_at DATETIME2 NULL,               -- 02/10/2025 15:02
    
    -- 4 chữ ký
    driver_name NVARCHAR(100) NULL,
    warehouse_keeper_employee_id INT NULL,    -- Thủ kho
    security_employee_id INT NULL,            -- Bảo vệ
    weighbridge_operator_employee_id INT NULL,-- NV cân xe
    
    -- Printout
    printed_no NVARCHAR(40) NULL,             -- '3PC10.25/008'
    printed_at DATETIME2 NULL;

CREATE INDEX IX_truck_receipts_product ON truck_receipts(product_code_id);
CREATE INDEX IX_truck_receipts_storage ON truck_receipts(storage_location_id);
CREATE INDEX IX_truck_receipts_contract ON truck_receipts(contract_id);
```

### 13.3 In phiếu (Print Template)

| Vùng phiếu | Trường DB |
|---|---|
| Header (Logo + Tên cty) | Constant |
| Số phiếu (3PC10.25/008) | `printed_no` |
| Số xe | `vehicle_plate` |
| Tên khách hàng | `counterparty_name` |
| Tên hàng | `product_description` |
| Trọng lượng xe + hàng / xe / hàng | `gross_kg` / `tare_kg` / `net_kg` |
| Trọng lượng bao bì + bảng chi tiết | `bag_type`, `bag_count`, `bag_unit_weight_g` |
| Trọng lượng thực hàng | `actual_goods_weight_kg` |
| Ngày giờ vào/ra cân | `gate_in_at` / `gate_out_at` |
| Kiểu cân | `weighing_type` |
| Tên kho | `storage_location_name` |
| Ngày in phiếu | `printed_at` |
| 4 ký tên | Tên 4 employees |

---

## 14. KCS NGUYÊN LIỆU ENHANCEMENT (GAP-12)

### 14.1 Bối cảnh

Phiếu KCS Hàng Nhập thực tế (mã 3KT05.26/229 — Image 39) có 14 chỉ tiêu chi tiết, đơn vị giám định, số phiếu lưu mẫu mà schema `qc_inspections` chưa cover.

### 14.2 Database Schema bổ sung

```sql
-- ═══════════════════════════════════════════════════════════════
-- GAP-12.1: Bảng KCS Nguyên Liệu chuyên biệt
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE raw_material_inspections (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    code NVARCHAR(40) NOT NULL,               -- '3KT05.26/229'
    
    -- Link nguồn gốc
    truck_receipt_id BIGINT NOT NULL,         -- FK → truck_receipts
    qc_inspection_id BIGINT NULL,             -- FK → qc_inspections (parent generic)
    
    -- Thông tin chung
    inspection_date DATE NOT NULL,
    customer_name NVARCHAR(200) NULL,         -- 'CÔNG TY TNHH CÀ PHÊ PHÚC NGHI'
    vehicle_plate NVARCHAR(20) NULL,          -- '49H 01468'
    product_code_id INT NULL,                 -- FK → product_codes
    product_description NVARCHAR(200) NULL,   -- 'RXOST - Cà phê nhân xô'
    description_note NVARCHAR(200) NULL,      -- 'PHÁT'
    total_weight_kg DECIMAL(14,2) NOT NULL,   -- 43490
    
    -- Đơn vị giám định
    inspection_unit_type NVARCHAR(20) NOT NULL DEFAULT 'SELF',
    -- SELF (Tự kiểm) / CAFECONTROL / SGS / CARGOMAR / CUSTOM
    inspection_unit_name NVARCHAR(100) NULL,
    sample_storage_no NVARCHAR(40) NULL,      -- '19HN' (Số phiếu lưu mẫu)
    
    -- Vị trí + Loại bao
    storage_position NVARCHAR(50) NULL,       -- 'NM1'
    bag_specification NVARCHAR(100) NULL,     -- '504 PPA60 * 120.00 Gram'
    
    -- 14 chỉ tiêu (mỗi cột là 1 phép đo)
    moisture_percent DECIMAL(5,2) NULL,       -- Độ ẩm: 15.20
    impurity_percent DECIMAL(5,2) NULL,       -- Tạp chất: 1.17
    black_broken_percent DECIMAL(5,2) NULL,   -- Đen vỡ: 4.00
    brown_percent DECIMAL(5,2) NULL,          -- Nâu: 5.00
    burnt_percent DECIMAL(5,2) NULL,          -- Cháy: 0.40
    moldy_percent DECIMAL(5,2) NULL,          -- Mốc: 0.20
    other_type_percent DECIMAL(5,2) NULL,     -- Khác loại: 0.50
    sterile_percent DECIMAL(5,2) NULL,        -- Quả bi: 0.00
    tln1_percent DECIMAL(5,2) NULL,           -- TLN1: 13.00 (Tỷ lệ nhân 1)
    tln2_percent DECIMAL(5,2) NULL,           -- TLN2: 23.10 (Tỷ lệ nhân 2)
    
    -- Cỡ hạt trên sàng (JSON hoặc cột riêng)
    screen_breakdown_json NVARCHAR(500) NULL, -- '{"S18":59,"S16":85,"S13":90,"S12":98}'
    screen_18 DECIMAL(5,2) NULL,
    screen_16 DECIMAL(5,2) NULL,
    screen_13 DECIMAL(5,2) NULL,
    screen_12 DECIMAL(5,2) NULL,
    
    -- Chất lượng khác (free text)
    quality_other_note NVARCHAR(500) NULL,
    general_note NVARCHAR(500) NULL,
    
    -- Kết luận
    inspection_status NVARCHAR(20) NOT NULL DEFAULT 'DRAFT',
    -- DRAFT / PASS / CONDITIONAL_PASS / REJECT
    decision_note NVARCHAR(500) NULL,
    
    -- 3 chữ ký
    supervisor_employee_id INT NULL,          -- Giám sát
    kcs1_employee_id INT NULL,
    kcs2_employee_id INT NULL,                -- 'Trịnh Văn Bằng'
    
    -- Audit
    created_by INT NOT NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    updated_at DATETIME2 NULL,
    updated_by INT NULL,
    
    CONSTRAINT UQ_rmi_code UNIQUE (tenant_id, code),
    CONSTRAINT FK_rmi_truck FOREIGN KEY (truck_receipt_id) 
        REFERENCES truck_receipts(id),
    INDEX IX_rmi_truck (truck_receipt_id),
    INDEX IX_rmi_date (tenant_id, inspection_date)
);
```

### 14.3 Form 3 Tab (theo PM KCS hiện tại — Image 37)

```
┌──────────────────────────────────────────────────────────────────┐
│ THÊM PHIẾU KIỂM TRA CHẤT LƯỢNG (KCS)                            │
├──────────────────────────────────────────────────────────────────┤
│ Tab 1: Thông số hàng hóa CAFE   (cho cà phê)                    │
│ Tab 2: Thông số hàng hóa TIÊU   (cho hồ tiêu)                   │
│ Tab 3: Thông tin CÂN XE         (link với truck_receipts)       │
└──────────────────────────────────────────────────────────────────┘
```

**Tab 1 (Cafe):** Độ ẩm, W thực tế, Tạp chất, Đen vỡ, Cháy, Sàng 18/16/13/12, TLN1, TLN2, Hạt xốp, Quả bi, Mốc, Nâu, Khác loại, Chất lượng khác, Đơn vị giám định, Ghi chú.

**Tab 3 (Cân xe):** Hiển thị thông tin từ `truck_receipts` đã liên kết — số phiếu, BSX, ngày giờ, trọng lượng, mã hàng, kho.

---

## 15. MASTER DATA SYNC KH/HỢP ĐỒNG TỪ PM KD (GAP-13)

### 15.1 Vấn đề v1.1

Trong v1.1, `sample_logs` đang lưu `customer_name` (NVARCHAR(200)) và `contract_code` (NVARCHAR(40)) dưới dạng **text rời**, không có FK về master data. Hệ quả:
- Sai chính tả khi nhập tay
- Không tự động load specs theo HĐ
- Không group/report theo KH chính xác

### 15.2 Database Schema bổ sung

```sql
-- ═══════════════════════════════════════════════════════════════
-- GAP-13.1: Master Customer sync từ PM KD
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE kd_customers (
    id INT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    kd_id NVARCHAR(50) NOT NULL,              -- ID từ PM KD
    code NVARCHAR(40) NOT NULL,               -- 'NESTRADE', 'MARUBENI', 'EFICO'
    name NVARCHAR(200) NOT NULL,
    short_name NVARCHAR(50) NULL,
    country NVARCHAR(100) NULL,               -- 'PORTUGAL', 'JAPAN'
    region NVARCHAR(50) NULL,                 -- 'EU', 'ASIA'
    
    -- Contact
    contact_person NVARCHAR(100) NULL,
    contact_email NVARCHAR(200) NULL,
    contact_phone NVARCHAR(30) NULL,
    
    -- Tax
    tax_code NVARCHAR(30) NULL,
    address NVARCHAR(500) NULL,
    
    -- Sync
    is_active BIT NOT NULL DEFAULT 1,
    last_synced_at DATETIME2 NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    updated_at DATETIME2 NULL,
    
    CONSTRAINT UQ_kd_customers_kd_id UNIQUE (tenant_id, kd_id),
    CONSTRAINT UQ_kd_customers_code UNIQUE (tenant_id, code),
    INDEX IX_kd_customers_active (tenant_id, is_active)
);

-- ═══════════════════════════════════════════════════════════════
-- GAP-13.2: Master Contracts sync từ PM KD
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE kd_contracts (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    tenant_id INT NOT NULL,
    kd_id NVARCHAR(50) NOT NULL,
    
    -- Mã HĐ
    contract_code NVARCHAR(40) NOT NULL,      -- '2000048034'
    buyer_contract_ref NVARCHAR(40) NULL,     -- Mã HĐ phía khách
    contract_type NVARCHAR(20) NULL,          -- 'FOB', 'CIF', 'EXW'
    
    -- Đối tác
    customer_id INT NOT NULL,                 -- FK → kd_customers
    
    -- SP + Số lượng
    product_code_id INT NULL,                 -- FK → product_codes
    product_code NVARCHAR(20) NULL,           -- 'R116CL', 'R213NE'
    total_quantity_kg DECIMAL(16,2) NULL,
    delivered_quantity_kg DECIMAL(16,2) DEFAULT 0,
    
    -- Thời gian
    contract_date DATE NULL,
    delivery_from_date DATE NULL,
    delivery_to_date DATE NULL,
    export_month NVARCHAR(10) NULL,           -- '02/2026'
    
    -- Giá
    unit_price_usd DECIMAL(12,4) NULL,
    
    -- Yêu cầu mẫu
    requires_sample_approval BIT DEFAULT 0,   -- Cần mẫu duyệt trước xuất?
    sample_lot_count INT NULL,                -- Mỗi lô cần lấy bao nhiêu mẫu
    
    -- Status
    status NVARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    -- DRAFT / ACTIVE / COMPLETED / CANCELLED
    
    -- Sync
    last_synced_at DATETIME2 NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    CONSTRAINT UQ_kd_contracts_kd_id UNIQUE (tenant_id, kd_id),
    CONSTRAINT UQ_kd_contracts_code UNIQUE (tenant_id, contract_code),
    CONSTRAINT FK_kd_contracts_customer FOREIGN KEY (customer_id) 
        REFERENCES kd_customers(id),
    INDEX IX_kd_contracts_status (tenant_id, status),
    INDEX IX_kd_contracts_customer (customer_id)
);

-- ═══════════════════════════════════════════════════════════════
-- GAP-13.3: Cập nhật sample_logs với FK chuẩn
-- ═══════════════════════════════════════════════════════════════

ALTER TABLE sample_logs ADD
    kd_customer_id INT NULL,                  -- FK → kd_customers
    kd_contract_id BIGINT NULL;               -- FK → kd_contracts

ALTER TABLE sample_logs ADD CONSTRAINT FK_sample_logs_kd_customer 
    FOREIGN KEY (kd_customer_id) REFERENCES kd_customers(id);
ALTER TABLE sample_logs ADD CONSTRAINT FK_sample_logs_kd_contract 
    FOREIGN KEY (kd_contract_id) REFERENCES kd_contracts(id);

CREATE INDEX IX_sample_logs_kd_customer ON sample_logs(kd_customer_id);
CREATE INDEX IX_sample_logs_kd_contract ON sample_logs(kd_contract_id);
```

### 15.3 Sync API

| Method | Endpoint PM KD | Trigger | Frequency |
|---|---|---|---|
| GET | `/api/kd/customers?updated_after=...` | Manual + Webhook `CUSTOMER_UPDATED` | Daily + on-demand |
| GET | `/api/kd/contracts?status=ACTIVE` | Manual + Webhook `CONTRACT_CREATED/UPDATED` | Daily + on-demand |
| GET | `/api/kd/contracts/{id}/quality-specs` | Khi load form Sample Log | On-demand |

---

## 16. QUALITY SPECS THEO HỢP ĐỒNG (GAP-14)

### 16.1 Lý do

File NHẬT KÝ MẪU VỤ GIÁM ĐỊNH 2025_2026 cho thấy 1 HĐ có specs riêng (thường khắt khe hơn template SKU chung). Schema `quality_spec_templates` chỉ theo SKU code (R2NE, 16CL) chưa đủ.

### 16.2 Database Schema bổ sung

```sql
-- ═══════════════════════════════════════════════════════════════
-- GAP-14.1: Specs theo Hợp Đồng (override template SKU)
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE kd_contract_quality_specs (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    kd_contract_id BIGINT NOT NULL,
    
    -- Specs (chuẩn EU/Nestle/UCC)
    spec_json NVARCHAR(MAX) NOT NULL,
    /*
    {
        "moisture": { "max": 12.5, "unit": "%" },
        "defect_total": { "max": 6.5, "unit": "%" },
        "NU": { "max": 2, "label": "Hạt nâu" },
        "DEN": { "max": 3, "label": "Hạt đen" },
        "SCREEN": { "S18": 5, "S16": 85, "S13": 90, "S12": 98 },
        "DENSITY": { "min": 610, "unit": "g/l" },
        "FOREIGN_MATTER": { "max": 0.1 }
    }
    */
    
    -- Tham chiếu template gốc (nếu có)
    base_template_id INT NULL,                -- FK → quality_spec_templates
    
    -- Override flag
    is_override BIT NOT NULL DEFAULT 0,       -- 1 = chặt hơn template
    override_note NVARCHAR(500) NULL,         -- 'Khách yêu cầu Mốc < 0.1%'
    
    -- Effective
    effective_from DATE NULL,
    effective_to DATE NULL,
    
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    CONSTRAINT FK_cqs_contract FOREIGN KEY (kd_contract_id) 
        REFERENCES kd_contracts(id),
    CONSTRAINT FK_cqs_template FOREIGN KEY (base_template_id) 
        REFERENCES quality_spec_templates(id),
    INDEX IX_cqs_contract (kd_contract_id)
);
```

### 16.3 Business Rule

```javascript
// BR-14.1: Resolve quality specs cho 1 sample
function resolveQualitySpecs(sampleLog) {
    // Ưu tiên 1: Specs theo HĐ (nếu có)
    if (sampleLog.kd_contract_id) {
        const contractSpec = await getContractSpec(sampleLog.kd_contract_id);
        if (contractSpec) return contractSpec.spec_json;
    }
    
    // Ưu tiên 2: Template theo SKU
    const skuTemplate = await getSkuTemplate(sampleLog.product_code);
    if (skuTemplate) return skuTemplate.specs_json;
    
    // Fallback: spec default
    return DEFAULT_SPECS;
}
```

---

## 17. NHẬT KÝ SẢN XUẤT TỔNG HỢP (GAP-15)

### 17.1 Yêu cầu khách hàng (19/05/2026)

> "SMC NM BD đã đồng ý việc đưa chức năng ghi nhận kết quả KCS vào bên trong Nhật Ký Sản Xuất. Như vậy, cũng đưa Kết quả cân xe vào Nhật Ký Sản Xuất."

Workflow tổng thể 1 màn hình:

```
┌─────────────────────────────────────────────────────────────────────────┐
│         NHẬT KÝ SẢN XUẤT TỔNG HỢP — NGÀY 19/05/2026                    │
├─────────────────────────────────────────────────────────────────────────┤
│  ① CÂN XE        ─►  ② KCS NL    ─►  ③ NHẬP KHO NL                    │
│     (Image 38)        (Image 39)        (storage_locations)             │
│                                                                          │
│  ④ LỊCH CHẾ BIẾN ─►  ⑤ LỊCH GỬI MẪU ─►  ⑥ PHẢN HỒI KH                 │
│     (PO theo 2 DC)    (sample_logs)      (kd_webhook)                   │
│                                                                          │
│  ⑦ CHẾ BIẾN     ─►  ⑧ KCS THÀNH PHẨM ─►  ⑨ ĐỐI CHIẾU MẪU vs TP        │
│     (process_runs)   (qc_inspections)     (sample_product_reconcil.)    │
└─────────────────────────────────────────────────────────────────────────┘
```

### 17.2 View Database (tổng hợp 9 bước)

```sql
-- ═══════════════════════════════════════════════════════════════
-- GAP-15.1: View tổng hợp 1 ngày sản xuất
-- ═══════════════════════════════════════════════════════════════

CREATE VIEW v_daily_production_journal AS
SELECT 
    CAST(tr.gate_in_at AS DATE) AS production_date,
    tr.tenant_id,
    
    -- ① Cân xe
    tr.id AS truck_receipt_id,
    tr.printed_no AS weighing_no,
    tr.vehicle_plate,
    tr.net_kg,
    tr.product_description,
    
    -- ② KCS NL
    rmi.id AS raw_material_inspection_id,
    rmi.code AS kcs_no,
    rmi.inspection_status AS kcs_status,
    rmi.moisture_percent,
    rmi.black_broken_percent,
    
    -- ③ Nhập kho
    tr.storage_location_name,
    
    -- ④ Lịch chế biến (nếu lot này đã được đưa vào PO)
    po.code AS production_order_code,
    po.status AS po_status,
    
    -- ⑤ Lịch gửi mẫu
    sl.code AS sample_log_code,
    sl.status AS sample_status,
    
    -- ⑥ Phản hồi KH
    sl.feedback_date,
    sl.is_approved,
    
    -- ⑦ Chế biến (process_runs latest)
    pr.id AS latest_process_run_id,
    pr.status AS process_status,
    
    -- ⑧ KCS thành phẩm
    fqi.id AS finished_qc_id,
    
    -- ⑨ Đối chiếu
    spr.overall_status AS reconciliation_status
FROM truck_receipts tr
LEFT JOIN raw_material_inspections rmi ON rmi.truck_receipt_id = tr.id
LEFT JOIN production_lots pl ON pl.truck_receipt_id = tr.id
LEFT JOIN process_runs pr ON pr.lot_id = pl.id
LEFT JOIN production_order_items poi ON poi.id = pr.production_order_item_id
LEFT JOIN production_orders po ON po.id = poi.production_order_id
LEFT JOIN sample_logs sl ON sl.lot_code = pl.lot_code
LEFT JOIN qc_inspections fqi ON fqi.lot_id = pl.id AND fqi.inspection_type = 'FINISHED'
LEFT JOIN sample_product_reconciliations spr ON spr.sample_log_id = sl.id;
```

### 17.3 UI Component

| Component | Mô tả |
|---|---|
| Timeline 9 bước | Mỗi ngày 1 timeline, click bước nào mở detail bước đó |
| Filter | Theo ngày / dây chuyền / mã hàng / KH |
| Kanban status | Mỗi bước có badge: ✅ DONE, ⏳ IN_PROGRESS, ⚠️ WARNING, ❌ FAILED |
| Drill-down | Click 1 dòng → mở modal đầy đủ thông tin 9 bước |
| Export | Xuất Excel báo cáo ngày |

---

## 18. KẾ HOẠCH TRIỂN KHAI BỔ SUNG (v1.2)

### 18.1 Sprint 7 — Cân Xe + KCS NL Enhancement (GAP-11, GAP-12)

| Task | Mô tả | Est. |
|---|---|---|
| DB-7.1 | Migration: ALTER truck_receipts (15 cột mới) | 3h |
| DB-7.2 | Migration: raw_material_inspections | 4h |
| SVC-7.1 | S_TruckReceipt (cập nhật với product_code, storage, contract) | 6h |
| SVC-7.2 | S_RawMaterialInspection (CRUD + 14 chỉ tiêu) | 8h |
| API-7.1 | Endpoints Cân Xe + KCS NL | 4h |
| UI-7.1 | Form Cân Xe + Print Template (Image 38) | 8h |
| UI-7.2 | Form KCS NL 3 tab (Image 37) + Print Template (Image 39) | 12h |
| | **Tổng Sprint 7** | **45h** |

### 18.2 Sprint 8 — Master Data Sync + Quality Specs (GAP-13, GAP-14)

| Task | Mô tả | Est. |
|---|---|---|
| DB-8.1 | Migration: kd_customers, kd_contracts, kd_contract_quality_specs | 4h |
| DB-8.2 | Migration: ALTER sample_logs (thêm FK kd_customer_id, kd_contract_id) | 1h |
| SVC-8.1 | S_KDCustomer + sync logic | 6h |
| SVC-8.2 | S_KDContract + sync logic + quality specs resolution | 8h |
| API-8.1 | Sync endpoints (3 GET PM KD) + scheduled job | 6h |
| API-8.2 | Webhook handler CUSTOMER_UPDATED, CONTRACT_UPDATED | 4h |
| UI-8.1 | Master KH + HĐ DataTable (read-only, sync indicator) | 6h |
| UI-8.2 | Cập nhật Sample Log form: dropdown KH/HĐ từ master + auto-load specs | 4h |
| | **Tổng Sprint 8** | **39h** |

### 18.3 Sprint 9 — Nhật Ký SX Tổng Hợp (GAP-15)

| Task | Mô tả | Est. |
|---|---|---|
| DB-9.1 | View v_daily_production_journal | 3h |
| SVC-9.1 | S_DailyProductionJournal (query view + aggregate) | 6h |
| API-9.1 | Endpoint GetDailyJournal + Export | 4h |
| UI-9.1 | Timeline 9 bước với Kanban status | 12h |
| UI-9.2 | Modal drill-down chi tiết | 6h |
| UI-9.3 | Export Excel báo cáo ngày | 4h |
| | **Tổng Sprint 9** | **35h** |

### 18.4 Timeline điều chỉnh

```
TUẦN          1  2  3  4  5  6  7  8  9 10 11 12 13 14
──────────────────────────────────────────────────────────
Sprint 3      ███████                                   (PO + Sample Request)
Sprint 4            ███████                             (Blend + Quality)
Sprint 5                  ███████                       (PM KD basic + Sổ Mẫu)
Sprint 6                        ███████                 (Đối chiếu)
Sprint 7  NEW                         ███████           (Cân Xe + KCS NL)
Sprint 8  NEW                               ███████     (Master KH/HĐ)
Sprint 9  NEW                                     ██████ (Nhật Ký SX Tổng Hợp)

MILESTONES:
├── Tuần 4:  Sprint 3+4 complete (PO + Quality)
├── Tuần 6:  PM KD integration basic
├── Tuần 8:  Sample workflow complete
├── Tuần 10: Cân Xe + KCS NL theo phiếu thực tế
├── Tuần 12: Master KH/HĐ sync từ PM KD
└── Tuần 14: Nhật Ký SX Tổng Hợp (1 màn hình end-to-end)
```

---

## 19. MA TRẬN PHÂN CÔNG (theo yêu cầu KH "thực hiện theo bảng phân công 1-2-3-4")

| Phân công | Bộ phận | Nhiệm vụ chính | Tham chiếu sprint |
|---|---|---|---|
| **1. Cân Xe** | Bảo vệ + NV Cân | Ghi nhận BSX, cân vào/ra, in phiếu cân | Sprint 7 — GAP-11 |
| **2. Kiểm tra Nguyên Liệu** | KCS1 + KCS2 + Giám sát | Lấy mẫu, đo 14 chỉ tiêu, kết luận PASS/REJECT | Sprint 7 — GAP-12 |
| **3. Nhập Kho NL** | Thủ kho | Định vị vị trí kho, ghi nhận NHẬP KHO | Sprint 7 — `storage_locations` |
| **4. Lập Lịch Chế Biến** | QL Sản xuất | Tạo PO theo 2 dây chuyền NM1/NM2 | Sprint 3 — `production_orders` |

→ Module **Phân công Trách nhiệm** (`responsibility_assignments`) cần được implement ở Sprint 7 để mapping 4 vai trò này với từng bước workflow.

---

## 20. RỦI RO MỚI & MITIGATION

| Risk | Impact | Probability | Mitigation |
|---|---|---|---|
| PM KCS hiện tại của SMC đang có data lịch sử | High | High | Migration script + import lịch sử trước go-live |
| User SMC đã quen với PM KCS cũ | High | High | Mirror UX 3-tab Form trên CPNX-MES + training |
| Sync KH/HĐ PM KD không realtime | Medium | Medium | Webhook + scheduled job 4h/lần làm fallback |
| Phiếu cân giấy in song song với hệ thống | Medium | High | Cho phép in từ CPNX-MES bằng template đồng nhất với form giấy hiện tại |
| Nhật Ký SX Tổng Hợp quá tải UI | Medium | Medium | Lazy load + pagination + filter mặc định "Hôm nay" |

---

## 21. TÓM TẮT THAY ĐỔI v1.2 so với v1.1

| Hạng mục | v1.1 | v1.2 |
|---|---|---|
| Số GAP | 10 | **15** (thêm GAP-11→15) |
| Số Sprint | 6 (Sprint 1-6) | **9** (Sprint 1-9) |
| Tổng giờ ước tính | ~110h | **~229h** (thêm 119h cho 3 sprint mới) |
| Timeline | 8 tuần | **14 tuần** |
| Schema bổ sung | 5 bảng | **5 bảng cũ + 4 bảng mới** (raw_material_inspections, kd_customers, kd_contracts, kd_contract_quality_specs) + 1 view + ALTER truck_receipts |
| Coverage yêu cầu KH | 80% | **100%** (đã cover toàn bộ 4 yêu cầu mới 19/05) |

---

*— Cập nhật v1.2 — 19/05/2026 — BA Bùi Tiến Thanh —*
