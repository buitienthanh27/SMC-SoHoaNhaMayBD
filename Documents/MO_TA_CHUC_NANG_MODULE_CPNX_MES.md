# MÔ TẢ CHỨC NĂNG MODULE — CPNX-MES v1.2

**Dự án:** Số hóa Nhà máy Chế biến Cà phê Nhân Xanh  
**Khách hàng:** SMC (Công ty con của Simexco)  
**Phiên bản:** v1.2 — 19/05/2026  
**Cập nhật:** Bổ sung chi tiết Lô xuất hàng (CargoList, Container, Booking) từ Q&A #11

---

## TỔNG QUAN HỆ THỐNG

### Mục tiêu kinh doanh
CPNX-MES là hệ thống điều hành sản xuất (Manufacturing Execution System) dành riêng cho nhà máy chế biến cà phê nhân xanh, giải quyết các vấn đề cốt lõi:

| Vấn đề hiện tại | Giải pháp CPNX-MES |
|-----------------|-------------------|
| Không truy xuất được nguồn gốc từ bao thành phẩm về xe/vườn | Chuỗi định danh không đứt đoạn: Vườn → Xe → Silo → Lot → Bao |
| Ghi chép thủ công, dễ sai sót | Tích hợp thiết bị IoT (cân, ẩm kế, camera) ghi tự động |
| Khó tuân thủ EUDR (quy định phá rừng EU) | GPS polygon vườn + đối soát vệ tinh tự động |
| Không biết yield thực tế từng công đoạn | Theo dõi realtime yield/loss tại mỗi máy |
| Chênh lệch tồn kho giữa sổ sách và thực tế | Module đối chiếu tự động + phê duyệt KCS |

### Kiến trúc Module

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CPNX-MES v1.1                               │
├─────────────────────────────────────────────────────────────────────┤
│  TỔNG QUAN          │  NHẬP LIỆU    │  SẢN XUẤT                    │
│  • Dashboard        │  • Tiếp nhận  │  • Kế hoạch ca               │
│  • Bản đồ truy xuất │    xe         │  • Nhật ký mẻ                │
│                     │               │  • Quản lý WIP ★             │
│                     │               │  • Worklist KCS              │
├─────────────────────┼───────────────┼──────────────────────────────┤
│  ĐÓNG GÓI & XUẤT    │  KHO & TỒN KHO                               │
│  • Đóng bao         │  • Sơ đồ vị trí kho ★                        │
│  • Xuất ước tính ★  │  • Silo & Kho NL                             │
│  • Lệnh xuất hàng   │  • Kho thành phẩm                            │
│                     │  • Chuyển kho nội bộ ★                       │
│                     │  • Đối chiếu tồn kho ★                       │
├─────────────────────┴───────────────────────────────────────────────┤
│  TRUY XUẤT          │  CHỨNG NHẬN          │  BÁO CÁO              │
│  • Truy xuôi/ngược  │  • Kho minh chứng    │  • Hao hụt & Yield    │
│  • Phả hệ lô        │  • EUDR Compliance   │  • Master data        │
│  • Quét QR công     │  • Hồ sơ Audit       │                       │
│    khai             │                      │                       │
└─────────────────────────────────────────────────────────────────────┘
                              ★ = Module mới v1.1
```

---

## NHÓM 1: TỔNG QUAN

### 1.1 Dashboard — Bảng điều hành

**Vị trí:** Sidebar > TỔNG QUAN > Dashboard  
**Use Case:** UC-00

#### Chức năng chính
Dashboard cung cấp cái nhìn tổng quan về vận hành nhà máy trong ngày/tuần/tháng:

| Thành phần | Mô tả | Đáp ứng nhu cầu |
|------------|-------|-----------------|
| **KPI Cards** | 6 chỉ số chính: Xe nhập, Lot đang chế biến, Yield tổng, Lot HOLD, Tồn kho TP, Bao đã quét QR | Ban giám đốc nắm tình hình sản xuất trong 10 giây |
| **Hero Banner** | Hiển thị sản lượng tháng (14.500 tấn), trạng thái EUDR, roadmap Net Zero | Khẳng định năng lực với khách hàng quốc tế |
| **Biểu đồ Yield** | Chart.js theo dõi yield 7 ngày qua theo công đoạn | Phát hiện sớm máy/công đoạn có vấn đề |
| **Cảnh báo** | 4 loại: Đỏ (critical), Vàng (warning), Xanh dương (info), Xanh lá (OK) | Không bỏ sót lô hàng cần xử lý |
| **Bảng xe hôm nay** | Danh sách xe vào cổng với đầy đủ thông tin: BSX, nông hộ, vùng trồng, ẩm, tạp chất, silo đổ, trạng thái | Theo dõi realtime hoạt động tiếp nhận |

#### Giá trị kinh doanh
- **Tiết kiệm thời gian:** Giám đốc không cần gọi điện hỏi từng bộ phận
- **Ra quyết định nhanh:** Thấy ngay Lot HOLD cần xử lý, máy có yield thấp
- **Minh bạch với đối tác:** Dashboard có thể share cho khách hàng XK xem trạng thái đơn hàng

---

### 1.2 Bản đồ truy xuất — Core Traceability

**Vị trí:** Sidebar > TỔNG QUAN > Bản đồ truy xuất  
**Use Case:** UC-50, UC-51

#### Chức năng chính
Module cốt lõi cho phép truy xuất **2 chiều** (xuôi và ngược) toàn bộ chuỗi cung ứng:

```
VƯỜN/LÔ ←→ XE CÂN ←→ SILO ←→ LOT GỐC ←→ CÔNG ĐOẠN ←→ LOT CON ←→ BAO TP ←→ KHÁCH HÀNG
   │                                                                        │
   └────────────────────── Truy xuất 2 chiều ──────────────────────────────┘
```

| Thành phần | Mô tả | Đáp ứng nhu cầu |
|------------|-------|-----------------|
| **Tra cứu đa tiêu chí** | Tìm theo: HarvestEvent, Vườn/Lô, Phiếu cân, Mã Lot, Mã Bao QR, Nông hộ | Tìm nhanh từ bất kỳ thông tin nào khách hàng cung cấp |
| **Trace Flow Visual** | 8 bước pipeline dạng cards ngang có thể click | Dễ hiểu cho cả người không chuyên |
| **Timeline đầy đủ** | Liệt kê 32+ sự kiện theo dòng thời gian từ hái cherry đến xuất khẩu | Đáp ứng audit EUDR/4C/RA yêu cầu chi tiết |
| **QR Card** | Mã QR + thông tin chi tiết bao (SKU, Lot, Net, Vườn %, Chứng nhận) | Khách XK quét QR tự xem nguồn gốc |
| **Bản đồ GPS** | Polygon vùng trồng EUDR với tọa độ chính xác | Minh chứng không phá rừng |
| **Bảng CCP đã pass** | Checklist 5 CCP (0-4) với trạng thái | Đảm bảo an toàn thực phẩm |

#### Giá trị kinh doanh
- **EUDR Compliance:** Đáp ứng 100% yêu cầu truy xuất nguồn gốc của EU
- **Giảm thời gian audit:** Từ 2-3 ngày xuống còn 30 phút (tự động xuất hồ sơ)
- **Tăng giá bán:** Cà phê có truy xuất rõ ràng bán giá cao hơn 5-15%
- **Phản hồi sự cố nhanh:** Nếu phát hiện lô có vấn đề, truy ngược ngay đến vườn

---

## NHÓM 2: NHẬP LIỆU

### 2.1 Tiếp nhận xe — Gate Entry

**Vị trí:** Sidebar > NHẬP LIỆU > Tiếp nhận xe  
**Use Case:** UC-01

#### Quy trình 3 giai đoạn (theo infographic SMC)

##### Giai đoạn 1: Trạm cân — Dữ liệu tự động
| Thiết bị | Dữ liệu thu | Tự động |
|----------|-------------|---------|
| Camera cổng (OCR) | Biển số xe | ✅ |
| Đầu đọc RFID | Thẻ xe/NCC | ✅ |
| Cân điện tử Mettler | Gross/Tare/Net | ✅ |
| Hệ thống | Giờ vào, Mã phiếu tự sinh | ✅ |

**Đồng bộ FMS:** Khi xe đến cổng, hệ thống tự động đồng bộ HarvestEvent từ FMS (Farm Management System) để gắn kết với lô thửa vườn đã hái.

##### Giai đoạn 2: KCS Entry — Kiểm chất lượng trên Tablet
| Chỉ tiêu | Ngưỡng HACCP | Nhập trên |
|----------|--------------|-----------|
| Ẩm Kett | ≤ 180 (15%) | Tablet + đồng bộ máy đo ẩm |
| Tạp chất (rác/đá/cuống) | ≤ 3% | Tablet |
| Đen vỡ | ≤ 8% | Tablet |
| Mốc | ≤ 1.5% | Tablet |
| Ảnh mẫu | ≥ 2 ảnh | Camera tablet |
| Mẫu lưu | ≥ 300g/6 tháng | Ghi mã mẫu |

**Tạo Lot ID:** Hệ thống tự động sinh Lot ID gắn kết với phiếu cân, mọi thao tác sau này đều truy về Lot ID này.

##### Giai đoạn 3: Lưu kho & Chế biến sơ cấp
- Định tuyến lô NL theo 3 phương án: Sàng→Silo, Trực tiếp kho NL, Cách ly chờ duyệt
- Cảnh báo trộn lô (blend warning) nếu silo đã chứa NL từ supplier khác
- In QR nhãn cho từng bao 60kg

#### Giá trị kinh doanh
- **Giảm 90% nhập liệu thủ công:** Thiết bị IoT tự động ghi
- **Không bỏ sót xe vào:** Camera + RFID bắt 100% xe
- **Đảm bảo CCP-0:** Kiểm tra chất lượng ngay tại cổng, không nhận hàng kém
- **Đồng bộ ERP realtime:** Dữ liệu cân vào sổ kế toán ngay lúc xe vào

---

## NHÓM 3: SẢN XUẤT

### 3.1 Kế hoạch ca — Production Planning

**Vị trí:** Sidebar > SẢN XUẤT > Kế hoạch ca · SX  
**Use Case:** UC-10, UC-11

#### Chức năng chính

| Thành phần | Mô tả | Đáp ứng nhu cầu |
|------------|-------|-----------------|
| **Bảng phân ca** | Grid Máy × Worker × Lot với tiến độ thanh bar | Quản đốc biết ai đang làm gì |
| **Lệnh sản xuất (PO)** | Khởi tạo từ NL silo → dây chuyền → SKU đầu ra | Theo dõi toàn bộ lệnh từ đầu đến cuối |
| **Hàng đợi lot** | Queue lot chờ chế biến với mức ưu tiên (Khẩn/Cao/Thường) | Không bỏ sót lot cần xử lý gấp |
| **Worker check-in** | Danh sách worker chưa check-in đầu ca | Đảm bảo đủ nhân lực |
| **Phê duyệt SPLIT/OVERRIDE** | Request từ KCS khi cần tách lot hoặc bypass ngưỡng | Kiểm soát chất lượng |

#### Luồng hoạt động
```
Quản đốc mở Lệnh SX → Chọn NL từ Silo → Chọn dây chuyền → Gán Worker × Máy
                                                              ↓
Worker check-in máy đầu ca → Hệ thống load đúng ProcessStageTemplate → Làm việc
```

---

### 3.2 Nhật ký mẻ — Batch Recording

**Vị trí:** Sidebar > SẢN XUẤT > Nhật ký mẻ  
**Use Case:** UC-21

#### Chức năng chính

**Concept Schema-Driven Form:**
- Worker check-in máy đầu ca (ví dụ DRY-02)
- Hệ thống biết máy DRY-02 = loại dryer → load template GMP03 (Sấy)
- Form tự động render các trường phù hợp: Nhiệt độ buồng, Thời gian, Số lần đảo, Ẩm đầu/cuối

| Trường cố định (mọi mẻ) | Trường schema-driven (theo máy) |
|------------------------|--------------------------------|
| Khối lượng vào (kg) | Nhiệt độ buồng (°C) — máy sấy |
| Khối lượng ra (kg) | Số hạt đen/nâu (%) — color sorter |
| Hao hụt (kg) | Điểm cupping — bàn cupping |
| Yield (auto calculate) | Áp suất (bar) — máy hấp |

#### Auto-Pass CCP
- Nếu yield ≥ ngưỡng VÀ các chỉ tiêu đạt → **tự động pass CCP**, không cần KCS xác nhận
- Nếu dưới ngưỡng → đẩy vào Worklist KCS

#### Giá trị kinh doanh
- **Worker không cần biết HACCP code:** Chỉ cần check-in máy, form tự hiển thị đúng
- **Giảm lỗi nhập sai:** Form validation + range check tự động
- **Tự động tính yield:** Không cần tính tay, giảm sai số

---

### 3.3 Quản lý WIP — Work In Progress ★ MỚI

**Vị trí:** Sidebar > SẢN XUẤT > Quản lý WIP  
**Use Case:** UC-52

#### Vấn đề giải quyết
- Hàng đang trên máy/băng chuyền (WIP) không được theo dõi
- Cuối ca không biết chính xác loss là bao nhiêu
- Không clear được hàng tồn trên máy khi đổi lot

#### Chức năng chính

| Thành phần | Mô tả | Công thức |
|------------|-------|-----------|
| **KPI Cards** | Tổng WIP hiện tại, Loss ca trước, Máy đang hoạt động | — |
| **Bảng WIP theo máy** | Mỗi dòng: Máy, Lot đầu vào, Nạp vào, Xuất ra, Tồn máy, Loss | Loss = Nạp − Xuất − Tồn |
| **Nút Nạp hàng vào máy** | Ghi nhận khi đưa lot mới vào máy | +qty_loaded |
| **Nút Kết thúc ca** | Công nhân cân hàng còn trên máy | Set qty_remaining, tính loss |

#### Quy trình kết ca
```
Công nhân cân hàng tồn trên máy (qty_remaining)
        ↓
Hệ thống tính: Loss = qty_loaded − qty_output − qty_remaining
        ↓
So sánh với định mức loss (0.5%)
        ↓
Nếu vượt ngưỡng → Cảnh báo cho Quản đốc/KCS
```

#### Giá trị kinh doanh
- **Biết chính xác loss từng ca:** Không còn "bốc hơi" không rõ nguyên nhân
- **Quy trách nhiệm:** Mỗi ca có Worker gắn với máy, loss gắn với ca
- **Tối ưu vận hành:** Máy nào loss cao → kiểm tra bảo trì

---

### 3.4 Worklist KCS — Quality Control

**Vị trí:** Sidebar > SẢN XUẤT > Worklist KCS  
**Use Case:** UC-30, UC-31

#### Chức năng chính
KCS không cần mở từng form GMP — hệ thống tổng hợp danh sách việc cần kiểm:

| Tab | Nội dung | Mô tả |
|-----|----------|-------|
| **Cần kiểm** | Badge đỏ hiện số lượng | Lot/xe đang chờ KCS lấy mẫu |
| **Đang chờ kết quả** | Đã lấy mẫu, chờ phân tích | Ví dụ: cupping cần 30 phút |
| **Đã kiểm hôm nay** | Lịch sử ca | Review lại quyết định |
| **Mẫu lưu** | Quản lý mẫu lưu 6 tháng | Theo yêu cầu HACCP |

#### Form lấy mẫu Template-Driven
- Mỗi CCP có form riêng: CCP-0 (Tiếp nhận), CCP-1 (Sấy), CCP-3 (Color), CCP-4 (Sau bóng)
- Quyết định: Đạt / Tái chế / Loại / Hạ phẩm
- Ký số điện tử + đính ảnh mẫu

---

## NHÓM 4: ĐÓNG GÓI & XUẤT

### 4.1 Đóng bao & In nhãn

**Vị trí:** Sidebar > ĐÓNG GÓI & XUẤT > Đóng bao & In nhãn  
**Use Case:** UC-40, UC-41

#### Chức năng chính
- Mỗi bao có **BagItem ID** riêng biệt (ví dụ: BAG-20260507-001423)
- In nhãn QR qua máy in Zebra (ZPL format)
- QR chứa link truy xuất về Lot và xe gốc
- Gắn bao vào Pallet, Pallet vào vị trí kho

---

### 4.2 Xuất hàng ước tính ★ MỚI

**Vị trí:** Sidebar > ĐÓNG GÓI & XUẤT > Xuất hàng ước tính  
**Use Case:** UC-25

#### Vấn đề giải quyết
- Xe tải vào cân chính xác tạo **Lot BULK** (ví dụ: 15.600 kg)
- Công nhân lấy hàng từ Lot BULK theo số bao (ước tính ~60kg/bao)
- Không thể cân chính xác từng lần lấy → chênh lệch tích lũy
- Cuối kỳ không biết Lot BULK thực sự còn bao nhiêu

#### Chức năng chính

| Thành phần | Mô tả |
|------------|-------|
| **Danh sách Lot BULK** | Các lot từ xe tải, hiện khối lượng gốc |
| **Phiếu xuất ước tính** | Ghi: Mã phiếu, Lot nguồn, Số bao, KL ước tính, Người lấy, Giờ |
| **Tổng hợp theo Lot BULK** | So sánh: KL gốc vs Tổng xuất ước tính → Còn lại (ước tính) |
| **Cảnh báo chênh lệch** | Nếu Còn lại < 0 hoặc chênh lớn → chip đỏ báo động |

#### Quy trình
```
Xe tải cân chính xác → Tạo Lot BULK (15.600 kg)
        ↓
Công nhân A lấy 25 bao → Phiếu EST-001 (1.500 kg ước tính)
Công nhân B lấy 30 bao → Phiếu EST-002 (1.800 kg ước tính)
        ↓
Tổng xuất ước tính: 3.300 kg → Còn lại ước tính: 12.300 kg
        ↓
Định kỳ: Cân kiểm thực tế Lot BULK → So sánh với số liệu ước tính
        ↓
Chênh lệch ≤2%: Auto approve | >2%: KCS Leader duyệt
```

#### Giá trị kinh doanh
- **Không cần cân từng lần lấy:** Tiết kiệm thời gian, không tắc nghẽn
- **Vẫn kiểm soát được hàng tồn:** Đối chiếu định kỳ phát hiện chênh lệch
- **Quy trách nhiệm:** Mỗi phiếu xuất có người lấy, dễ truy vấn

---

### 4.3 Lệnh xuất hàng (Lô xuất / CargoList) ★ CẬP NHẬT

**Vị trí:** Sidebar > ĐÓNG GÓI & XUẤT > Lệnh xuất hàng  
**Use Case:** UC-50, UC-51

#### Vấn đề giải quyết
- Khách hàng cần quản lý toàn bộ quy trình xuất khẩu từ hợp đồng → container → tàu
- Cần truy xuất ngược từ lô xuất về nguồn gốc vườn (EUDR compliance)
- Nhiều chứng từ cần liên kết: Invoice, B/L, C/O, Phyto

#### Mô hình dữ liệu (Cập nhật từ khảo sát Q&A #11)

```
┌───────────────┐     ┌───────────────┐     ┌───────────────┐
│   CONTRACT    │ ──▶ │  CARGO LIST   │ ──▶ │   BOOKING     │
│   (Hợp đồng)  │     │  (Lô xuất)    │     │  (Tàu/Vessel) │
└───────────────┘     └───────┬───────┘     └───────────────┘
                              │
           ┌──────────────────┼──────────────────┐
           ▼                  ▼                  ▼
    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
    │ CONTAINER 1 │    │ CONTAINER 2 │    │ CONTAINER N │
    └──────┬──────┘    └──────┬──────┘    └──────┬──────┘
           │                  │                  │
           ▼                  ▼                  ▼
    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
    │   ITEMS     │    │   ITEMS     │    │   ITEMS     │
    │ + BAG_QRs   │    │ + BAG_QRs   │    │ + BAG_QRs   │
    └─────────────┘    └─────────────┘    └─────────────┘
```

#### Chức năng chính

| Màn hình | Chức năng |
|----------|-----------|
| **Danh sách lô xuất** | Grid hiển thị: Mã lô, Khách hàng, Container, Trạng thái, ETD |
| **Tạo lô xuất mới** | Chọn hợp đồng → Nhập booking → Assign container |
| **Chi tiết lô xuất** | Tab: Thông tin chung / Container / Items / Chứng từ / EUDR |
| **Picking hàng** | Quét QR bao hoặc chọn từ kho → link vào CargoListItem |
| **Đóng container** | Nhập ContNum, SealNum, SealCompany → Chụp ảnh minh chứng |
| **In chứng từ** | Invoice, Packing List, C/O, Phyto, Bill of Lading |

#### Trường dữ liệu chính

| Nhóm | Trường |
|------|--------|
| **Lô xuất** | Code, LotNumber, StartDate, StuffingDate |
| **Hợp đồng** | Contract.Code, BuyerContractRef, Customer.Name |
| **Booking** | BookingNo, VesselName, VesselNo, PortOfLoading, PortOfDischarge, FinalDestination, ETD, ETA, ClosingTime |
| **Container** | ContNum, SealNum, SealCompany, LicensePlate, Lot |
| **Chứng từ** | InvoiceNum, BillNo (B/L), CoNo, PhytoNo |
| **Trạng thái** | Status (DRAFT → STUFFED → SHIPPED), StatusEudr (PENDING_DDS → SUBMITTED → APPROVED) |
| **Phê duyệt** | ApproveAt, ApproveBy |

#### Quy trình nghiệp vụ

```
1. Tạo CargoList từ Contract
   └── Link BookingNo (từ hãng tàu)

2. Picking hàng → Quét QR từng bao hoặc chọn lot
   └── Hệ thống tự tính: net_weight, gross_weight, bag_count

3. Đóng container → Nhập ContNum + SealNum
   └── Chụp ảnh đóng cont (minh chứng)

4. Hoàn tất chứng từ
   └── Nhập InvoiceNum, BillNo, CoNo, PhytoNo

5. Nộp EUDR DDS (nếu đi EU)
   └── Hệ thống export JSON truy xuất → nộp lên portal EU

6. Xuất cảng → Cập nhật Atd, Status = SHIPPED
```

#### Giá trị kinh doanh
- **Truy xuất 2 chiều:** Từ CargoList → BAO → LOT → VƯỜN và ngược lại
- **EUDR compliance:** Mỗi lô xuất có status_eudr riêng, link tới DDS
- **Giảm sai sót chứng từ:** Tất cả thông tin tập trung 1 nơi
- **Audit trail:** Biết ai picking, ai đóng cont, khi nào

---

## NHÓM 5: KHO & TỒN KHO

### 5.1 Sơ đồ vị trí kho ★ MỚI

**Vị trí:** Sidebar > KHO & TỒN KHO > Sơ đồ vị trí kho  
**Use Case:** UC-24

#### Vấn đề giải quyết
- Sản phẩm có thể đặt ở bất kỳ vị trí nào trong kho (không cố định)
- Cần biết vị trí chính xác để picking nhanh
- Cần quản lý theo cấu trúc phân cấp: Kho → Khu vực → Dãy → Ô

#### Chức năng chính

| Thành phần | Mô tả |
|------------|-------|
| **Cây vị trí kho** | Hiển thị dạng tree: Kho TP A → Khu A1 (40 ô) → A1-01, A1-02... |
| **Grid pallet** | Visual dạng lưới với fill level (%) theo màu |
| **Legend** | R1 = xanh, R2 = vàng, Trống = xám |
| **Nút Thêm vị trí** | Tạo mới vị trí khi mở rộng kho |
| **Lọc theo Grade** | Chỉ hiện ô chứa grade cụ thể |

#### Cấu trúc StorageLocation
```
Kho thành phẩm A (WAREHOUSE)
├── Khu A1 (ZONE) — 40 ô
│   ├── A1-01 (BIN) — R1-S18-WP — 85%
│   ├── A1-02 (BIN) — R1-S16-WP — 70%
│   ├── A1-03 (BIN) — Trống
│   └── ...
├── Khu A2 (ZONE) — 32 ô
└── ...
```

#### Giá trị kinh doanh
- **Picking nhanh:** Biết chính xác vị trí, không tìm kiếm
- **Tối ưu không gian:** Thấy ngay ô trống để xếp hàng
- **Quản lý FIFO:** Dựa vào tuổi hàng (ngày nhập) trong từng ô

---

### 5.2 Silo & Kho NL

**Vị trí:** Sidebar > KHO & TỒN KHO > Silo & Kho NL  
**Use Case:** UC-23

#### Chức năng chính
- Hiển thị visual 3D các silo với fill level
- Cảnh báo silo gần đầy (>80%)
- Cảnh báo blend supplier (silo chứa NL từ nhiều nông hộ)
- Theo dõi SiloBatch ID: Batch nào từ xe nào, lúc nào

---

### 5.3 Kho thành phẩm — Digital Bin Card

**Vị trí:** Sidebar > KHO & TỒN KHO > Kho thành phẩm  
**Use Case:** UC-24

#### Chức năng chính
Bảng bin card số hóa với các cột:
- SKU / Lot
- Vị trí (Pallet-Zone-Bin)
- Tồn đầu kỳ
- Nhập (từ đóng bao)
- Xuất (theo DO)
- Tồn cuối
- Tuổi (ngày)

Tự động cập nhật theo mọi InventoryMovement (IN, OUT, ADJUST, TRANSFER).

---

### 5.4 Chuyển kho nội bộ ★ MỚI

**Vị trí:** Sidebar > KHO & TỒN KHO > Chuyển kho nội bộ  
**Use Case:** UC-24 (mở rộng)

#### Vấn đề giải quyết
- Hàng cần chuyển từ vị trí A → B vì nhiều lý do: tối ưu không gian, chuẩn bị xuất, sắp xếp lại
- Cần ghi nhận lịch sử di chuyển để truy xuất ngược
- Cần biết hàng đã ở đâu trước khi đến vị trí hiện tại

#### Chức năng chính

| Thành phần | Mô tả |
|------------|-------|
| **Form chuyển kho** | Chọn Lot/Pallet → Từ vị trí (readonly) → Đến vị trí (dropdown ô trống) → Lý do |
| **Lịch sử chuyển kho** | Bảng: Mã phiếu, Lot, Từ, Đến, KL, Người, Thời gian |
| **Lý do chuẩn** | Tối ưu không gian, Chuẩn bị xuất, Kiểm kê, Khác |

#### Hỗ trợ truy xuất ngược
Mỗi movement ghi nhận `from_location_id` và `to_location_id` → Query ngược để biết lot đã đi qua những vị trí nào.

---

### 5.5 Đối chiếu tồn kho ★ MỚI

**Vị trí:** Sidebar > KHO & TỒN KHO > Đối chiếu tồn kho  
**Use Case:** UC-54

#### Vấn đề giải quyết
- Chênh lệch giữa sổ sách (book_qty) và kiểm kê thực tế (actual_qty) là không thể tránh khỏi
- Cần quy trình chuẩn để xử lý chênh lệch
- Phân quyền: chênh lệch nhỏ auto approve, lớn cần cấp cao duyệt

#### Quy tắc phê duyệt

| Tỷ lệ chênh lệch | Phê duyệt |
|------------------|-----------|
| ≤ 2% | Hệ thống tự động duyệt |
| > 2% | KCS Leader phải duyệt |

#### Chức năng chính

| Thành phần | Mô tả |
|------------|-------|
| **KPI Cards** | Phiếu đã duyệt, Chờ duyệt, Tổng chênh lệch tháng |
| **Phiếu chờ duyệt** | Alert box nổi bật với nút Duyệt/Từ chối |
| **Bảng chi tiết** | Mã phiếu, Lot, Vị trí, Tồn sổ, Kiểm kê, Chênh lệch, Tỷ lệ |
| **Lịch sử đối chiếu** | Trạng thái: Tự động duyệt / KCS duyệt, Người duyệt, Thời gian |

#### Giá trị kinh doanh
- **Kiểm soát hao hụt:** Phát hiện sớm mất mát, hư hỏng
- **Phân quyền rõ ràng:** Chênh lệch lớn có người chịu trách nhiệm duyệt
- **Minh bạch với kiểm toán:** Mọi điều chỉnh đều có log

---

## NHÓM 6: TRUY XUẤT NGUỒN GỐC

### 6.1 Truy xuôi (Forward Trace)
Từ xe/nguyên liệu → theo dõi ra bao thành phẩm nào.

### 6.2 Truy ngược (Backward Trace)
Từ bao thành phẩm → truy về xe/vườn gốc.

### 6.3 Phả hệ lô (Lot Genealogy)
Hiển thị dạng tree: Lot gốc → Lot con (theo size S18/S16/S13...) → Bao.

### 6.4 Quét QR công khai
Cho phép khách hàng quét QR bao thành phẩm để xem thông tin nguồn gốc (không cần đăng nhập).

---

## NHÓM 7: CHỨNG NHẬN & MINH CHỨNG

### 7.1 Kho minh chứng — Evidence Vault
- Lưu trữ tất cả ảnh, tài liệu, chứng từ gắn với Lot/Bao
- Hỗ trợ audit offline (export zip)

### 7.2 Trạng thái chứng nhận
- Dashboard hiện trạng các chứng nhận: EUDR, 4C, RA (Rainforest Alliance), UTZ, Organic, FairTrade
- Cảnh báo chứng nhận sắp hết hạn

### 7.3 EUDR · Đối soát vệ tinh
- Tích hợp API kiểm tra ảnh vệ tinh
- So sánh GPS polygon vườn với bản đồ rừng
- Tự động đánh dấu lot EUDR compliant / non-compliant

### 7.4 Hồ sơ Audit / Xuất gói
- Tự động tổng hợp tất cả tài liệu cần thiết cho audit
- Export PDF/ZIP theo template của từng bên chứng nhận

---

## NHÓM 8: BÁO CÁO & QUẢN TRỊ

### 8.1 Báo cáo Hao hụt & Yield
- So sánh yield thực tế vs định mức theo từng công đoạn/máy/ca
- Biểu đồ bar chart định mức vs thực tế
- Highlight máy có yield thấp nhất

### 8.2 Master data & Cấu hình
- Quản lý danh mục: Máy, Công đoạn, SKU, Nông hộ, Vùng trồng
- Phân quyền 7 vai trò: Worker, KCS, Quản đốc, Cổng cân, Đóng bao, Kế toán kho, Giám đốc
- 38 permission chi tiết

---

## TÓM TẮT GIÁ TRỊ KINH DOANH

| Lĩnh vực | Trước CPNX-MES | Sau CPNX-MES |
|----------|---------------|--------------|
| **Truy xuất nguồn gốc** | 2-3 ngày tra cứu thủ công | 30 giây quét QR |
| **EUDR Compliance** | Không đáp ứng được | 100% compliant |
| **Nhập liệu** | 90% thủ công | 90% tự động từ IoT |
| **Theo dõi yield** | Cuối tháng mới biết | Realtime từng mẻ |
| **Chênh lệch tồn kho** | Không kiểm soát | Auto detect + approve workflow |
| **Thời gian audit** | 2-3 ngày | 30 phút export hồ sơ |
| **Loss tracking** | Không rõ nguồn gốc | Loss từng ca từng máy |

---

## PHỤ LỤC: THIẾT BỊ TÍCH HỢP

| Thiết bị | Giao thức | Dữ liệu |
|----------|-----------|---------|
| Cân điện tử Mettler | RS232 | Gross, Tare, Net (kg) |
| Máy đo ẩm Kett | RS232 | Kett reading, % ẩm |
| Camera cổng OCR | IP Camera | Biển số xe |
| Đầu đọc RFID UHF | WiFi | Thẻ xe, thẻ NCC |
| Tablet KCS | WiFi | Form QC, ảnh mẫu |
| Máy in nhãn Zebra | TCP/ZPL | QR code, barcode |

---

*Tài liệu này mô tả chức năng UI dựa trên wireframe index.html phiên bản v1.1. Chi tiết kỹ thuật backend xem tại: `Thiet_ke_He_thong_CPNX_MES_MVP.md`.*
