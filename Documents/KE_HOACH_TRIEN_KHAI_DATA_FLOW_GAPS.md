# KẾ HOẠCH TRIỂN KHAI — BỔ SUNG DATA FLOW GAPS

**Dự án:** CPNX-MES — Số hóa Nhà máy Chế biến Cà phê Nhân Xanh  
**Phiên bản:** 1.0  
**Ngày tạo:** 19/05/2026  
**Dựa trên:** BA_DANH_GIA_DATA_FLOW_MES.md (đánh giá 8.1/10)  
**Người tạo:** System Architect  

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
