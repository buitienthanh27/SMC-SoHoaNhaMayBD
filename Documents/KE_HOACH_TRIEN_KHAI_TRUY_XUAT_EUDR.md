# KẾ HOẠCH TRIỂN KHAI HỆ THỐNG TRUY XUẤT NGUỒN GỐC
## CPNX-MES — Tuân thủ EUDR cho Nhà máy SMC Bình Dương

| | |
|---|---|
| **Dự án** | CPNX-MES — Số hóa nhà máy chế biến cà phê nhân xanh |
| **Khách hàng** | SMC — Công ty TNHH MTV XNK 2-9 Đắk Lắk |
| **Ngày soạn** | 17/05/2026 |
| **Phiên bản** | 1.3 |
| **Cập nhật** | 19/05/2026 — Bổ sung nghiệp vụ Lô xuất hàng (CargoList, Container, Booking) từ Q&A #11 |
| **Tài liệu nguồn** | GiaiMaHinhAnhKeHoach.md, Thiết kế hệ thống MVP, Báo cáo BA |

---

## MỤC LỤC

1. [Tổng quan vấn đề](#1-tổng-quan-vấn-đề)
2. [Phân tích quy trình sản xuất thực tế](#2-phân-tích-quy-trình-sản-xuất-thực-tế)
3. [Mô hình truy xuất nguồn gốc](#3-mô-hình-truy-xuất-nguồn-gốc)
4. [Quản lý tồn kho & Di chuyển](#4-quản-lý-tồn-kho--di-chuyển)
5. [Quản lý WIP & Reconciliation](#5-quản-lý-wip--reconciliation)
6. [Thiết kế mã định danh](#6-thiết-kế-mã-định-danh)
7. [Kế hoạch triển khai A-Z](#7-kế-hoạch-triển-khai-a-z)
8. [Timeline chi tiết](#8-timeline-chi-tiết)
9. [Rủi ro và giải pháp](#9-rủi-ro-và-giải-pháp)
10. [Checklist EUDR](#10-checklist-eudr)

---

## 1. TỔNG QUAN VẤN ĐỀ

### 1.1 Hiện trạng (AS-IS)

Dựa trên phân tích từ `GiaiMaHinhAnhKeHoach.md`, nhà máy SMC Bình Dương đang vận hành như sau:

| Khâu | Công cụ hiện tại | Vấn đề |
|------|------------------|--------|
| **Kế hoạch sản xuất** | Zalo + tin nhắn | Không có audit trail, dễ bỏ sót |
| **Ghi chép mẻ** | Sổ tay viết tay | Sai lệch số liệu, mất dấu lô |
| **Mã lô hàng** | Chỉ có mã ERP vào/ra | **KHÔNG CÓ MÃ CHẾ BIẾN** — hộp đen |
| **Truy xuất** | Không có | Không biết bao TP từ xe nào |
| **EUDR compliance** | Chưa triển khai | Rủi ro pháp lý với EU |

### 1.2 "Nỗi đau lớn nhất" — Trích từ phân tích

> *"Quá trình chia lô, gộp lô, bắn màu 2 lần, xử lý lọt sàng (LSWP) và lấy mẫu được điều phối qua Zalo và ghi chép bằng sổ tay rất dễ dẫn đến **sai lệch số liệu tồn kho**, **mất dấu truy xuất nguồn gốc** và **khó tính toán được tỷ lệ thu hồi (Yield)**."*

### 1.3 Mục tiêu (TO-BE)

```
┌──────────────────────────────────────────────────────────────────────┐
│ QUÉT MÃ QR BẤT KỲ BAO THÀNH PHẨM → TRUY XUẤT ĐƯỢC TOÀN BỘ QUY TRÌNH │
│                                                                      │
│   Vườn trồng (GPS) → Xe nhập → Silo → Chế biến → Bao TP → Xuất khẩu │
│                                                                      │
│                    ✓ EUDR Compliance Ready                          │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 2. PHÂN TÍCH QUY TRÌNH SẢN XUẤT THỰC TẾ

### 2.1 Từ điển ký hiệu nhà máy (Giải mã từ ảnh)

| Ký hiệu | Tên đầy đủ | Mô tả |
|---------|------------|-------|
| **XO** | Cà Xô | Nguyên liệu thô sau làm sạch sơ bộ |
| **CL** | Clean | Thành phẩm qua bắn màu (loại hạt đen/nâu) |
| **WP** | Wet Polished | Đánh bóng ướt (bóc vỏ lụa) |
| **ST** | Standard | Qua sàng trọng lượng, chưa bắn màu |
| **LSWP** | Lọt Sàng WP | Phế phẩm vỡ mẻ sau đánh bóng |
| **BIST** | Bi Standard | Hàng cà bi sàng nhỏ |
| **R2NE** | R2 Nestle | Sàng 13 cho khách Nestle |
| **NM1** | Nhà máy 1 | Dây chuyền có máy bắn màu đa sắc |
| **NM2** | Nhà máy 2 | Dây chuyền có máy tách đá + bắn màu đơn sắc |

### 2.2 Sơ đồ quy trình sản xuất (dựa trên kế hoạch thực tế)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        QUY TRÌNH SẢN XUẤT NHÀ MÁY SMC                       │
└─────────────────────────────────────────────────────────────────────────────┘

                              ┌─────────────┐
                              │   XE NHẬP   │
                              │ (NCC + GPS) │
                              └──────┬──────┘
                                     │
                              ┌──────▼──────┐
                              │    CÂN      │
                              │   + KCS     │
                              └──────┬──────┘
                                     │
                         ┌───────────┼───────────┐
                         │           │           │
                  ┌──────▼──────┐    │    ┌──────▼──────┐
                  │   SILO-01   │    │    │   SILO-02   │
                  │  (Blend?)   │    │    │  (Blend?)   │
                  └──────┬──────┘    │    └──────┬──────┘
                         │           │           │
                         └───────────┼───────────┘
                                     │
              ┌──────────────────────┼──────────────────────┐
              │                      │                      │
       ┌──────▼──────┐        ┌──────▼──────┐        ┌──────▼──────┐
       │   18XO      │        │   16XO      │        │   13XO      │
       │ (Sàng 18)   │        │ (Sàng 16)   │        │ (Sàng 13)   │
       └──────┬──────┘        └──────┬──────┘        └──────┬──────┘
              │                      │                      │
       ┌──────▼──────┐        ┌──────▼──────┐               │
       │   CỐI WP    │        │  BẮN MÀU    │               │
       │ (Đánh bóng) │        │  (1-2 lần)  │               │
       └──────┬──────┘        └──────┬──────┘               │
              │                      │                      │
       ┌──────┴──────┐               │                      │
       │             │               │                      │
┌──────▼────┐ ┌──────▼────┐   ┌──────▼──────┐        ┌──────▼──────┐
│  18WP     │ │  18LSWP   │   │   16CL      │        │   R2NE      │
│ (Thành    │ │ (Phế      │   │ (Thành      │        │ (Sàng 13    │
│  phẩm)    │ │  phẩm)    │   │  phẩm)      │        │  + BIST)    │
└─────┬─────┘ └─────┬─────┘   └─────┬───────┘        └─────┬───────┘
      │             │               │                      │
      │      ┌──────▼──────┐        │                      │
      │      │ TÁI CHẾ     │        │                      │
      │      │ → 16WP      │        │                      │
      │      └─────────────┘        │                      │
      │                             │                      │
      └──────────────┬──────────────┴──────────────────────┘
                     │
              ┌──────▼──────┐
              │  ĐÓNG BAO   │
              │ + IN QR     │
              └──────┬──────┘
                     │
              ┌──────▼──────┐
              │   XUẤT KHO  │
              │  (FOB/CIF)  │
              └─────────────┘
```

### 2.3 Các điểm SPLIT/MERGE cần theo dõi

| Sự kiện | Input | Output | Ghi chú |
|---------|-------|--------|---------|
| **Silo blend** | 2+ xe từ 2+ NCC | 1 SiloBatch | Phải lưu % từng NCC |
| **Phân cỡ sàng** | 1 lot XO | N lot con (S18, S16, S13...) | SPLIT |
| **Tái chế LSWP** | 18LSWP | 16WP | Phế → lot mới |
| **Gộp R2NE** | 13XO + 16XO + BIST | 1 lot R2NE | MERGE |
| **Đánh bóng WP** | 18XO | 18WP + 18LSWP | 1 input → 2 output |

### 2.4 Thông tin vận hành từ khảo sát khách hàng (19/05/2026)

#### Thông số kỹ thuật

| Chỉ tiêu | Giá trị | Công thức/Ghi chú |
|----------|---------|-------------------|
| **1 m³** | 1.000 lít | Đơn vị quy đổi chuẩn |
| **Bao jumbo** | 1,2m × 1,2m × 1,45m = **2,088 m³** | Chứa được 1 tấn cà phê |
| **Mật độ cà phê** | ≈ **479 kg/m³** | 1.000 kg ÷ 2,088 m³ |
| **Chênh 1% ẩm** | ≈ **11,36 kg/tấn** | Weight_new = Weight_old × (100 - Ẩm_cũ) / (100 - Ẩm_mới) |

**Ví dụ tính chênh lệch ẩm:**
- 1.000 kg ở 13% ẩm → sấy xuống 12% ẩm
- Weight_new = 1.000 × (100 - 13) / (100 - 12) = 1.000 × 87/88 = **988,64 kg**
- Hao hụt do sấy: **11,36 kg**

#### Tổ chức nhân sự mỗi ca

| Số lượng | Vai trò | Trách nhiệm trong hệ thống |
|----------|---------|---------------------------|
| **1** | Tổ trưởng sản xuất | Nhập báo cáo ca, ghi nhật ký mẻ |
| **5** | Công nhân vận hành | Không tương tác trực tiếp với hệ thống |

> **Lưu ý:** Chỉ tổ trưởng nhập liệu vào hệ thống. Công nhân đứng máy không cần account.

#### Cấu hình dây chuyền

| Thông tin | Giá trị |
|-----------|---------|
| Số dây chuyền | **2** (không phải 2 nhà máy riêng biệt) |
| Chế độ vận hành | Chạy cùng lúc, có thể chạy song song |
| Cuối ca | **Chạy hết hàng trên băng tải/sàng** — không dư |
| WIP cuối ca | **= 0** (không cần track tồn máy cuối ca) |

#### Cấu trúc mã hàng (ProductCode)

```
[GRADE][SIZE][STATE]

Ví dụ: R118CL = R1 + 18 + CL
       R213ST = R2 + 13 + ST
```

| Thành phần | Giá trị có thể | Ý nghĩa |
|------------|----------------|---------|
| **GRADE** | R1, R2, R3 | Cấp chất lượng Robusta |
| **SIZE** | 13, 16, 18, 20, Bi, LS | Kích cỡ sàng |
| **STATE** | XO, ST, CL, WP, NE | Trạng thái chế biến |

> **Quản lý:** Có danh mục sẵn (Master Data). Nếu cần thêm mã mới → cho phép tự nhập.

#### Loại bao (BagType)

| Loại | Dung tích | Ghi chú |
|------|-----------|---------|
| **PP (Polypropylene)** | 60 kg | Bao tiêu chuẩn xuất khẩu |
| **Jumbo / BBOB** | 1.000 kg (1 tấn) | Big bag, container |

#### Vị trí kho

| Thông tin | Giá trị |
|-----------|---------|
| Quy tắc đặt tên | Theo sơ đồ kho (sẽ cung cấp) |
| Ví dụ | AC1, AD2, BB3... |
| Lot nằm nhiều vị trí | **Có thể** — 1 lot phân bổ nhiều ô |

#### Trộn hàng (Blending)

| Thông tin | Giá trị |
|-----------|---------|
| Có trộn hàng? | **CÓ** |
| Yêu cầu | **Phải lưu lại hết** thành phần trộn |
| Thiết kế | `parent_lot_ids[]` trong entity Lot |

#### Phân quyền người dùng (Đơn giản hóa)

| Vai trò | Quyền hạn |
|---------|-----------|
| **Sếp tổng** (Giám đốc) | Full access, phê duyệt tối cao |
| **Điều hành** (Quản đốc/KCS) | Quản lý sản xuất, KCS, duyệt chênh lệch |
| **Nhân viên** (Tổ trưởng) | Nhập liệu, ghi log, không duyệt |

> **Thay đổi từ v1.0:** Giảm từ 7 vai trò xuống 3 vai trò theo thực tế.

#### Đơn vị đo lường

| Ngữ cảnh | Đơn vị | Ghi chú |
|----------|--------|---------|
| Mua vào | **kg** | Cân xe tính bằng kg |
| Tồn kho | **kg** | Thống nhất kg |
| Xuất hàng | **kg** hoặc **bao** | Tùy chứng từ |
| Báo cáo | **kg** và **tấn** | Có thể quy đổi |

#### QR Code trong sản xuất

| Câu hỏi | Trả lời |
|---------|---------|
| In QR giữa quá trình SX? | **KHÔNG** |
| In QR khi nào? | Chỉ khi **đóng bao** thành phẩm |

### 2.5 Nghiệp vụ Lô xuất hàng (Export Shipment) — Khảo sát Q&A #11

> **Nguồn:** Phỏng vấn khách hàng SMC về cấu trúc dữ liệu xuất khẩu.

#### Luồng nghiệp vụ xuất hàng

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│  CONTRACT   │ ───▶ │ CARGO LIST  │ ───▶ │  BOOKING    │
│  Hợp đồng   │      │ Lô xuất     │      │  Tàu/Vessel │
└─────────────┘      └──────┬──────┘      └─────────────┘
                            │
           ┌────────────────┼────────────────┐
           ▼                ▼                ▼
    ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
    │ CONTAINER 1 │  │ CONTAINER 2 │  │ CONTAINER N │
    │ + Seal      │  │ + Seal      │  │ + Seal      │
    └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
           │                │                │
           ▼                ▼                ▼
    ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
    │  ITEMS      │  │  ITEMS      │  │  ITEMS      │
    │ (Sản phẩm)  │  │ (Sản phẩm)  │  │ (Sản phẩm)  │
    └──────┬──────┘  └─────────────┘  └─────────────┘
           │
           ▼
    ┌─────────────┐
    │  BAG ITEMS  │  ← Truy xuất QR từng bao
    │ (QR codes)  │
    └─────────────┘
```

#### Thành phần thông tin lô xuất hàng

| Nhóm | Trường dữ liệu | Mô tả |
|------|----------------|-------|
| **Lô xuất (CargoList)** | Code, LotNumber | Mã lô nội bộ, mã lô khách |
| | StartDate, StuffingDate | Ngày bắt đầu, ngày đóng cont |
| | Status, StatusDraft, StatusEudr | Trạng thái đa cấp |
| **Hợp đồng (Contract)** | Code, BuyerContractRef | Số HĐ nội bộ + phía khách |
| | CustomerObj.Name | Tên khách hàng |
| **Booking tàu** | BookingNo, VesselName, VesselNo | Thông tin tàu |
| | PortOfLoading, PortOfDischarge | Cảng xếp/dỡ |
| | FinalDestination | Điểm đến cuối |
| | Etd, Eta, ClosingTime | Thời gian dự kiến |
| **Container** | ContNum, SealNum | Số cont, số seal |
| | SealCompany, LicensePlate | Công ty đóng seal, biển số xe |
| | Lot | Số lô trong cont |
| **Chứng từ** | InvoiceNum, BillNo | Số invoice, vận đơn B/L |
| | CoNo, PhytoNo | C/O, Phytosanitary |
| | Atd (Actual Departure) | Thời điểm xuất thực tế |
| **Phê duyệt** | ApproveAt, ApproveBy | Duyệt bởi ai, khi nào |

#### Quy trình tạo lô xuất

```
1. Khách hàng đặt hàng / ký hợp đồng
   └── Tạo Contract + ContractItems (sản phẩm + số lượng)

2. Lập kế hoạch xuất hàng
   └── Tạo CargoList, link tới Contract
   └── Nhận BookingNo từ hãng tàu → Tạo Booking

3. Picking hàng từ kho
   └── Chọn các lot/bag_items thỏa mãn điều kiện
   └── Tạo CargoListItems, link tới bag_items

4. Đóng container
   └── Tạo ExportContainer (ContNum, SealNum)
   └── Link vào CargoListContainers
   └── Chụp ảnh minh chứng

5. Hoàn tất chứng từ
   └── Cập nhật InvoiceNum, BillNo, CoNo, PhytoNo
   └── Nộp DDS nếu đi EU → cập nhật StatusEudr

6. Xuất cảng
   └── Cập nhật Atd, Status = SHIPPED
```

#### Truy xuất từ lô xuất

| Hướng | Đường đi |
|-------|----------|
| **Forward (Xuôi)** | bag_items.qr → cargo_list_bag_items → cargo_list_items → cargo_lists → contracts → customers |
| **Backward (Ngược)** | cargo_lists → cargo_list_items → cargo_list_bag_items → bag_items → process_runs → production_lots → truck_receipts → fms_plot |

#### Liên kết EUDR

- Mỗi CargoList có `status_eudr` riêng biệt với `status` chính
- Khi đi EU: nộp DDS (Due Diligence Statement) → cập nhật `eudr_dds_ref`
- Truy xuất từ CargoList → bag_items → lots → plots → GeoJson coordinates

---

## 3. MÔ HÌNH TRUY XUẤT NGUỒN GỐC

### 3.1 Chuỗi truy xuất 8 chặng

```
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│ VƯỜN   │───▶│   XE    │───▶│  SILO   │───▶│   LOT   │
│ (Plot) │    │ (Truck) │    │ (Batch) │    │  GỐC    │
└─────────┘    └─────────┘    └─────────┘    └────┬────┘
                                                  │
    ┌─────────────────────────────────────────────┘
    │
    ▼
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│ PROCESS │───▶│   LOT   │───▶│   BAO   │───▶│  KHÁCH  │
│  RUNS   │    │   CON   │    │   TP    │    │  HÀNG   │
└─────────┘    └─────────┘    └─────────┘    └─────────┘
```

### 3.2 Entity Relationship (Cập nhật v1.1)

```mermaid
erDiagram
    PLOT ||--o{ SUPPLIER : belongs_to
    SUPPLIER ||--o{ TRUCK_RECEIPT : delivers
    PLOT ||--o{ TRUCK_RECEIPT : sources
    
    TRUCK_RECEIPT ||--o{ SILO_BATCH : creates
    SILO ||--o{ SILO_BATCH : contains
    
    SILO_BATCH ||--o{ LOT_SILO_CONSUMPTION : consumed_in
    PRODUCTION_LOT ||--o{ LOT_SILO_CONSUMPTION : consumes
    
    PRODUCTION_LOT ||--o{ PRODUCTION_LOT : parent_of
    PRODUCTION_LOT ||--o{ PROCESS_RUN : runs
    
    PROCESS_RUN ||--o{ QC_INSPECTION : inspected_by
    PROCESS_RUN ||--o{ MACHINE_WIP : creates_wip
    
    PRODUCTION_LOT ||--o{ BAG_ITEM : packaged_into
    BAG_ITEM ||--o{ SALES_ORDER : sold_in
    
    %% NEW: Inventory Management
    STORAGE_LOCATION ||--o{ INVENTORY_MOVEMENT : from_location
    STORAGE_LOCATION ||--o{ INVENTORY_MOVEMENT : to_location
    PRODUCTION_LOT ||--o{ INVENTORY_MOVEMENT : moved
    PRODUCTION_LOT }|--|| STORAGE_LOCATION : current_location
    
    %% NEW: Reconciliation
    PRODUCTION_LOT ||--o{ LOT_RECONCILIATION : reconciled
    STORAGE_LOCATION ||--o{ LOT_RECONCILIATION : at_location
    
    %% NEW: WIP
    MACHINE ||--o{ MACHINE_WIP : has_wip
    PRODUCTION_LOT ||--o{ MACHINE_WIP : on_machine
```

### 3.3 Entity mới (v1.1)

| Entity | Mục đích |
|--------|----------|
| `StorageLocation` | Vị trí kho (KHO-A01, SILO-01, MACHINE-NM1) |
| `InventoryMovement` | Phiếu xuất/nhập/chuyển kho nội bộ |
| `LotReconciliation` | Đối chiếu tồn kho (sổ sách vs thực tế) |
| `MachineWIP` | Tồn trên máy (Work In Progress) |

### 3.4 Luồng truy xuất 2 chiều

#### Truy xuất XUÔI (Forward): Bao TP → Vườn

```
BAG-20260507-001423
    │
    └──▶ production_lot_id → PRD-260507-NHO01-007-S18
              │
              └──▶ parent_lot_codes[] → PRD-260507-NHO01-007
                        │
                        └──▶ lot_silo_consumptions[]
                                    │
                                    ├── SB-S01-007 (71% NHO01)
                                    └── SB-S01-006 (29% NHO02)
                                              │
                                              └──▶ truck_receipt_id
                                                        │
                                                        └──▶ supplier_id + plot_id
                                                                    │
                                                                    └──▶ GPS polygon EUDR
```

#### Truy xuất NGƯỢC (Backward): Vườn → Bao TP

```
Plot FRM01-B03 (GPS: 12.7833°N, 108.1500°E)
    │
    └──▶ truck_receipts WHERE plot_id = FRM01-B03
              │
              └──▶ silo_batches
                        │
                        └──▶ production_lots (via lot_silo_consumptions)
                                    │
                                    └──▶ child lots (via parent_lot_codes)
                                              │
                                              └──▶ bag_items
                                                        │
                                                        └──▶ 29 bao BAG-...-001401 → 001429
```

---

## 4. QUẢN LÝ TỒN KHO & DI CHUYỂN

> **Thực tế nhà máy**: Hàng sau chế biến có thể đưa vào nhiều kho khác nhau, không cố định. Một lô có thể di chuyển nhiều lần trước khi đóng bao hoặc chế biến tiếp.

### 4.1 Vấn đề cần giải quyết

| # | Vấn đề thực tế | Giải pháp |
|---|----------------|-----------|
| 1 | Lưu kho không cố định | `StorageLocation` + `InventoryMovement` |
| 2 | Cần biết lô đang ở đâu | Trạng thái `current_location_id` trên Lot |
| 3 | Truy vết ngược | `LotHistory` ghi mọi di chuyển |
| 4 | Phế phẩm/Thứ phẩm vẫn lưu kho | Lot với `grade_type` = BYPRODUCT, WASTE |
| 5 | Một số hàng đóng bao ngay, số khác lưu kho chờ | Lot có trạng thái `READY_FOR_PACKING` vs `IN_STORAGE` |

### 4.2 Entity: StorageLocation (Vị trí kho)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ StorageLocation                                                             │
├─────────────────────────────────────────────────────────────────────────────┤
│ id: int (PK)                                                                │
│ code: string              -- "KHO-A01", "KHO-B03", "SILO-01"               │
│ name: string              -- "Kho A Tầng 1", "Silo 1"                      │
│ type: enum                -- WAREHOUSE, SILO, BIN, PALLET, MACHINE         │
│ zone: string              -- "A", "B", "C" (phân khu)                      │
│ capacity_kg: decimal?     -- Sức chứa tối đa (nếu biết)                    │
│ current_qty_kg: decimal   -- Tồn hiện tại (tính toán)                      │
│ is_active: bool                                                             │
│ parent_location_id: int?  -- Cấp cha (VD: Kho A chứa nhiều Bin)            │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Ví dụ cấu trúc kho:**
```
WAREHOUSE-A (Kho A)
├── BIN-A01 (Cây hàng A01)
├── BIN-A02
└── BIN-A03

WAREHOUSE-B (Kho B - Thứ phẩm)
├── BIN-B01
└── BIN-B02

SILO-01
SILO-02
MACHINE-NM1 (Đang trên máy NM1)
MACHINE-NM2
```

### 4.3 Entity: InventoryMovement (Phiếu xuất/nhập kho nội bộ)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ InventoryMovement                                                           │
├─────────────────────────────────────────────────────────────────────────────┤
│ id: int (PK)                                                                │
│ code: string              -- "MOV-20260517-001"                            │
│ lot_id: int (FK)          -- Lot nào đang di chuyển                        │
│ movement_type: enum       -- IN, OUT, TRANSFER, ADJUSTMENT                 │
│                                                                             │
│ from_location_id: int?    -- Vị trí nguồn (null nếu IN từ ngoài)           │
│ to_location_id: int?      -- Vị trí đích (null nếu OUT ra ngoài)           │
│                                                                             │
│ qty_kg: decimal           -- Khối lượng di chuyển                          │
│ qty_bags: int?            -- Số bao (nếu đếm được)                         │
│                                                                             │
│ reason: string            -- "Chuyển chờ chế biến", "Xuất đóng bao"        │
│ reference_type: enum      -- PROCESS_RUN, PACKING_ORDER, MANUAL            │
│ reference_id: int?        -- ID của ProcessRun hoặc PackingOrder           │
│                                                                             │
│ created_by: int                                                             │
│ created_at: datetime                                                        │
│ approved_by: int?         -- KCS xác nhận (nếu cần)                        │
│ approved_at: datetime?                                                      │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.4 Cập nhật Entity: ProductionLot

```diff
  ProductionLot
  ├── id, code, parent_lot_codes[], ...
+ ├── current_location_id: int (FK)   -- Đang ở đâu
+ ├── lot_status: enum                 -- Trạng thái chi tiết
+ │       ├── CREATED                  -- Vừa tạo
+ │       ├── IN_STORAGE               -- Đang lưu kho
+ │       ├── QUEUED_FOR_PROCESS       -- Chờ chế biến
+ │       ├── IN_PROCESS               -- Đang trên máy
+ │       ├── READY_FOR_PACKING        -- Chờ đóng bao
+ │       ├── PACKED                   -- Đã đóng bao xong
+ │       └── DEPLETED                 -- Đã hết (qty = 0)
+ ├── grade_type: enum                 -- Loại sản phẩm
+ │       ├── FINISHED                 -- Thành phẩm (WP, CL, ST)
+ │       ├── SEMI_FINISHED            -- Bán thành phẩm (chờ chế biến tiếp)
+ │       ├── BYPRODUCT                -- Thứ phẩm (LSWP, BIST...)
+ │       └── WASTE                    -- Phế phẩm
+ ├── available_qty_kg: decimal        -- Tồn khả dụng
+ └── reserved_qty_kg: decimal         -- Đã reserved cho đơn hàng
```

### 4.5 Luồng di chuyển lô hàng

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           LIFECYCLE CỦA MỘT LÔ                              │
└─────────────────────────────────────────────────────────────────────────────┘

[1] Xe vào cân → Tạo Lot BULK (IN_STORAGE tại SILO-01)
         │
         ▼
[2] Xuất NL chế biến → Movement OUT từ SILO-01
         │              (qty ước tính, công nhân lấy vài chục bao)
         ▼
[3] Nạp vào máy → Lot trạng thái IN_PROCESS, location = MACHINE-NM1
         │
         ▼
[4] Chế biến xong → Sinh Lot con (18WP, LSWP)
         │
         ├── 18WP → FINISHED → Movement IN tới KHO-A01 (IN_STORAGE)
         │                     Hoặc: READY_FOR_PACKING → Đóng bao ngay
         │
         └── LSWP → BYPRODUCT → Movement IN tới KHO-B01 (IN_STORAGE)
                                Chờ tái chế hoặc bán phế
         │
         ▼
[5] Đơn hàng đặt → Lot 18WP chuyển sang QUEUED_FOR_PROCESS hoặc READY_FOR_PACKING
         │
         ▼
[6] Đóng bao → Lot trạng thái PACKED, sinh BagItem[]
         │
         ▼
[7] Xuất kho → Movement OUT, Lot trạng thái DEPLETED
```

### 4.6 Flow truy vết ngược (Backward Traceability)

```
                    ┌─────────────────────────────────────────┐
                    │ Câu hỏi: Lô 18WP ở KHO-A05 từ đâu ra?  │
                    └────────────────────┬────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ Step 1: Tìm Lot hiện tại                                                    │
│ SELECT * FROM ProductionLot WHERE current_location_id = 'KHO-A05'          │
│ → Lot: PRD-260515-NHO01-003-18WP                                           │
└────────────────────────────────────────┬────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ Step 2: Xem lịch sử di chuyển                                               │
│ SELECT * FROM InventoryMovement WHERE lot_id = ? ORDER BY created_at DESC  │
│ → MOV-260517-003: TRANSFER KHO-A02 → KHO-A05 (chuyển kho chờ xuất)         │
│ → MOV-260516-012: IN từ MACHINE-NM1 → KHO-A02 (ra máy, vào kho)            │
│ → MOV-260516-008: TRANSFER SILO-01 → MACHINE-NM1 (nạp máy)                 │
└────────────────────────────────────────┬────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ Step 3: Truy về lot cha                                                     │
│ parent_lot_codes[] → PRD-260515-NHO01-003                                  │
│ → Lot gốc này từ SiloBatch SB-S01-2026-015                                 │
│ → SiloBatch từ TruckReceipt CAN-20260515-007                               │
│ → TruckReceipt từ Supplier NHO01 (Nguyễn Hồng Oanh)                        │
│ → Plot GPS: 12.7833°N, 108.1500°E                                          │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.7 Wireframe: Màn hình Quản lý Tồn Kho

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ ☰  CPNX-MES                                    📍 KHO & TỒN KHO    👤 Admin │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─ Bộ lọc ──────────────────────────────────────────────────────────────┐ │
│  │ Khu vực: [Tất cả    ▾] Loại: [Tất cả     ▾] Trạng thái: [Tất cả   ▾] │ │
│  │ Tìm mã lô: [________________] [🔍 Tìm]                                │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  ┌─ Sơ đồ kho (Visual) ─────────────────────────────────────────────────┐  │
│  │                                                                       │  │
│  │   ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐                        │  │
│  │   │A01  │ │A02  │ │A03  │     │B01  │ │B02  │                        │  │
│  │   │▓▓▓▓▓│ │▓▓░░░│ │░░░░░│     │▓▓▓░░│ │░░░░░│                        │  │
│  │   │85%  │ │60%  │ │0%   │     │70%  │ │0%   │                        │  │
│  │   │18WP │ │16CL │ │Trống│     │LSWP │ │Trống│                        │  │
│  │   └─────┘ └─────┘ └─────┘     └─────┘ └─────┘                        │  │
│  │     KHO A (Thành phẩm)          KHO B (Thứ phẩm)                     │  │
│  │                                                                       │  │
│  │   ┌───────────┐ ┌───────────┐                                        │  │
│  │   │  SILO-01  │ │  SILO-02  │                                        │  │
│  │   │  ▓▓▓▓▓▓▓  │ │  ▓▓▓░░░░  │                                        │  │
│  │   │   120T    │ │    45T    │                                        │  │
│  │   │ 3 NCC    │ │  1 NCC    │                                        │  │
│  │   └───────────┘ └───────────┘                                        │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─ Danh sách Lô tại vị trí đã chọn: KHO-A01 ────────────────────────────┐ │
│  │                                                                        │ │
│  │  #  Mã Lô                      Grade   SL(kg)  Trạng thái   Ngày vào  │ │
│  │ ─────────────────────────────────────────────────────────────────────  │ │
│  │  1  PRD-260515-NHO01-003-18WP  18WP    8,500   Chờ đóng bao 15/05     │ │
│  │  2  PRD-260514-SMC02-001-18WP  18WP    6,200   Lưu kho      14/05     │ │
│  │  3  PRD-260513-NHO01-002-18WP  18WP    4,800   Đã reserve   13/05     │ │
│  │                                                                        │ │
│  │  [📦 Tạo phiếu xuất]  [🔄 Chuyển kho]  [📋 Xem lịch sử]               │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.8 Wireframe: Phiếu Chuyển Kho

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ ☰  CPNX-MES                                  📦 CHUYỂN KHO NỘI BỘ  👤 Admin │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─ Thông tin phiếu ───────────────────────────────────────────────────┐   │
│  │                                                                      │   │
│  │  Mã phiếu:  MOV-20260517-004 (tự sinh)                              │   │
│  │  Ngày:      17/05/2026  14:35                                       │   │
│  │  Người tạo: Nguyễn Văn A                                            │   │
│  │                                                                      │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─ Chi tiết di chuyển ────────────────────────────────────────────────┐   │
│  │                                                                      │   │
│  │  Lô hàng:     [PRD-260515-NHO01-003-18WP ▾]  📷 Quét QR             │   │
│  │               Grade: 18WP | Tồn: 8,500 kg | Đang ở: KHO-A01         │   │
│  │                                                                      │   │
│  │  Từ vị trí:   KHO-A01 (tự động)                                     │   │
│  │  Đến vị trí:  [KHO-A05 ▾]                                           │   │
│  │                                                                      │   │
│  │  Số lượng:    [8,500____] kg   ☑ Toàn bộ lô                         │   │
│  │               hoặc: [____] bao x 60kg                               │   │
│  │                                                                      │   │
│  │  Lý do:       [Chuyển chờ xuất đơn hàng MARUBENI #123          ▾]   │   │
│  │                                                                      │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─ Xác nhận ──────────────────────────────────────────────────────────┐   │
│  │                                                                      │   │
│  │  ☐ KCS xác nhận đã kiểm tra vị trí đích                             │   │
│  │                                                                      │   │
│  │  [       ❌ Hủy       ]              [     ✓ XÁC NHẬN CHUYỂN     ]  │   │
│  │                                                                      │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 5. QUẢN LÝ WIP & RECONCILIATION

> **CẬP NHẬT 19/05/2026 - Từ khảo sát khách hàng:**
> - Nhà máy SMC **chạy hết ca** — khi dừng máy phải chạy hết hàng trên băng tải/sàng
> - **WIP cuối ca = 0** — không cần track tồn máy cuối ca
> - Tuy nhiên vẫn cần track **Lot BULK** và **Xuất ước tính** (xem 5.3)

### 5.1 Vấn đề WIP (Work In Progress) — ĐÃ ĐƠN GIẢN HÓA

**Thực tế vận hành SMC:**
| Thời điểm | Hàng trên máy | Xử lý |
|-----------|---------------|-------|
| Đang chạy | Có | Lot status = IN_PROCESS |
| Kết thúc mẻ | Chạy hết | WIP = 0, không cần cân lại |
| Cuối ca | **0** | Phải chạy hết, không dừng giữa chừng |

**Luồng đơn giản:**
```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     QUẢN LÝ WIP — SMC (ĐƠN GIẢN)                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  [1] Bắt đầu chế biến                                                       │
│      └── Lot chuyển trạng thái: IN_STORAGE → IN_PROCESS                    │
│      └── current_location_id = MACHINE-LINE1 hoặc MACHINE-LINE2            │
│      └── Ghi nhận qty_input_kg                                             │
│                                                                             │
│  [2] Kết thúc mẻ (chạy hết hàng trên máy)                                   │
│      └── Sinh Lot con (output) theo SIZE: S18, S16, S13...                 │
│      └── Lot cha chuyển DEPLETED                                           │
│      └── Tính yield = qty_output / qty_input                               │
│      └── Tính loss = qty_input - qty_output                                │
│                                                                             │
│  [3] Cuối ca                                                                │
│      └── Tổng kết các mẻ trong ca                                          │
│      └── KHÔNG cần cân tồn máy (vì đã chạy hết)                            │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

> **Lưu ý:** Entity `MachineWIP` vẫn giữ để dự phòng nếu sau này có yêu cầu track giữa mẻ, nhưng MVP không cần implement đầy đủ.

### 5.2 Entity: MachineWIP (Tồn trên máy)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ MachineWIP                                                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│ id: int (PK)                                                                │
│ machine_id: int (FK)      -- Máy nào (NM1, NM2, Cối WP...)                 │
│ lot_id: int (FK)          -- Lot nào đang trên máy                         │
│ process_run_id: int (FK)  -- ProcessRun liên quan                          │
│                                                                             │
│ qty_loaded_kg: decimal    -- Đã nạp vào máy                                │
│ qty_output_kg: decimal    -- Đã ra thành phẩm                              │
│ qty_remaining_kg: decimal -- Ước tính còn trên máy                         │
│                                                                             │
│ status: enum              -- ACTIVE, CLEARED, RECONCILED                   │
│ shift_id: int?            -- Ca nào                                        │
│                                                                             │
│ created_at: datetime                                                        │
│ cleared_at: datetime?     -- Khi nào dọn máy                               │
│ cleared_by: int?                                                            │
│ reconciled_at: datetime?  -- Khi nào đối chiếu                             │
│ reconciled_by: int?                                                         │
│ reconcile_note: string?                                                     │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5.3 Vấn đề Cân xe tổng vs Xuất ước tính

**Thực tế:**
```
Xe vào cân: 32,000 kg (chính xác)
    │
    └── Hàng chất trong bao bố 60kg trên xe
    │
    └── Đổ vào Silo hoặc để tại bãi
    │
    ▼
Công nhân lấy hàng chế biến:
    - Lần 1: Lấy ~30 bao (ước tính ~1,800 kg)
    - Lần 2: Lấy ~50 bao (ước tính ~3,000 kg)
    - ...
    │
    ▼
Vấn đề: Tổng xuất ước tính ≠ Cân ban đầu
        Sai lệch tích lũy theo thời gian
```

### 5.4 Giải pháp: Lot BULK + Periodic Reconciliation

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         BULK LOT + RECONCILIATION                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  [1] Xe vào cân                                                             │
│      └── Tạo Lot type = BULK                                               │
│      └── qty_weighed = 32,000 kg (chính xác từ cân)                        │
│      └── qty_available = 32,000 kg                                         │
│      └── is_reconciled = false                                             │
│                                                                             │
│  [2] Mỗi lần xuất chế biến                                                  │
│      └── Tạo InventoryMovement type = OUT                                  │
│      └── qty_estimated = 1,800 kg (công nhân ước tính số bao)              │
│      └── Trừ qty_available của Lot BULK                                    │
│      └── Lot BULK: qty_available = 32,000 - 1,800 = 30,200 kg              │
│                                                                             │
│  [3] Cuối ca / Cuối lô / Định kỳ → RECONCILIATION                          │
│      └── Cân lại tồn thực tế trong Silo/Bãi                                │
│      └── So sánh: qty_available (sổ sách) vs qty_actual (thực tế)          │
│      └── Chênh lệch → tạo Adjustment Movement                              │
│      └── Ghi nhận variance_kg và variance_reason                           │
│                                                                             │
│  [4] Lot BULK hết                                                           │
│      └── Tổng hợp: Nhập - Xuất - Điều chỉnh = 0                            │
│      └── Tính Yield thực tế cho NCC                                        │
│      └── Lot chuyển trạng thái DEPLETED, is_reconciled = true              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5.5 Entity: LotReconciliation (Đối chiếu)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ LotReconciliation                                                           │
├─────────────────────────────────────────────────────────────────────────────┤
│ id: int (PK)                                                                │
│ code: string              -- "REC-20260517-001"                            │
│ lot_id: int (FK)          -- Lot BULK hoặc Lot thường                      │
│ location_id: int (FK)     -- Vị trí đối chiếu                              │
│                                                                             │
│ book_qty_kg: decimal      -- Tồn theo sổ sách                              │
│ actual_qty_kg: decimal    -- Tồn thực tế (cân/đếm)                         │
│ variance_kg: decimal      -- Chênh lệch = actual - book                    │
│ variance_pct: decimal     -- % chênh lệch                                  │
│                                                                             │
│ variance_reason: enum     -- MEASUREMENT_ERROR, LOSS, GAIN, OTHER          │
│ note: string?                                                               │
│                                                                             │
│ adjustment_movement_id: int? -- Movement điều chỉnh đã tạo                 │
│                                                                             │
│ reconciled_by: int                                                          │
│ reconciled_at: datetime                                                     │
│ approved_by: int?         -- KCS leader duyệt nếu chênh > ngưỡng          │
│ approved_at: datetime?                                                      │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5.6 Quy trình xuất ước tính + Đối chiếu

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        QUY TRÌNH XUẤT HÀNG CHẾ BIẾN                         │
└─────────────────────────────────────────────────────────────────────────────┘

          ┌──────────────────────┐
          │ Lot BULK: 32,000 kg  │
          │ Tại: SILO-01         │
          └──────────┬───────────┘
                     │
    ┌────────────────┼────────────────┐
    │                │                │
    ▼                ▼                ▼
┌─────────┐    ┌─────────┐     ┌─────────┐
│ Xuất #1 │    │ Xuất #2 │     │ Xuất #N │
│ ~30 bao │    │ ~50 bao │ ... │         │
│ 1,800kg │    │ 3,000kg │     │         │
└────┬────┘    └────┬────┘     └────┬────┘
     │              │               │
     ▼              ▼               ▼
┌─────────────────────────────────────────┐
│ Sổ sách: qty_available = 32,000         │
│          - 1,800 - 3,000 - ... = X kg   │
└─────────────────┬───────────────────────┘
                  │
                  ▼ (Cuối ca / Định kỳ)
┌─────────────────────────────────────────┐
│ RECONCILIATION                          │
│                                         │
│ Cân/Đếm thực tế Silo-01: 12,500 kg     │
│ Theo sổ sách:            12,800 kg     │
│                          ─────────      │
│ Chênh lệch:                -300 kg     │
│ Tỷ lệ:                     -0.94%      │
│                                         │
│ ☐ Trong ngưỡng (< 2%) → Tự duyệt       │
│ ☐ Ngoài ngưỡng → KCS Leader duyệt      │
│                                         │
│ [Tạo phiếu điều chỉnh -300 kg]         │
└─────────────────────────────────────────┘
```

### 5.7 Wireframe: Màn hình Đối chiếu Tồn Kho

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ ☰  CPNX-MES                              📊 ĐỐI CHIẾU TỒN KHO      👤 KCS  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─ Chọn đối tượng ─────────────────────────────────────────────────────┐  │
│  │                                                                       │  │
│  │  ○ Theo vị trí: [SILO-01 ▾]                                          │  │
│  │  ○ Theo Lot:    [PRD-260515-NHO01-003 ▾]                             │  │
│  │  ○ Cuối ca:     Ca [1 ▾] Ngày [17/05/2026]                           │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─ Số liệu sổ sách ────────────────────────────────────────────────────┐  │
│  │                                                                       │  │
│  │  Vị trí:         SILO-01                                             │  │
│  │  Lot:            PRD-260515-NHO01-003 (XO từ NCC Nguyễn Hồng Oanh)   │  │
│  │  Tồn đầu ca:     15,200 kg                                           │  │
│  │  Nhập trong ca:       0 kg                                           │  │
│  │  Xuất trong ca:   2,400 kg (4 lần xuất)                              │  │
│  │                   ──────────                                          │  │
│  │  Tồn cuối sổ sách: 12,800 kg                                         │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─ Nhập số thực tế ────────────────────────────────────────────────────┐  │
│  │                                                                       │  │
│  │  Phương pháp:  ○ Cân  ● Đếm bao  ○ Ước tính                          │  │
│  │                                                                       │  │
│  │  Số bao:       [208] bao x 60 kg = 12,480 kg                         │  │
│  │  Hoặc kg:      [12,500_______]                                       │  │
│  │                                                                       │  │
│  │  ┌─────────────────────────────────────────────────────────────────┐ │  │
│  │  │  📸 Chụp ảnh minh chứng (không bắt buộc)  [Chọn ảnh]            │ │  │
│  │  └─────────────────────────────────────────────────────────────────┘ │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─ Kết quả đối chiếu ──────────────────────────────────────────────────┐  │
│  │                                                                       │  │
│  │     Sổ sách     Thực tế      Chênh lệch    Tỷ lệ                     │  │
│  │    ─────────────────────────────────────────────────                  │  │
│  │     12,800 kg   12,500 kg    -300 kg       -2.34%  ⚠️                │  │
│  │                                                                       │  │
│  │  Lý do chênh lệch: [Hao hụt trong vận chuyển ▾]                      │  │
│  │  Ghi chú:          [________________________________]                 │  │
│  │                                                                       │  │
│  │  ⚠️ Chênh lệch > 2%, yêu cầu KCS Leader duyệt                        │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│            [       ❌ Hủy       ]         [    ✓ GỬI DUYỆT     ]           │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5.8 Wireframe: Xuất hàng ước tính

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ ☰  CPNX-MES                                 📤 XUẤT HÀNG CHẾ BIẾN  👤 CN   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─ Thông tin xuất ─────────────────────────────────────────────────────┐  │
│  │                                                                       │  │
│  │  Nguồn:     [SILO-01 ▾]  └─ Tồn hiện tại: 12,800 kg                  │  │
│  │                                                                       │  │
│  │  Lot:       PRD-260515-NHO01-003                                     │  │
│  │             Grade: XO | NCC: Nguyễn Hồng Oanh | Vào: 15/05/2026      │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─ Số lượng xuất ──────────────────────────────────────────────────────┐  │
│  │                                                                       │  │
│  │  Phương pháp:  ● Đếm bao (ước tính)  ○ Cân chính xác                 │  │
│  │                                                                       │  │
│  │  ┌──────────────────────────────────────────────────────────────┐    │  │
│  │  │                                                              │    │  │
│  │  │  Số bao lấy:  [  50  ]  bao                                  │    │  │
│  │  │                                                              │    │  │
│  │  │  Loại bao:    [60 kg/bao ▾]                                  │    │  │
│  │  │                                                              │    │  │
│  │  │  ─────────────────────────────────────────                   │    │  │
│  │  │  Ước tính:    50 x 60 = 3,000 kg                             │    │  │
│  │  │                                                              │    │  │
│  │  │  ⚠️ Đây là ước tính. Đối chiếu cuối ca để điều chỉnh.        │    │  │
│  │  │                                                              │    │  │
│  │  └──────────────────────────────────────────────────────────────┘    │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─ Đích đến ───────────────────────────────────────────────────────────┐  │
│  │                                                                       │  │
│  │  Máy chế biến: [NM1 - Sàng + Bắn màu ▾]                              │  │
│  │                                                                       │  │
│  │  Công đoạn:    [Bắn màu 2 lần ▾]                                     │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│               [       ❌ Hủy       ]      [     ✓ XÁC NHẬN     ]           │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 6. THIẾT KẾ MÃ ĐỊNH DANH

### 6.1 Cấu trúc mã (Production Lot Code)

```
PRD-{YYMMDD}-{NCC}-{SEQ}[-{GRADE}]

Ví dụ:
- PRD-260507-NHO01-007          → Lot gốc
- PRD-260507-NHO01-007-S18      → Lot con sàng 18
- PRD-260507-NHO01-007-S16      → Lot con sàng 16
- PRD-260507-NHO01-007-LSWP     → Phế phẩm lọt sàng
- PRD-260507-MERGE-001          → Lot gộp từ nhiều NCC
```

### 6.2 Bảng mã định danh toàn hệ thống (Cập nhật)

| Entity | Pattern | Ví dụ | Ghi chú |
|--------|---------|-------|---------|
| **TruckReceipt** | `CAN-{YYYYMMDD}-{SEQ}` | CAN-20260507-001 | Phiếu cân xe |
| **SiloBatch** | `SB-{SILO}-{YYYY}-{SEQ}` | SB-S01-2026-007 | Mẻ trong silo |
| **ProductionLot** | `PRD-{YYMMDD}-{NCC}-{SEQ}` | PRD-260507-NHO01-007 | **CỐT LÕI** |
| **ProcessRun** | `RUN-{LOT}-{STAGE}` | RUN-PRD...-GMP03 | Mẻ chế biến |
| **ByProduct** | `BPR-{YYMMDD}-{TYPE}-{SEQ}` | BPR-260507-LSWP-001 | Thứ phẩm |
| **BagItem** | `BAG-{YYYYMMDD}-{SEQ6}` | BAG-20260507-001423 | Từng bao 60kg |
| **Sample** | `SMP-{YYMMDD}-{LOT}-{SEQ}` | SMP-260507-PRD...-01 | Mẫu lưu |
| **StorageLocation** | `{TYPE}-{ZONE}{SEQ}` | KHO-A01, SILO-01 | Vị trí kho |
| **InventoryMovement** | `MOV-{YYYYMMDD}-{SEQ}` | MOV-20260517-001 | Phiếu xuất/nhập |
| **LotReconciliation** | `REC-{YYYYMMDD}-{SEQ}` | REC-20260517-001 | Phiếu đối chiếu |
| **MachineWIP** | `WIP-{MACHINE}-{YYMMDD}-{SEQ}` | WIP-NM1-260517-001 | Tồn trên máy |

### 6.3 QR Code Content

```json
{
  "type": "CPNX-MES",
  "version": "1.0",
  "id": "BAG-20260507-001423",
  "lot": "PRD-260507-NHO01-007-S18",
  "sku": "R1-S18-WP-60",
  "net_kg": 60.00,
  "url": "https://trace.smc.vn/bag/BAG-20260507-001423"
}
```

---

## 7. KẾ HOẠCH TRIỂN KHAI A-Z

### 7.1 Tổng quan 4 Phase (Cập nhật)

```
┌────────────────────────────────────────────────────────────────────────────┐
│ PHASE 0: CHUẨN BỊ (Tuần 0-1)                                              │
│ ─────────────────────────────                                              │
│ • Khảo sát hạ tầng IT nhà máy                                             │
│ • Setup môi trường dev/staging                                            │
│ • Import master data từ ERP                                               │
│ • Setup vị trí kho (StorageLocation)                                      │
│ • Training nhóm pilot                                                      │
├────────────────────────────────────────────────────────────────────────────┤
│ PHASE 1: THU MUA + KHO (Tuần 2-3)                                         │
│ ─────────────────────────────                                              │
│ • Module Tiếp nhận xe + Cân + KCS sơ bộ                                   │
│ • Tạo mã chế biến (Production Lot BULK)                                   │
│ • Quản lý vị trí kho + Di chuyển lô                                       │
│ • Xuất hàng ước tính (đếm bao)                                            │
│ • In QR code cho lô                                                       │
│ • Đồng bộ ERP (phiếu nhập)                                                │
├────────────────────────────────────────────────────────────────────────────┤
│ PHASE 2: CHẾ BIẾN + WIP (Tuần 4-6)                                        │
│ ─────────────────────────────                                              │
│ • Quét QR vào máy + Quản lý WIP                                           │
│ • Ghi nhận mẻ (form generic theo stage)                                   │
│ • Split/Merge lot + Tự động sinh lot con                                  │
│ • Sinh mã thứ phẩm, phế phẩm                                              │
│ • Nhập kho không cố định (lưu nhiều vị trí)                               │
│ • Truy xuất 2 chiều (Xuôi + Ngược)                                        │
├────────────────────────────────────────────────────────────────────────────┤
│ PHASE 3: ĐỐI CHIẾU + HOÀN THIỆN (Tuần 7-8)                                │
│ ─────────────────────────────                                              │
│ • Đối chiếu tồn kho cuối ca (Reconciliation)                              │
│ • Điều chỉnh chênh lệch + Duyệt                                           │
│ • Đóng bao + In nhãn QR                                                   │
│ • Dashboard + Báo cáo                                                     │
│ • UAT + Training toàn bộ                                                  │
│ • Go-live MVP                                                             │
└────────────────────────────────────────────────────────────────────────────┘
```

### 7.2 Phase 0: CHUẨN BỊ (Tuần 0-1)

#### Tuần 0: Khảo sát & Setup

| Task | Người phụ trách | Output |
|------|----------------|--------|
| Khảo sát hạ tầng mạng nhà máy | Infra team | Báo cáo network topology |
| Kiểm tra thiết bị (cân, Kett, camera, máy in) | Infra team | Danh sách thiết bị + protocol |
| Setup server staging (on-prem hoặc cloud) | DevOps | Server running |
| Setup database SQL Server | DBA | Schema baseline |
| Import master data từ ERP | BA + Dev | NCC, SKU, Máy móc |
| Setup StorageLocation | BA + Dev | Danh sách vị trí kho |
| Cài đặt tablet/mobile cho pilot | Infra | 5 thiết bị sẵn sàng |

#### Tuần 1: Training & Pilot planning

| Task | Người phụ trách | Output |
|------|----------------|--------|
| Training admin system | BA | 2 admin thành thạo |
| Training pilot group (5 CN + 2 KCS) | BA | Nhóm pilot sẵn sàng |
| Chốt workflow tiếp nhận xe | BA + Nhà máy | SOP v1.0 |
| Chốt danh sách CCP + ngưỡng | KCS leader | CCP config |
| Chuẩn bị template nhãn QR | Dev | ZPL template |

### 7.3 Phase 1: THU MUA + KHO (Tuần 2-3)

#### Tuần 2: Tiếp nhận xe

| Ngày | Task | Chi tiết |
|------|------|----------|
| T2-T3 | Dev UC-01 Tiếp nhận xe | Camera OCR BSX, Cân RS232, Form KCS |
| T4 | Tích hợp thiết bị | Test thực tế với cân + Kett |
| T5 | In nhãn QR | Zebra ZPL, test 100 nhãn |
| T6 | Push phiếu nhập ERP | API integration |
| T7 | Pilot 1 ngày | 5 xe thực tế, ghi nhận feedback |

#### Tuần 3: Quản lý Kho + Xuất ước tính

| Ngày | Task | Chi tiết |
|------|------|----------|
| T2-T3 | Fix bugs từ pilot | Dựa trên feedback |
| T4 | Quản lý Silo + Blend | Ghi nhận % từng NCC khi blend |
| T5 | Màn hình quản lý vị trí kho | StorageLocation CRUD |
| T6 | Xuất hàng ước tính | Đếm bao, tạo InventoryMovement |
| T7 | Review + sign-off Phase 1 | Demo cho stakeholder |

**Milestone Phase 1:**
- ✅ Xe vào → có mã chế biến ngay (Lot BULK)
- ✅ Biết Silo đang chứa NL của NCC nào
- ✅ Xuất hàng ước tính bằng đếm bao
- ✅ Track vị trí kho của từng lô

### 7.4 Phase 2: CHẾ BIẾN + WIP (Tuần 4-6)

#### Tuần 4: Ghi nhận mẻ + WIP

| Ngày | Task | Chi tiết |
|------|------|----------|
| T2 | Dev form generic theo stage | Render dynamic từ template |
| T3 | Check-in máy đầu ca | Gán worker × máy |
| T4 | Quét QR + Nạp máy | Lot chuyển trạng thái IN_PROCESS |
| T5 | Quản lý WIP | Ghi nhận tồn trên máy MachineWIP |
| T6 | Kết thúc mẻ + Sinh output | Lot con tự động, chọn vị trí kho |
| T7 | Pilot 1 ngày chế biến | 1 dây chuyền thực tế |

#### Tuần 5: Split/Merge + Nhập kho linh hoạt

| Ngày | Task | Chi tiết |
|------|------|----------|
| T2 | Dev Split lot | 18XO → 18WP + LSWP |
| T3 | Dev Merge lot | 13XO + 16XO + BIST → R2NE |
| T4 | Sinh lot thứ phẩm/phế phẩm | grade_type = BYPRODUCT/WASTE |
| T5 | Nhập kho không cố định | Chọn vị trí kho cho mỗi lot output |
| T6 | Chuyển kho nội bộ | InventoryMovement TRANSFER |
| T7 | Pilot toàn dây chuyền | NM1 + NM2, lưu kho nhiều vị trí |

#### Tuần 6: Truy xuất + Yield

| Ngày | Task | Chi tiết |
|------|------|----------|
| T2 | Dev truy xuất xuôi | Bao → Vườn |
| T3 | Dev truy xuất ngược | Vườn → Bao, Kho → Nguồn gốc |
| T4 | Xem lịch sử di chuyển | LotHistory từ InventoryMovement |
| T5 | Tính Yield theo NCC | Input - Output - WIP - Loss |
| T6 | Cảnh báo Yield ngoài ngưỡng | SignalR notification |
| T7 | Review + sign-off Phase 2 | Demo truy xuất + kho |

**Milestone Phase 2:**
- ✅ Lot ở bất kỳ vị trí → biết nguồn gốc (truy vết ngược)
- ✅ Split/Merge lot được track đầy đủ
- ✅ Thứ phẩm/Phế phẩm có mã riêng, lưu kho riêng
- ✅ Quản lý WIP trên máy

### 7.5 Phase 3: ĐỐI CHIẾU + HOÀN THIỆN (Tuần 7-8)

#### Tuần 7: Reconciliation + Đóng bao

| Ngày | Task | Chi tiết |
|------|------|----------|
| T2 | Đối chiếu tồn kho cuối ca | LotReconciliation form |
| T3 | Tạo phiếu điều chỉnh | Adjustment Movement tự động |
| T4 | Duyệt chênh lệch | KCS Leader approve nếu > ngưỡng |
| T5 | Đóng bao + In nhãn QR | BAG-... ID, vị trí đóng |
| T6 | Trang QR công khai | Khách quét QR ra timeline |
| T7 | UAT với full team | Toàn bộ actor + Reconciliation

#### Tuần 8: Dashboard + Go-live

| Ngày | Task | Chi tiết |
|------|------|----------|
| T2 | Fix bugs UAT | Priority fixes |
| T3 | Dashboard điều hành | KPI cards, tồn kho, alerts |
| T4 | Báo cáo Yield + Phế | Auto-generate theo NCC |
| T5 | Training toàn bộ | Công nhân, KCS, Kế toán |
| T6 | Parallel run | Cũ + Mới song song |
| T7 | Go-live MVP | Cut-over + Celebration |

**Milestone Phase 3:**
- ✅ Đối chiếu tồn kho cuối ca
- ✅ Điều chỉnh chênh lệch có duyệt
- ✅ Đóng bao + QR truy xuất
- ✅ Dashboard real-time + Báo cáo

---

## 8. TIMELINE CHI TIẾT

### 8.1 Gantt Chart

```
Tuần    │ 0   │ 1   │ 2   │ 3   │ 4   │ 5   │ 6   │ 7   │ 8   │
────────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┤
PHASE 0 │█████│█████│     │     │     │     │     │     │     │
        │Setup│Train│     │     │     │     │     │     │     │
        │     │+Kho │     │     │     │     │     │     │     │
────────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┤
PHASE 1 │     │     │█████│█████│     │     │     │     │     │
        │     │     │Xe   │Kho  │     │     │     │     │     │
        │     │     │BULK │Xuất │     │     │     │     │     │
────────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┤
PHASE 2 │     │     │     │     │█████│█████│█████│     │     │
        │     │     │     │     │Mẻ   │Split│Trace│     │     │
        │     │     │     │     │WIP  │Kho  │Yield│     │     │
────────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┤
PHASE 3 │     │     │     │     │     │     │     │█████│█████│
        │     │     │     │     │     │     │     │Rec  │LIVE │
        │     │     │     │     │     │     │     │Bao  │Dash │
────────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┘
```

### 8.2 Key Milestones

| Tuần | Milestone | Deliverable |
|------|-----------|-------------|
| W1 | **Pilot Ready** | Nhóm pilot trained, vị trí kho setup |
| W3 | **Kho & Xuất** | Xe vào → Lot BULK, xuất ước tính |
| W6 | **Truy xuất + WIP** | Truy vết ngược, quản lý WIP |
| W7 | **Reconciliation** | Đối chiếu cuối ca, điều chỉnh chênh lệch |
| W8 | **Go-live MVP** | Toàn nhà máy dùng hệ thống |

---

## 9. RỦI RO VÀ GIẢI PHÁP

| # | Rủi ro | Xác suất | Tác động | Mitigation |
|---|--------|----------|----------|------------|
| R1 | Công nhân không adopt | Cao | Cao | UI đơn giản, 1 màn = 1 nhiệm vụ, đào tạo 1:1 |
| R2 | Mạng nhà máy không ổn định | Trung bình | Cao | PWA offline-first, sync khi online |
| R3 | ERP team không support kịp | Trung bình | Trung bình | Fallback CSV import, API later |
| R4 | Thiết bị cũ không tương thích | Thấp | Cao | Khảo sát kỹ tuần 0, backup plan |
| R5 | Blend silo phức tạp | Trung bình | Trung bình | Bắt buộc xác nhận KCS khi blend |
| R6 | Data lịch sử không nhập được | Cao | Thấp | Chỉ bắt đầu từ go-live, không migrate |
| R7 | **Xuất ước tính sai lệch lớn** | Cao | Trung bình | Reconciliation cuối ca, ngưỡng cảnh báo |
| R8 | **Quên ghi WIP** | Trung bình | Trung bình | Cảnh báo cuối ca nếu WIP chưa clear |
| R9 | **Kho lộn xộn** | Trung bình | Thấp | Bắt buộc chọn vị trí, visual map kho |

---

## 10. CHECKLIST EUDR

### 10.1 Yêu cầu EUDR cho cà phê

EU Deforestation Regulation yêu cầu:

| # | Yêu cầu | Cách đáp ứng |
|---|---------|--------------|
| 1 | **Geolocation** của vùng trồng | GPS polygon từ FMS hoặc nhập tay |
| 2 | **Thời điểm sản xuất** | HarvestEvent date từ FMS |
| 3 | **Không phá rừng** (sau 31/12/2020) | Đối soát vệ tinh Sentinel-2 (Phase 2) |
| 4 | **Truy xuất nguồn gốc** | 8-chặng trace từ bao → vườn |
| 5 | **Due Diligence Statement** | PDF export với timeline + chứng nhận |

### 10.2 Checklist trước khi xuất hàng EU

```
□ Bao TP có QR code valid
□ Quét QR → hiển thị timeline đầy đủ
□ GPS polygon của vùng trồng có trong hệ thống
□ Chứng nhận supplier (4C/RA/UTZ) còn hiệu lực
□ Tất cả CCP đều PASS
□ PDF Due Diligence có thể export
□ Mẫu lưu còn trong kho (nếu khách yêu cầu)
```

### 10.3 Roadmap EUDR (sau MVP)

| Phase | Tính năng | Timeline |
|-------|-----------|----------|
| MVP | Truy xuất 8 chặng + QR công khai | Tuần 1-8 |
| P2 | Đối soát vệ tinh Sentinel-2 | Tháng 3-4 |
| P2 | Tích hợp FMS (HarvestEvent) | Tháng 3-4 |
| P3 | Due Diligence Statement tự động | Tháng 5-6 |
| P3 | EU Trace platform integration | Tháng 5-6 |

---

## 11. TÓM TẮT

### 11.1 Giá trị mang lại (Cập nhật)

| Trước (Zalo + Sổ tay) | Sau (CPNX-MES) |
|-----------------------|----------------|
| Không biết bao TP từ xe nào | Quét QR → biết ngay nguồn gốc |
| Không biết lô đang ở kho nào | Xem vị trí real-time trên sơ đồ kho |
| Xuất hàng không ghi nhận | Mỗi lần xuất có phiếu, đối chiếu cuối ca |
| Hàng trên máy = "hộp đen" | WIP tracking, biết tồn trên máy |
| Split/Merge mất dấu | Mọi chuyển đổi được log |
| Chênh lệch tích lũy | Reconciliation định kỳ, điều chỉnh |
| Yield tính thủ công | Yield auto = Input - Output - WIP - Loss |
| EUDR compliance = 0 | EUDR ready, truy vết xuôi + ngược |
| Phế phẩm bỏ quên | Phế/Thứ phẩm có mã, lưu kho riêng |

### 11.2 ROI dự kiến

- **Giảm thất thoát** do tracking chính xác + reconciliation: 2-3%
- **Giảm thời gian báo cáo**: 80%
- **Giảm rủi ro pháp lý EUDR**: Tránh bị cấm xuất EU
- **Tăng giá bán** nhờ truy xuất minh bạch: 2-5%
- **Giảm chênh lệch tồn kho**: Từ 5-10% → dưới 2%
- **Biết Yield thực tế theo NCC**: Ra quyết định thu mua tốt hơn

### 11.3 Next Steps

1. **Ngay**: Approve kế hoạch này
2. **Tuần 0**: Bắt đầu khảo sát + setup
3. **Tuần 8**: Go-live MVP

---

*— Hết tài liệu —*

*Kế hoạch triển khai · CPNX-MES · v1.0 · 17/05/2026 · EcoTech2A*
