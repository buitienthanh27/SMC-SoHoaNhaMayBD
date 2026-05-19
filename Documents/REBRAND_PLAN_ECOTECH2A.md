# Rebrand Plan — Simexco Daklak → ECOTECH 2A JSC

> **Phạm vi:** Chuyển đổi toàn bộ brand identity của frontend Simexco Global Commodity Portal sang ECOTECH 2A JSC. Giữ nguyên kiến trúc kỹ thuật (React + Vite + Tailwind 3, React Router v7), chỉ thay đổi: tone màu, logo, typography accent, contact info, copy mặc định.
>
> **Audience:** Tôi (dev) + chị PM. File này dùng để bám và checklist.
>
> **Ngày lập:** 2026-05-11
> **Cập nhật v1.1 — 2026-05-11:** Bổ sung 11 files thiếu trong v1.0 (utils/constants.js, 5 storage utils, 5 mock data files), quyết định giữ localStorage keys cũ, thêm centralized `utils/brand.js`, fix hardcoded rgba navy trong globals.css.
> **Cập nhật v1.2 — 2026-05-11:** Chị đã cung cấp folder `assets/ecotech2a/` đầy đủ (logo + banners + certs + partners + products). Plan đơn giản hóa thành **rename path simexco → ecotech2a + reuse 1 logo file duy nhất cho 4 size**. Bỏ 7 câu hỏi xác nhận §7 đã chốt.

---

## 0. Tình trạng & quyết định (v1.2 — đã chốt với chị)

### 0.1. Assets đã có sẵn trong `assets/ecotech2a/`

Chị đã tạo và copy toàn bộ assets. Inventory:

```
assets/ecotech2a/
├── logos/                                                   (3 file — chị bổ sung 2 file v1.2)
│   ├── new logo EcoTech 2A 2026.jpg                         (~4.3 MB — full hi-res, có thể có background trắng)
│   ├── new logo EcoTech 2A 2026_ circular logo.png          (~1.1 MB — circular icon — phù hợp favicon + mark)
│   └── new logo EcoTech 2A _ no background.png              (~1.9 MB — transparent BG — phù hợp header wide / footer dark)
├── banners/         (7 file — giống Simexco)
│   ├── factory-hero.jpg
│   ├── coffee-journey.jpg
│   ├── warehouse.jpg
│   ├── news-1.jpg ... news-4.jpg
│   └── (KHÔNG có vision.png — Simexco có nhưng dead import, sẽ bỏ)
├── certifications/  (3 file — copy y nguyên)
│   ├── usda-organic.svg
│   ├── fairtrade.svg
│   └── rainforest-alliance.jpg
├── partners/        (11 logo — copy y nguyên: Nestlé, Lavazza, Mondelez, Olam, McCormick, …)
└── products/        (6 file — copy y nguyên: coffee-1/2/3.png, fine-honey-robusta.webp, …)
```

### 0.2. Quyết định đã chốt (override §7 v1.1)

| # | Hạng mục | Quyết định |
|---|----------|-----------|
| 1 | **Logo mapping** (v1.2 cập nhật — chị có 3 file) | **Đề xuất:**<br>• `LOGOS.full` = `new logo EcoTech 2A _ no background.png` (header wide, footer dark — transparent BG hợp mọi nền)<br>• `LOGOS.mark` = `new logo EcoTech 2A 2026_ circular logo.png` (square mark cho sidebar/dark BG)<br>• `LOGOS.favicon` = `new logo EcoTech 2A 2026_ circular logo.png` (tab browser — circular đẹp ở 32×32)<br>• `LOGOS.favicon180` = `new logo EcoTech 2A 2026_ circular logo.png` (apple touch icon)<br>• File `.jpg` 4.3 MB **không dùng** trực tiếp (quá nặng + JPG không transparent) — giữ làm reference hi-res. |
| 2 | **Banners** | **Giữ ảnh hiện tại** (copy từ Simexco). KHÔNG cần ảnh agritech mới cho v1. |
| 3 | **Partners** | **Giữ 11 logo Nestlé/Lavazza/…** Đây là đối tác ngành cà phê thật (nếu Ecotech 2A định hướng làm trade platform cùng ngành thì OK; nếu không sau v1 có thể swap). |
| 4 | **Products** | **Giữ toàn bộ catalog cà phê + tiêu** (không đổi sản phẩm) |
| 5 | **localStorage keys** | **Giữ nguyên prefix `simexco-*`** (theo §3.7 v1.1) |
| 6 | **Email demo** | `admin@ecotech2a.com` (giữ login test cũ — chỉ đổi domain) |
| 7 | **Hex code primary** | Dùng đề xuất `#1f7a47` (forest green deep) trừ khi chị có brand book khác |

### 0.3. Scope rebrand thật sự (đơn giản hơn v1.1 nhiều)

Vì assets đã có sẵn và chị yêu cầu "**chỉ cần thay đường dẫn simexco → ecotech2a**", scope thực tế chỉ gồm 3 nhóm thay đổi:

1. **Path swap (cơ học):** `../assets/simexco/...` → `../assets/ecotech2a/...` trong `utils/assets.js` + `data/mockCertifications.js`.
2. **Logo unification:** 4 import logo trong `utils/assets.js` đều trỏ về cùng 1 file circular logo.
3. **Tokens + copy:** đổi color palette + brand strings (Header/Footer/Hero/mockContent/mockUsers/...).

### 0.4. Loại trừ khỏi scope v1.2

- **KHÔNG cần** tạo riêng 4 phiên bản logo (full/mark/favicon-32/favicon-180) — 1 file dùng chung.
- **KHÔNG cần** đổi ảnh banner/partner/product photos (đã copy y nguyên).
- **KHÔNG cần** decision §7.6, §7.7 (đã chốt giữ).
- **KHÔNG cần** copy 3 cert logo (chị đã copy sẵn vào `assets/ecotech2a/certifications/`).

---

## 1. Bối cảnh

### 1.1. Hiện trạng (Simexco)

| Yếu tố | Giá trị hiện tại |
|--------|------------------|
| Brand name | Simexco Daklak — Vietnam Coffee & Pepper Exporter |
| Primary color | `#1454a3` (navy royal blue) ` |
| Secondary accent | `#be9c79` (warm gold/sand), `#138a4a` (green), `#db2222` (red urgent) |
| Logo files | `assets/simexco/logos/*.png` (simexco-logo.png, simexco-vietnam-value.png, favicon) |
| Font | Montserrat (display + sans), Dancing Script (decorative) |
| Hard-coded contact | `export@simexcodaklak.com`, `+84 262 3950 787`, `sales@simexcodaklak.com`, `admin@simexco.com` (demo) |
| Brand text refs | 30+ references ("Buon Ma Thuot", "Daklak", "Vietnam Value", "Robusta", "1993") trong home + layout |
| File chứa brand string | 16 JSX files (auth, layout, home, portal, products, admin/trace) + mock data |

### 1.2. Target (Ecotech 2A)

Trích từ https://ecotech2a.com/ (May 2026):

| Yếu tố | Thông tin Ecotech 2A |
|--------|----------------------|
| Tên đầy đủ EN | **Eco Technology 2A Joint Stock Company** (ECOTECH 2A JSC) |
| Tên gọn | **ECOTECH 2A** |
| Tagline chính | *"High Speed — Low Cost"* và *"WebGIS · EUDR · GHG/CO₂e · Traceability · Sustainable Agriculture · Net Zero"* |
| Mission | Building digital solutions grounded in operational realities — serving agriculture and manufacturing with supply chain transparency and sustainability focus |
| Ngành | AgriTech + Enterprise Software (digital transformation for supply chain, EUDR compliance, carbon tracking) |
| Trụ sở | C19-20, Lane 40, Nguyen Du Street, Binh Thien Ward, Tran Bien Town, Dong Nai City, Vietnam |
| Liên hệ | +84 976 888 438 · ecotechnology2a@gmail.com |
| Thành lập | 13/11/2020 |
| Brand color (theo trang chủ + logic ngành "ECO") | **Deep forest green** primary, **navy/dark blue** secondary, white/neutral base |
| Logo | Wordmark "ECOTECH 2A JSC" — clean modern sans-serif, có icon đính kèm (`600900cf-c240-428a-98be-2c50fbaf9999.webp` từ trang) |
| Sustainability positioning | Net Zero 2045, EUDR-ready, GHG Scope-by-Scope, "green digital transformation" |

### 1.3. Yêu cầu của sếp (chị đã chốt)

1. **Tone UI chủ đạo:** màu **xanh lá / xanh forest** theo Ecotech 2A.
2. **Tone product cards (cà phê):** giữ **màu nâu** chủ đạo (coffee tone).
3. **Logo:** đổi từ Simexco → Ecotech 2A.
4. **Toàn bộ UI text:** **English 100%** (đã có rule `ui-language.md` áp dụng).
5. **Áp dụng cho cả 3 layer:** Public (catalog), Portal (customer), Admin CMS.

---

## 2. Brand System mới — ECOTECH 2A

### 2.1. Color palette

Đề xuất hex codes (lấy cảm hứng từ tag "ECO" + "Net Zero" + ngành nông nghiệp công nghệ cao). Sẽ điều chỉnh sau khi chị lấy được mã chính xác từ Ecotech 2A:

#### 2.1.1. Primary brand (Forest Green) — thay cho `#1454a3` navy

```
brand-50   #e8f4ec   // Selected row bg, hover tint
brand-100  #c4e2ce   // Sidebar active bg, soft chip
brand-200  #95cbab
brand-300  #5aac80
brand-500  #1f7a47   // PRIMARY — CTA, links, active nav, brand accents
brand-600  #186138   // Hover pressed
brand-700  #11472a   // Deep
brand-800  #0c3520
brand-900  #082516
```

**Lý do chọn:** Forest green deep (`#1f7a47`) cân bằng được "ECO" + "professional B2B" — không bị tươi quá (như #84cc16 lime) cũng không tối quá (như #1e5128). Đủ contrast 4.5:1 với white text cho WCAG AA.

#### 2.1.2. Secondary navy (Tech / corporate trust) — accent giữ tinh thần "tech"

```
navy-500  #0e3a6b   // Footer dark, utility topbar (thay #0e1b2c)
navy-700  #082855
```

#### 2.1.3. Coffee tone (PRODUCT CARDS only — preserve theo yêu cầu)

```
coffee-50   #faf5ef   // Card bg subtle
coffee-100  #efe1cc
coffee-300  #c9a374
coffee-500  #8b5e34   // Primary coffee
coffee-700  #5c3d1f   // Deep espresso
coffee-900  #2e1f10
```

**Scope sử dụng:** chỉ trong `ProductCard.jsx` (coffee variants), banner/hero coffee section, traceability map coffee region. KHÔNG dùng trong portal/admin chrome.

#### 2.1.4. Functional / status (giữ nguyên — không phụ thuộc brand)

```
ink-*      (giữ nguyên — neutral grays cho text)
accent-red    #db2222  // Danger, urgent
accent-amber  #e8a13a  // Warning, pending
accent-gold   (REMOVE — không còn dùng vì Vietnam Value đã bỏ)
```

#### 2.1.5. Mapping cũ → mới

| Token cũ (Simexco) | Token mới (Ecotech 2A) | Ghi chú |
|--------------------|------------------------|---------|
| `brand-500: #1454a3` | `brand-500: #1f7a47` | Primary chuyển navy → forest green |
| `topbar: #0e1b2c` | `navy-500: #0e3a6b` | Top utility bar — vẫn tối nhưng pha xanh |
| `accent-gold: #be9c79` | DEPRECATED | Bỏ — gold dùng cho "Vietnam Value" cũ |
| `accent-green: #138a4a` | DEPRECATED | Trùng với brand mới — bỏ, dùng `brand-500` thay |
| (mới) | `coffee-500: #8b5e34` | Chỉ cho product card cà phê |

### 2.2. Logo

| Asset | Hiện tại | Cần làm |
|-------|----------|---------|
| Wordmark full | `simexco-logo.png` | Thay bằng `ecotech2a-logo.png` (wordmark "ECOTECH 2A JSC") |
| Mark / square | `simexco-vietnam-value.png` | Thay bằng `ecotech2a-mark.png` (icon vuông 300×300) |
| Favicon 32 | `simexco-favicon-32.png` | Thay bằng `ecotech2a-favicon-32.png` |
| Favicon 180 (apple) | `simexco-favicon-180.png` | Thay bằng `ecotech2a-favicon-180.png` |

**Lấy logo:** download `600900cf-c240-428a-98be-2c50fbaf9999.webp` từ ecotech2a.com hoặc yêu cầu file gốc từ team thiết kế Ecotech 2A. Cần đủ 4 size + có cả phiên bản trắng (cho dark background) và phiên bản đầy đủ.

### 2.3. Typography

| Element | Hiện tại | Mới | Lý do |
|---------|----------|-----|-------|
| Display + Sans | Montserrat | **Giữ Montserrat** | Modern sans-serif phù hợp với Ecotech (tech-forward), không cần đổi |
| Script (decorative) | Dancing Script | **REMOVE** | Ecotech 2A là tech brand, không phù hợp với script handwriting |
| Letter-spacing eyebrow | `0.18em` | Giữ nguyên | OK |

### 2.4. Visual style notes

- **Pattern overlay:** thay coffee bean texture (nếu có) bằng leaf/eco motif hoặc subtle data-grid pattern (gợi ý "WebGIS / digital").
- **Hero photography:** thay ảnh nhà máy cà phê → ảnh agritech (drone đồng ruộng, dashboard tablet, cảm biến IoT).
- **Iconography:** giữ icon set hiện tại (`components/ui/Icon.jsx`) vì đã đủ neutral.

### 2.5. Centralized brand constants (MỚI — v1.1)

Tạo file mới `utils/brand.js` làm **single source of truth** cho tất cả brand metadata. Mọi file khác (`utils/constants.js`, `Header`, `Footer`, `AuthModal`, `mockUsers`, …) đều import từ đây. Lợi ích: nếu sau này white-label lại hoặc đổi liên hệ, chỉ cần sửa 1 file.

```js
// utils/brand.js
export const BRAND = {
  name:       "ECOTECH 2A",
  nameFull:   "Eco Technology 2A Joint Stock Company",
  nameShort:  "ECOTECH 2A JSC",
  tagline:    "High Speed — Low Cost",
  taglineSub: "WebGIS · EUDR · GHG Traceability · Net Zero",
  email: {
    info:   "info@ecotech2a.com",
    sales:  "sales@ecotech2a.com",
    admin:  "admin@ecotech2a.com",
    export: "export@ecotech2a.com",
  },
  phone:   "+84 976 888 438",
  address: "C19-20, Lane 40, Nguyen Du Street, Dong Nai City, Vietnam",
  founded: 2020,
  website: "ecotech2a.com",
};

// Domain-aware staff email helper (cho mockUsers / mockActivityLog)
export const buildStaffEmail = (slug) => `${slug}@ecotech2a.com`;
```

`utils/constants.js` sẽ đơn giản hóa thành:

```js
import { BRAND } from "./brand.js";

export const COMPANY_INFO = {
  address: BRAND.address,
  postal:  "Vietnam",
  email:   BRAND.email.info,
  buildVersion: "v0.5.0 · build 2026.05.11",
};
```

---

## 3. Phân loại scope — 5 luồng cần đụng

### 3.1. Token & theme (foundation)

| File | Số dòng đụng | Mức độ |
|------|--------------|--------|
| `utils/brand.js` (**TẠO MỚI**) | ~25 dòng | **CAO** — single source of truth |
| `utils/constants.js` (refactor để import từ `brand.js`) | ~10 dòng | **CAO** — `COMPANY_INFO.address` + `email` chứa "Buon Ma Thuot" + "simexcodaklak.com" |
| `tailwind.config.js` | ~40 dòng (palette block) | **CAO** — đổi token thì kéo toàn UI |
| `styles/globals.css` | ~15 dòng CSS variables `--brand-*` + `--accent-*` + **3 dòng hardcoded `rgba(20,84,163,...)`** (line 358, 2497, 2673) — focus ring + shadow | **CAO** |
| Bỏ Dancing Script khỏi `index.html` line 12 | 1 dòng | THẤP |

### 3.2. Logo & assets

| File / Folder | Hành động |
|---------------|-----------|
| `utils/assets.js` lines 5-8, 47-52 | Đổi 4 import + key `LOGOS` |
| `components/layout/Logo.jsx` lines 13, 22 | Đổi alt text |
| `assets/simexco/logos/*` | Tạo folder mới `assets/ecotech2a/logos/` và đặt 4 file mới vào |
| `index.html` lines 6, 7, 8, 9 | Đổi `<title>`, `<meta description>`, favicon paths |

### 3.3. Brand strings (UI copy)

16 file chứa hard-coded "Simexco", "SIMEXCO", "Daklak", "Buon Ma Thuot", "1993":

| File | Loại copy | Hành động |
|------|-----------|-----------|
| `components/layout/Header.jsx` | Email export@simexcodaklak.com (line 115, 120, 485) | Đổi sang `info@ecotech2a.com` |
| `components/layout/Footer.jsx` | Address Buon Ma Thuot + copyright "Simexco Daklak" | Đổi sang Dong Nai address + Ecotech 2A |
| `components/home/HomeHero.jsx` | "Vietnam Coffee & Pepper Exporter" tagline | Đổi sang Ecotech 2A tagline B2B platform |
| `components/home/HomeVisitorBanner.jsx` | "Trade fair" copy | Giữ concept, đổi brand name |
| `components/auth/AuthModal.jsx` lines 52, 53, 196, 263 | `admin@simexco.com` demo credential | Đổi sang `admin@ecotech2a.com` |
| `components/auth/AuthPage.jsx` | "Simexco Portal" heading | Đổi sang "Ecotech 2A Portal" |
| `components/cart/AddToCartButton.jsx` line 12 | `SALES_INBOX = "sales@simexcodaklak.com"` | Đổi sang `sales@ecotech2a.com` |
| `components/common/CertificationCard.jsx` lines 43, 55 | `source: "simexcodl.com.vn/sustainability"` | Đổi sang `ecotech2a.com/sustainability` |
| `components/common/StaticPage.jsx` | Slug pages (sustainability/about/contact) | Rewrite copy theo Ecotech 2A |
| `components/common/VisitorCaptureModal.jsx` | Lead capture form copy | Đổi brand voice |
| `components/portal/AccountProfilePage.jsx` line 90 | Demo email | Đổi `admin@ecotech2a.com` |
| `components/portal/AssistantPage.jsx` | AI assistant intro | Đổi tone |
| `components/portal/LoyaltyPage.jsx` | "Simexco loyalty" copy | Đổi sang Ecotech 2A |
| `components/portal/contracts/ContractTrace.jsx` line 177 | URL `simexco.com/trace/{id}` | Đổi sang `ecotech2a.com/trace/{id}` |
| `components/products/ProductDetailPage.jsx` | Mentions "Simexco Daklak source" | Đổi sang "Ecotech 2A network" hoặc generic supplier |
| `components/admin/trace/TraceFormModals.jsx` | "Simexco supply chain" | Đổi sang "Ecotech 2A supply chain" |
| `data/mockContent.js` line 269 | "Buon Ma Thuot... export@simexcodaklak.com" | Đổi address + email Ecotech 2A |

### 3.4. Comments / docs (KHÔNG đụng UI)

| File | Hành động |
|------|-----------|
| `.claude/CLAUDE.md` | Update overview, paths nếu có |
| Comments trong code (`// match simexcodl.com.vn`) | KHÔNG bắt buộc đổi — comment chỉ là history, có thể để |
| `BaoCao_Simexco_Portal.md` + `BaoCao_Simexco_Portal.docx` | Tạo bản mới cho Ecotech 2A (giữ file Simexco cũ) |

### 3.5. Product domain (coffee tone + brand string fix)

| File | Hành động |
|------|-----------|
| `components/products/ProductCard.jsx` | Thêm coffee tone variants — `kind="coffee"` dùng `coffee-*` palette cho price tag, badge, hover state |
| `components/products/CatalogPage.jsx` | Banner cà phê: giữ ảnh + dùng overlay `coffee-700/40` thay vì `brand-700/40` |
| `components/products/ProductDetailPage.jsx` | Section "Origin" cà phê: dùng coffee tone trên timeline/icon |
| `data/mockProducts.js` (**SỬA — đối ngược v1.0**) | line 68: `supplier.name: "Simexco Daklak"` → `"Ecotech 2A"` · line 101, 131, 324: rewrite 3 product descriptions bỏ chữ "Simexco" → "Ecotech 2A" hoặc tone neutral |

### 3.6. Mock data layer (MỚI — v1.1)

Các file mock data có hard-coded brand string user nhìn thấy:

| File | Số dòng đụng | Hành động |
|------|--------------|-----------|
| `data/mockUsers.js` | 6 emails (lines 9, 17, 25, 33, 41, 49) | Đổi domain `@simexcodaklak.com` → `@ecotech2a.com` |
| `data/mockDocuments.js` | line 13 | "Simexco Company Profile 2026.pdf" → "Ecotech 2A Company Profile 2026.pdf" |
| `data/mockActivityLog.js` | 4 lines (31, 41, 73, 94) | "Simexco QA team", "Simexco logistics", "Simexco extension officer" → "Ecotech 2A QA team", … |
| `data/mockCertifications.js` | lines 1-3 | Asset paths `../assets/simexco/certifications/*` → `../assets/ecotech2a/certifications/*` (cần copy 3 SVG/JPG sang folder mới) |
| `data/mockContent.js` | **~22 occurrences** (đánh giá lại v1.0 là underestimate) | Rewrite static pages copy — sustainability/about/contact. ETA tăng 0.5 ngày. |

### 3.7. localStorage keys — Policy (MỚI — v1.1)

**Quyết định: GIỮ NGUYÊN keys prefix `simexco-*`** cho 5 utils files dưới đây — KHÔNG đổi sang `ecotech2a-*`.

| File | Storage key | Lý do giữ |
|------|-------------|-----------|
| `utils/authSession.js` line 1 | `simexco-auth` | Đổi sẽ logout toàn bộ tester đang demo |
| `utils/cartStore.js` lines 14, 15 | `simexco-inquiry-list`, `simexco-inquiry-history` | Đổi sẽ làm mất giỏ hàng đang test |
| `utils/cmsStore.js` line 19 | `simexco-cms.v1.*` (prefix) | CMS data sẽ mất hết nếu đổi prefix |
| `utils/leadStore.js` line 17 | `simexco-leads` | Lead pipeline test data sẽ mất |
| `utils/navigation.js` line 7 | `simexco-route` (legacy) | Legacy fallback, không nên touch |

**Rationale:** localStorage keys là **internal identifier**, không hiển thị cho người dùng cuối. Demo còn nhiều tester đang dùng — đổi prefix sẽ làm mất context. Nếu sau này thật sự cần migrate, viết một-time migration script (đọc cũ → ghi mới → xóa cũ) trong `main.jsx`. Phase này không cần.

**Comment update bắt buộc:** thêm 1 dòng comment trong mỗi file giải thích lý do giữ key cũ:
```js
// Storage key intentionally kept as "simexco-*" for backward compat with existing demo sessions.
// Do NOT rename — see docs/REBRAND_PLAN_ECOTECH2A.md §3.7.
```

---

## 4. Roadmap — 5 phase tuần tự

### Phase 1: Brand assets & tokens (Foundation)
**Mục tiêu:** Đổi color + path assets + brand constants ở layer thấp nhất, tất cả UI tự kế thừa.
**ETA:** 0.5 ngày (giảm từ 1 — vì assets đã sẵn, không cần chuẩn bị thiết kế).

#### Tasks (thứ tự bắt buộc — depend chain)

1. **TẠO MỚI `utils/brand.js`** — single source of truth theo schema ở §2.5.
2. **Refactor `utils/constants.js`** — import từ `brand.js`, expose `COMPANY_INFO` với address + email mới. Bump `buildVersion`.
3. **Update `tailwind.config.js`** — đổi block `colors.brand`, thêm `colors.coffee`, đổi `colors.topbar`, bỏ `colors.accent.gold`.
4. **Update `styles/globals.css`** — đổi CSS variables `--brand-*`, `--topbar`, `--footer` + thêm `--coffee-*`; **fix 3 dòng hardcoded `rgba(20,84,163,*)`** (line 358, 2497, 2673) → `rgba(31,122,71,*)` (forest green tương đương).
5. **Update `utils/assets.js`** (**đơn giản hóa v1.2**):
   - Đổi tất cả `../assets/simexco/...` → `../assets/ecotech2a/...` (banners + partners + products)
   - Logo mapping (theo §0.2 quyết định #1):
     ```js
     import ecotech2aLogoFull     from "../assets/ecotech2a/logos/new logo EcoTech 2A _ no background.png";
     import ecotech2aLogoCircular from "../assets/ecotech2a/logos/new logo EcoTech 2A 2026_ circular logo.png";

     export const LOGOS = {
       full:        ecotech2aLogoFull,      // header wide / footer (transparent BG)
       mark:        ecotech2aLogoCircular,  // square mark / sidebar dark
       favicon:     ecotech2aLogoCircular,  // tab browser
       favicon180:  ecotech2aLogoCircular,  // apple touch
     };
     ```
   - **XÓA** dòng `import vision from "../assets/simexco/banners/vision.png"` (dead import, không component nào dùng) và key `BANNERS.vision`.
6. **Update `data/mockCertifications.js` lines 1-3** — đổi 3 path `../assets/simexco/certifications/*` → `../assets/ecotech2a/certifications/*`.
7. **Update `components/layout/Logo.jsx`** — đổi `alt` text "Simexco Daklak" → "Ecotech 2A JSC".
8. **Update `index.html`** — đổi `<title>`, `<meta description>`, favicon paths (trỏ về `/assets/ecotech2a/logos/new logo EcoTech 2A 2026_ circular logo.png`), bỏ Dancing Script font.

#### Verify
- `npm run dev` → trang chủ load không lỗi, màu CTA chuyển sang green.
- Header logo hiện logo Ecotech 2A circular.
- Favicon tab browser hiện đúng logo circular.
- Header utility bar (top) hiện email `info@ecotech2a.com` (từ `COMPANY_INFO`).
- Focus ring khi Tab vào input hiện viền green nhạt, không phải navy.
- Tất cả ảnh banner/partner/product render bình thường (không bị 404).
- Admin Certifications page render đủ 3 logo (usda/fairtrade/rainforest).

### Phase 2: Layout chrome (Header, Footer, Shell)
**Mục tiêu:** Mọi chrome (header/footer/sidebar) hiển thị brand Ecotech 2A.
**ETA:** 0.5 ngày.

#### Tasks

1. `components/layout/Header.jsx` — đổi 3 chỗ email + contact phone (import từ `BRAND` thay vì hardcode).
2. `components/layout/Footer.jsx` — rewrite địa chỉ Dong Nai, đổi copyright, link social (nếu có).
3. `components/layout/AuthShell.jsx` — cập nhật welcome copy nếu có brand name.
4. `components/layout/PublicShell.jsx` (**BỔ SUNG v1.1**) — line 7 comment "match simexcodl.com.vn" → "match ecotech2a.com" (chỉ comment, không user-facing nhưng giữ docs nhất quán).
5. `components/layout/PortalShell.jsx` — header sidebar logo + brand name.
6. `components/layout/AdminShell.jsx` — header sidebar logo + brand name.

#### Verify
- 3 layout (Public/Portal/Admin) đều hiển thị logo + brand name Ecotech 2A.
- Contact info xuất hiện đúng ở footer, header utility bar.
- `grep -rn "simexco\|Simexco\|SIMEXCO" components/layout/` → chỉ còn comment (nếu chấp nhận giữ), không còn UI text.

### Phase 3: Home + landing copy
**Mục tiêu:** Trang chủ + visitor capture phản ánh Ecotech 2A.
**ETA:** 1.5 ngày (tăng từ 1 — vì `mockContent.js` có ~22 occurrences cần rewrite, không phải 1 vài chỗ).

#### Tasks

1. `components/home/HomeHero.jsx` — rewrite hero title, subtitle, CTA copy.
2. `components/home/HomeVisitorBanner.jsx` — đổi "Trade fair Buon Ma Thuot" copy.
3. `components/home/HomeProducts.jsx` (nếu còn) — đổi tagline section.
4. `components/home/HomeTrust.jsx` — đổi counter (50+ projects, 200+ customers, 300+ partners, 5+ certs) theo Ecotech 2A.
5. `components/home/HomeMarkets.jsx` — đổi danh sách thị trường (nếu phù hợp).
6. `components/home/HomeCTA.jsx` — đổi CTA closing.
7. `components/home/HomeTraceFlow.jsx` — đổi tagline traceability (Ecotech 2A có WebGIS EUDR — khớp luôn).
8. `data/mockContent.js` — rewrite **22 occurrences** static pages copy (sustainability/about/contact + meta tags per page).

#### Verify
- Trang chủ kể đúng câu chuyện Ecotech 2A.
- Stats counter đúng số liệu (50/200/300/5).
- Lead form gửi tới `sales@ecotech2a.com`.
- Open `/sustainability`, `/about`, `/contact` (nếu còn enabled) → copy mới, không còn "Simexco" / "Buon Ma Thuot".
- Meta tags (`<title>`, OG description) per static page đã update.

### Phase 3.5: Mock data layer
**Mục tiêu:** Loại bỏ "Simexco" trong mock data hiển thị cho user/admin/customer.
**ETA:** 0.5 ngày.

> Note v1.2: `mockCertifications.js` đã được xử lý trong Phase 1 task 6 — không lặp ở đây.

#### Tasks

1. `data/mockUsers.js` — đổi 6 email staff `@simexcodaklak.com` → `@ecotech2a.com` (line 9, 17, 25, 33, 41, 49).
2. `data/mockDocuments.js` line 13 — `"Simexco Company Profile 2026.pdf"` → `"Ecotech 2A Company Profile 2026.pdf"`.
3. `data/mockActivityLog.js` — đổi 4 actor strings (line 31, 41, 73, 94): "Simexco QA team" → "Ecotech 2A QA team", v.v.

#### Verify
- Admin Users page hiển thị danh sách 6 staff với email mới.
- Admin Documents page có file "Ecotech 2A Company Profile 2026.pdf".
- Activity feed (nếu hiển thị) actor names đã đổi.

### Phase 4: Portal + Admin copy
**Mục tiêu:** Khu vực đã đăng nhập đúng brand voice.
**ETA:** 0.5 ngày.

#### Tasks

1. `components/auth/AuthModal.jsx` — đổi demo credential text + email placeholder.
2. `components/auth/AuthPage.jsx` — đổi headline.
3. `components/portal/AccountProfilePage.jsx` — đổi demo email.
4. `components/portal/AssistantPage.jsx` — đổi intro AI assistant ("Ecotech 2A Insights").
5. `components/portal/LoyaltyPage.jsx` — đổi program name.
6. `components/portal/contracts/ContractTrace.jsx` — đổi URL pattern `ecotech2a.com/trace/{id}`.
7. `components/admin/trace/TraceFormModals.jsx` — đổi mentions.
8. `components/cart/AddToCartButton.jsx` line 12 — đổi `SALES_INBOX`.
9. `components/common/CertificationCard.jsx` lines 43, 55 — đổi source URL.

#### Verify
- Login với `admin@ecotech2a.com / admin` hoạt động.
- Portal dashboard hiển thị "Ecotech 2A Insights" (không còn "Simexco").
- Admin CMS title đúng brand.

### Phase 5: Product domain (coffee tone preserve)
**Mục tiêu:** Cà phê dùng tone nâu, các sản phẩm khác (pepper) dùng default brand green.
**ETA:** 0.5 ngày.

#### Tasks

1. `components/products/ProductCard.jsx` — conditional tone:
   - `kind="coffee"` → dùng `coffee-50` cho card hover bg, `coffee-700` cho price text accent, `coffee-300` cho border highlight.
   - `kind="pepper"` → giữ default (brand green).
2. `components/products/CatalogPage.jsx` — banner cà phê overlay từ `brand-700/40` → `coffee-700/40`.
3. `components/products/ProductDetailPage.jsx` — Origin section coffee dùng coffee tone cho timeline marker, badge.
4. `components/cart/CartDrawer.jsx` (đã có gating) — confirm "Login to view price" button không bị đụng (giữ green chính).

#### Verify
- Catalog: cà phê card có viền/hover nâu, pepper card có viền/hover xanh.
- Detail cà phê: timeline marker nâu.
- Detail pepper: timeline marker xanh.

---

## 5. Risk & rollback

### 5.1. Rủi ro

| Rủi ro | Mức độ | Mitigation |
|--------|--------|------------|
| Color contrast WCAG AA bị fail sau khi đổi | TRUNG BÌNH | Test cả `brand-500` (white text) và `brand-700` (white text) ở Chrome DevTools Lighthouse trước khi merge |
| Mã hex Ecotech 2A khác đề xuất | THẤP | Đặt hex trong 1 chỗ duy nhất (tailwind config + CSS vars) — đổi 1 lần áp dụng all |
| Logo aspect ratio khác Simexco → vỡ layout header | TRUNG BÌNH | Trong `Logo.jsx`, dùng `height: size, width: "auto"` — auto scale theo ratio |
| Copy mất chất lượng tiếng Anh khi rewrite | TRUNG BÌNH | Sau Phase 3, nhờ `copywriter-seo` agent review microcopy |
| Trang Admin Certifications (mới merge) bị regression | THẤP | Test smoke Phase 4 |
| Comment cũ "// match simexcodl.com.vn" gây nhầm lẫn cho dev sau | THẤP | Không bắt buộc đổi, ưu tiên UI |

### 5.2. Rủi ro bổ sung (v1.1 — từ review)

| Rủi ro | Mức độ | Mitigation |
|--------|--------|------------|
| `globals.css` hardcoded `rgba(20,84,163,*)` ở 3 dòng (focus ring, shadow) — không kế thừa CSS variable | TRUNG BÌNH | Đã add task fix trong Phase 1 task 5 |
| Banner/hero images vẫn là ảnh nhà máy cà phê Simexco (`factory-hero.jpg`, `coffee-journey.jpg`, `warehouse.jpg`, …) | TRUNG BÌNH | **Quyết định cần chốt §7 câu hỏi #6** — out of scope v1 vs. thay ảnh agritech |
| **Partner logos (11 logos Nestlé, Lavazza, Mondelez, Olam, McCormick, …)** — là partner của Simexco, không phải Ecotech 2A | **CAO** | **Quyết định cần chốt §7 câu hỏi #7** — giữ demo / xóa section / thay bằng Ecotech 2A partners |
| SEO/OG meta tags per static page (trong `mockContent.js`) | THẤP | Đã cover trong Phase 3 task 8 |
| Vercel custom domain (nếu có) | THẤP | Ngoài scope frontend code — ghi note vào Phase deploy |
| Lighthouse a11y score drop sau đổi contrast | THẤP | Quality gate cuối có check |

### 5.3. Rollback plan

- Commit Phase 1 riêng (chỉ tokens + assets + brand.js) → nếu sai có thể `git revert` 1 commit, không phá layout.
- Phase 2-5 mỗi phase 1 commit độc lập, message format: `chore(rebrand): phase N — <scope>`.
- Branch name: `feature/rebrand-ecotech2a` (off `Merge1`).
- Trước khi merge về `Merge1`, deploy preview lên Vercel, demo cho sếp duyệt.

---

## 6. Checklist tổng — 6 phase (v1.1)

### Phase 1 — Foundation
- [x] ~~Lấy 4 file logo~~ → Chị đã có 3 file trong `assets/ecotech2a/logos/`
- [x] ~~Copy 3 cert logos~~ → Đã có sẵn trong `assets/ecotech2a/certifications/`
- [ ] Confirm hex codes chính thức (hoặc dùng đề xuất `#1f7a47`)
- [ ] **TẠO** `utils/brand.js`
- [ ] **REFACTOR** `utils/constants.js` (import từ `brand.js`)
- [ ] Đổi `tailwind.config.js` palette
- [ ] Đổi `styles/globals.css` CSS variables
- [ ] **FIX** 3 dòng hardcoded `rgba(20,84,163,*)` trong globals.css
- [ ] **REWRITE** `utils/assets.js` — đổi path simexco→ecotech2a, map LOGOS từ 3 file logo
- [ ] **PATCH** `data/mockCertifications.js` lines 1-3 — đổi path cert (gộp Phase 3.5 → Phase 1)
- [ ] Đổi `components/layout/Logo.jsx` alt text
- [ ] Đổi `index.html` title + meta + favicon path

### Phase 2 — Chrome
- [ ] `Header.jsx` — contact info (import từ BRAND)
- [ ] `Footer.jsx` — address + copyright
- [ ] `AuthShell.jsx`
- [ ] `PublicShell.jsx` — update comment header
- [ ] `PortalShell.jsx` — brand text
- [ ] `AdminShell.jsx` — brand text

### Phase 3 — Home
- [ ] `HomeHero.jsx` — tagline + CTA
- [ ] `HomeVisitorBanner.jsx`
- [ ] `HomeProducts.jsx`
- [ ] `HomeTrust.jsx` — stats counter (50/200/300/5)
- [ ] `HomeMarkets.jsx`
- [ ] `HomeCTA.jsx`
- [ ] `HomeTraceFlow.jsx`
- [ ] `data/mockContent.js` — static pages (22 occurrences)

### Phase 3.5 — Mock data
- [ ] `data/mockUsers.js` — 6 emails
- [ ] `data/mockDocuments.js` — file name
- [ ] `data/mockActivityLog.js` — 4 actor names
- [x] ~~`data/mockCertifications.js`~~ → gộp vào Phase 1 task 9

### Phase 4 — Portal + Admin
- [ ] `AuthModal.jsx` — demo credential
- [ ] `AuthPage.jsx`
- [ ] `AccountProfilePage.jsx`
- [ ] `AssistantPage.jsx`
- [ ] `LoyaltyPage.jsx`
- [ ] `ContractTrace.jsx` — URL pattern
- [ ] `TraceFormModals.jsx`
- [ ] `AddToCartButton.jsx` — `SALES_INBOX` (import từ BRAND)
- [ ] `CertificationCard.jsx` — source URL
- [ ] 5 utils localStorage files — **CHỈ thêm comment** giải thích keep key

### Phase 5 — Product tone
- [ ] `ProductCard.jsx` — conditional coffee tone (kind="coffee")
- [ ] `CatalogPage.jsx` — banner overlay (coffee section)
- [ ] `ProductDetailPage.jsx` — timeline marker tone
- [ ] `data/mockProducts.js` — supplier name + 3 product descriptions
- [ ] Smoke test cart + checkout không bị đụng tone

### Quality gates
- [ ] `grep -rni "simexco\|daklak\|buon ma thuot" components/ data/ utils/ App.jsx | grep -v node_modules | grep -v _legacy` → chỉ còn comment (đã agree giữ), KHÔNG còn UI text
- [ ] `npm run build` pass không warning lạ
- [ ] Lighthouse accessibility ≥ 90 (contrast OK với green `#1f7a47`)
- [ ] Test 3 vai trò (Guest/Customer/Admin) end-to-end
- [ ] Mobile + tablet responsive không vỡ
- [ ] Test 5 ngữ cảnh tester quan trọng: existing localStorage demo (`simexco-auth`) vẫn login được, giỏ hàng cũ không mất
- [ ] Decision §7.6 (banner photos) + §7.7 (partner logos) đã thực hiện
- [ ] Deploy Vercel preview → demo sếp duyệt
- [ ] Merge `feature/rebrand-ecotech2a` → `Merge1`

---

## 7. Cần chị xác nhận trước khi code (v1.2 — gần như đã chốt hết)

Hầu hết quyết định đã được chốt trong §0.2. Chỉ còn các điểm sau cần chị OK trước khi tôi bắt đầu code Phase 1:

1. **Mã hex primary `#1f7a47`** — chị có brand color guide Ecotech 2A chính thức không, hay OK dùng đề xuất forest green này?
2. **Logo mapping** (§0.2 quyết định #1) — chị OK với:
   - File `_no background.png` cho header + footer
   - File `circular logo.png` cho mark + favicon
   - File `.jpg` 4.3 MB không dùng trực tiếp
3. **Static pages copy** (`sustainability/about/contact` trong `mockContent.js`) — rewrite **full** theo brand voice Ecotech 2A (Net Zero, EUDR, WebGIS) hay chỉ replace tên + email?

Các điểm sau **đã chốt** trong §0.2, chị xác nhận lại nếu khác:

- Logo: dùng file `_no background.png` + `circular logo.png` đã có
- Banners + Partners + Products: **giữ nguyên** (đã copy sang `assets/ecotech2a/`)
- Sản phẩm demo: **giữ cà phê + tiêu**
- Email demo: `admin@ecotech2a.com`
- localStorage keys: **giữ** prefix `simexco-*`

---

## 8. Files-at-glance — chuẩn bị code (v1.1)

**ETA tổng v1.2:** ~**3.5 ngày** (giảm 0.5 ngày so với v1.1 vì assets đã sẵn).
- Phase 1: 0.5 ngày (giảm từ 1)
- Phase 2: 0.5 ngày
- Phase 3: 1.5 ngày
- Phase 3.5: 0.5 ngày
- Phase 4: 0.5 ngày
- Phase 5: 0.5 ngày (gồm `mockProducts.js`)

```
SỬA TRONG PHASE 1 (Foundation):
  utils/brand.js                   (TẠO MỚI — single source of truth)
  utils/constants.js               (REFACTOR — import từ brand.js)
  tailwind.config.js              ─┐
  styles/globals.css               │  Token & theme
  utils/assets.js                  │  + fix 3 dòng hardcoded rgba(20,84,163,*)
  components/layout/Logo.jsx       │
  index.html                      ─┘

SỬA TRONG PHASE 2 (Chrome):
  components/layout/Header.jsx        ─┐
  components/layout/Footer.jsx         │  Layout chrome
  components/layout/AuthShell.jsx      │
  components/layout/PortalShell.jsx    │
  components/layout/AdminShell.jsx    ─┘

SỬA TRONG PHASE 3 (Home + copy):
  components/home/HomeHero.jsx        ─┐
  components/home/HomeVisitorBanner.jsx│
  components/home/HomeProducts.jsx     │  Landing & home
  components/home/HomeTrust.jsx        │
  components/home/HomeMarkets.jsx      │
  components/home/HomeCTA.jsx          │
  components/home/HomeTraceFlow.jsx    │
  data/mockContent.js                 ─┘

SỬA TRONG PHASE 3.5 (Mock data — MỚI v1.1):
  data/mockUsers.js          (6 emails)
  data/mockDocuments.js      (file name)
  data/mockActivityLog.js    (4 actors)
  data/mockCertifications.js (3 import paths)

SỬA TRONG PHASE 4 (Portal & admin):
  components/auth/AuthModal.jsx          ─┐
  components/auth/AuthPage.jsx            │
  components/portal/AccountProfilePage.jsx│
  components/portal/AssistantPage.jsx     │  Portal & admin copy
  components/portal/LoyaltyPage.jsx       │
  components/portal/contracts/ContractTrace.jsx
  components/admin/trace/TraceFormModals.jsx
  components/cart/AddToCartButton.jsx     │  (import SALES_INBOX từ BRAND)
  components/common/CertificationCard.jsx│
  components/common/StaticPage.jsx        │
  components/common/VisitorCaptureModal.jsx
                                          ─┘
  + CHỈ THÊM COMMENT (không đổi logic):
  utils/authSession.js       (giữ "simexco-auth")
  utils/cartStore.js         (giữ "simexco-inquiry-*")
  utils/cmsStore.js          (giữ "simexco-cms.v1.*")
  utils/leadStore.js         (giữ "simexco-leads")
  utils/navigation.js        (giữ "simexco-route" legacy)

SỬA TRONG PHASE 5 (Product tone + brand):
  components/products/ProductCard.jsx           ─┐
  components/products/CatalogPage.jsx            │  Product domain
  components/products/ProductDetailPage.jsx      │
  data/mockProducts.js                          ─┘  (supplier name + 3 descriptions)

THÊM MỚI (chỉ 1 file code — assets đã có v1.2):
  utils/brand.js                                      (single source of truth)

ĐÃ CÓ SẴN — KHÔNG CẦN TẠO (chị đã copy v1.2):
  assets/ecotech2a/logos/new logo EcoTech 2A 2026.jpg                       (hi-res reference)
  assets/ecotech2a/logos/new logo EcoTech 2A 2026_ circular logo.png       (mark + favicon)
  assets/ecotech2a/logos/new logo EcoTech 2A _ no background.png            (header + footer)
  assets/ecotech2a/banners/* (7 file)
  assets/ecotech2a/certifications/* (3 file)
  assets/ecotech2a/partners/* (11 file)
  assets/ecotech2a/products/* (6 file)

GIỮ NGUYÊN (KHÔNG ĐỤNG):
  assets/simexco/*                     // Để lại làm reference, có thể xóa sau v1
  components/ui/*                       // Generic primitives
  components/cart/CartDrawer.jsx (đã sửa)
  components/cart/InquiryForm.jsx (đã sửa)
  utils/router.jsx (đã sửa)
  utils/routes.js (đã sửa)
  utils/cmsHooks.js
  data/mockContracts.js                 // Không có brand string user-facing
```

---

## 9. Mockup nhanh — trước/sau (text only)

### Header (Public)
```
TRƯỚC:
┌─ ☎ +84 262 3950 787 · ✉ export@simexcodaklak.com ─ EN ─┐
│  [Simexco Daklak logo] | Products  Prices  Sustain… │
└─────────────────────────────────────────────────────┘

SAU:
┌─ ☎ +84 976 888 438 · ✉ info@ecotech2a.com ─ EN ───┐
│  [ECOTECH 2A logo]    | Products  …               │
└────────────────────────────────────────────────────┘
```

### Hero
```
TRƯỚC:
  H1: Vietnam Coffee & Pepper Export Platform
  Sub: Established 1993 · EUDR-ready · 125 countries
  CTA: Request Quote

SAU:
  H1: Digital Trade Platform for Sustainable Agriculture
  Sub: WebGIS · EUDR · GHG Traceability · Net Zero Ready
  CTA: Request Quote
```

### Product card (coffee)
```
TRƯỚC (navy theme):
  [Bean photo]
  Robusta Natural Specialty · Daklak
  $3,820/MT       [Request sample · NAVY]

SAU (coffee theme — chỉ card cà phê):
  [Bean photo]
  Robusta Natural Specialty · Highland origin
  $3,820/MT       [Request sample · COFFEE BROWN]
```

### Footer
```
TRƯỚC:
  SIMEXCO DAKLAK
  Buon Ma Thuot, Daklak, Vietnam
  Estd. 1993 · © 2026 Simexco Daklak

SAU:
  ECOTECH 2A JSC
  C19-20, Lane 40, Nguyen Du Street, Dong Nai City, Vietnam
  Estd. 2020 · © 2026 Eco Technology 2A JSC
```

---

*Plan version 1.2 — 2026-05-11. Cập nhật sau khi chị cung cấp folder `assets/ecotech2a/` (đầy đủ banners/certs/partners/products) + 3 file logo. Plan đơn giản hóa: scope chính giờ là **path swap + token swap + copy rewrite**, không cần chuẩn bị thiết kế. ETA 4d → 3.5d. Đợi xác nhận §7 (3 câu còn lại).*
