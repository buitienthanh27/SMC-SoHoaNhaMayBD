# UI DESIGN SPECIFICATION
## CPNX-MES — MVP 2 Tháng (08 Tuần)
### Số hóa nhà máy chế biến cà phê nhân xanh

| Mục | Nội dung |
|-----|----------|
| **Dự án** | CPNX-MES v0.1 |
| **Khách hàng** | SMC — Công ty TNHH MTV XNK 2-9 Đắk Lắk (Simexco Group) |
| **Ngày tạo** | 12/05/2026 |
| **Dựa trên** | Báo cáo BA 08/05/2026 + Simexco Design System |
| **Mục đích** | Spec đưa vào OpenDesign để thiết kế UI chi tiết |
| **Design Reference** | `Web_SimexcoEBussiness/.claude/rules/ux-design-system.md` |

---

## 1. DESIGN SYSTEM

> **Áp dụng Simexco Design System** với tone màu Navy Blue chủ đạo, giữ consistency với các sản phẩm digital khác của Simexco.

### 1.1 Color Palette

#### Primary Colors (Navy Blue — Simexco Brand)
```scss
$brand-50:  #eaf1fb;   // Selected row bg, active sidebar bg, icon container bg
$brand-100: #d1dff5;   // Border active, tint surfaces
$brand-200: #a3bfeb;   // Badge background light
$brand-500: #1454a3;   // PRIMARY — CTA buttons, links, active nav, focus rings
$brand-600: #10448a;   // Hover state
$brand-700: #0c3470;   // Pressed state
```

#### Dark Chrome (Topbar, Footer, Sidebar accent)
```scss
$topbar:    #0e1b2c;   // Utility bar, footer, portal sidebar accent
$navy-700:  #082040;   // Dark variant
$navy-900:  #051525;   // Footer background
```

#### Coffee Tones (product/lot/batch cards — tạo feel ngành cà phê)
```scss
$coffee-50:  #faf5ef;  // Card background nhẹ
$coffee-100: #efe1cc;  // Border
$coffee-300: #c9a374;  // Accent text
$coffee-500: #8b5e34;  // Card top-border (lot cards)
$coffee-700: #5c3d1f;  // Dark text
```

#### Functional / Status (4 semantic accents only)
```scss
$accent-green: #138a4a;  // Success, Đạt, confirmation, positive metrics
$accent-gold:  #be9c79;  // Warning, Chờ xử lý, pending status, premium indicators
$accent-red:   #db2222;  // Danger, Không đạt, CCP fail, destructive actions
$teal:         #0d9488;  // Info, Vườn/FMS data (secondary)
```

#### Neutral (Ink scale — text, borders, backgrounds)
```scss
$ink-50:  #f7f7f8;  // Page alt bg, table header bg, zebra rows
$ink-100: #f1f5f9;  // Card background subtle
$ink-200: #e2e8f0;  // Border default
$ink-300: #cbd5e1;  // Border hover
$ink-400: #9ca3af;  // Placeholders, captions, timestamps, disabled text (CHỈ non-essential)
$ink-500: #6b7280;  // Descriptions, labels, breadcrumbs
$ink-600: #4b5563;  // Body text (minimum cho WCAG AA)
$ink-700: #334155;  // Heading text secondary
$ink-900: #0a0101;  // Headings, primary body text
```

### Color Rules (BẮT BUỘC)
- **KHÔNG hardcode hex** — luôn dùng token (`bg-brand-500`, `text-ink-900`)
- **4 semantic accents only** — brand (primary), green (success), gold (warning), red (danger). KHÔNG thêm accent mới
- **Text hierarchy 3 cấp** — `ink-900` headings → `ink-600` body → `ink-400` muted. Không skip level
- **Tint surfaces** — `brand-50` cho selected/active states, `ink-50` cho neutral alt surfaces
- **WCAG AA contrast** — 4.5:1 text, 3:1 UI elements. `ink-400` on white = 2.9:1 → CHỈ dùng cho non-essential
- **Không dựa vào màu sắc duy nhất** để truyền đạt status — luôn kèm icon hoặc text label

### 1.2 Typography

#### Font Families
```css
--font-display: 'Montserrat', system-ui, -apple-system, sans-serif;  /* H1/H2, hero */
--font-sans: 'Montserrat', system-ui, -apple-system, sans-serif;     /* Body, UI */
--font-mono: 'JetBrains Mono', 'SFMono-Regular', ui-monospace, monospace; /* Numbers, codes */
```

#### Type Scale (Simexco Standard)
| Element | Font | Size | Weight | Tracking | Usage |
|---------|------|------|--------|----------|-------|
| Hero H1 | `font-display` | `clamp(28px, 3.4vw, 38px)` | 700 | -0.015em | Landing hero, page hero banners |
| Page H1 | `font-display` | `clamp(22px, 2.6vw, 28px)` | 700 | -0.015em | Portal page title |
| Section H2 | `font-display` | 20-22px | 600 | -0.015em | Section headings, card group titles |
| Card H3 | `font-sans` | 15-16px | 600 | normal | Card titles, modal headings |
| Body | `font-sans` | 14-15px | 400 | normal | Paragraphs, descriptions, table cells |
| Eyebrow | `font-sans` | 11px | 700 | 0.18em | Section kickers, metric labels, form labels |
| Caption | `font-sans` | 12-13px | 400 | normal | Timestamps, breadcrumbs, helper text |
| Numbers | `font-mono` / `.tnum` | inherit | inherit | normal | Prices, KPIs, quantities |

#### Typography Rules (BẮT BUỘC)
- **1 H1 per page** — không skip heading level (H1 → H3 là sai)
- **Responsive heading** — dùng `clamp()` cho H1/H2, KHÔNG dùng font-size breakpoints
- **Eyebrow pattern** — 11px, uppercase, 0.18em tracking, brand color. Class `.eyebrow`
- **`.tnum` bắt buộc** trên mọi số/giá/metric để đảm bảo tabular alignment
- **Số liệu, mã**: Dùng `font-family: var(--font-mono)` + `font-variant-numeric: tabular-nums`

### 1.3 Spacing System
```scss
$space-1: 4px;
$space-2: 8px;
$space-3: 12px;
$space-4: 16px;
$space-5: 20px;
$space-6: 24px;
$space-7: 28px;
$space-8: 32px;
```

### 1.4 Border Radius
```scss
$radius-sm: 4px;   // Button, chip
$radius-md: 6px;   // Input, small card
$radius-lg: 8px;   // Alert, timeline node
$radius-xl: 12px;  // Card, modal
$radius-2xl: 14px; // Hero banner
$radius-full: 999px; // Pill badge, avatar
```

### 1.5 Shadows
```scss
$shadow-card: 0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1);
$shadow-card-hover: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
$shadow-topbar: 0 10px 40px -10px rgba(0, 0, 0, 0.12);
```

---

## 2. CORE COMPONENTS

### 2.1 Layout Structure

```
┌─────────────────────────────────────────────────────────────────┐
│ TOPBAR (fixed, floating glass, height: 64px desktop, 56px mobile)│
├──────────┬──────────────────────────────────────────────────────┤
│ SIDEBAR  │                    CONTENT                           │
│ (260px)  │ - page-header (title + actions)                      │
│          │ - kpi-grid (stats cards)                             │
│          │ - card-d (data cards)                                │
│ Sticky   │ - tables, forms, timeline...                         │
│ scroll   │                                                      │
└──────────┴──────────────────────────────────────────────────────┘
│                         FOOTER                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Topbar (Simexco Dark Chrome)
- **Height**: 64px desktop, 56px tablet, 48px mobile
- **Position**: Fixed top
- **Background**: `$topbar` (#0e1b2c) — dark chrome style
- **Elements**:
  - Logo + Brand name "SMC" / "CPNX-MES" (click → Dashboard)
  - Search box (center, hidden mobile) — light input on dark bg
  - Status indicators (Trạng thái nhà máy, Mùa vụ)
  - Actions (Bell notification với badge, Settings)
  - User profile (avatar + name + role, light text on dark)

### 2.3 Sidebar
- **Width**: 260px desktop, hidden mobile (hamburger toggle)
- **Background**: #ffffff
- **Border-right**: 1px solid $ink-100
- **Sections**: Grouped by domain với section-title (eyebrow style, ink-400)
- **Nav Item States** (Simexco pattern):
  - Default: color $ink-700
  - Hover: bg $brand-50, color $brand-600
  - Active: bg rgba(20,84,163,0.08), color $brand-700, left-border 4px $brand-500
- **On mobile (<lg)**: Collapse sang hamburger overlay (GUIDELINE)

### 2.4 Card (`card-d`)
```scss
.card-d {
  background: #fff;
  border: 1px solid $ink-200;
  border-radius: 12px;
  padding: 20px;
  box-shadow: $shadow-card;
}
.card-d-title {
  font-size: 14px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 14px;
}
.card-d-title .ic {
  color: $brand-500;
  font-size: 16px;
}
```

### 2.5 KPI Card (MetricCard pattern)
- **Layout**: `auto-fit minmax(190px, 1fr)` grid, 4-6 cards
- **Top border accent**: 3px solid (variants: brand, coffee, amber, green)
- **Anatomy**: 
  - Eyebrow label (`.eyebrow`, 11px uppercase)
  - Large value (`.tnum`, 600wt, 24-28px)
  - Trend indicator (▲ up accent-green, ▼ down accent-red)
  - Sublabel (ink-500)
- **Card background**: white, 1px ink-100 border, 12px radius, shadow-card

### 2.6 Chip / Badge (Pill pattern — Simexco)
| Variant | Background | Text Color | Border | Usage |
|---------|------------|------------|--------|-------|
| pill-brand | $brand-50 | $brand-600 | $brand-100 | Active/In Progress |
| pill-green | #dcfce7 | #166534 | #bbf7d0 | Success, Đạt, Completed |
| pill-amber | #fef3c7 | #92400e | #fde68a | Warning, Pending Review |
| pill-red | #fee2e2 | #991b1b | #fecaca | Error, Cancelled, Rejected |
| pill-mute | $ink-50 | $ink-600 | $ink-200 | Draft, Neutral |
| pill-dark | $topbar | #fff | transparent | Special emphasis |
| pill-coffee | $coffee-50 | $coffee-700 | $coffee-300 | Lot/Batch specific |

**Rule:** KHÔNG tạo variant mới. Dùng mapping status nhất quán:
```
pill-mute (Draft) → pill-brand (Active) → pill-amber (Pending) 
                                        → pill-green (Completed)
                                        → pill-red (Cancelled)
```

### 2.7 Buttons (Simexco pattern)
| Class | Background | Text | Border | Use |
|-------|------------|------|--------|-----|
| `.btn .btn-primary` | $brand-500 | #fff | $brand-500 | Primary CTA |
| `.btn .btn-ghost` | transparent | $brand-500 | $brand-500 | Secondary action |
| `.btn .btn-emerald` | $accent-green | #fff | $accent-green | Success/Confirm |
| `.btn .btn-red` | $accent-red | #fff | $accent-red | Destructive |
| `.btn .btn-dark` | $topbar | #fff | $topbar | Portal emphasis |

**Button anatomy:** 13px, 600wt, uppercase, 4px radius, 0.18s transition

### 2.8 Form Controls
- **Input height**: 38px
- **Label**: Uppercase, 10.5px, $ink-600, letter-spacing 0.12em, margin-bottom 8px
- **Focus**: border-color $brand-500, box-shadow 0 0 0 3px rgba(31,122,71,0.12)
- **Readonly**: bg $ink-50

### 2.9 Table (`tbl`)
- **Header**: bg $ink-50, font-size 11px, uppercase, letter-spacing 0.18em
- **Row hover**: bg $ink-50
- **Mono columns**: font-family var(--mono), 11.5px

### 2.10 Alert
| Type | Background | Border | Icon |
|------|------------|--------|------|
| alert-green | #dcfce7 | #bbf7d0 | bi-check-circle-fill |
| alert-amber | #fef3c7 | #fde68a | bi-exclamation-triangle-fill |
| alert-red | #fee2e2 | #fecaca | bi-exclamation-octagon-fill |
| alert-blue | $brand-50 | $brand-100 | bi-info-circle-fill |

---

## 2.A UI LANGUAGE — TIẾNG VIỆT CHO NỘI BỘ

> **LƯU Ý:** Khác với Simexco B2B Portal (English-only cho buyer quốc tế), CPNX-MES là app **nội bộ cho công nhân nhà máy** → UI hoàn toàn bằng **Tiếng Việt**.

### Phạm vi Tiếng Việt
- Headings, labels, buttons, descriptions
- Form placeholders, error messages
- Toast notifications, status badges
- Helper text, tooltips

### Thuật ngữ ngành KHÔNG DỊCH (giữ nguyên English)
| Loại | Giữ nguyên |
|------|------------|
| **Coffee grades** | Robusta, Arabica, Grade 1, S16, S18, Screen 13 |
| **Certifications** | EUDR, 4C, Rainforest Alliance, UTZ, Organic, Fair Trade, HACCP, GMP |
| **Quality metrics** | Moisture (%), Defects (%), Black/Broken (%), Yield (%) |
| **Incoterms** | FOB, CIF, CFR (nếu có) |
| **Tech terms** | QR code, Lot, Batch, Split, Merge |

### Date/Number Format (Việt Nam)
| Type | Format | Example |
|------|--------|---------|
| Date | `DD/MM/YYYY` | `07/05/2026` |
| Time | `HH:mm` | `14:30` |
| Number | `X.XXX,XX` hoặc `X,XXX.XX` | `5.420 kg` |
| Currency (nếu có) | `XXX.XXX đ` | `150.000 đ/kg` |

### Tone
- **Ngắn gọn, rõ ràng** — công nhân cần hiểu nhanh
- **Action-oriented** — "Quét QR", "Ghi nhận", "Xác nhận"
- **KHÔNG dùng từ phức tạp** — ưu tiên từ quen thuộc với công nhân

---

## 2.B MANDATORY UI STATES (Simexco Pattern)

Mọi interactive component PHẢI handle các states sau:

### Loading State
**Button loading:**
```html
<button disabled class="btn btn-primary opacity-50 cursor-not-allowed">
  <span class="animate-spin inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full mr-2"></span>
  Đang xử lý…
</button>
```

**Content skeleton:**
```html
<div class="animate-pulse space-y-3">
  <div class="h-4 bg-ink-100 rounded w-3/4"></div>
  <div class="h-4 bg-ink-100 rounded w-1/2"></div>
  <div class="h-32 bg-ink-100 rounded"></div>
</div>
```

### Empty State (BẮT BUỘC)
```
56px circle icon container (bg-brand-50 or bg-ink-50)
  → Icon (26px, ink-400 color)
  → Heading (600wt, ink-900): "Chưa có dữ liệu"
  → Description (ink-400, 13px): "Mô tả hành động tiếp theo"
  → Action button (.btn .btn-ghost)
```
**KHÔNG BAO GIỜ** để vùng trống không có empty state khi data rỗng.

### Error State
**Inline error (form field):**
```html
<input class="input border-accent-red" />
<p class="text-accent-red text-xs mt-1">Trường này bắt buộc</p>
```

**Page-level error (API failure):**
```
56px circle icon container (bg-red-50)
  → Warning icon (accent-red)
  → "Không thể tải dữ liệu" heading
  → "Đã xảy ra lỗi. Vui lòng thử lại." description
  → Retry button (.btn .btn-primary)
```

### Success State
- **High-stakes** (form submit): Full-view replacement — green circle check + heading + reference number
- **Low-stakes** (quick action): Toast notification — green-left-border bar, auto-dismiss 4s, top-right

### Disabled State
| Element | Treatment |
|---------|-----------|
| Button | `opacity-50 cursor-not-allowed` + `disabled` attribute |
| Input | `bg-ink-50 cursor-not-allowed` + `disabled` attribute |
| Link/action | `pointer-events-none text-ink-400` |

---

### 2.11 Timeline
- **Left line**: 2px solid $ink-200
- **Node**: 12px circle, white bg, 2px border ($brand-500 default)
- **Node variants**: amber ($accent-gold), red ($accent-red), teal ($teal)
- **Node halo**: box-shadow 0 0 0 3px $brand-50
- **Content**: time (mono, 11px) + title (14px, 600) + detail (13px, $ink-600)

### 2.12 Trace Flow (horizontal steps)
- **Grid**: 8 columns, gap 8px, horizontal scroll mobile
- **Step card**: min-width 100px, border-radius 8px, padding 12px
- **Active state**: border-color $brand-500, bg $brand-50
- **Arrow connector**: bi-arrow-right giữa các step

### 2.13 QR Card
- **Background**: linear-gradient(135deg, #fff, $brand-50)
- **Border**: $brand-100
- **Layout**: QR image (120x120) + info column
- **Info**: lot code (mono, bold) + meta lines

---

## 3. MODULE STRUCTURE (MVP 8 TUẦN)

### 3.1 Phân chia Module

```
CPNX-MES MVP
├── 1. Dashboard (Tổng quan)
├── 2. Mã chế biến & QR [CORE] ★
│   ├── 2a. Tạo mã chế biến từ phiếu cân
│   ├── 2b. In QR code
│   └── 2c. Quét QR xem thông tin
├── 3. Nhật ký mẻ (Ghi nhận sản xuất)
│   ├── 3a. Bắt đầu mẻ (quét QR vào)
│   ├── 3b. Ghi nhận sản lượng ra
│   ├── 3c. Split/Merge lot
│   └── 3d. Ghi nhận thứ phẩm
├── 4. Truy xuất nguồn gốc
│   ├── 4a. Truy xuôi (NL → TP)
│   ├── 4b. Truy ngược (TP → NL)
│   └── 4c. Phả hệ lô
└── 5. Đánh giá hiệu suất công nhân [MỚI]
    ├── 5a. Bảng xếp hạng ca
    ├── 5b. Form bàn giao ca
    └── 5c. Báo cáo hiệu suất tuần
```

### 3.2 Sitemap chi tiết

```
/ (root)
├── /dashboard                    Dashboard điều hành
├── /production-lot               Mã chế biến
│   ├── /create                   Tạo mã mới
│   ├── /:id                      Chi tiết lot
│   └── /scan                     Quét QR
├── /shopfloor                    Nhật ký mẻ
│   ├── /run/:id                  Chi tiết mẻ đang chạy
│   ├── /start                    Bắt đầu mẻ mới
│   └── /by-product               Thứ phẩm
├── /trace                        Truy xuất
│   ├── /forward                  Truy xuôi
│   ├── /backward                 Truy ngược
│   └── /tree/:lotId              Phả hệ
├── /performance                  Hiệu suất công nhân
│   ├── /shift-handover           Bàn giao ca
│   └── /report                   Báo cáo
└── /settings                     Cài đặt (Master data)
```

---

## 4. WIREFRAMES & FLOWS

### 4.1 Module 2: Mã chế biến & QR [CORE]

#### Screen 2a: Tạo mã chế biến từ phiếu cân

**Entry point**: Khi xe nhập NL được cân xong và KCS đạt

```
┌────────────────────────────────────────────────────────────────┐
│ PAGE HEADER                                                    │
│ [h1] Tạo mã chế biến                                          │
│ [sub] Từ phiếu cân CAN-20260507-001                           │
│                                           [btn] Hủy  [btn] Tạo │
├────────────────────────────────────────────────────────────────┤
│ ┌──────────────────────────────────────────────────────────┐  │
│ │ CARD: Thông tin xe/phiếu cân (auto-fill, readonly)       │  │
│ │ ─────────────────────────────────────────────────────────│  │
│ │ [row]                                                     │  │
│ │   Phiếu cân: CAN-20260507-001    BSX: 47C-12345          │  │
│ │   Nông hộ: NHO01 - Nguyễn Văn A                          │  │
│ │   Vùng: DL01 - Krông Búk          Khối lượng: 5.420 kg   │  │
│ │ ─────────────────────────────────────────────────────────│  │
│ │ [alert-green] ✓ KCS đạt · Ẩm 142 · Tạp 2.1%              │  │
│ └──────────────────────────────────────────────────────────┘  │
│                                                                │
│ ┌──────────────────────────────────────────────────────────┐  │
│ │ CARD: Mã chế biến sẽ tạo                                 │  │
│ │ ─────────────────────────────────────────────────────────│  │
│ │ [big-mono-preview]                                        │  │
│ │   PRD-260507-NHO01-001                                   │  │
│ │ ─────────────────────────────────────────────────────────│  │
│ │ [form-row]                                                │  │
│ │   [label] Prefix       [label] Ngày        [label] NCC   │  │
│ │   [input] PRD          [input] 260507      [input] NHO01 │  │
│ │   (readonly)           (readonly)          (readonly)    │  │
│ │ [form-row]                                                │  │
│ │   [label] Số thứ tự trong ngày                           │  │
│ │   [input] 001  [chip] Auto-increment                     │  │
│ │ ─────────────────────────────────────────────────────────│  │
│ │ [checkbox] ☑ In QR ngay sau khi tạo                      │  │
│ │ [select] Máy in: [Zebra ZT410 - Line 01 ▾]               │  │
│ └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

**Key UX Notes**:
- Auto-fill từ phiếu cân, user chỉ cần nhấn "Tạo"
- Preview mã lớn, rõ ràng (24px+ mono font)
- Checkbox "In QR ngay" checked by default

#### Screen 2b: QR Preview & Print

```
┌────────────────────────────────────────────────────────────────┐
│ MODAL: In mã QR                                     [×] Close  │
├────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────┐   │
│  │                    [QR CODE 200x200]                   │   │
│  │                                                        │   │
│  │              PRD-260507-NHO01-001                     │   │
│  │                                                        │   │
│  │  NCC: Nguyễn Văn A (NHO01)                            │   │
│  │  Khối lượng: 5.420 kg                                 │   │
│  │  Ngày tạo: 07/05/2026 08:15                           │   │
│  │  Vùng: Krông Búk (DL01)                               │   │
│  └────────────────────────────────────────────────────────┘   │
│                                                                │
│  [form-row]                                                    │
│    [label] Số lượng nhãn    [label] Kích thước                │
│    [input] 2                [select] 50x30mm ▾                │
│                                                                │
│  ─────────────────────────────────────────────────────────────│
│  [btn-soft] Tải PNG   [btn-soft] Tải PDF   [btn-green] IN     │
└────────────────────────────────────────────────────────────────┘
```

#### Screen 2c: Quét QR xem thông tin (Mobile-first)

```
┌──────────────────────────┐
│ ← Quét mã chế biến       │
├──────────────────────────┤
│  ┌────────────────────┐  │
│  │                    │  │
│  │   [CAMERA VIEW]    │  │
│  │                    │  │
│  │    ┌──────────┐    │  │
│  │    │  ▢ ▢ ▢   │    │  │
│  │    │  ▢   ▢   │    │  │
│  │    │  ▢ ▢ ▢   │    │  │
│  │    └──────────┘    │  │
│  │                    │  │
│  └────────────────────┘  │
│                          │
│  [input] Hoặc nhập mã... │
│                          │
│  ─────────────────────── │
│  Quét gần đây:           │
│  • PRD-260507-NHO01-001  │
│  • PRD-260507-NHO02-003  │
└──────────────────────────┘
```

**Sau khi quét thành công**:

```
┌──────────────────────────┐
│ ← PRD-260507-NHO01-001   │
├──────────────────────────┤
│  ┌────────────────────┐  │
│  │ [chip-green] Đang  │  │
│  │   chế biến         │  │
│  │                    │  │
│  │ NCC: Nguyễn Văn A  │  │
│  │ Vùng: Krông Búk    │  │
│  │ KL vào: 5.420 kg   │  │
│  │ KL hiện tại: 4.825 │  │
│  └────────────────────┘  │
│                          │
│  Công đoạn hiện tại:     │
│  ┌────────────────────┐  │
│  │ GMP06 - Phân cỡ    │  │
│  │ Máy: SIZER-02      │  │
│  │ CN: Trần Văn B     │  │
│  └────────────────────┘  │
│                          │
│  [btn] Ghi nhận mẻ       │
│  [btn-soft] Xem timeline │
└──────────────────────────┘
```

---

### 4.2 Module 3: Nhật ký mẻ (Shopfloor)

#### Screen 3a: Bắt đầu mẻ mới (Mobile-first, công nhân dùng)

**Design principle**: 1 màn hình = 1 nhiệm vụ. Tối thiểu chữ, tối đa nút lớn.

```
┌──────────────────────────┐
│ ← Bắt đầu mẻ mới         │
├──────────────────────────┤
│                          │
│  [BIG SCAN BUTTON]       │
│  ┌────────────────────┐  │
│  │                    │  │
│  │   📷 QUÉT MÃ LÔ    │  │
│  │                    │  │
│  │   Quét QR để bắt   │  │
│  │   đầu mẻ mới       │  │
│  │                    │  │
│  └────────────────────┘  │
│                          │
│  ─── HOẶC ───            │
│                          │
│  [dropdown] Chọn lô      │
│  [PRD-260507-NHO01-001▾] │
│                          │
│  ─────────────────────── │
│  [form]                  │
│    [label] Máy đang chạy │
│    [select] [SIZER-02 ▾] │
│                          │
│    [label] Công đoạn     │
│    [select] [GMP06 ▾]    │
│                          │
│  ─────────────────────── │
│  [btn-green BIG]         │
│  ▶ BẮT ĐẦU MẺ            │
└──────────────────────────┘
```

#### Screen 3b: Ghi nhận sản lượng ra

```
┌──────────────────────────┐
│ PRD-260507-NHO01-001     │
│ GMP06 · SIZER-02         │
├──────────────────────────┤
│  [timer] 02:15:33        │
│  Đang chạy...            │
│                          │
│  Vào: 4.825 kg           │
│  ─────────────────────── │
│                          │
│  [BIG INPUT]             │
│  Sản lượng RA (kg):      │
│  ┌────────────────────┐  │
│  │      4,650         │  │
│  └────────────────────┘  │
│  [chip] Yield: 96.4%     │
│                          │
│  ─────────────────────── │
│  Phân chia sản phẩm:     │
│                          │
│  S18: [input] 1,940 kg   │
│  S16: [input] 1,460 kg   │
│  S13: [input] 980 kg     │
│  S12: [input] 320 kg     │
│  Lọt sàng: [input] 110   │
│                          │
│  [btn-amber] Ghi thứ phẩm│
│  ─────────────────────── │
│  [btn-green BIG]         │
│  ✓ KẾT THÚC MẺ           │
└──────────────────────────┘
```

#### Screen 3c: Split lot (tạo lot con)

```
┌────────────────────────────────────────────────────────────────┐
│ Split Lot · PRD-260507-NHO01-001                               │
├────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────┐ │
│  │ LOT MẸ: PRD-260507-NHO01-001                             │ │
│  │ Khối lượng vào: 4.825 kg                                 │ │
│  └──────────────────────────────────────────────────────────┘ │
│                          ↓                                     │
│  ┌────────────────┐ ┌────────────────┐ ┌────────────────┐     │
│  │ LOT CON #1     │ │ LOT CON #2     │ │ LOT CON #3     │     │
│  │ ...-001-S18    │ │ ...-001-S16    │ │ ...-001-S13    │     │
│  │ 1,940 kg       │ │ 1,460 kg       │ │ 980 kg         │     │
│  │ [chip-green]   │ │ [chip-green]   │ │ [chip-green]   │     │
│  │ 40.2%          │ │ 30.3%          │ │ 20.3%          │     │
│  └────────────────┘ └────────────────┘ └────────────────┘     │
│                                                                │
│  ┌────────────────┐ ┌────────────────┐                        │
│  │ LOT CON #4     │ │ THỨ PHẨM       │                        │
│  │ ...-001-S12    │ │ ...-001-LS     │                        │
│  │ 320 kg         │ │ 110 kg         │                        │
│  │ [chip-amber]   │ │ [chip-dim]     │                        │
│  │ 6.6%           │ │ 2.3%           │                        │
│  └────────────────┘ └────────────────┘                        │
│                                                                │
│  [alert-amber] Tổng: 4,810 kg · Hao hụt: 15 kg (0.3%)         │
│                                                                │
│  [btn-green] Xác nhận Split    [btn-soft] Hủy                  │
└────────────────────────────────────────────────────────────────┘
```

#### Screen 3d: Ghi nhận thứ phẩm

```
┌──────────────────────────┐
│ ← Ghi thứ phẩm           │
├──────────────────────────┤
│  Lot: PRD-260507-NHO01   │
│  Công đoạn: GMP06        │
│                          │
│  ─────────────────────── │
│  [form]                  │
│                          │
│  Loại thứ phẩm:          │
│  [select] [Cà mẻ ▾]      │
│  • Cà mẻ                 │
│  • Lọt sàng              │
│  • Hạt nhẹ               │
│  • Phế tay               │
│                          │
│  Khối lượng (kg):        │
│  [input] 45              │
│                          │
│  Hướng xử lý:            │
│  [radio] ○ Tái chế       │
│  [radio] ● Bán           │
│  [radio] ○ Hủy           │
│                          │
│  Ghi chú:                │
│  [textarea]              │
│                          │
│  ─────────────────────── │
│  [btn-green]             │
│  ✓ LƯU THỨ PHẨM          │
└──────────────────────────┘
```

---

### 4.3 Module 4: Truy xuất nguồn gốc

#### Screen 4a: Truy xuất 2 chiều (Desktop)

*Giữ nguyên design từ index.html hiện tại* — đã tốt với:
- Trace flow 8 bước horizontal
- Timeline chi tiết
- QR card với thông tin lot
- Map placeholder cho EUDR polygon

#### Screen 4b: Phả hệ lô (Lot Tree)

```
┌────────────────────────────────────────────────────────────────┐
│ Phả hệ lô · PRD-260507-NHO01-001                               │
├────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────┐ │
│  │ [lot-tree mono-font]                                     │ │
│  │                                                          │ │
│  │ 🌳 FMS: HRV-20260504-FRM01-B03 (5,580 kg cherry)        │ │
│  │ └── 🚛 CAN-20260507-001 (5,420 kg)                       │ │
│  │     └── 🏭 PRD-260507-NHO01-001 [root]                   │ │
│  │         ├── 📦 PRD-...-001-S18 (1,940 kg) → 29 bao       │ │
│  │         │   ├── BAG-...-001401                           │ │
│  │         │   ├── BAG-...-001402                           │ │
│  │         │   └── ... (27 more)                            │ │
│  │         ├── 📦 PRD-...-001-S16 (1,460 kg) → 24 bao       │ │
│  │         ├── 📦 PRD-...-001-S13 (980 kg) → 16 bao         │ │
│  │         ├── 📦 PRD-...-001-S12 (320 kg) → 5 bao          │ │
│  │         └── 🗑 PRD-...-001-LS (110 kg) [thứ phẩm]        │ │
│  │                                                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  [btn-soft] Expand All   [btn-soft] Collapse   [btn] Export   │
└────────────────────────────────────────────────────────────────┘
```

---

### 4.4 Module 5: Đánh giá hiệu suất công nhân [MỚI]

#### Screen 5a: Bảng xếp hạng ca

```
┌────────────────────────────────────────────────────────────────┐
│ Đánh giá hiệu suất · Ca sáng 07/05/2026                        │
├────────────────────────────────────────────────────────────────┤
│  [tabs] [Ca sáng] [Ca chiều] [Tuần này] [Tháng]               │
│                                                                │
│  ┌───────────────────────────────────────────────────────────┐│
│  │ KPI CARDS (4 columns)                                     ││
│  │ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          ││
│  │ │Top CN   │ │Yield TB │ │Phế TB   │ │Sự cố    │          ││
│  │ │Trần B   │ │94.2%    │ │2.1%     │ │2        │          ││
│  │ │2,450 kg │ │▲ 1.2%   │ │▼ 0.3%   │ │Line 02  │          ││
│  │ └─────────┘ └─────────┘ └─────────┘ └─────────┘          ││
│  └───────────────────────────────────────────────────────────┘│
│                                                                │
│  ┌───────────────────────────────────────────────────────────┐│
│  │ BẢNG XẾP HẠNG                                             ││
│  │ ─────────────────────────────────────────────────────────-││
│  │ #  | Công nhân    | Máy    | SL (kg) | Yield | Phế | Rank ││
│  │ ─────────────────────────────────────────────────────────-││
│  │ 1  | Trần Văn B   | DRY-01 | 2,450   | 96.1% | 1.8%| ⭐⭐⭐││
│  │ 2  | Nguyễn C     | SIZER  | 2,120   | 94.5% | 2.2%| ⭐⭐  ││
│  │ 3  | Lê Thị D     | COLOR  | 1,890   | 93.8% | 2.5%| ⭐⭐  ││
│  │ 4  | Phạm E       | POLISH | 1,650   | 92.1% | 3.1%| ⭐   ││
│  │ ...                                                       ││
│  └───────────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────────┘
```

#### Screen 5b: Form bàn giao ca (Mobile)

```
┌──────────────────────────┐
│ ← Bàn giao ca            │
├──────────────────────────┤
│  Ca sáng → Ca chiều      │
│  07/05/2026 · 12:00      │
│                          │
│  ─────────────────────── │
│  NGƯỜI BÀN GIAO          │
│  [avatar] Trần Văn B     │
│  Máy: DRY-01             │
│                          │
│  ─────────────────────── │
│  TỔNG KẾT CA             │
│                          │
│  Số mẻ hoàn thành: 8     │
│  Tổng SL ra: 2,450 kg    │
│  Yield trung bình: 96.1% │
│  Sự cố/ghi chú: 0        │
│                          │
│  ─────────────────────── │
│  NGƯỜI NHẬN BÀN GIAO     │
│  [select] [Chọn CN ca    │
│            chiều ▾]      │
│                          │
│  [checkbox list]         │
│  ☑ Đã kiểm tra máy       │
│  ☑ Đã vệ sinh khu vực    │
│  ☑ Đã bàn giao lô dở     │
│  ☐ Có vấn đề cần lưu ý   │
│                          │
│  Ghi chú:                │
│  [textarea]              │
│                          │
│  ─────────────────────── │
│  [btn-green BIG]         │
│  ✓ XÁC NHẬN BÀN GIAO     │
│                          │
│  [small] Cả 2 bên cùng   │
│  xác nhận bằng fingerprint│
└──────────────────────────┘
```

#### Screen 5c: Báo cáo hiệu suất tuần

```
┌────────────────────────────────────────────────────────────────┐
│ Báo cáo hiệu suất · Tuần 19 (06-12/05/2026)                   │
├────────────────────────────────────────────────────────────────┤
│  [row: 2 charts]                                               │
│  ┌───────────────────────────┐ ┌───────────────────────────┐  │
│  │ Sản lượng theo ngày       │ │ Yield theo công đoạn      │  │
│  │ [BAR CHART]               │ │ [LINE CHART]              │  │
│  │                           │ │                           │  │
│  └───────────────────────────┘ └───────────────────────────┘  │
│                                                                │
│  ┌───────────────────────────────────────────────────────────┐│
│  │ TOP 5 CÔNG NHÂN TUẦN                                      ││
│  │ ─────────────────────────────────────────────────────────-││
│  │ 🥇 Trần Văn B    | 14,280 kg | Yield 95.8% | 0 sự cố      ││
│  │ 🥈 Nguyễn C      | 12,450 kg | Yield 94.2% | 1 sự cố      ││
│  │ 🥉 Lê Thị D      | 11,890 kg | Yield 93.9% | 0 sự cố      ││
│  │ 4. Phạm E        | 10,650 kg | Yield 93.1% | 2 sự cố      ││
│  │ 5. Hoàng F       | 10,120 kg | Yield 92.8% | 1 sự cố      ││
│  └───────────────────────────────────────────────────────────┘│
│                                                                │
│  [btn-soft] Xuất Excel   [btn-green] In báo cáo               │
└────────────────────────────────────────────────────────────────┘
```

---

## 5. RESPONSIVE BREAKPOINTS

| Breakpoint | Width | Layout Changes |
|------------|-------|----------------|
| Desktop | ≥992px | Sidebar visible, 2-3 column grids |
| Tablet | 768-991px | Sidebar hidden (hamburger), 1-2 columns |
| Mobile | 480-767px | Single column, compact KPIs |
| Small Mobile | <480px | Extra compact, stacked buttons |

### Key Mobile Adaptations
1. **Topbar**: Giảm height, ẩn search + status
2. **Sidebar**: Overlay từ trái, 85% viewport width
3. **KPI Grid**: 2 columns tablet, 1 column mobile
4. **Tables**: Horizontal scroll
5. **Trace Flow**: Horizontal scroll với snap
6. **Buttons**: Full-width, stacked
7. **Forms**: Label height auto, reduced padding

---

## 6. SPECIAL UI PATTERNS

### 6.1 Offline-First Indicators
```
┌────────────────────────────────┐
│ [topbar-status]                │
│ 🟢 Online                      │ ← Dot xanh + text
│ 🟡 Đang đồng bộ (3 mẻ)...      │ ← Dot vàng + count pending
│ 🔴 Offline · 5 mẻ chờ đồng bộ  │ ← Dot đỏ + alert
└────────────────────────────────┘
```

### 6.2 Big Action Buttons (Công nhân dùng)
- Min height: 56px mobile, 48px desktop
- Font size: 16px
- Full-width on mobile
- Icon + text, vertically centered
- Touch target: 44x44px minimum

### 6.3 Scan-to-Action Flow
```
[Quét QR] → [Show lot info] → [Action buttons]
                              ├── Ghi nhận mẻ
                              ├── Xem chi tiết
                              └── In lại QR
```

### 6.4 Number Input Helpers
- Large input box (48px height min)
- `+` `-` steppers for mobile
- Unit suffix inside input (kg)
- Auto-calculate yield khi nhập số

### 6.5 Status Timeline Dots
| Status | Color | Icon |
|--------|-------|------|
| Completed | $green | bi-check-circle-fill |
| In Progress | $amber | bi-hourglass-split |
| Pending | $ink-300 | bi-circle |
| Error/Hold | $red | bi-exclamation-circle-fill |

---

## 7. ICONS (Bootstrap Icons)

### Core Actions
- `bi-qr-code-scan` — Quét QR
- `bi-qr-code` — Hiển thị/In QR
- `bi-printer` — In
- `bi-download` — Xuất/Tải
- `bi-search` — Tìm kiếm
- `bi-plus-circle` — Tạo mới
- `bi-check-circle` — Xác nhận
- `bi-x-circle` — Hủy

### Modules
- `bi-speedometer2` — Dashboard
- `bi-diagram-3-fill` — Truy xuất
- `bi-truck` — Tiếp nhận xe
- `bi-clipboard-pulse` — Nhật ký mẻ
- `bi-bag-check` — Đóng bao
- `bi-people` — Hiệu suất CN
- `bi-arrow-left-right` — Bàn giao ca

### Status
- `bi-check-circle-fill` — Đạt
- `bi-exclamation-triangle-fill` — Cảnh báo
- `bi-exclamation-octagon-fill` — Lỗi
- `bi-hourglass-split` — Đang xử lý

### Process Flow
- `bi-tree-fill` — Vườn/FMS
- `bi-bricks` — Silo
- `bi-gear-wide-connected` — Công đoạn
- `bi-arrows-fullscreen` — Split lot
- `bi-globe` — Xuất khẩu

---

## 8. ANIMATION & MICRO-INTERACTIONS (Simexco Pattern)

### Approved Animation Budget
| Animation | Property | Duration | Easing | Usage |
|-----------|----------|----------|--------|-------|
| Page enter | fadeUp (Y 6→0px) | 0.35s | `cubic-bezier(0.2,0.7,0.2,1)` | Page mount |
| Card hover | translateY(-3px) + shadow | 0.2s | `ease` | Clickable cards |
| Button | background + shadow | 0.18s | `ease` | All buttons |
| Modal enter | fadeUp on backdrop + box | 0.2s | `ease` | Modal open |
| Progress fill | width | 0.7s | `cubic-bezier(0.2,0.7,0.2,1)` | ProgressBar |
| Skeleton | animate-pulse | 2s infinite | ease-in-out | Loading placeholders |

### Motion Rules (BẮT BUỘC)
- **Duration budget:** Micro ≤ 0.2s. Entrance 0.2–0.35s. Data ≤ 1.5s. KHÔNG > 2s
- **No layout-shift** — KHÔNG animate width/height. Chỉ dùng `transform` / `opacity`
- **Reduce motion:** Wrap decorative animations trong `@media (prefers-reduced-motion: no-preference)`

### Hover Patterns
| Element | Hover treatment |
|---------|----------------|
| Button | Darken bg (brand-500 → brand-600) + subtle shadow |
| Card (clickable) | translateY(-3px) + shadow increase + border-brand-100 |
| Table row (clickable) | bg-ink-50 + cursor-pointer |
| Nav item | brand-50 bg fill + brand color text |

### Success Toast
```
┌────────────────────────────────┐
│ ✓ Đã tạo mã PRD-260507-NHO01  │ ← accent-green left border
│   In QR trong 3s...            │   slide-in top-right, 4s dismiss
└────────────────────────────────┘
```

---

## 9. ACCESSIBILITY (WCAG AA — BẮT BUỘC)

### Checklist
- [ ] Color contrast ratio ≥ 4.5:1 cho text, 3:1 cho UI elements
- [ ] Focus states visible cho tất cả interactive elements
- [ ] Touch targets ≥ 44x44px trên mobile
- [ ] Form labels luôn visible (không placeholder-only)
- [ ] Error messages rõ ràng, gần field bị lỗi
- [ ] Keyboard navigation cho toàn bộ actions
- [ ] Screen reader labels cho icons
- [ ] Skip-to-main link (first child of body)
- [ ] Modal: role="dialog" + aria-modal="true" + focus trap + Escape close

### Focus Ring (PRESCRIPTIVE)
Mọi focusable element PHẢI có visible focus indicator:
```css
focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand-500
```
Dùng `focus-visible` (không phải `focus`). **KHÔNG BAO GIỜ** dùng `outline: none` mà không có replacement.

### Contrast Rules
- **Text on white:** `ink-600` minimum = 7.2:1 ✓
- **Text on brand-500:** white text = 5.8:1 ✓
- **ink-400 on white:** 2.9:1 — CHỈ dùng cho non-essential (placeholders)

---

## 10. IMPLEMENTATION NOTES

### Tech Stack
- ASP.NET Core 8 MVC + Razor (không SPA)
- Tailwind CSS + custom CSS variables (theo Simexco pattern)
- PWA với ServiceWorker cho offline
- Chart.js cho biểu đồ
- Zebra ZPL over TCP/IP cho in QR

### Design System Reference
```
D:\EcoTech2A\Simexco-clone\Web_SimexcoEBussiness\.claude\rules\
├── ux-design-system.md    ← Color, Typography, Components
├── ux-b2b-commodity.md    ← B2B patterns, Data-dense UI
└── ui-language.md         ← Language conventions (adapted for Vietnamese)

### File Structure Suggestion
```
/Views
├── Dashboard/Index.cshtml
├── ProductionLot/
│   ├── Index.cshtml
│   ├── Create.cshtml
│   ├── Detail.cshtml
│   └── Scan.cshtml
├── Shopfloor/
│   ├── Index.cshtml
│   ├── Run.cshtml
│   └── ByProduct.cshtml
├── Trace/
│   ├── Forward.cshtml
│   ├── Backward.cshtml
│   └── Tree.cshtml
├── Performance/
│   ├── Index.cshtml
│   ├── ShiftHandover.cshtml
│   └── Report.cshtml
└── Shared/
    ├── _Layout.cshtml
    ├── _Topbar.cshtml
    ├── _Sidebar.cshtml
    └── Components/
        ├── KpiCard.cshtml
        ├── LotCard.cshtml
        ├── QrCard.cshtml
        └── TimelineItem.cshtml
```

---

## 11. OPEN QUESTIONS FOR DESIGNER

1. **Logo placement mobile**: Ẩn text "SMC" hay giữ? Dùng logo Simexco hay riêng SMC?
2. **Dark mode**: Có cần support không? (hiện chưa design)
3. **Print stylesheet**: Cần riêng cho báo cáo hiệu suất?
4. **Loading states**: Skeleton (preferred) hay spinner?
5. **Empty states**: Design riêng cho "Chưa có dữ liệu"? (xem pattern ở 2.B)
6. **Topbar style**: Giữ dark chrome (#0e1b2c) hay chuyển sang glassmorphism light?

---

## 12. CHANGE LOG

| Version | Date | Changes |
|---------|------|---------|
| 1.1 | 12/05/2026 | Update theo Simexco Design System: Navy primary (#1454a3), dark chrome topbar, Tailwind tokens, UI states, Vietnamese UI language |
| 1.0 | 12/05/2026 | Initial spec từ báo cáo BA 08/05/2026 |

---

*— Hết tài liệu —*

*UI Design Spec · CPNX-MES MVP · v1.1 · 12/05/2026 · SMC / Simexco Group*
