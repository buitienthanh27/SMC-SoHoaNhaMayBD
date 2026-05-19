# THIẾT KẾ HỆ THỐNG CPNX-MES — MVP 2 THÁNG
## Use Case · Data Flow · Database Schema · Phase Plan

| | |
|---|---|
| **Dự án** | CPNX-MES — Số hóa nhà máy chế biến cà phê nhân xanh |
| **Khách hàng** | Công ty TNHH MTV XNK 2-9 Đắk Lắk (SMC) |
| **Phạm vi** | MVP 2 tháng (8 tuần) — Sản xuất → Chế biến → Chấm công |
| **Người soạn** | BA — Bùi Tiến Thanh |
| **Ngày soạn** | 08/05/2026 |
| **Phiên bản** | 1.4 |
| **Cập nhật** | 19/05/2026 — v1.5: Bổ sung tích hợp PM SMC KD + Sổ Ghi Mẫu mở rộng + Đối chiếu Mẫu vs TP |
| **Tài liệu nguồn** | SRS_CPNX_MES_v2.0, KE_HOACH_TRIEN_KHAI_TRUY_XUAT_EUDR.md v1.2 |

> **Hướng dẫn xem**: Mở file này bằng VS Code với extension *Markdown Preview Mermaid Support* hoặc xem trên GitHub/GitLab — các sơ đồ Mermaid sẽ render trực quan.

---

## MỤC LỤC

1. [Tổng quan & nguyên tắc thiết kế](#1-tổng-quan--nguyên-tắc-thiết-kế)
2. [Sơ đồ Use Case](#2-sơ-đồ-use-case)
3. [Luồng dữ liệu (Data Flow Diagram)](#3-luồng-dữ-liệu-data-flow-diagram)
4. [Sequence Diagram — luồng nghiệp vụ chính](#4-sequence-diagram--luồng-nghiệp-vụ-chính)
5. [Thiết kế Cơ sở dữ liệu](#5-thiết-kế-cơ-sở-dữ-liệu)
6. [Phase triển khai & Tiến độ](#6-phase-triển-khai--tiến-độ)
7. [Phụ lục](#7-phụ-lục)

---

## 1. TỔNG QUAN & NGUYÊN TẮC THIẾT KẾ

### 1.1 Phạm vi MVP đã chốt

```
[Sprint 1-2: Sản xuất]   → Mã chế biến + QR + lô NL vào dây chuyền
[Sprint 3-5: Chế biến]   → Ghi nhận mẻ + sinh lot con + truy xuất 2 chiều
[Sprint 6-8: Chấm công]  → Đánh giá hiệu suất công nhân + UAT + go-live
```

### 1.2 Trọng tâm MVP

1. **Mã chế biến** (`production_lot`) — entity cốt lõi, lấp khoảng trống lớn nhất hiện tại của khách
2. **Quét QR ở dây chuyền** — công nhân quét → app render đúng form theo machine type
3. **Sinh mã thứ phẩm** (`by_product`) — cà mẻ, lọt sàng, hạt nhẹ, phế tay
4. **Truy xuất 2 chiều** xe ↔ bao TP (xuôi + ngược)
5. **Đánh giá hiệu suất** công nhân theo ca + máy + bàn giao chéo
6. **Mẫu lưu link với lô** — gửi mẫu cho khách → khách quét QR ra lô gốc

**Bổ sung v1.1 (18/05/2026):**

7. **Quản lý vị trí kho linh hoạt** (`storage_location`) — lưu kho không cố định, track vị trí từng lô
8. **Xuất hàng ước tính** — công nhân đếm bao khi xuất chế biến, không cần cân mỗi lần
9. **Quản lý WIP** (`machine_wip`) — hàng tồn trên máy đang chế biến, clear cuối ca
10. **Đối chiếu tồn kho** (`lot_reconciliation`) — reconciliation cuối ca, điều chỉnh chênh lệch

**Bổ sung v1.4 (19/05/2026) — Đóng 3 Data Flow Gap theo BA 8.1/10:**

11. **Lệnh sản xuất** (`production_orders` + `production_order_items`) — số hóa kế hoạch Zalo (NM1/NM2/MẪU/TỊNH-XUẤT), trace KH ↔ TT qua FK process_runs
12. **Công thức đấu trộn** (`blend_formulas`) — tỷ lệ % thành phần (`13XO+16XO+BIST` …) ràng buộc sum = 100%
13. **Yêu cầu lấy mẫu khách** (`sample_requests`) — workflow PENDING → SAMPLING → SENT → APPROVED/REJECTED, tách biệt với `samples` (lưu mẫu) và `sample_dispatches` (vận chuyển)

**Bổ sung v1.5 (19/05/2026) — Tích hợp PM SMC KD + Sổ Ghi Mẫu:**

14. **Tích hợp PM SMC KD** (`kd_processing_plans`, `kd_integration_mappings`) — Lấy API kế hoạch chế biến, hợp đồng, khách hàng từ PM Kinh Doanh; Webhook nhận lệnh xuất hàng + phản hồi mẫu
15. **Sổ Ghi Mẫu mở rộng** (`sample_logs`) — Nhật ký gửi mẫu theo format Excel hiện tại (NGÀY, KH, HĐ, LOẠI HÀNG, LOT, ĐẠT/KO ĐẠT); Link với Processing Plan từ PM KD
16. **Đối chiếu Mẫu vs Thành Phẩm** (`sample_product_reconciliations`) — So sánh kết quả KCS mẫu gửi khách với thành phẩm thực tế; Cảnh báo chênh lệch trước xuất hàng

### 1.3 Nguyên tắc thiết kế

| Nguyên tắc | Áp dụng |
|---|---|
| **Đơn giản trước, phức tạp sau** | Cắt scope: bỏ Cupping, FMS deep, vệ tinh, multi-tenant trong MVP |
| **Schema-driven** | 1 form Nhật ký mẻ generic — render theo `process_stage_templates`, không 16 form GMP riêng |
| **Truy xuất không đứt đoạn** | Mọi chuyển giao phải tạo entity (TruckReceipt → SiloBatch → ProductionLot → ProcessRun → BagItem) |
| **Audit-ready từ ngày 1** | `audit_logs` immutable cho mọi thay đổi · `evidences` link tới entity nghiệp vụ |
| **Kế thừa ERP** | Không xây lại WMS — pull master code từ ERP qua mapping table |
| **Multi-tenant ready** | Mọi bảng nghiệp vụ có cột `tenant_id` ngay từ ngày đầu (cost gần 0) |

### 1.4 Tech stack chốt

- **Backend**: ASP.NET Core 8 + EF Core + SQL Server 2019+
- **Frontend**: Razor MVC + Bootstrap 5 + jQuery + DataTables (theo rule EcoTech2A)
- **Mobile/Tablet**: PWA cùng codebase, offline-first qua ServiceWorker
- **Auth**: Cookie (Portal) + JWT (API)
- **Real-time**: SignalR cho cảnh báo CCP và đồng bộ trạng thái lot

### 1.5 Thông tin vận hành từ khảo sát (19/05/2026)

> Kết quả phỏng vấn trực tiếp khách hàng SMC để làm rõ các chi tiết thiết kế.

#### Thông số kỹ thuật cà phê

| Chỉ tiêu | Giá trị | Công thức/Ghi chú |
|----------|---------|-------------------|
| 1 m³ | 1.000 lít | Đơn vị quy đổi chuẩn |
| Bao jumbo | 1,2m × 1,2m × 1,45m = **2,088 m³** | Chứa được 1 tấn cà phê |
| Mật độ cà phê | ≈ **479 kg/m³** | 1.000 kg ÷ 2,088 m³ |
| Chênh 1% ẩm | ≈ **11,36 kg/tấn** | Công thức bên dưới |

**Công thức tính chênh lệch khối lượng do độ ẩm:**
```
Weight_new = Weight_old × (100 - Moisture_old) / (100 - Moisture_new)

Ví dụ: 1.000 kg ở 13% → sấy xuống 12%
Weight_new = 1.000 × (100 - 13) / (100 - 12) = 1.000 × 87/88 = 988,64 kg
Hao hụt do sấy: 1.000 - 988,64 = 11,36 kg
```

#### Cấu hình vận hành

| Thông tin | Giá trị | Ảnh hưởng thiết kế |
|-----------|---------|-------------------|
| Số dây chuyền | **2** | Entity `ProductionLine` (không phải 2 nhà máy) |
| Nhân sự mỗi ca | **6** người (1 tổ trưởng + 5 công nhân) | Chỉ tổ trưởng cần account |
| Người nhập liệu | **Tổ trưởng** | Đơn giản hóa UI cho 1 vai trò |
| Cuối ca | **Chạy hết** hàng trên máy | WIP cuối ca = 0, không cần track |
| QR trong SX | **KHÔNG** in giữa quá trình | Chỉ in khi đóng bao |
| Trộn hàng | **CÓ** | `parent_lot_ids[]` bắt buộc lưu |
| Lot nhiều vị trí | **CÓ** | Quan hệ N-N Lot ↔ StorageLocation |

#### Cấu trúc mã hàng

```
[GRADE][SIZE][STATE]  →  R118CL, R213ST, R118WP...

GRADE: R1, R2, R3
SIZE:  13, 16, 18, 20, Bi, LS
STATE: XO (Xô), ST (Standard), CL (Clean), WP (Wet Polished), NE (Nestle)
```

#### Loại bao

| Loại | Dung tích | Dùng khi |
|------|-----------|----------|
| PP | 60 kg | Bao tiêu chuẩn xuất khẩu |
| Jumbo/BBOB | 1.000 kg | Container, bulk |

#### Phân quyền (Đơn giản hóa từ 8 → 3)

| Vai trò | Mô tả | Account cần |
|---------|-------|-------------|
| Sếp tổng | Full access | Có |
| Điều hành | Quản đốc + KCS + Kế toán | Có |
| Nhân viên | Tổ trưởng nhập liệu | Có |
| Công nhân | Đứng máy | **KHÔNG** cần account |
- **Object storage**: MinIO on-prem cho ảnh mẫu, file đính kèm
- **In nhãn**: Zebra ZPL over TCP/IP

---

## 2. SƠ ĐỒ USE CASE

### 2.1 Use Case Diagram tổng quan

```mermaid
flowchart LR
    classDef actor fill:#1454a3,stroke:#0c3470,color:#fff,font-weight:bold
    classDef uc fill:#eaf1fb,stroke:#1454a3,color:#0a0101
    classDef sysactor fill:#138a4a,stroke:#0e6d3a,color:#fff,font-weight:bold

    A1((Bảo vệ /<br/>Cổng cân)):::actor
    A2((Quản đốc)):::actor
    A3((Công nhân)):::actor
    A4((KCS)):::actor
    A5((NV Đóng bao)):::actor
    A6((Kế toán kho)):::actor
    A7((Giám đốc)):::actor
    A8((Khách / Audit)):::actor
    SYS((ERP /<br/>FMS)):::sysactor

    UC01[UC-01<br/>Tiếp nhận xe]:::uc
    UC10[UC-10<br/>Lập kế hoạch ca]:::uc
    UC11[UC-11<br/>Tạo Production Order]:::uc
    UC12[UC-12<br/>Phê duyệt Split/Merge]:::uc
    UC20[UC-20<br/>Check-in máy]:::uc
    UC21[UC-21<br/>Ghi nhận mẻ]:::uc
    UC22[UC-22<br/>Sinh mã thứ phẩm]:::uc
    UC23[UC-23<br/>Bàn giao ca]:::uc
    UC24[UC-24<br/>Clear WIP cuối ca]:::uc
    UC25[UC-25<br/>Xuất hàng ước tính]:::uc
    UC30[UC-30<br/>Worklist KCS]:::uc
    UC31[UC-31<br/>Lấy mẫu / Quyết định lot]:::uc
    UC32[UC-32<br/>Quản lý mẫu lưu]:::uc
    UC40[UC-40<br/>Tạo lệnh đóng bao]:::uc
    UC41[UC-41<br/>In nhãn QR + cấp BagItem]:::uc
    UC50[UC-50<br/>Lệnh xuất theo PO]:::uc
    UC51[UC-51<br/>Picking + xuất kho]:::uc
    UC52[UC-52<br/>Đối chiếu tồn kho]:::uc
    UC53[UC-53<br/>Duyệt chênh lệch]:::uc
    UC54[UC-54<br/>Chuyển kho nội bộ]:::uc
    UC60[UC-60<br/>Bảng xếp hạng hiệu suất]:::uc
    UC61[UC-61<br/>Báo cáo phế tuần]:::uc
    UC70[UC-70<br/>Dashboard điều hành]:::uc
    UC71[UC-71<br/>Truy xuất xuôi bao→vườn]:::uc
    UC72[UC-72<br/>Truy xuất ngược vườn→bao]:::uc
    UC80[UC-80<br/>Quét QR công khai]:::uc
    UC90[UC-90<br/>Đồng bộ master data]:::uc

    A1 --> UC01
    A2 --> UC10 & UC11 & UC12 & UC54 & UC60
    A3 --> UC20 & UC21 & UC22 & UC23 & UC24 & UC25
    A4 --> UC30 & UC31 & UC32 & UC52 & UC53
    A5 --> UC40 & UC41
    A6 --> UC50 & UC51 & UC52 & UC54 & UC61
    A7 --> UC60 & UC70 & UC71 & UC72
    A8 --> UC80
    SYS -.-> UC90
    UC90 -.-> UC01
```

### 2.2 Bảng Use Case theo Actor

| Actor | UC | Mô tả ngắn | Tần suất | Độ ưu tiên |
|---|---|---|---|---|
| **Bảo vệ / Cổng cân** | UC-01 | Tiếp nhận xe (cân + KCS sơ bộ + nhập kho) | Mỗi xe vào | P0 |
| **Quản đốc** | UC-10 | Lập kế hoạch ca (gán worker × máy) | 2 lần/ngày | P0 |
| | UC-11 | Tạo Production Order từ kho NL (NM1/NM2/MẪU/TỊNH-XUẤT theo Zalo + blend formula) (v1.4) | 5-10 lần/ngày | P0 |
| | UC-12 | Phê duyệt split/merge lot | 3-5 lần/ngày | P0 |
| **Công nhân** | UC-20 | Check-in máy đầu ca | 1 lần/ca | P0 |
| | UC-21 | Ghi nhận mẻ (1 form generic) | 5-15 lần/ca | P0 |
| | UC-22 | Sinh mã thứ phẩm (cà mẻ, lọt sàng...) | 2-5 lần/ca | P0 |
| | UC-23 | Bàn giao ca + giám sát chéo | 1 lần/ca | P0 |
| | **UC-24** | **Clear WIP cuối ca** (v1.1) | 1 lần/ca | P0 |
| | **UC-25** | **Xuất hàng ước tính** (đếm bao) (v1.1) | 3-10 lần/ca | P0 |
| **KCS** | UC-30 | Xem worklist CCP cần kiểm | Liên tục | P0 |
| | UC-31 | Lấy mẫu + quyết định PASS/REWORK/REJECT/DOWNGRADE | 10-20 lần/ngày | P0 |
| | UC-32 | Quản lý mẫu lưu + gửi mẫu cho khách | 1-3 lần/tuần | P0 |
| | UC-33 | **Xử lý yêu cầu lấy mẫu khách hàng** (sample request workflow) (v1.4) | 2-5 lần/tuần | P0 |
| | **UC-52** | **Đối chiếu tồn kho cuối ca** (v1.1) | 1 lần/ca | P0 |
| | **UC-53** | **Duyệt chênh lệch > ngưỡng** (v1.1) | Khi cần | P0 |
| **NV Đóng bao** | UC-40 | Tạo lệnh đóng bao từ lot PASS CCP-4 | 5-10 lần/ngày | P0 |
| | UC-41 | In nhãn QR + cấp BagItem ID | Theo bao | P0 |
| **Kế toán kho** | UC-50 | Tạo lệnh xuất theo PO khách | 2-5 lần/ngày | P0 |
| | UC-51 | Picking + xuất kho (FIFO/FEFO) | Theo lệnh | P0 |
| | **UC-54** | **Chuyển kho nội bộ** (v1.1) | 3-5 lần/ngày | P0 |
| | UC-61 | Báo cáo phế tuần | 1 lần/tuần | P0 |
| **Giám đốc** | UC-60 | Bảng xếp hạng hiệu suất công nhân | Hàng tuần | P0 |
| | UC-70 | Dashboard điều hành | Liên tục | P0 |
| | UC-71 | Truy xuất xuôi (bao TP → vườn) | Khi cần | P0 |
| | UC-72 | Truy xuất ngược (vườn/xe → bao) | Khi cần (thu hồi) | P0 |
| **Khách / Audit** | UC-80 | Quét QR công khai trên bao TP | Tùy khách | P0 |
| **ERP/FMS (system)** | UC-90 | Đồng bộ master code (NCC, NL, SKU) | Daily batch | P1 |

### 2.3 Use Case Scenario chi tiết — 5 UC quan trọng nhất

#### UC-01 · Tiếp nhận xe

| Mục | Nội dung |
|---|---|
| **Actor chính** | Bảo vệ / NV cổng cân |
| **Actor phụ** | KCS (lấy mẫu sơ bộ), ERP (push phiếu cân) |
| **Tiền điều kiện** | Worker đã đăng nhập, các thiết bị (cân, Kett, camera) online |
| **Hậu điều kiện** | TruckReceipt + ProductionLot mới được tạo, NL đã đổ silo hoặc xếp pallet, ERP đã nhận phiếu nhập |
| **Luồng chính** | 1. Xe vào cổng — Camera OCR auto-fill BSX<br>2. Cân điện tử RS232 → auto-fill Gross<br>3. NV chọn NCC từ dropdown (lấy từ ERP master)<br>4. KCS lấy mẫu, nhập Ẩm Kett (auto), tạp chất (rác/đá/cành), đen vỡ, mốc<br>5. Hệ thống check ngưỡng HACCP → Đạt/Cần duyệt/Từ chối<br>6. NV chọn silo đích hoặc pallet kho NL<br>7. Hệ thống tạo TruckReceipt + ProductionLot + In nhãn QR cho từng bao 60kg<br>8. Push phiếu nhập sang ERP |
| **Luồng phụ** | 5a. Ẩm > 15.2% → Khóa phiếu, đề xuất từ chối<br>6a. Silo blend nhiều NCC → cảnh báo, KCS xác nhận |
| **Exception** | Cân không phản hồi → cho phép nhập tay với note "Manual entry" |

#### UC-21 · Ghi nhận mẻ (form generic)

| Mục | Nội dung |
|---|---|
| **Actor chính** | Công nhân vận hành máy |
| **Tiền điều kiện** | Worker đã check-in máy đầu ca (UC-20), Lot đang chạy được scan QR |
| **Hậu điều kiện** | ProcessRun mới được tạo, Lot có thể split/merge, Yield được tính, CCP work item gửi sang KCS nếu cần |
| **Luồng chính** | 1. Worker quét QR lot đang xử lý<br>2. App load `process_stage_templates` theo machine.type<br>3. Render form với các trường đã định nghĩa trong template<br>4. Worker nhập kg vào, kg ra, các params đặc thù<br>5. Hệ thống tự tính yield, check ngưỡng<br>6. Nếu là CCP → tạo `qc_work_items` đẩy sang Worklist KCS<br>7. Cập nhật trạng thái lot (current_stage), tạo lot con nếu split |
| **Luồng phụ** | 4a. Yield ngoài ngưỡng → cảnh báo, yêu cầu nhập lý do<br>5a. Sinh phế (cà mẻ, lọt sàng) → mở UC-22 |
| **Exception** | Mất mạng → ghi vào IndexedDB, sync khi online |

#### UC-71 · Truy xuất xuôi (bao TP → vườn trồng)

| Mục | Nội dung |
|---|---|
| **Actor chính** | Giám đốc / Khách hàng / Audit |
| **Tiền điều kiện** | BagItem ID hoặc QR đã có |
| **Hậu điều kiện** | Hiển thị toàn bộ chuỗi 8 chặng + cho phép tải PDF hồ sơ |
| **Luồng chính** | 1. User quét QR hoặc nhập BagItem ID<br>2. Hệ thống lookup `bag_items` → `packaging_runs` → `production_lots` → trace ngược qua `parent_lot_codes[]`<br>3. Lấy `process_runs` theo từng lot trong chuỗi<br>4. Lấy `qc_inspections` link với từng process_run<br>5. Lấy `truck_receipts` và `silo_batches` từ lot gốc<br>6. Lấy supplier + plot từ truck_receipt<br>7. Render timeline 32+ sự kiện + bản đồ vùng trồng + checklist CCP<br>8. Cho phép export PDF |
| **Hiệu năng** | < 500ms cho full chain |

#### UC-31 · KCS lấy mẫu + quyết định lot

| Mục | Nội dung |
|---|---|
| **Actor chính** | KCS |
| **Tiền điều kiện** | Có CCP work item trong worklist |
| **Hậu điều kiện** | QCInspection mới, lot có quyết định PASS/REWORK/REJECT/DOWNGRADE |
| **Luồng chính** | 1. KCS mở worklist, click CCP cần kiểm<br>2. App render form sampling theo template stage_code<br>3. KCS lấy mẫu, nhập kết quả + đính ảnh + ghi mã mẫu lưu<br>4. Hệ thống tự đánh giá theo ngưỡng tiêu chuẩn<br>5. KCS xác nhận quyết định (có thể override)<br>6. Ký số → QCInspection được lưu immutable<br>7. Cập nhật trạng thái lot, mở khóa công đoạn tiếp theo |

#### UC-41 · In nhãn QR + cấp BagItem ID

| Mục | Nội dung |
|---|---|
| **Actor chính** | NV Đóng bao |
| **Tiền điều kiện** | Lot PASS CCP-4 |
| **Hậu điều kiện** | N BagItem được tạo, N nhãn ZPL được in |
| **Luồng chính** | 1. NV chọn lot từ list lot PASS<br>2. Chọn SKU + số bao + pallet đích<br>3. Hệ thống generate N BagItem ID (`BAG-YYYYMMDD-NNNNNN`)<br>4. Sinh ZPL command + push máy in Zebra qua TCP<br>5. Sau in xong, NV cân tịnh từng bao, scan nhãn xác nhận<br>6. Cập nhật InventoryMovement IN cho kho TP |

### 2.4 Use Case Scenario — UC mới v1.1

#### UC-25 · Xuất hàng ước tính (đếm bao)

| Mục | Nội dung |
|---|---|
| **Actor chính** | Công nhân |
| **Tiền điều kiện** | Lot BULK đang lưu tại Silo/Kho, Worker đã check-in máy |
| **Hậu điều kiện** | InventoryMovement OUT được tạo, Lot.available_qty trừ đi |
| **Luồng chính** | 1. Worker chọn vị trí nguồn (Silo/Kho)<br>2. Hệ thống hiển thị các Lot có sẵn tại vị trí<br>3. Worker chọn Lot cần xuất<br>4. Worker nhập số bao lấy ra (VD: 50 bao)<br>5. Hệ thống tính qty ước tính = số_bao × 60kg<br>6. Worker chọn máy đích (NM1, NM2...)<br>7. Hệ thống tạo InventoryMovement OUT + MachineWIP<br>8. Cập nhật Lot trạng thái IN_PROCESS |
| **Luồng phụ** | 5a. Qty ước tính > available_qty → cảnh báo, yêu cầu xác nhận |
| **Ghi chú** | Đây là ước tính — sẽ đối chiếu cuối ca qua UC-52 |

#### UC-52 · Đối chiếu tồn kho cuối ca

| Mục | Nội dung |
|---|---|
| **Actor chính** | KCS / Kế toán kho |
| **Tiền điều kiện** | Cuối ca hoặc cuối ngày |
| **Hậu điều kiện** | LotReconciliation được tạo, chênh lệch được ghi nhận |
| **Luồng chính** | 1. KCS chọn vị trí cần đối chiếu (Silo/Kho)<br>2. Hệ thống hiển thị tồn theo sổ sách (book_qty)<br>3. KCS nhập tồn thực tế (đếm bao hoặc cân)<br>4. Hệ thống tính chênh lệch = actual - book<br>5. KCS chọn lý do chênh lệch<br>6. Nếu chênh lệch ≤ ngưỡng (2%) → tự duyệt<br>7. Nếu chênh lệch > ngưỡng → gửi duyệt UC-53<br>8. Tạo Adjustment Movement để cân bằng sổ |
| **Luồng phụ** | 3a. Chụp ảnh minh chứng (tùy chọn) |

#### UC-53 · Duyệt chênh lệch

| Mục | Nội dung |
|---|---|
| **Actor chính** | KCS Leader |
| **Tiền điều kiện** | Có LotReconciliation chờ duyệt (chênh lệch > ngưỡng) |
| **Hậu điều kiện** | LotReconciliation được duyệt/từ chối |
| **Luồng chính** | 1. KCS Leader xem danh sách chờ duyệt<br>2. Review chi tiết: book vs actual, lý do, ảnh<br>3. Duyệt hoặc Từ chối<br>4. Nếu duyệt → tạo Adjustment Movement<br>5. Nếu từ chối → yêu cầu kiểm tra lại |

#### UC-24 · Clear WIP cuối ca

| Mục | Nội dung |
|---|---|
| **Actor chính** | Công nhân |
| **Tiền điều kiện** | Cuối ca, có MachineWIP ACTIVE trên máy đang vận hành |
| **Hậu điều kiện** | MachineWIP được clear, tồn trên máy được ghi nhận |
| **Luồng chính** | 1. Worker mở form Clear WIP<br>2. Hệ thống hiển thị tồn ước tính trên máy<br>3. Worker nhập tồn thực tế (đếm/ước tính)<br>4. Hệ thống tính: qty_loaded - qty_output - qty_remaining<br>5. Chênh lệch = loss trong quá trình<br>6. MachineWIP chuyển status CLEARED |
| **Luồng phụ** | 4a. Loss > ngưỡng → cảnh báo, yêu cầu ghi chú |

#### UC-54 · Chuyển kho nội bộ

| Mục | Nội dung |
|---|---|
| **Actor chính** | Quản đốc / Kế toán kho |
| **Tiền điều kiện** | Lot đang lưu tại một vị trí |
| **Hậu điều kiện** | InventoryMovement TRANSFER được tạo, Lot.current_location_id cập nhật |
| **Luồng chính** | 1. Chọn Lot cần chuyển (quét QR hoặc search)<br>2. Hệ thống hiển thị vị trí hiện tại<br>3. Chọn vị trí đích<br>4. Nhập số lượng (toàn bộ hoặc một phần)<br>5. Nhập lý do chuyển<br>6. Xác nhận → tạo InventoryMovement TRANSFER<br>7. Cập nhật Lot.current_location_id |

---

## 3. LUỒNG DỮ LIỆU (DATA FLOW DIAGRAM)

### 3.1 Context Diagram (DFD Level 0)

```mermaid
flowchart TB
    classDef ext fill:#be9c79,stroke:#8a6a3f,color:#fff
    classDef sys fill:#1454a3,stroke:#0c3470,color:#fff,font-weight:bold

    SMC[CPNX-MES<br/>Hệ thống số hóa<br/>nhà máy SMC]:::sys

    Worker((Công nhân)):::ext
    KCS((KCS)):::ext
    Manager((Quản đốc)):::ext
    Acc((Kế toán)):::ext
    Buyer((Khách hàng)):::ext
    ERP[ERP hiện hữu]:::ext
    Devices[Cân + Kett +<br/>Camera + Máy in]:::ext
    Sat[Sentinel-2 / WRI<br/>P2 - hoãn]:::ext

    Worker -- Quét QR · Ghi mẻ · Bàn giao ca --> SMC
    SMC -- Form đúng stage · Cảnh báo --> Worker
    KCS -- Kết quả KCS · Quyết định lot --> SMC
    SMC -- Worklist · Mẫu cần lưu --> KCS
    Manager -- Kế hoạch · Production Order · Phê duyệt --> SMC
    SMC -- Dashboard · Bảng xếp hạng --> Manager
    Acc -- Lệnh xuất · Picking --> SMC
    SMC -- Báo cáo phế tuần · Tồn kho --> Acc
    Buyer -- Quét QR công khai --> SMC
    SMC -- Trang truy xuất · Hồ sơ PDF --> Buyer

    Devices -- Trọng lượng · Ẩm · BSX · Log --> SMC
    SMC -- Lệnh in nhãn ZPL --> Devices

    ERP -- Master code (NCC, NL, SKU) --> SMC
    SMC -- Phiếu nhập · phiếu xuất · sản lượng phế --> ERP
```

### 3.2 DFD Level 1 — phân rã 4 process chính

```mermaid
flowchart LR
    classDef proc fill:#eaf1fb,stroke:#1454a3,color:#0a0101
    classDef store fill:#f7f1e9,stroke:#be9c79,color:#0a0101
    classDef ext fill:#be9c79,stroke:#8a6a3f,color:#fff

    P1[P1<br/>Tiếp nhận<br/>NL]:::proc
    P2[P2<br/>Sản xuất<br/>+ Chế biến]:::proc
    P3[P3<br/>QC + Đóng bao<br/>+ Xuất kho]:::proc
    P4[P4<br/>Truy xuất +<br/>Báo cáo]:::proc

    DS1[(D1: Master<br/>NCC, máy, SKU)]:::store
    DS2[(D2: Truck Receipt<br/>+ Silo Batch)]:::store
    DS3[(D3: Production Lot<br/>+ Process Run)]:::store
    DS4[(D4: QC Inspection<br/>+ Sample)]:::store
    DS5[(D5: Bag Item<br/>+ Inventory)]:::store
    DS6[(D6: Performance<br/>+ Audit Log)]:::store

    Worker((Công nhân)):::ext
    KCS((KCS)):::ext
    Manager((Quản đốc)):::ext
    ERP[ERP]:::ext
    Buyer((Khách)):::ext

    ERP -- Pull master --> DS1
    Manager -- Cấu hình --> DS1

    P1 -- Đọc NCC, máy --> DS1
    P1 -- Lưu phiếu cân --> DS2
    P1 -- Push phiếu nhập --> ERP
    Worker -- Cân + KCS sơ bộ --> P1

    P2 -- Đọc Truck/Silo --> DS2
    P2 -- Tạo Production Lot --> DS3
    P2 -- Sinh thứ phẩm --> DS3
    P2 -- Ghi performance --> DS6
    Worker -- Quét QR + ghi mẻ --> P2
    Manager -- Tạo Production Order --> P2

    P3 -- Đọc Lot --> DS3
    P3 -- Lưu QC --> DS4
    P3 -- Tạo Bag Item --> DS5
    P3 -- Push xuất kho --> ERP
    KCS -- Kết quả KCS --> P3

    P4 -- Đọc tất cả --> DS3
    P4 -- Đọc Bag/Inventory --> DS5
    P4 -- Đọc QC --> DS4
    Buyer -- Quét QR --> P4
    P4 -- Trả timeline + PDF --> Buyer
```

### 3.3 Data Flow chi tiết — luồng truy xuất 2 chiều

```mermaid
flowchart LR
    classDef e fill:#fff,stroke:#1454a3,color:#0a0101

    Plot[Plot<br/>FRM01-B03]:::e
    Sup[Supplier<br/>NHO01]:::e
    Truck[TruckReceipt<br/>CAN-...001]:::e
    Silo[SiloBatch<br/>SB-S01-007]:::e
    Lot[ProductionLot<br/>PRD-260508-NHO01-007]:::e
    Run[ProcessRun<br/>x N stages]:::e
    Child[Lot con<br/>...-S18, -S16, -S13]:::e
    Bag[BagItem<br/>BAG-...001423]:::e
    Sale[SalesOrder<br/>PO-EU-2026-08]:::e

    Plot -.--> Sup
    Sup --> Truck
    Truck --> Silo
    Silo -- silo_batch_consumption[]<br/>FIFO --> Lot
    Lot -- process_runs --> Run
    Run --> Child
    Child --> Bag
    Bag --> Sale

    Bag -. parent_lot · trace forward .-> Lot
    Lot -. trace backward · % blend .-> Silo
    Silo -. trace backward .-> Truck
    Truck -. supplier + plot .-> Plot
```

---

## 4. SEQUENCE DIAGRAM — luồng nghiệp vụ chính

### 4.1 Tiếp nhận xe (UC-01)

```mermaid
sequenceDiagram
    autonumber
    actor Driver as Tài xế
    actor Guard as Bảo vệ
    actor KCS as KCS
    participant App as CPNX-MES App
    participant Cam as Camera OCR
    participant Scale as Cân điện tử
    participant Kett as Máy Kett
    participant Printer as Máy in Zebra
    participant DB as Database
    participant ERP as ERP

    Driver->>Cam: Xe vào cổng
    Cam->>App: Auto-fill BSX (47C-87651)
    Driver->>Scale: Đỗ xe lên cân
    Scale->>App: Stream Gross 6.420kg (RS232)
    Guard->>App: Chọn NCC từ dropdown
    App->>DB: Tạo TruckReceipt (status=pending)

    KCS->>Driver: Lấy mẫu 100% bao
    KCS->>Kett: Đo độ ẩm
    Kett->>App: Số đọc 148
    KCS->>App: Nhập Tạp chất breakdown,<br/>Đen vỡ, Mốc
    App->>App: Check ngưỡng HACCP
    App-->>KCS: Đạt → cho phép tiếp nhận

    Guard->>App: Chọn silo đích S-01
    App->>DB: Tạo SiloBatch + ProductionLot
    App->>DB: Update TruckReceipt status=accepted
    App->>Printer: Gửi ZPL in 104 nhãn QR
    Printer-->>Driver: Nhãn dán lên 104 bao 60kg
    App->>ERP: Push phiếu nhập (async)
    ERP-->>App: Confirmation
    App-->>Guard: Hoàn tất
```

### 4.2 Công nhân ghi nhận mẻ (UC-21)

```mermaid
sequenceDiagram
    autonumber
    actor W as Công nhân
    participant Tab as Tablet/PWA
    participant App as Backend
    participant DB as Database
    participant SignalR

    W->>Tab: Check-in đầu ca máy DRY-02
    Tab->>App: GET /machines/DRY-02
    App->>DB: SELECT machine + stage_template
    DB-->>App: type=dryer → template GMP03
    App-->>Tab: Render form Sấy<br/>(temp, duration, kett_in, kett_out)

    W->>Tab: Quét QR Lot PRD-260508-NHO01-007
    Tab->>App: GET /lots/{code}
    App-->>Tab: Hiển thị thông tin lot

    W->>Tab: Nhập qty_in 5000kg, params sấy
    W->>Tab: Submit
    Tab->>App: POST /process-runs
    App->>App: Tính yield = qty_out/qty_in
    App->>DB: INSERT process_runs
    App->>DB: UPDATE production_lots.current_stage

    alt Yield ngoài ngưỡng
        App->>SignalR: Broadcast warning
        SignalR-->>Tab: Hiển thị cảnh báo
        App->>DB: INSERT qc_work_items (cho KCS)
    end

    alt Stage là CCP
        App->>DB: INSERT qc_work_items
        App->>SignalR: Notify KCS
    end

    App-->>Tab: Lot chuyển sang stage tiếp theo
```

### 4.3 Truy xuất xuôi từ bao TP (UC-71)

```mermaid
sequenceDiagram
    autonumber
    actor U as Khách hàng / Audit
    participant Web as Trang công khai
    participant API as API
    participant DB as Database
    participant Cache as Redis Cache

    U->>Web: Quét QR BAG-20260507-001423
    Web->>API: GET /trace/forward/BAG-...

    API->>Cache: Lookup cache?
    alt Cache hit
        Cache-->>API: Cached chain
    else Cache miss
        API->>DB: SELECT bag_item + packaging_run
        API->>DB: SELECT production_lot (chain via parent_lot_codes)
        API->>DB: SELECT process_runs theo từng lot
        API->>DB: SELECT qc_inspections
        API->>DB: SELECT silo_batches + truck_receipts
        API->>DB: SELECT supplier + plot
        API->>API: Tính % blend từ silo_batch_consumption
        API->>Cache: Set cache 1h
    end

    API-->>Web: JSON timeline 32 sự kiện
    Web-->>U: Render trang truy xuất

    U->>Web: Click "Tải PDF"
    Web->>API: GET /trace/forward/BAG-.../pdf
    API->>API: Generate PDF với QuestPDF
    API-->>Web: PDF file
    Web-->>U: Download
```

### 4.4 Bàn giao ca + giám sát chéo (UC-23)

```mermaid
sequenceDiagram
    autonumber
    actor W1 as Worker ca trước
    actor W2 as Worker ca sau
    participant App
    participant DB

    Note over W1: Cuối ca sáng
    W1->>App: Mở form bàn giao ca
    App->>DB: SELECT process_runs trong ca
    App-->>W1: Tổng hợp sản lượng + sự cố
    W1->>App: Ghi chú bàn giao + ký số
    App->>DB: INSERT shift_handovers (status=pending)

    Note over W2: Đầu ca chiều
    W2->>App: Check-in máy + quét QR W1
    App->>DB: SELECT shift_handovers latest
    App-->>W2: Hiển thị bàn giao của W1
    W2->>App: Xác nhận đã đọc + ký số
    App->>DB: UPDATE shift_handovers (status=acknowledged, witness_id=W2)
    App->>DB: INSERT performance_metrics<br/>cho W1 đã được giám sát chéo

    Note over App: Cuối tuần auto<br/>tổng hợp KPI
```

### 4.5 Xuất hàng ước tính + WIP (UC-25) — v1.1

```mermaid
sequenceDiagram
    autonumber
    actor W as Công nhân
    participant Tab as Tablet/PWA
    participant App as Backend
    participant DB as Database

    W->>Tab: Mở form Xuất hàng chế biến
    W->>Tab: Chọn nguồn: SILO-01
    Tab->>App: GET /storage-locations/SILO-01/lots
    App->>DB: SELECT production_lots WHERE current_location_id = SILO-01
    App-->>Tab: Danh sách Lot có sẵn

    W->>Tab: Chọn Lot PRD-260515-NHO01-003
    W->>Tab: Nhập số bao: 50 bao × 60kg = 3,000 kg
    W->>Tab: Chọn máy đích: NM1
    Tab->>App: POST /inventory-movements/estimate-out

    App->>DB: INSERT inventory_movements (type=OUT, qty_kg=3000, from_location=SILO-01)
    App->>DB: UPDATE production_lots SET available_qty -= 3000, lot_status='IN_PROCESS'
    App->>DB: INSERT machine_wip (machine_id=NM1, lot_id=..., qty_loaded=3000)
    
    App-->>Tab: Thành công — Lot đang trên máy NM1
    
    Note over W: Tiếp tục chế biến...
    Note over App: Cuối ca → UC-24 Clear WIP + UC-52 Reconciliation
```

### 4.6 Đối chiếu tồn kho cuối ca (UC-52) — v1.1

```mermaid
sequenceDiagram
    autonumber
    actor KCS as KCS
    participant Tab as Tablet/PWA
    participant App as Backend
    participant DB as Database
    actor Leader as KCS Leader

    Note over KCS: Cuối ca sáng
    KCS->>Tab: Mở form Đối chiếu tồn kho
    KCS->>Tab: Chọn vị trí: SILO-01
    Tab->>App: GET /reconciliation/book-qty?location=SILO-01
    App->>DB: SELECT SUM movements, Lot tồn
    App-->>Tab: Tồn sổ sách: 12,800 kg

    KCS->>Tab: Nhập tồn thực tế: 12,500 kg (đếm 208 bao)
    KCS->>Tab: Chọn lý do: Hao hụt vận chuyển
    Tab->>App: POST /reconciliation

    App->>App: Tính chênh lệch = 12,500 - 12,800 = -300 kg (-2.34%)
    
    alt Chênh lệch ≤ 2%
        App->>DB: INSERT lot_reconciliation (status=AUTO_APPROVED)
        App->>DB: INSERT inventory_movements (type=ADJUST, qty=-300)
        App-->>Tab: Đã tự động duyệt + điều chỉnh
    else Chênh lệch > 2%
        App->>DB: INSERT lot_reconciliation (status=PENDING_APPROVAL)
        App-->>Tab: Chờ KCS Leader duyệt
        App->>Leader: SignalR notify: Có phiếu chờ duyệt
        
        Note over Leader: UC-53 Duyệt
        Leader->>Tab: Review + Duyệt
        Tab->>App: PUT /reconciliation/{id}/approve
        App->>DB: UPDATE lot_reconciliation (approved_by, approved_at)
        App->>DB: INSERT inventory_movements (type=ADJUST)
    end
```

### 4.7 Chuyển kho nội bộ (UC-54) — v1.1

```mermaid
sequenceDiagram
    autonumber
    actor Acc as Kế toán kho
    participant App as Backend
    participant DB as Database

    Acc->>App: Quét QR Lot PRD-260515-NHO01-003-18WP
    App->>DB: SELECT lot + current_location
    App-->>Acc: Lot đang ở KHO-A01, qty=8,500 kg

    Acc->>App: Chọn đích: KHO-A05
    Acc->>App: Qty: Toàn bộ (8,500 kg)
    Acc->>App: Lý do: Chuyển chờ xuất đơn hàng MARUBENI

    App->>DB: INSERT inventory_movements (type=TRANSFER, from=KHO-A01, to=KHO-A05)
    App->>DB: UPDATE production_lots SET current_location_id = KHO-A05
    
    App-->>Acc: Đã chuyển thành công
    
    Note over App: Lịch sử di chuyển được lưu<br/>Truy vết ngược: KHO-A05 → KHO-A01 → MACHINE-NM1 → SILO-01
```

---

## 5. THIẾT KẾ CƠ SỞ DỮ LIỆU

### 5.1 Sơ đồ ERD tổng quan

```mermaid
erDiagram
    SUPPLIERS ||--o{ PLOTS : has
    SUPPLIERS ||--o{ TRUCK_RECEIPTS : delivers
    PLOTS ||--o{ TRUCK_RECEIPTS : sources
    TRUCK_RECEIPTS ||--|{ SILO_BATCHES : creates
    SILOS ||--o{ SILO_BATCHES : contains
    SILO_BATCHES ||--o{ LOT_SILO_CONSUMPTIONS : consumed_in
    PRODUCTION_LOTS ||--o{ LOT_SILO_CONSUMPTIONS : consumes
    PRODUCTION_LOTS ||--o{ PRODUCTION_LOTS : parent_of
    PRODUCTION_LOTS ||--o{ PROCESS_RUNS : runs
    MACHINES ||--o{ PROCESS_RUNS : on
    EMPLOYEES ||--o{ PROCESS_RUNS : operated_by
    PROCESS_STAGE_TEMPLATES ||--o{ PROCESS_RUNS : template_for
    PROCESS_RUNS ||--o{ BY_PRODUCTS : produces
    PROCESS_RUNS ||--o{ QC_INSPECTIONS : triggers
    PRODUCTION_LOTS ||--o{ QC_INSPECTIONS : inspected
    QC_INSPECTIONS ||--o{ SAMPLES : retains
    SAMPLES ||--o{ SAMPLE_DISPATCHES : sent_via
    PRODUCTION_LOTS ||--|{ PACKAGING_RUNS : packed_into
    SKUS ||--o{ PACKAGING_RUNS : sku
    PACKAGING_RUNS ||--|{ BAG_ITEMS : contains
    BAG_ITEMS ||--o{ INVENTORY_MOVEMENTS : moves
    SALES_ORDERS ||--o{ INVENTORY_MOVEMENTS : triggers
    EMPLOYEES ||--o{ PERFORMANCE_METRICS : measured
    EMPLOYEES ||--o{ SHIFT_HANDOVERS : hands_over
    EMPLOYEES ||--o{ SHIFT_HANDOVERS : witnesses
    EMPLOYEES ||--o{ AUDIT_LOGS : performs
    
    %% NEW v1.1: Storage & Inventory Management
    STORAGE_LOCATIONS ||--o{ STORAGE_LOCATIONS : parent_of
    STORAGE_LOCATIONS ||--o{ INVENTORY_MOVEMENTS : from_location
    STORAGE_LOCATIONS ||--o{ INVENTORY_MOVEMENTS : to_location
    PRODUCTION_LOTS }|--|| STORAGE_LOCATIONS : current_location
    
    %% NEW v1.1: WIP Management
    MACHINES ||--o{ MACHINE_WIPS : has_wip
    PRODUCTION_LOTS ||--o{ MACHINE_WIPS : on_machine
    PROCESS_RUNS ||--o{ MACHINE_WIPS : creates
    
    %% NEW v1.1: Reconciliation
    PRODUCTION_LOTS ||--o{ LOT_RECONCILIATIONS : reconciled
    STORAGE_LOCATIONS ||--o{ LOT_RECONCILIATIONS : at_location
```

### 5.2 Phân nhóm bảng

```
🔵 MASTER DATA (cấu hình ban đầu, ít thay đổi)
   tenants, suppliers, plots, varieties, warehouses, silos, machines,
   skus, employees, roles, permissions, role_permissions, employee_roles,
   process_stage_templates, quality_standards, by_product_types, erp_mappings,
   storage_locations (v1.1)

🟢 TRANSACTIONAL CORE (chuỗi truy xuất)
   truck_receipts, silo_batches, production_lots, lot_silo_consumptions,
   process_runs, by_products, packaging_runs, bag_items,
   inventory_movements, sales_orders, sales_order_items

🟣 INVENTORY & WIP (v1.1)
   machine_wips, lot_reconciliations

🟡 QC & MẪU LƯU
   qc_work_items, qc_inspections, samples, sample_dispatches

🟠 PERFORMANCE & SHIFT
   shift_definitions, shift_handovers, performance_metrics

🔴 SYSTEM & AUDIT
   audit_logs, evidences, attachments, notifications
```

### 5.3 Chi tiết các bảng MASTER DATA

#### 5.3.1 `tenants`

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | ID tenant |
| code | NVARCHAR(20) | UK | NO | Mã tenant (`SMC`, `SMC-CN1`) |
| name | NVARCHAR(200) | | NO | Tên đầy đủ |
| factory_address | NVARCHAR(500) | | YES | Địa chỉ nhà máy |
| timezone | NVARCHAR(50) | | NO | Default `Asia/Ho_Chi_Minh` |
| created_at | DATETIME2 | | NO | |
| is_active | BIT | | NO | Default 1 |

#### 5.3.2 `suppliers` — Nhà cung cấp / Nông hộ (sync từ ERP)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK → tenants | NO | Multi-tenant |
| code | NVARCHAR(20) | UK(tenant,code) | NO | Mã NCC `NHO01` (kế thừa ERP) |
| name | NVARCHAR(200) | | NO | Tên đầy đủ |
| tax_code | NVARCHAR(20) | | YES | MST |
| cccd | NVARCHAR(20) | | YES | CCCD nông hộ cá thể |
| address | NVARCHAR(500) | | YES | |
| phone | NVARCHAR(20) | | YES | |
| erp_id | NVARCHAR(50) | | YES | ID bên ERP để mapping |
| status | NVARCHAR(20) | | NO | active / inactive / blacklist |
| created_at | DATETIME2 | | NO | |
| updated_at | DATETIME2 | | NO | |

**Index**: `IX_suppliers_tenant_code` UNIQUE, `IX_suppliers_erp_id`

#### 5.3.3 `plots` — Vườn / Lô thửa (sync từ FMS - simplified MVP)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK → tenants | NO | |
| supplier_id | INT | FK → suppliers | NO | |
| code | NVARCHAR(50) | UK(tenant,code) | NO | `FRM01-B03` |
| area_ha | DECIMAL(10,2) | | YES | |
| variety_id | INT | FK → varieties | YES | |
| gps_polygon | NVARCHAR(MAX) | | YES | GeoJSON (P2: dùng cho EUDR) |
| planted_year | SMALLINT | | YES | |
| certifications | NVARCHAR(200) | | YES | CSV: `RFA,4C,UTZ` |

#### 5.3.4 `varieties`

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| code | NVARCHAR(20) | UK | NO | `ROBUSTA-TR4`, `ARABICA-CATIMOR` |
| name | NVARCHAR(100) | | NO | |
| species | NVARCHAR(20) | | NO | `Robusta` / `Arabica` |

#### 5.3.5 `warehouses` & `silos`

```sql
warehouses(id, tenant_id FK, code UK, name, type ['raw','wip','finished'],
           capacity_kg, location, is_active)

silos(id, tenant_id FK, code UK ['S-01'], capacity_kg,
      content_type ['robusta_r1','robusta_r2','arabica','pre_dry','empty'],
      current_qty_kg [computed],
      is_active)
```

#### 5.3.6 `machines`

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(20) | UK(tenant,code) | NO | `DRY-02`, `KT-12`, `CS-01`, `HPK-01` |
| name | NVARCHAR(100) | | NO | |
| type | NVARCHAR(30) | | NO | `dryer/screen/magnet/stoner/size_sorter/gravity/color_sorter/polisher/hand_picking_table` |
| line_no | TINYINT | | YES | 1 hoặc 2 |
| capacity_per_hour_kg | INT | | YES | |
| stage_template_id | INT | FK → process_stage_templates | NO | Liên kết schema form |
| last_maintenance_at | DATETIME2 | | YES | |
| is_active | BIT | | NO | |

#### 5.3.7 `skus` — Sản phẩm thành phẩm

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(50) | UK | NO | `R1-S18-WP-60` |
| grade | NVARCHAR(20) | | NO | `R1`, `R2` |
| screen_size | NVARCHAR(10) | | NO | `S18`, `S16`, `S13` |
| process_method | NVARCHAR(20) | | NO | `Wet Polished`, `Natural`, `Honey` |
| bag_type | NVARCHAR(30) | | NO | `60kg đay`, `Bigbag`, `60kg PP` |
| weight_per_bag_kg | DECIMAL(8,2) | | NO | |
| certifications | NVARCHAR(200) | | YES | CSV |
| erp_id | NVARCHAR(50) | | YES | |

#### 5.3.8 `process_stage_templates` — Cốt lõi schema-driven

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| stage_code | NVARCHAR(20) | UK(tenant,stage_code) | NO | `GMP01..16`, `GMP13b`, `QC-Cup` |
| display_name | NVARCHAR(100) | | NO | |
| ccp_level | NVARCHAR(10) | | YES | `CCP-0..4` hoặc null |
| machine_types | NVARCHAR(200) | | NO | CSV `dryer,size_sorter` |
| parameters_json | NVARCHAR(MAX) | | NO | Schema JSON định nghĩa các trường form |
| yield_formula | NVARCHAR(200) | | YES | Default `qty_out / qty_in * 100` |
| yield_warn_below | DECIMAL(5,2) | | YES | |
| yield_warn_above | DECIMAL(5,2) | | YES | |
| evidence_required | NVARCHAR(MAX) | | YES | JSON danh sách evidence cần đính kèm |
| order_index | INT | | NO | Thứ tự hiển thị |
| is_active | BIT | | NO | |

**Ví dụ `parameters_json` cho GMP03 (Sấy):**
```json
[
  {"key":"temp_c","label":"Nhiệt độ buồng (°C)","type":"number","min":60,"max":100,"required":true},
  {"key":"duration_min","label":"Thời gian (phút)","type":"number","required":true},
  {"key":"turning_count","label":"Số lần đảo","type":"number"},
  {"key":"moisture_kett_in","label":"Ẩm Kett vào","type":"number","auto_from":"kett_device"},
  {"key":"moisture_kett_out","label":"Ẩm Kett ra","type":"number","auto_from":"kett_device","warn_above":150}
]
```

#### 5.3.9 `by_product_types` — Loại thứ phẩm

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(20) | UK | NO | `BROKEN`, `LIGHT`, `SCREEN_LOSS`, `MANUAL_REJECT` |
| name | NVARCHAR(100) | | NO | `Cà mẻ`, `Hạt nhẹ`, `Lọt sàng`, `Phế tay` |
| default_intended_use | NVARCHAR(20) | | NO | `sale` / `recycle` / `disposal` |
| default_price_per_kg | DECIMAL(15,0) | | YES | |

#### 5.3.9b `bag_types` — Loại bao (MỚI v1.1)

> **Từ khảo sát 19/05/2026:** Nhà máy sử dụng 2 loại bao chính.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(20) | UK | NO | `PP60`, `JUMBO1000` |
| name | NVARCHAR(100) | | NO | `Bao PP 60kg`, `Bao Jumbo 1 tấn` |
| capacity_kg | DECIMAL(10,2) | | NO | 60.00 hoặc 1000.00 |
| dimensions | NVARCHAR(50) | | YES | `60x90cm` hoặc `1.2x1.2x1.45m` |
| volume_m3 | DECIMAL(8,4) | | YES | 2.088 cho jumbo |
| is_default | BIT | | NO | Loại bao mặc định khi đóng |
| is_active | BIT | | NO | |

**Dữ liệu mẫu:**
| code | name | capacity_kg | dimensions | volume_m3 |
|------|------|-------------|------------|-----------|
| PP60 | Bao PP 60kg | 60.00 | 60x90cm | NULL |
| JUMBO1000 | Bao Jumbo 1 tấn | 1000.00 | 1.2x1.2x1.45m | 2.088 |

#### 5.3.9c `product_codes` — Mã hàng (MỚI v1.1)

> **Từ khảo sát 19/05/2026:** Cấu trúc mã hàng = GRADE + SIZE + STATE. Có danh mục sẵn, cho phép thêm mới.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(20) | UK | NO | `R118CL`, `R213ST`, `R118WP`... |
| grade | NVARCHAR(10) | | NO | `R1`, `R2`, `R3` |
| size | NVARCHAR(10) | | NO | `13`, `16`, `18`, `20`, `Bi`, `LS` |
| state | NVARCHAR(10) | | NO | `XO`, `ST`, `CL`, `WP`, `NE` |
| description | NVARCHAR(200) | | YES | |
| is_active | BIT | | NO | |
| created_at | DATETIME2 | | NO | |
| created_by | INT | FK | YES | Ai tạo (nếu tự nhập) |

**Quy tắc cấu trúc mã:**
```
[GRADE][SIZE][STATE]

Ví dụ:
  R118CL = R1 (Grade 1) + 18 (Sàng 18) + CL (Clean/Bắn màu)
  R213ST = R2 (Grade 2) + 13 (Sàng 13) + ST (Standard)
  R118WP = R1 + 18 + WP (Wet Polished/Đánh bóng ướt)
```

| Thành phần | Giá trị | Ý nghĩa |
|------------|---------|---------|
| GRADE | R1 | Robusta Grade 1 (cao cấp) |
| | R2 | Robusta Grade 2 (trung bình) |
| | R3 | Robusta Grade 3 (thấp) |
| SIZE | 13 | Sàng 13 (hạt nhỏ) |
| | 16 | Sàng 16 |
| | 18 | Sàng 18 |
| | 20 | Sàng 20 (hạt lớn) |
| | Bi | Cà bi |
| | LS | Lọt sàng |
| STATE | XO | Cà Xô (nguyên liệu thô) |
| | ST | Standard (qua sàng TL, chưa bắn màu) |
| | CL | Clean (đã bắn màu) |
| | WP | Wet Polished (đánh bóng ướt) |
| | NE | Nestle grade |

#### 5.3.10 `employees` & RBAC

> **CẬP NHẬT 19/05/2026:** Đơn giản hóa từ 8 vai trò xuống 3 vai trò theo thực tế vận hành.

```sql
employees(id, tenant_id FK, code UK, full_name, phone, role_default,
          shift_default, signature_image_url, is_active)

roles(id, code UK, name)
   -- ĐƠN GIẢN HÓA: 3 vai trò chính
   -- 'director'  : Sếp tổng (full access, phê duyệt tối cao)
   -- 'operation' : Điều hành (quản đốc, KCS, duyệt chênh lệch)
   -- 'staff'     : Nhân viên (tổ trưởng nhập liệu, không duyệt)

permissions(id, code UK, name)
   -- 'truck_receipt.create', 'production_lot.split', 'qc.decide', etc.

role_permissions(role_id FK, permission_id FK)  -- composite PK

employee_roles(employee_id FK, role_id FK, valid_from, valid_to)  -- composite PK
```

**Ma trận quyền (3 vai trò):**

| Quyền | director | operation | staff |
|-------|----------|-----------|-------|
| `truck_receipt.create` | ✓ | ✓ | ✓ |
| `production_lot.create` | ✓ | ✓ | ✓ |
| `process_run.record` | ✓ | ✓ | ✓ |
| `qc.decide` | ✓ | ✓ | ✗ |
| `reconciliation.approve` | ✓ | ✓ | ✗ |
| `lot.split` | ✓ | ✓ | ✗ |
| `lot.merge` | ✓ | ✓ | ✗ |
| `master_data.edit` | ✓ | ✗ | ✗ |
| `reports.export` | ✓ | ✓ | ✗ |
| `settings.manage` | ✓ | ✗ | ✗ |

> **Ghi chú:** Công nhân đứng máy KHÔNG cần tài khoản. Chỉ tổ trưởng (staff) nhập liệu.

#### 5.3.11 `erp_mappings` — Cầu nối với ERP

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| entity_type | NVARCHAR(50) | | NO | `supplier`, `sku`, `warehouse`, ... |
| local_id | INT | | NO | ID trong CPNX-MES |
| erp_id | NVARCHAR(50) | | NO | ID bên ERP |
| last_synced_at | DATETIME2 | | YES | |

**Index**: UNIQUE `(tenant_id, entity_type, local_id)`, `(tenant_id, entity_type, erp_id)`

#### 5.3.12 `storage_locations` — Vị trí kho (v1.1)

> **Mới v1.1**: Quản lý vị trí kho chi tiết hơn warehouses. Hỗ trợ lưu kho không cố định.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(30) | UK(tenant,code) | NO | `KHO-A01`, `SILO-01`, `BIN-A01`, `MACHINE-NM1` |
| name | NVARCHAR(100) | | NO | Tên hiển thị |
| type | NVARCHAR(20) | | NO | `WAREHOUSE`, `SILO`, `BIN`, `PALLET`, `MACHINE` |
| zone | NVARCHAR(10) | | YES | Phân khu: `A`, `B`, `C` |
| parent_location_id | INT | FK → storage_locations | YES | Cấp cha (VD: BIN thuộc WAREHOUSE) |
| capacity_kg | DECIMAL(12,2) | | YES | Sức chứa tối đa |
| current_qty_kg | DECIMAL(12,2) | | NO | Tồn hiện tại (computed hoặc trigger) |
| is_active | BIT | | NO | Default 1 |
| created_at | DATETIME2 | | NO | |

**Index**: `IX_storage_locations_tenant_code` UNIQUE, `IX_storage_locations_type`, `IX_storage_locations_parent`

**Ví dụ cấu trúc kho:**
```
WAREHOUSE-A (type=WAREHOUSE, zone=A)
├── BIN-A01 (type=BIN, parent=WAREHOUSE-A)
├── BIN-A02
└── BIN-A03

SILO-01 (type=SILO)
SILO-02 (type=SILO)

MACHINE-NM1 (type=MACHINE) ← Đại diện cho hàng đang trên máy
MACHINE-NM2 (type=MACHINE)
```

### 5.4 Chi tiết các bảng TRANSACTIONAL CORE

#### 5.4.1 `truck_receipts` — Phiếu cân (entity gốc của truy xuất)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(30) | UK(tenant,code) | NO | `CAN-20260508-001` |
| supplier_id | INT | FK → suppliers | NO | |
| plot_id | INT | FK → plots | YES | (P2: bắt buộc cho EUDR) |
| bsx | NVARCHAR(20) | | NO | Biển số xe |
| driver_name | NVARCHAR(100) | | YES | |
| rfid_tag | NVARCHAR(50) | | YES | |
| gate_camera_image_url | NVARCHAR(500) | | YES | |
| arrived_at | DATETIME2 | | NO | |
| gross_kg | DECIMAL(12,2) | | NO | |
| tare_kg | DECIMAL(12,2) | | NO | |
| net_kg | DECIMAL(12,2) | | NO | Computed = gross - tare |
| price_per_kg | DECIMAL(15,2) | | YES | |
| raw_material_type | NVARCHAR(30) | | NO | `cherry/parchment/natural_hulled` |
| status | NVARCHAR(20) | | NO | `pending/accepted/rejected/needs_approval` |
| reject_reason | NVARCHAR(500) | | YES | |
| kcs_employee_id | INT | FK → employees | NO | |
| accepted_by_employee_id | INT | FK → employees | YES | |
| erp_pushed_at | DATETIME2 | | YES | |
| erp_doc_no | NVARCHAR(50) | | YES | Mã phiếu trên ERP sau push |
| created_at | DATETIME2 | | NO | |

**Index**: `IX_truck_receipts_tenant_code` UNIQUE, `IX_truck_receipts_supplier_arrived`, `IX_truck_receipts_status`

#### 5.4.2 `silo_batches` — Mẻ NL trong silo

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK | NO | `SB-S01-2026-007` |
| silo_id | INT | FK → silos | NO | |
| truck_receipt_id | BIGINT | FK → truck_receipts | NO | |
| qty_kg_in | DECIMAL(12,2) | | NO | Khi đổ vào |
| qty_kg_remaining | DECIMAL(12,2) | | NO | Còn lại sau khi rút |
| dumped_at | DATETIME2 | | NO | |
| is_exhausted | BIT | | NO | Default 0 |

**Index**: `IX_silo_batches_silo_dumped` (cho FIFO query), `IX_silo_batches_truck_receipt`

#### 5.4.3 `production_lots` — **MÃ CHẾ BIẾN** (cốt lõi MVP, cập nhật v1.1)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(50) | UK(tenant,code) | NO | `PRD-260508-NHO01-007` hoặc `...-S18` (split) |
| parent_lot_codes | NVARCHAR(500) | | YES | CSV mã lot cha (cho split/merge) |
| split_type | NVARCHAR(20) | | YES | `screen_size` / `merge` / null |
| screen_size | NVARCHAR(10) | | YES | `S18`, `S16`, `S13`, `S12`, `LS`, `ME`, `NH` |
| origin_truck_receipt_id | BIGINT | FK → truck_receipts | YES | (lot gốc) |
| current_stage_code | NVARCHAR(20) | FK → process_stage_templates(stage_code) | YES | |
| current_qty_kg | DECIMAL(12,2) | | NO | |
| **current_location_id** | INT | FK → storage_locations | YES | **v1.1**: Vị trí hiện tại |
| current_warehouse_id | INT | FK → warehouses | YES | (deprecated, dùng current_location_id) |
| current_pallet_code | NVARCHAR(30) | | YES | |
| current_silo_id | INT | FK → silos | YES | (deprecated, dùng current_location_id) |
| sku_id | INT | FK → skus | YES | (gán khi đã định Grade) |
| status | NVARCHAR(20) | | NO | `created/in_process/qc_hold/passed/packed/shipped/cancelled` |
| **lot_status** | NVARCHAR(20) | | NO | **v1.1**: `CREATED/IN_STORAGE/QUEUED_FOR_PROCESS/IN_PROCESS/READY_FOR_PACKING/PACKED/DEPLETED` |
| **grade_type** | NVARCHAR(20) | | NO | **v1.1**: `FINISHED/SEMI_FINISHED/BYPRODUCT/WASTE` |
| **available_qty_kg** | DECIMAL(12,2) | | NO | **v1.1**: Tồn khả dụng |
| **reserved_qty_kg** | DECIMAL(12,2) | | NO | **v1.1**: Đã reserve cho đơn hàng |
| process_method | NVARCHAR(20) | | NO | |
| created_by_employee_id | INT | FK → employees | NO | |
| created_at | DATETIME2 | | NO | |
| finished_at | DATETIME2 | | YES | |

**Index**: `IX_production_lots_tenant_code` UNIQUE, `IX_production_lots_status`, `IX_production_lots_origin_truck`, `IX_production_lots_current_stage`, `IX_production_lots_location` (v1.1), `IX_production_lots_lot_status` (v1.1)

#### 5.4.4 `lot_silo_consumptions` — Quan hệ N:M giữ % blend

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| production_lot_id | BIGINT | FK → production_lots | NO | |
| silo_batch_id | BIGINT | FK → silo_batches | NO | |
| qty_kg | DECIMAL(12,2) | | NO | Lượng rút từ batch này |
| consumed_at | DATETIME2 | | NO | |

**Index**: UNIQUE `(production_lot_id, silo_batch_id)`, `IX_consumptions_lot`

#### 5.4.5 `process_runs` — Mỗi mẻ xử lý

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| **production_order_id** | BIGINT | FK → production_orders | YES | **v1.4**: Lệnh SX nguồn (NULL nếu mẻ ad-hoc không theo PO) |
| **production_order_item_id** | BIGINT | FK → production_order_items | YES | **v1.4**: Item cụ thể trong PO (NM1/NM2/MẪU/TỊNH-XUẤT) |
| production_lot_id | BIGINT | FK → production_lots | NO | |
| stage_code | NVARCHAR(20) | FK → process_stage_templates(stage_code) | NO | |
| machine_id | INT | FK → machines | NO | |
| operator_employee_id | INT | FK → employees | NO | |
| shift_id | INT | FK → shift_definitions | NO | |
| start_time | DATETIME2 | | NO | |
| end_time | DATETIME2 | | YES | |
| qty_in_kg | DECIMAL(12,2) | | NO | |
| qty_out_kg | DECIMAL(12,2) | | YES | |
| waste_kg | DECIMAL(12,2) | | YES | |
| yield_pct | DECIMAL(5,2) | | YES | Computed |
| parameters_json | NVARCHAR(MAX) | | YES | Tuân theo schema của template |
| notes | NVARCHAR(MAX) | | YES | |
| status | NVARCHAR(20) | | NO | `running/completed/aborted` |

**Index**: `IX_process_runs_lot`, `IX_process_runs_machine_start`, `IX_process_runs_operator_shift`, `IX_process_runs_po` (v1.4)

---

#### 5.4.5a `production_orders` — **LỆNH SẢN XUẤT** (mới v1.4 — Gap #1 BA)

> **Mục đích**: Đóng kín gap "Production Order" trong data flow (BA đánh giá 8.1/10).
> Lưu kế hoạch SX dạng Zalo format (NM1/NM2/MẪU/TỊNH-XUẤT) do tổ trưởng tạo từ bản kế hoạch tuần.
> Mỗi `process_run` (mẻ thực tế) trace ngược về 1 `production_order` để so sánh KH vs TT.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK(tenant,code) | NO | `PO-20260514-001` |
| order_date | DATE | | NO | Ngày của lệnh (Zalo header) |
| line_code | NVARCHAR(10) | | NO | `NM1` / `NM2` (1 PO = 1 dây chuyền/ngày) |
| shift_id | INT | FK → shift_definitions | YES | Ca dự kiến |
| planned_start | DATETIME2 | | YES | |
| planned_end | DATETIME2 | | YES | |
| target_qty_kg | DECIMAL(12,2) | | NO | Tổng tấn KH (sum items) |
| status | NVARCHAR(20) | | NO | `DRAFT/RELEASED/IN_PROGRESS/COMPLETED/CANCELLED` |
| released_at | DATETIME2 | | YES | Khi tổ trưởng "Phát hành" |
| completed_at | DATETIME2 | | YES | |
| source_message | NVARCHAR(MAX) | | YES | Raw text Zalo gốc (audit) |
| notes | NVARCHAR(MAX) | | YES | |
| created_by_employee_id | INT | FK → employees | NO | |
| created_at | DATETIME2 | | NO | |
| updated_by_employee_id | INT | FK → employees | YES | |
| updated_at | DATETIME2 | | YES | |

**Index**: `IX_production_orders_tenant_code` UNIQUE, `IX_production_orders_status`, `IX_production_orders_date_line` `(order_date, line_code)`

**Business rules**:
- PO `RELEASED` mới được tạo `process_run` từ items
- Một dây chuyền (`NM1`/`NM2`) chỉ có tối đa 1 PO `IN_PROGRESS` cùng lúc
- Khi mọi item `COMPLETED` → PO tự chuyển `COMPLETED`

#### 5.4.5b `production_order_items` — Chi tiết lệnh SX

> Mỗi PO chia nhiều dòng theo format Zalo: input lot → output qty/grade. Có thể là blend (nhiều thành phần → 1 sản phẩm) hoặc split (1 lot → nhiều grade).

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| production_order_id | BIGINT | FK → production_orders | NO | |
| sequence_no | INT | | NO | Thứ tự trong PO (1, 2, 3…) |
| item_type | NVARCHAR(20) | | NO | `MAU` (mẫu) / `TINH_XUAT` (tinh xuất) / `BLEND` (đấu trộn) / `SPLIT` (tách grade) / `OTHER` |
| input_lot_codes | NVARCHAR(500) | | YES | CSV mã lot input dự kiến (vd `13XO,16XO,BIST`) |
| target_machine_id | INT | FK → machines | YES | Máy dự kiến |
| target_stage_code | NVARCHAR(20) | FK → process_stage_templates(stage_code) | YES | Stage dự kiến |
| target_grade | NVARCHAR(20) | | YES | Grade output (`S18/S16/G1/G2`…) |
| target_qty_kg | DECIMAL(12,2) | | NO | KH số lượng output |
| actual_qty_kg | DECIMAL(12,2) | | YES | Cộng dồn từ process_runs.qty_out_kg |
| variance_kg | DECIMAL(12,2) | | YES | Computed: actual - target |
| status | NVARCHAR(20) | | NO | `PENDING/IN_PROGRESS/COMPLETED/CANCELLED` |
| notes | NVARCHAR(MAX) | | YES | |

**Index**: `IX_po_items_order`, `IX_po_items_status`

**Business rules**:
- `item_type = BLEND` BẮT BUỘC có ≥ 1 record trong `blend_formulas` với `sum(ratio_pct) = 100`
- `actual_qty_kg` được cập nhật tự động qua trigger hoặc job khi `process_runs.status = completed`

#### 5.4.5c `blend_formulas` — Công thức đấu trộn (mới v1.4 — Gap #2 BA)

> **Mục đích**: Đóng kín gap "Blend Formula" — Zalo viết "13XO+16XO+BIST" nhưng không nói tỷ lệ. Bảng này lưu tỷ lệ % chi tiết cho từng thành phần.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| production_order_item_id | BIGINT | FK → production_order_items | NO | |
| component_no | INT | | NO | 1, 2, 3… (thứ tự thành phần) |
| input_lot_code | NVARCHAR(50) | | NO | Mã lot input (vd `13XO`) |
| input_production_lot_id | BIGINT | FK → production_lots | YES | Link cụ thể nếu đã chọn lot |
| ratio_pct | DECIMAL(5,2) | | NO | Tỷ lệ % (sum trong 1 item phải = 100) |
| planned_qty_kg | DECIMAL(12,2) | | NO | = target_qty_kg × ratio_pct / 100 |
| actual_qty_kg | DECIMAL(12,2) | | YES | Thực tế dùng (cập nhật từ lot_silo_consumptions) |
| notes | NVARCHAR(MAX) | | YES | |

**Index**: UNIQUE `(production_order_item_id, component_no)`, `IX_blend_formulas_item`

**Constraint**: `CHECK (ratio_pct > 0 AND ratio_pct <= 100)`

**Validation app-level**: Khi save PO item type=BLEND, sum(ratio_pct) WHERE production_order_item_id=? phải = 100 ± 0.01

---

#### 5.4.6 `by_products` — **Mã thứ phẩm** (yêu cầu mới P0-4)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK | NO | `BPR-260508-NHO01-007-ME` |
| source_process_run_id | BIGINT | FK → process_runs | NO | |
| source_production_lot_id | BIGINT | FK → production_lots | NO | |
| by_product_type_id | INT | FK → by_product_types | NO | |
| qty_kg | DECIMAL(12,2) | | NO | |
| intended_use | NVARCHAR(20) | | NO | `sale/recycle/disposal` |
| destination_warehouse_id | INT | FK → warehouses | YES | |
| sold_to | NVARCHAR(200) | | YES | |
| sold_price_per_kg | DECIMAL(15,0) | | YES | |
| sold_at | DATETIME2 | | YES | |
| status | NVARCHAR(20) | | NO | `created/in_warehouse/sold/recycled/disposed` |
| reported_in_weekly_id | INT | FK → weekly_waste_reports | YES | |

#### 5.4.7 `packaging_runs` & `bag_items`

```sql
packaging_runs(
   id BIGINT PK,
   tenant_id INT FK,
   code NVARCHAR(40) UK,           -- 'PKG-20260508-001'
   production_lot_id BIGINT FK,
   sku_id INT FK,
   bag_count INT,
   weight_per_bag_kg DECIMAL(8,2),
   total_net_kg DECIMAL(12,2),
   pallet_code NVARCHAR(30),
   destination_warehouse_id INT FK,
   packed_by_employee_id INT FK,
   packed_at DATETIME2,
   labels_printed_at DATETIME2
)

bag_items(
   id BIGINT PK,
   tenant_id INT FK,
   code NVARCHAR(40) UK,           -- 'BAG-20260508-001423' (dùng làm QR)
   packaging_run_id BIGINT FK,
   weight_kg DECIMAL(8,2),
   pallet_code NVARCHAR(30),
   current_warehouse_id INT FK,
   status NVARCHAR(20),            -- 'in_warehouse/picked/shipped'
   sales_order_item_id BIGINT FK NULL,
   shipped_at DATETIME2 NULL
)
```

**Index**: `IX_bag_items_status`, `IX_bag_items_packaging_run`

#### 5.4.8 `inventory_movements` (cập nhật v1.1)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| **code** | NVARCHAR(30) | UK | NO | **v1.1**: `MOV-20260518-001` |
| production_lot_id | BIGINT | FK → production_lots | YES | |
| bag_item_id | BIGINT | FK → bag_items | YES | |
| by_product_id | BIGINT | FK → by_products | YES | |
| sku_id | INT | FK → skus | YES | |
| **from_location_id** | INT | FK → storage_locations | YES | **v1.1**: Vị trí nguồn |
| **to_location_id** | INT | FK → storage_locations | YES | **v1.1**: Vị trí đích |
| warehouse_id | INT | FK → warehouses | YES | (deprecated) |
| silo_id | INT | FK → silos | YES | (deprecated) |
| pallet_code | NVARCHAR(30) | | YES | |
| movement_type | NVARCHAR(10) | | NO | `IN/OUT/ADJUST` + **`TRANSFER`** (v1.1) |
| qty_kg | DECIMAL(12,2) | | NO | |
| **qty_bags** | INT | | YES | **v1.1**: Số bao (cho xuất ước tính) |
| **reason** | NVARCHAR(200) | | YES | **v1.1**: Lý do di chuyển |
| reference_doc_type | NVARCHAR(30) | | YES | `truck_receipt/process_run/packaging_run/sales_order/stocktake` + **`reconciliation`** |
| reference_doc_id | BIGINT | | YES | |
| occurred_at | DATETIME2 | | NO | |
| performed_by_employee_id | INT | FK → employees | NO | |
| **approved_by_employee_id** | INT | FK → employees | YES | **v1.1**: Người duyệt (nếu cần) |
| **approved_at** | DATETIME2 | | YES | **v1.1**: Thời điểm duyệt |
| erp_pushed_at | DATETIME2 | | YES | |

**Index**: `IX_inv_warehouse_lot_time`, `IX_inv_bag_item`, `IX_inv_reference`, `IX_inv_from_location` (v1.1), `IX_inv_to_location` (v1.1)

#### 5.4.9 Mô hình Lô xuất hàng (Export Shipment)

> **CẬP NHẬT 19/05/2026**: Thiết kế lại theo cấu trúc nghiệp vụ thực tế từ khảo sát khách hàng SMC. Mô hình bao gồm: Hợp đồng → Đơn hàng (CargoList) → Container → Items.

**Sơ đồ quan hệ:**

```mermaid
erDiagram
    customers ||--o{ contracts : has
    contracts ||--o{ contract_items : contains
    contract_items }o--|| products : references
    
    cargo_lists }o--|| contracts : fulfills
    cargo_lists ||--o{ cargo_list_containers : has
    cargo_list_containers }o--|| export_containers : uses
    cargo_list_containers ||--o{ cargo_list_items : contains
    cargo_list_items }o--|| contract_items : from
    cargo_list_items }o--o{ bag_items : picks
    
    cargo_lists }o--o| bookings : assigned
```

##### 5.4.9a `customers` — Khách hàng

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(20) | UK | NO | Mã khách hàng |
| name | NVARCHAR(200) | | NO | Tên công ty |
| country | NVARCHAR(50) | | YES | Quốc gia |
| address | NVARCHAR(500) | | YES | Địa chỉ |
| contact_person | NVARCHAR(100) | | YES | Người liên hệ |
| contact_email | NVARCHAR(100) | | YES | |
| contact_phone | NVARCHAR(20) | | YES | |
| is_active | BIT | | NO | Default 1 |
| created_at | DATETIME2 | | NO | |

##### 5.4.9b `contracts` — Hợp đồng xuất khẩu

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK | NO | Số hợp đồng nội bộ `HD-2026-001` |
| buyer_contract_ref | NVARCHAR(50) | | YES | Số HĐ phía khách (BuyerContractRef) |
| customer_id | INT | FK → customers | NO | |
| incoterm | NVARCHAR(10) | | YES | `FOB`, `CIF`, `CFR` |
| total_qty_kg | DECIMAL(14,2) | | YES | Tổng khối lượng HĐ |
| currency | NVARCHAR(5) | | NO | Default `USD` |
| unit_price | DECIMAL(12,4) | | YES | Giá/kg |
| sign_date | DATE | | YES | Ngày ký |
| valid_until | DATE | | YES | Hiệu lực đến |
| status | NVARCHAR(20) | | NO | `DRAFT/ACTIVE/COMPLETED/CANCELLED` |
| created_at | DATETIME2 | | NO | |
| created_by_employee_id | INT | FK → employees | NO | |

##### 5.4.9c `contract_items` — Chi tiết hợp đồng theo sản phẩm

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| contract_id | BIGINT | FK → contracts | NO | |
| product_id | INT | FK → products | NO | Mã hàng (R118CL, R213ST...) |
| qty_kg | DECIMAL(14,2) | | NO | Khối lượng theo HĐ |
| qty_fulfilled_kg | DECIMAL(14,2) | | NO | Đã giao |
| unit_price | DECIMAL(12,4) | | YES | Giá riêng nếu khác HĐ |
| note | NVARCHAR(500) | | YES | |

##### 5.4.9d `bookings` — Thông tin booking tàu

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| booking_no | NVARCHAR(50) | UK | NO | Số booking hãng tàu |
| vessel_name | NVARCHAR(100) | | YES | Tên tàu |
| vessel_no | NVARCHAR(50) | | YES | Số hiệu chuyến (voyage) |
| port_of_loading | NVARCHAR(100) | | YES | Cảng xếp hàng (VD: `Cat Lai`) |
| port_of_discharge | NVARCHAR(100) | | YES | Cảng dỡ hàng |
| final_destination | NVARCHAR(100) | | YES | Điểm đến cuối (nếu khác POD) |
| etd | DATETIME2 | | YES | Estimated Time of Departure |
| eta | DATETIME2 | | YES | Estimated Time of Arrival |
| atd | DATETIME2 | | YES | Actual Time of Departure |
| closing_time | DATETIME2 | | YES | Giờ đóng cont tại cảng |
| shipping_line | NVARCHAR(100) | | YES | Hãng tàu |
| created_at | DATETIME2 | | NO | |

##### 5.4.9e `cargo_lists` — Lô xuất hàng (CargoList)

> **Entity chính**: Đại diện cho 1 lô hàng xuất, có thể chứa nhiều container, thuộc 1 hợp đồng, link tới 1 booking.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK | NO | Mã lô xuất `LX-2026-05-001` |
| lot_number | NVARCHAR(50) | | YES | Số lô phía khách (LotNumber) |
| contract_id | BIGINT | FK → contracts | NO | Hợp đồng gốc |
| booking_id | BIGINT | FK → bookings | YES | Booking tàu |
| start_date | DATE | | YES | Ngày bắt đầu chuẩn bị |
| stuffing_date | DATE | | YES | Ngày đóng hàng vào container |
| invoice_num | NVARCHAR(50) | | YES | Số invoice thương mại |
| bill_no | NVARCHAR(50) | | YES | Số vận đơn B/L |
| co_no | NVARCHAR(50) | | YES | Số C/O (Certificate of Origin) |
| phyto_no | NVARCHAR(50) | | YES | Số Phytosanitary Certificate |
| ico_mark | NVARCHAR(50) | | YES | ICO coffee mark |
| total_net_kg | DECIMAL(14,2) | | YES | Tổng tịnh (kg) |
| total_gross_kg | DECIMAL(14,2) | | YES | Tổng bì (kg) |
| total_bags | INT | | YES | Tổng số bao |
| status | NVARCHAR(20) | | NO | Trạng thái chính |
| status_draft | NVARCHAR(20) | | YES | Trạng thái nháp nội bộ |
| status_eudr | NVARCHAR(20) | | YES | Trạng thái EUDR DDS |
| eudr_dds_ref | NVARCHAR(100) | | YES | Reference từ hệ thống EUDR |
| note | NVARCHAR(1000) | | YES | |
| created_at | DATETIME2 | | NO | |
| created_by_employee_id | INT | FK → employees | NO | |
| approved_at | DATETIME2 | | YES | Ngày duyệt |
| approved_by_employee_id | INT | FK → employees | YES | Người duyệt |

**Giá trị `status`:**
- `DRAFT` — Đang lập
- `PICKING` — Đang picking hàng
- `STUFFED` — Đã đóng cont
- `SHIPPED` — Đã xuất cảng
- `DELIVERED` — Đã giao khách
- `CLEARED` — Hoàn thành

**Giá trị `status_eudr`:**
- `NOT_REQUIRED` — Không cần EUDR
- `PENDING_DDS` — Chờ nộp DDS
- `DDS_SUBMITTED` — Đã nộp
- `DDS_APPROVED` — Đã duyệt

##### 5.4.9f `export_containers` — Container xuất

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| cont_num | NVARCHAR(20) | UK | NO | Số container (MSKU1234567) |
| cont_type | NVARCHAR(10) | | NO | `20DC`, `40HC` |
| seal_num | NVARCHAR(30) | | YES | Số seal hải quan |
| seal_company | NVARCHAR(100) | | YES | Công ty đóng seal |
| license_plate | NVARCHAR(20) | | YES | Biển số xe kéo |
| tare_weight_kg | DECIMAL(10,2) | | YES | Khối lượng vỏ cont |
| max_payload_kg | DECIMAL(10,2) | | YES | Tải trọng tối đa |
| created_at | DATETIME2 | | NO | |

##### 5.4.9g `cargo_list_containers` — Link CargoList ↔ Container

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| cargo_list_id | BIGINT | FK → cargo_lists | NO | |
| container_id | BIGINT | FK → export_containers | NO | |
| lot_in_cont | NVARCHAR(50) | | YES | Số lô trong cont (Lot) |
| net_weight_kg | DECIMAL(12,2) | | YES | Tịnh trong cont này |
| gross_weight_kg | DECIMAL(12,2) | | YES | Bì trong cont này |
| bag_count | INT | | YES | Số bao trong cont này |
| stuffing_at | DATETIME2 | | YES | Thời điểm đóng cont |
| stuffing_by_employee_id | INT | FK → employees | YES | |
| photo_urls | NVARCHAR(MAX) | | YES | Ảnh đóng cont (CSV URL) |

**Index**: `IX_clc_cargo_list`, `IX_clc_container`

##### 5.4.9h `cargo_list_items` — Chi tiết sản phẩm trong lô xuất

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| cargo_list_container_id | BIGINT | FK → cargo_list_containers | NO | Container chứa |
| contract_item_id | BIGINT | FK → contract_items | NO | Mục HĐ tương ứng |
| product_id | INT | FK → products | NO | Mã hàng |
| net_weight_kg | DECIMAL(12,2) | | NO | Khối lượng tịnh |
| gross_weight_kg | DECIMAL(12,2) | | YES | Khối lượng bì |
| bag_count | INT | | NO | Số bao |
| bag_type | NVARCHAR(20) | | NO | `PP60`, `JUMBO1000` |
| lot_ids | NVARCHAR(MAX) | | YES | JSON array lot nguồn |
| moisture_pct | DECIMAL(4,2) | | YES | Độ ẩm xuất |
| screen_info | NVARCHAR(50) | | YES | Thông số sàng |
| created_at | DATETIME2 | | NO | |

**Index**: `IX_cli_container`, `IX_cli_product`, `IX_cli_contract_item`

##### 5.4.9i `cargo_list_bag_items` — Link chi tiết bao xuất (truy xuất)

> Bảng linking để truy xuất từ bao QR → lô xuất

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| cargo_list_item_id | BIGINT | FK → cargo_list_items | NO | |
| bag_item_id | BIGINT | FK → bag_items | NO | QR bao cụ thể |
| picked_at | DATETIME2 | | NO | Thời điểm pick |
| picked_by_employee_id | INT | FK → employees | YES | |

**Index**: `IX_clbi_item`, `IX_clbi_bag`

**Truy xuất 2 chiều:**
```
Forward:  bag_items.qr_code → cargo_list_bag_items → cargo_list_items 
          → cargo_list_containers → cargo_lists → bookings/contracts
          
Backward: cargo_lists.code → cargo_list_containers → cargo_list_items 
          → cargo_list_bag_items → bag_items → process_runs → production_lots 
          → truck_receipts → fms_plot
```

### 5.x Chi tiết các bảng INVENTORY & WIP (v1.1)

#### 5.x.1 `machine_wips` — Hàng tồn trên máy (Work In Progress)

> **Mới v1.1**: Theo dõi hàng đang chế biến trên máy, chưa ra thành phẩm.
>
> **CẬP NHẬT 19/05/2026**: Nhà máy SMC **chạy hết ca** — khi dừng máy phải chạy hết hàng trên băng tải. **WIP cuối ca = 0**, do đó bảng này đơn giản hóa: chỉ track trong khi đang chạy, không cần reconcile cuối ca.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK | NO | `WIP-NM1-260518-001` |
| machine_id | INT | FK → machines | NO | Máy nào |
| lot_id | BIGINT | FK → production_lots | NO | Lot nào đang trên máy |
| process_run_id | BIGINT | FK → process_runs | YES | ProcessRun liên quan |
| shift_id | INT | FK → shift_definitions | YES | Ca nào |
| qty_loaded_kg | DECIMAL(12,2) | | NO | Đã nạp vào máy |
| qty_output_kg | DECIMAL(12,2) | | NO | Đã ra thành phẩm |
| qty_remaining_kg | DECIMAL(12,2) | | NO | Ước tính còn trên máy |
| status | NVARCHAR(20) | | NO | `ACTIVE/CLEARED/RECONCILED` |
| created_at | DATETIME2 | | NO | |
| created_by_employee_id | INT | FK → employees | NO | |
| cleared_at | DATETIME2 | | YES | Khi nào dọn máy |
| cleared_by_employee_id | INT | FK → employees | YES | |
| reconciled_at | DATETIME2 | | YES | Khi nào đối chiếu |
| reconciled_by_employee_id | INT | FK → employees | YES | |
| reconcile_note | NVARCHAR(500) | | YES | |

**Index**: `IX_machine_wips_machine_status`, `IX_machine_wips_lot`, `IX_machine_wips_shift`

**Tính toán:**
```
Loss = qty_loaded - qty_output - qty_remaining
Yield_actual = qty_output / qty_loaded * 100
```

#### 5.x.2 `lot_reconciliations` — Đối chiếu tồn kho

> **Mới v1.1**: Ghi nhận việc đối chiếu tồn kho sổ sách vs thực tế.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(30) | UK | NO | `REC-20260518-001` |
| lot_id | BIGINT | FK → production_lots | YES | Lot cần đối chiếu (nullable nếu theo vị trí) |
| location_id | INT | FK → storage_locations | NO | Vị trí đối chiếu |
| shift_id | INT | FK → shift_definitions | YES | Ca nào |
| book_qty_kg | DECIMAL(12,2) | | NO | Tồn theo sổ sách |
| actual_qty_kg | DECIMAL(12,2) | | NO | Tồn thực tế (cân/đếm) |
| variance_kg | DECIMAL(12,2) | | NO | Chênh lệch = actual - book |
| variance_pct | DECIMAL(5,2) | | NO | % chênh lệch |
| variance_reason | NVARCHAR(50) | | YES | `MEASUREMENT_ERROR/LOSS/GAIN/OTHER` |
| note | NVARCHAR(500) | | YES | |
| photo_urls | NVARCHAR(MAX) | | YES | Ảnh minh chứng (CSV URL) |
| status | NVARCHAR(20) | | NO | `PENDING/AUTO_APPROVED/PENDING_APPROVAL/APPROVED/REJECTED` |
| adjustment_movement_id | BIGINT | FK → inventory_movements | YES | Movement điều chỉnh đã tạo |
| created_by_employee_id | INT | FK → employees | NO | |
| created_at | DATETIME2 | | NO | |
| approved_by_employee_id | INT | FK → employees | YES | KCS Leader duyệt |
| approved_at | DATETIME2 | | YES | |

**Index**: `IX_lot_reconciliations_location_date`, `IX_lot_reconciliations_status`, `IX_lot_reconciliations_lot`

**Business Rule:**
- `variance_pct ≤ 2%` → `status = AUTO_APPROVED`, tự tạo adjustment movement
- `variance_pct > 2%` → `status = PENDING_APPROVAL`, chờ KCS Leader duyệt

### 5.5 Chi tiết các bảng QC & MẪU LƯU

#### 5.5.1 `qc_work_items` — Worklist KCS

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| target_type | NVARCHAR(20) | | NO | `truck_receipt/process_run/packaging_run` |
| target_id | BIGINT | | NO | (polymorphic ref) |
| stage_code | NVARCHAR(20) | FK → process_stage_templates | NO | |
| ccp_level | NVARCHAR(10) | | YES | |
| priority | NVARCHAR(10) | | NO | `urgent/high/normal` |
| ready_at | DATETIME2 | | NO | |
| due_at | DATETIME2 | | YES | |
| assigned_kcs_id | INT | FK → employees | YES | |
| status | NVARCHAR(20) | | NO | `pending/in_progress/done/cancelled` |
| qc_inspection_id | BIGINT | FK → qc_inspections | YES | |

**Index**: `IX_qc_work_items_status_priority`

#### 5.5.2 `qc_inspections`

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| target_type | NVARCHAR(20) | | NO | |
| target_id | BIGINT | | NO | |
| production_lot_id | BIGINT | FK → production_lots | YES | |
| stage_code | NVARCHAR(20) | FK | NO | |
| inspection_type | NVARCHAR(20) | | NO | `intake/in-process/final/cupping` |
| measurements_json | NVARCHAR(MAX) | | NO | `{moisture:12.9, impurity:{trash:1.2,stone:0.4,stick:0.5}, black:5.4, ...}` |
| decision | NVARCHAR(20) | | NO | `PASS/REWORK/REJECT/DOWNGRADE` |
| inspector_employee_id | INT | FK → employees | NO | |
| signature_hash | NVARCHAR(100) | | NO | Hash chữ ký số (immutable) |
| inspected_at | DATETIME2 | | NO | |
| notes | NVARCHAR(MAX) | | YES | |
| sample_id | BIGINT | FK → samples | YES | |

**Index**: `IX_qc_inspections_lot`, `IX_qc_inspections_target`, `IX_qc_inspections_inspector_time`

#### 5.5.3 `samples` — Mẫu lưu (link với lô — yêu cầu P0-8)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK | NO | `MLU-260508-PRD007-001` |
| production_lot_id | BIGINT | FK → production_lots | NO | |
| **sample_request_id** | BIGINT | FK → sample_requests | YES | **v1.4**: Yêu cầu mẫu nguồn (NULL nếu mẫu lưu định kỳ, không theo request) |
| qc_inspection_id | BIGINT | FK → qc_inspections | YES | |
| weight_g | INT | | NO | ≥ 300 |
| stored_location | NVARCHAR(100) | | NO | Tủ mẫu A · Ngăn 12 |
| stored_until | DATE | | NO | Default +6 tháng |
| photo_urls | NVARCHAR(MAX) | | YES | CSV URL |
| created_by_employee_id | INT | FK → employees | NO | |
| created_at | DATETIME2 | | NO | |
| status | NVARCHAR(20) | | NO | `stored/sent_to_customer/discarded` |

#### 5.5.4 `sample_dispatches` — Gửi mẫu cho khách

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| sample_id | BIGINT | FK → samples | NO | |
| customer_name | NVARCHAR(200) | | NO | |
| customer_address | NVARCHAR(500) | | YES | |
| dispatched_at | DATETIME2 | | NO | |
| courier_tracking_no | NVARCHAR(50) | | YES | |
| dispatched_by_employee_id | INT | FK → employees | NO | |
| customer_response | NVARCHAR(MAX) | | YES | |

#### 5.5.5 `sample_requests` — **YÊU CẦU LẤY MẪU** (mới v1.4 — Gap #3 BA)

> **Mục đích**: Đóng kín gap "Sample Request" — workflow yêu cầu mẫu từ khách hàng (sales/PM) → KCS lấy mẫu → gửi đi → nhận phản hồi APPROVED/REJECTED. Tách biệt với `samples` (mẫu lưu định kỳ) và `sample_dispatches` (vận chuyển).

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK(tenant,code) | NO | `SR-20260514-001` |
| customer_id | INT | FK → customers | YES | NULL nếu khách chưa có trong master |
| customer_name | NVARCHAR(200) | | NO | Tên khách yêu cầu (fallback nếu không có customer_id) |
| customer_contact | NVARCHAR(200) | | YES | SĐT/email/người liên hệ |
| product_code_id | INT | FK → product_codes | YES | Mã hàng dự kiến (nếu đã chốt) |
| target_grade | NVARCHAR(20) | | YES | Grade yêu cầu (`S18`, `S16`…) |
| target_qty_g | INT | | NO | Khối lượng mẫu yêu cầu (gram), default 500 |
| sample_count | INT | | NO | Số bao mẫu yêu cầu, default 1 |
| request_date | DATE | | NO | Ngày khách yêu cầu |
| required_by_date | DATE | | YES | Hạn gửi mẫu |
| purpose | NVARCHAR(100) | | YES | `pre_order` / `quality_check` / `tender` / `complaint` |
| linked_lot_ids | NVARCHAR(500) | | YES | CSV id production_lots dự kiến lấy mẫu (10/12 lots…) |
| status | NVARCHAR(20) | | NO | `PENDING/SAMPLING/SENT/APPROVED/REJECTED/CANCELLED` |
| sampling_started_at | DATETIME2 | | YES | |
| sent_at | DATETIME2 | | YES | |
| customer_decision_at | DATETIME2 | | YES | |
| customer_feedback | NVARCHAR(MAX) | | YES | Lý do reject hoặc note approved |
| linked_sample_id | BIGINT | FK → samples | YES | Mẫu lưu kết quả (tạo khi SAMPLING) |
| linked_dispatch_id | BIGINT | FK → sample_dispatches | YES | Lệnh gửi (tạo khi SENT) |
| created_by_employee_id | INT | FK → employees | NO | Sales/PM tạo |
| handled_by_employee_id | INT | FK → employees | YES | KCS xử lý |
| created_at | DATETIME2 | | NO | |
| updated_at | DATETIME2 | | YES | |

**Index**: `IX_sample_requests_tenant_code` UNIQUE, `IX_sample_requests_status`, `IX_sample_requests_customer`, `IX_sample_requests_request_date`

**Workflow state machine**:
```
PENDING ─(KCS nhận)→ SAMPLING ─(đã có mẫu)→ SENT ─→ APPROVED
   │                     │                    │       │
   └─(hủy)→ CANCELLED ───┴────────────────────┴───→ REJECTED
```

**Business rules**:
- Mỗi request có tối đa 1 `linked_sample_id` (mẫu lưu nguồn)
- Khi chuyển `SAMPLING → SENT`: BẮT BUỘC có `linked_dispatch_id`
- `linked_lot_ids` CSV: dùng để traceback "mẫu này gồm hỗn hợp lot nào" (10/12 lots theo UI demo)

#### 5.5.6 `kd_processing_plans` — Kế hoạch chế biến từ PM KD (mới v1.5)

> **Mục đích**: Lưu cache kế hoạch chế biến nhận từ PM SMC KD (Kinh Doanh) qua API/Webhook. Dựa trên hình ảnh "Processing Plan" với các field: Contract Code, Buyer Code, Customer, Product, Factory, Weight, Export Month.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| kd_id | NVARCHAR(50) | UK | NO | ID từ PM KD |
| code | NVARCHAR(40) | UK(tenant,code) | NO | `KCB26051902` |
| contract_code | NVARCHAR(40) | | YES | `KDX/C2526/778` |
| buyer_code | NVARCHAR(40) | | YES | `2006-P0022` |
| customer_name | NVARCHAR(200) | | YES | `TOUTON SA` |
| product_code | NVARCHAR(20) | | YES | `R116CL`, `R213NE` |
| factory_code | NVARCHAR(20) | | YES | `Simexco Tân Hoà` |
| target_weight_kg | DECIMAL(14,2) | | YES | 66400 (66.4T) |
| export_month | NVARCHAR(10) | | YES | `02/2026` |
| progress_weight_kg | DECIMAL(14,2) | | NO | Default 0 — cập nhật từ CPNX-MES |
| linked_lot_codes | NVARCHAR(MAX) | | YES | JSON array lot đã sản xuất |
| lot_code | NVARCHAR(50) | | YES | Lot field từ PM KD |
| remark | NVARCHAR(500) | | YES | |
| status | NVARCHAR(20) | | NO | `PENDING/IN_PROGRESS/COMPLETED` |
| received_at | DATETIME2 | | NO | Thời điểm nhận từ PM KD |
| last_progress_at | DATETIME2 | | YES | Lần cập nhật tiến độ cuối |
| created_at | DATETIME2 | | NO | |

**Index**: `IX_kd_pp_tenant_code` UNIQUE, `IX_kd_pp_status`, `IX_kd_pp_contract`

#### 5.5.7 `sample_logs` — Sổ Ghi Mẫu (mới v1.5)

> **Mục đích**: Số hóa file Excel "NHẬT KÝ MẪU VỤ GIÁM ĐỊNH" hiện tại của nhà máy. Lưu toàn bộ lịch sử gửi mẫu + phản hồi từ khách hàng theo đúng format hiện có.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(40) | UK(tenant,code) | NO | `SBD0001` hoặc `SL-20260519-001` |
| kd_processing_plan_id | BIGINT | FK → kd_processing_plans | YES | Link kế hoạch từ PM KD |
| contract_id | BIGINT | FK → contracts | YES | |
| contract_code | NVARCHAR(40) | | YES | `2000048034` (Cột HỢP ĐỒNG) |
| customer_id | INT | FK → customers | YES | |
| customer_name | NVARCHAR(200) | | NO | `NESTLE/PORTUGAL` (Cột KHÁCH HÀNG) |
| product_code_id | INT | FK → product_codes | YES | |
| product_code | NVARCHAR(20) | | NO | `R116CL`, `R213NE` (Cột LOẠI HÀNG) |
| lot_code | NVARCHAR(50) | | YES | `SBD0001` (Cột SỐ LOT) |
| lot_weight_kg | DECIMAL(12,2) | | YES | 21600 = 21.6T (Cột SỐ LƯỢNG) |
| storage_location_id | INT | FK → storage_locations | YES | |
| storage_location_code | NVARCHAR(30) | | YES | `BA1`, `BB1` (Cột VỊ TRÍ) |
| processing_lot_no | INT | | YES | 1, 2, 3... (Cột LOT CB) |
| sample_weight_g | INT | | NO | Default 500g |
| sample_count | INT | | NO | Default 1 |
| status | NVARCHAR(20) | | NO | `PENDING/SAMPLING/SENT/WAITING_FEEDBACK/APPROVED/REJECTED` |
| request_date | DATE | | NO | Ngày tạo yêu cầu |
| send_date | DATE | | YES | (Cột NGÀY) |
| feedback_date | DATE | | YES | Ngày khách phản hồi |
| is_approved | BIT | | YES | 1 = Đạt (Cột ĐẠT) |
| is_rejected | BIT | | YES | 1 = Không đạt (Cột KO ĐẠT) |
| sent_to | NVARCHAR(100) | | YES | `NESTLE` (Cột GỞI MẪU) |
| feedback_note | NVARCHAR(MAX) | | YES | Ghi chú phản hồi từ khách |
| feedback_by | NVARCHAR(100) | | YES | `Mr. Thieu - SMC KD` |
| sample_request_id | BIGINT | FK → sample_requests | YES | Link workflow request |
| sample_id | BIGINT | FK → samples | YES | Link mẫu lưu |
| quality_specs_json | NVARCHAR(MAX) | | YES | Tiêu chuẩn CL từ HĐ |
| kcs_measurements_json | NVARCHAR(MAX) | | YES | Kết quả KCS: `{moisture, defect, screen}` |
| kcs_inspector_id | INT | FK → employees | YES | |
| kcs_inspected_at | DATETIME2 | | YES | |
| created_by_employee_id | INT | FK → employees | NO | |
| created_at | DATETIME2 | | NO | |
| updated_at | DATETIME2 | | YES | |

**Index**: `IX_sample_logs_tenant_code` UNIQUE, `IX_sample_logs_status`, `IX_sample_logs_customer`, `IX_sample_logs_contract`, `IX_sample_logs_date`

#### 5.5.8 `sample_product_reconciliations` — Đối chiếu Mẫu vs Thành Phẩm (mới v1.5)

> **Mục đích**: So sánh kết quả KCS của mẫu gửi khách (đã được APPROVED) với kết quả KCS final của thành phẩm thực tế. Cảnh báo nếu có chênh lệch > ngưỡng trước khi xuất hàng.

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| sample_log_id | BIGINT | FK → sample_logs | NO | Mẫu đã gửi |
| production_lot_id | BIGINT | FK → production_lots | NO | Lot thành phẩm |
| sample_moisture | DECIMAL(5,2) | | YES | Độ ẩm mẫu |
| sample_defect | DECIMAL(5,2) | | YES | Tỷ lệ lỗi mẫu |
| sample_screen | DECIMAL(5,2) | | YES | % trên sàng mẫu |
| sample_density | DECIMAL(6,2) | | YES | Mật độ mẫu (g/l) |
| finished_moisture | DECIMAL(5,2) | | YES | Độ ẩm thành phẩm |
| finished_defect | DECIMAL(5,2) | | YES | Tỷ lệ lỗi thành phẩm |
| finished_screen | DECIMAL(5,2) | | YES | % trên sàng TP |
| finished_density | DECIMAL(6,2) | | YES | Mật độ TP |
| variance_moisture | DECIMAL(5,2) | | YES | Chênh lệch độ ẩm |
| variance_defect | DECIMAL(5,2) | | YES | Chênh lệch lỗi |
| variance_screen | DECIMAL(5,2) | | YES | Chênh lệch sàng |
| variance_density | DECIMAL(6,2) | | YES | Chênh lệch mật độ |
| overall_status | NVARCHAR(20) | | NO | `MATCH/WARNING/MISMATCH` |
| warning_fields | NVARCHAR(200) | | YES | CSV: `moisture,defect` |
| action_taken | NVARCHAR(20) | | YES | `NONE/RETEST/ADJUST/HOLD` |
| action_note | NVARCHAR(500) | | YES | |
| reconciled_by_employee_id | INT | FK → employees | NO | |
| reconciled_at | DATETIME2 | | NO | |

**Index**: `IX_spr_sample_lot` UNIQUE (sample_log_id, production_lot_id), `IX_spr_status`

**Business rules — Ngưỡng cảnh báo:**
- Moisture: chênh > 0.5% → WARNING
- Defect: chênh > 1.0% → WARNING  
- Screen: chênh > 2.0% → WARNING
- Density: chênh > 10 g/l → WARNING
- Nếu > 2 fields WARNING → overall_status = MISMATCH

### 5.6 Chi tiết các bảng PERFORMANCE & SHIFT

#### 5.6.1 `shift_definitions`

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| code | NVARCHAR(20) | UK | NO | `SHIFT-MORNING`, `SHIFT-AFTERNOON`, `SHIFT-NIGHT` |
| name | NVARCHAR(50) | | NO | |
| start_time | TIME | | NO | |
| end_time | TIME | | NO | |

#### 5.6.2 `shift_handovers` — Bàn giao ca + giám sát chéo (yêu cầu P0-6)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| shift_id | INT | FK → shift_definitions | NO | |
| machine_id | INT | FK → machines | NO | |
| handed_over_by_employee_id | INT | FK → employees | NO | Worker ca trước |
| witnessed_by_employee_id | INT | FK → employees | YES | Worker ca sau (giám sát chéo) |
| handover_at | DATETIME2 | | NO | |
| acknowledged_at | DATETIME2 | | YES | Khi worker sau xác nhận |
| sign_hash_handover | NVARCHAR(100) | | NO | |
| sign_hash_witness | NVARCHAR(100) | | YES | |
| total_qty_processed_kg | DECIMAL(12,2) | | NO | Tổng sản lượng ca |
| issues_reported | NVARCHAR(MAX) | | YES | Sự cố trong ca |
| machine_condition | NVARCHAR(20) | | NO | `good/needs_check/needs_repair` |
| status | NVARCHAR(20) | | NO | `pending/acknowledged/disputed` |

**Index**: `IX_shift_handovers_machine_time`

#### 5.6.3 `performance_metrics` — KPI hàng ca/tuần

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| employee_id | INT | FK → employees | NO | |
| machine_id | INT | FK → machines | YES | (nếu chuyên 1 máy) |
| period_type | NVARCHAR(10) | | NO | `shift/day/week/month` |
| period_start | DATETIME2 | | NO | |
| period_end | DATETIME2 | | NO | |
| total_qty_processed_kg | DECIMAL(12,2) | | NO | |
| avg_yield_pct | DECIMAL(5,2) | | YES | |
| qty_reject_manual_kg | DECIMAL(12,2) | | YES | |
| reject_rate_pct | DECIMAL(5,2) | | YES | |
| incident_count | INT | | NO | Default 0 |
| handovers_count | INT | | NO | |
| witness_count | INT | | NO | Số lần được giám sát chéo |
| computed_at | DATETIME2 | | NO | |

**Index**: `IX_perf_employee_period`

#### 5.6.4 `weekly_waste_reports` — Phế tuần (P1-4)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | INT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| week_start | DATE | UK(tenant,week_start) | NO | Thứ 2 |
| week_end | DATE | | NO | CN |
| total_waste_kg | DECIMAL(12,2) | | NO | Tổng tự cộng dồn |
| by_type_json | NVARCHAR(MAX) | | NO | Breakdown theo by_product_type |
| status | NVARCHAR(20) | | NO | `auto_aggregated/closed_by_kcs_lead` |
| closed_by_employee_id | INT | FK → employees | YES | |
| closed_at | DATETIME2 | | YES | |

### 5.7 Chi tiết các bảng SYSTEM & AUDIT

#### 5.7.1 `audit_logs` — IMMUTABLE

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| entity_type | NVARCHAR(50) | | NO | |
| entity_id | BIGINT | | NO | |
| action | NVARCHAR(20) | | NO | `CREATE/UPDATE/DELETE/SOFT_DELETE` |
| old_value_json | NVARCHAR(MAX) | | YES | |
| new_value_json | NVARCHAR(MAX) | | YES | |
| performed_by_employee_id | INT | FK → employees | NO | |
| ip_address | NVARCHAR(45) | | YES | |
| user_agent | NVARCHAR(500) | | YES | |
| occurred_at | DATETIME2 | | NO | |

**Index**: `IX_audit_entity`, `IX_audit_employee_time`
**Constraint**: Bảng dùng `INSERT ONLY` policy — không UPDATE/DELETE bao giờ.

#### 5.7.2 `evidences` — Kho minh chứng (foundation cho P2)

| Cột | Type | Key | Null | Mô tả |
|---|---|---|---|---|
| id | BIGINT IDENTITY | PK | NO | |
| tenant_id | INT | FK | NO | |
| type | NVARCHAR(20) | | NO | `photo/doc/log/sat/geo/audit/lab` |
| entity_type | NVARCHAR(50) | | NO | |
| entity_id | BIGINT | | NO | |
| file_url | NVARCHAR(500) | | NO | MinIO key |
| file_hash_sha256 | NVARCHAR(100) | | NO | |
| file_size_bytes | BIGINT | | NO | |
| mime_type | NVARCHAR(50) | | NO | |
| generated_by | NVARCHAR(50) | | NO | `auto/manual_upload/integration` |
| generated_at | DATETIME2 | | NO | |
| certification_tags | NVARCHAR(200) | | YES | CSV `EUDR,RFA,4C` |

#### 5.7.3 `notifications`

```sql
notifications(
   id BIGINT PK,
   tenant_id INT FK,
   recipient_employee_id INT FK,
   type NVARCHAR(30),       -- 'qc_alert/yield_warning/handover_pending/erp_sync_failed'
   title NVARCHAR(200),
   message NVARCHAR(MAX),
   reference_type NVARCHAR(30),
   reference_id BIGINT,
   priority NVARCHAR(10),
   read_at DATETIME2 NULL,
   created_at DATETIME2
)
```

### 5.8 Coding conventions

- **PK**: `INT IDENTITY` cho master, `BIGINT IDENTITY` cho transactional
- **Natural code**: cột `code` UNIQUE, dùng cho UI/QR (vd `PRD-260508-NHO01-007`)
- **Datetime**: `DATETIME2` (precision 7) — KHÔNG dùng DATETIME
- **Tiền tệ**: `DECIMAL(15,2)` cho VND, `DECIMAL(15,4)` cho USD
- **Khối lượng**: `DECIMAL(12,2)` (kg, max 9.999.999.999,99)
- **Tỉ lệ %**: `DECIMAL(5,2)` (max 999,99%)
- **JSON**: `NVARCHAR(MAX)` (validate ở application layer)
- **Soft delete**: cột `deleted_at DATETIME2 NULL` cho master data; transactional dùng `status='cancelled'`
- **Tên cột thời gian**: `_at` cho timestamp, `_date` cho DATE only
- **Index naming**: `IX_<table>_<col1>_<col2>`
- **Foreign key naming**: `FK_<table>_<ref_table>_<col>`
- **Mọi bảng nghiệp vụ**: PHẢI có `tenant_id`, `created_at`, được audit qua `audit_logs`

---

## 6. PHASE TRIỂN KHAI & TIẾN ĐỘ

### 6.1 Tổng quan các phase

| Phase | Tên | Thời gian | Phạm vi | Bàn giao chính |
|---|---|---|---|---|
| **Phase 0** | Pre-MVP / Khởi động | 2 tuần (12-23/05) | SoW + Sprint 0 (kickoff, môi trường, ERP integration spec) | Hợp đồng + Dev environment ready + ERP API doc |
| **Phase 1** | MVP — Sản xuất | W1-W2 (26/05-08/06) | Master data, Auth/RBAC, Mã chế biến, in QR | Nhân viên cổng cân tạo được Mã chế biến + in QR cho 60kg bao |
| **Phase 1** | MVP — Chế biến | W3-W5 (09/06-29/06) | Quét QR vào máy, ghi nhận mẻ, sinh lot con, mã thứ phẩm, truy xuất 2 chiều | Công nhân quét QR + ghi mẻ thực tế · truy xuất end-to-end |
| **Phase 1** | MVP — Chấm công + UAT | W6-W8 (30/06-21/07) | Đánh giá hiệu suất, bàn giao ca, báo cáo phế tuần, UAT, đào tạo, go-live | **GO-LIVE 21/07/2026** |
| **Phase 2** | Mở rộng | T8-T10 (22/07-30/09) | Mobile/PWA hoàn thiện, IoT cảm biến sấy, Color Sorter CSV import, Dashboard + báo cáo nâng cao | Mobile offline-first ổn định · Auto-import IoT |
| **Phase 3** | Compliance | T11-T13 (01/10-31/12) | CertificationVault, đối soát vệ tinh Sentinel-2, đóng gói hồ sơ audit, FMS integration | Sẵn sàng audit RFA/4C + EUDR |
| **Phase 4** | Mở rộng quy mô | 2027 Q1-Q2 | Multi-tenant, đa ngôn ngữ EN, ERP/WMS sâu, native mobile (nếu cần) | Sẵn sàng thêm nhà máy |

### 6.2 Gantt Chart MVP (Phase 0 + Phase 1)

```mermaid
gantt
    title CPNX-MES MVP Timeline (12/05 - 21/07/2026)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section Phase 0 - Pre-MVP
    Họp ERP team chốt API           :p0a, 2026-05-12, 3d
    Trả lời 18 câu hỏi từ khách     :p0b, 2026-05-12, 5d
    Cập nhật SRS v2.1 + đặc tả      :p0c, after p0b, 4d
    Cập nhật demo · Demo lần 2      :p0d, after p0c, 3d
    Ký SoW                          :milestone, m1, 2026-05-22, 0d
    Sprint 0 kickoff                :p0e, 2026-05-23, 3d

    section Phase 1 - Sản xuất (W1-W2)
    DB schema + migration v1        :p1a, 2026-05-26, 5d
    Auth/RBAC + Master data         :p1b, 2026-05-26, 8d
    Mã chế biến entity + API        :p1c, after p1a, 6d
    Tích hợp cân + Kett             :p1d, 2026-06-02, 5d
    In QR Zebra ZPL                 :p1e, 2026-06-02, 4d
    Tích hợp ERP - mapping          :p1f, 2026-06-02, 7d
    Sprint review 1                 :milestone, m2, 2026-06-08, 0d

    section Phase 1 - Chế biến (W3-W5)
    Quét QR + check-in máy          :p2a, 2026-06-09, 5d
    Form Nhật ký mẻ generic         :p2b, 2026-06-09, 7d
    Split/Merge lot logic           :p2c, after p2a, 5d
    Sinh mã thứ phẩm                :p2d, after p2b, 4d
    Worklist KCS + form sampling    :p2e, 2026-06-16, 7d
    Đóng bao + nhãn QR TP           :p2f, 2026-06-23, 5d
    Truy xuất 2 chiều cơ bản        :p2g, 2026-06-23, 6d
    Sprint review 2                 :milestone, m3, 2026-06-29, 0d

    section Phase 1 - Chấm công + UAT (W6-W8)
    Đánh giá hiệu suất công nhân    :p3a, 2026-06-30, 6d
    Bàn giao ca + giám sát chéo     :p3b, 2026-06-30, 5d
    Báo cáo phế tuần                :p3c, after p3a, 3d
    Dashboard cơ bản                :p3d, 2026-07-06, 5d
    UAT round 1                     :p3e, 2026-07-13, 4d
    Đào tạo công nhân (1 tuần)      :p3f, 2026-07-13, 7d
    UAT round 2 + bug fix           :p3g, 2026-07-17, 3d
    GO-LIVE                         :milestone, m4, 2026-07-21, 0d
```

### 6.3 Phase 1 — MVP chi tiết theo sprint

#### Sprint 1-2 (W1-W2, 26/05 - 08/06): Sản xuất

| Story | Ai | Effort (story point) | Acceptance criteria |
|---|---|---|---|
| Setup project skeleton ASP.NET Core 8 + EF Core | TL | 3 | Solution build, migration empty chạy ok, swagger up |
| DB schema migration v1 (master + truck_receipts + production_lots) | BE | 8 | Tất cả bảng master và core có migration · seed data cho 1 tenant SMC |
| Auth Cookie + RBAC middleware | BE | 5 | Login/Logout · 3 role test (worker, kcs, manager) · permission check |
| CRUD master data (suppliers, machines, silos, skus) | BE+FE | 13 | Đầy đủ list/detail/edit + search + pagination |
| Process Stage Templates seed data 16 GMP + JSON params | BA+BE | 5 | Đầy đủ template GMP01..16, GMP13b · UI quản trị view-only |
| Tích hợp cân điện tử Mettler RS232 | BE+Devops | 8 | Stream Gross về API · UI cổng cân hiện realtime |
| Tích hợp Kett RS232 quy đổi % ẩm | BE | 5 | Đọc số Kett · auto quy đổi · cảnh báo ngưỡng |
| Phiếu cân (TruckReceipt) + UI Stage 1+2 | BE+FE | 13 | Tạo phiếu, KCS sơ bộ, đầy đủ field theo demo.html |
| Mã chế biến generator (PRD-YYMMDD-NCC-SEQ) | BE | 5 | Unique per tenant + thread-safe khi concurrent |
| In nhãn Zebra ZPL TCP/IP | BE+Devops | 8 | In test 1 nhãn 60kg với QR code |
| ERP mapping table + Pull master daily | BE+ERP team | 8 | Mapping NCC + SKU · scheduled job 03:00 |
| ERP push phiếu nhập kho | BE+ERP team | 5 | Async job · retry on fail · log đầy đủ |
| Sprint review demo cho khách | All | - | **Demo cho khách: tạo được mã chế biến + in QR** |

**Tổng**: ~86 story point cho 2 tuần × ~6 dev = ~14 SP/dev/tuần (lực lượng hợp lý)

#### Sprint 3-5 (W3-W5, 09/06 - 29/06): Chế biến

| Story | Ai | Effort | Acceptance criteria |
|---|---|---|---|
| Worker check-in máy đầu ca + UI | BE+FE | 5 | Quét QR worker badge · check-in tạo session |
| Form Nhật ký mẻ generic schema-driven | BE+FE | 21 | Render form theo `parameters_json` · validate · auto-save draft offline |
| Split lot logic (sau GMP06) | BE | 8 | Tạo N lot con · tổng = qty_in ±0.1% · parent_lot_codes[] |
| Merge lot logic | BE | 5 | Tạo lot mới · bảo toàn parent_lot_codes[] · cảnh báo blend khác grade |
| Sinh by_product (cà mẻ, lọt sàng, hạt nhẹ, phế tay) | BE+FE | 8 | Tự gen mã `BPR-...` · UI cho phép chọn loại + qty |
| Worklist KCS + tạo qc_work_items khi process_run là CCP | BE+FE | 13 | Worklist hiển thị priority/due · click → form sampling |
| Form sampling template-driven (CCP-0..4) | BE+FE | 13 | Render theo CCP · validate ngưỡng · ký số |
| Sample (mẫu lưu) + sample_dispatches | BE+FE | 8 | Mã `MLU-...` · in nhãn QR mẫu · gửi mẫu cho khách |
| Truy xuất xuôi (bao TP → vườn) | BE+FE | 13 | Quét QR → hiển thị 8 chặng · timeline events · cache 1h |
| Truy xuất ngược (vườn/xe → bao) | BE+FE | 8 | Filter by supplier/plot · % blend |
| Trang QR công khai (rút gọn) | BE+FE | 8 | Không cần login · LÔ HÀNG/Nguồn gốc/Tiêu chuẩn |
| UC-40 Đóng bao + nhãn QR TP | BE+FE | 8 | Lệnh đóng · sinh N bag_items · in nhãn |
| UC-50 Lệnh xuất theo PO + Picking | BE+FE | 8 | UI tạo PO · scan QR bao để pick · update inventory |
| Sprint review demo cho khách | All | - | **Demo: full chuỗi xe → bao + truy xuất 2 chiều** |

**Tổng**: ~134 story point cho 3 tuần × ~6 dev = ~7 SP/dev/tuần (cần thêm 1 dev hoặc giảm scope)

#### Sprint 6-8 (W6-W8, 30/06 - 21/07): Chấm công + UAT

| Story | Ai | Effort | Acceptance criteria |
|---|---|---|---|
| Performance metrics computation (job hàng ca) | BE | 8 | Tính KPI cho mỗi worker × ca · lưu performance_metrics |
| Bàn giao ca + form ký số | BE+FE | 13 | UC-23 đầy đủ · ký số PAdES light |
| Giám sát chéo (worker ca sau xác nhận) | BE+FE | 5 | Quét QR worker ca trước · cập nhật witness |
| Bảng xếp hạng hiệu suất (UC-60) | FE | 5 | Dashboard 5 KPI · filter ca/máy/worker |
| Báo cáo phế tuần (UC-61) | BE+FE | 5 | Auto cộng dồn cuối tuần · KCS leader xác nhận đóng tuần |
| Dashboard điều hành cơ bản | FE | 8 | KPI strip + chart yield + alerts |
| Notifications (SignalR cảnh báo CCP, yield, sự cố) | BE+FE | 5 | Push realtime · badge số chưa đọc |
| UAT round 1 (3 ngày) | QA+All | 8 | 50 test case pass / 80 |
| Bug fix round 1 | All | 13 | Block bugs = 0 |
| Đào tạo công nhân (1 tuần on-site) | BA+QA | - | 100% KCS + 80% công nhân hoàn thành |
| UAT round 2 (sau đào tạo) | All | 5 | Pass rate ≥ 95% |
| Documentation (admin guide + user manual) | BA | 8 | 2 file PDF tiếng Việt |
| Backup + DR procedure | DevOps | 5 | RTO ≤ 4h, RPO ≤ 1h verified |
| **GO-LIVE** | All | - | **21/07/2026 thay sổ tay thật** |

**Tổng**: ~88 story point cho 3 tuần (có thời gian buffer cho UAT/bugfix)

### 6.4 Phase 2 — Mở rộng (T8-T10)

| Hạng mục | Tuần | Ghi chú |
|---|---|---|
| Mobile/PWA hoàn thiện offline | 1-3 | IndexedDB sync robust, conflict resolution |
| IoT cảm biến nhiệt độ sấy → DryingLog tự động | 2-4 | Modbus TCP integration |
| Color Sorter CSV import scheduled | 3-5 | Chọn 1 model thực tế của khách, parse CSV |
| TimescaleDB cho drying_logs (migration time-series) | 5-7 | Optional nếu data lớn |
| Cupping cuối + Q-Grade scoring | 6-8 | Form chuẩn SCAA |
| Hand-picking detail (per picker) | 7-9 | Track sản lượng từng người ở bàn nhặt |
| Báo cáo nâng cao + export PDF/Excel | 8-10 | Yield trend, cost analysis, supplier ranking |
| Public traceability page bilingual VI/EN | 9-10 | i18n |

### 6.5 Phase 3 — Compliance (T11-T13)

| Hạng mục | Tháng | Ghi chú |
|---|---|---|
| CertificationStandard + Evidence checklist master | 11 | Cấu hình 6 tiêu chuẩn |
| Evidence auto-tagging trong process_run/qc_inspection | 11 | Backfill cho lot đã tạo |
| Đối soát vệ tinh Sentinel-2 cron job tháng | 11-12 | OAuth2 ESA Hub |
| WRI Global Forest Watch fallback | 12 | API key |
| EUDR block lot xuất EU khi plot có warning | 12 | Business rule |
| Đóng gói hồ sơ audit (Evidence Package) | 12-13 | ZIP + SHA-256 + PAdES |
| FMS deep integration (HarvestEvent realtime) | 13 | Webhook bidirectional |
| Audit RFA + 4C trial | 13 | UAT compliance |

### 6.6 Phase 4 — Mở rộng quy mô (2027)

| Hạng mục | Quý | Ghi chú |
|---|---|---|
| Multi-tenant production hardening | 2027 Q1 | Tenant isolation testing |
| Đa ngôn ngữ UI (EN) | 2027 Q1 | i18n full |
| ERP/WMS sâu (2-way sync) | 2027 Q1-Q2 | Inventory sync realtime |
| Mobile native (Flutter) — optional | 2027 Q2 | Chỉ nếu PWA không đủ |
| Kết nối nhà máy thứ 2 | 2027 Q2 | Onboarding template |

### 6.7 Đội hình & ngân sách dự kiến (12 tháng)

| Vai trò | FTE | Tham gia phase |
|---|---|---|
| PM | 0.5 | Toàn dự án |
| BA | 1.0 | Toàn dự án (cao nhất ở Phase 0-1) |
| Tech Lead | 0.5 | Toàn dự án |
| Backend dev (.NET) | 2.0 → 2.5 (P3) | Toàn dự án |
| Frontend dev | 1.5 | Toàn dự án |
| Mobile/PWA | 0.5 (P1) → 1.0 (P2) | P1, P2 |
| QA | 1.0 | Toàn dự án (cao nhất P1 cuối, P3) |
| DevOps | 0.3 | Toàn dự án |
| Compliance specialist | 0.3 | P3 |
| **Tổng** | **~7.5 FTE TB** | |

### 6.8 Success criteria cho từng Phase

| Phase | Tiêu chí thành công (Definition of Done) |
|---|---|
| **Phase 0** | SoW ký · Dev env up · ERP team chốt giao thức · Demo lần 2 được khách phê duyệt |
| **Phase 1 MVP** | (1) 100% xe vào cổng được tạo Mã chế biến + in QR · (2) 100% bao TP có QR truy xuất ra đầy đủ chuỗi · (3) Worker quét QR ghi mẻ hàng ngày KHÔNG dùng giấy · (4) Báo cáo phế tuần được KCS leader đóng đúng hạn 4 tuần liên tiếp · (5) Bảng xếp hạng hiệu suất chạy đúng mỗi cuối ca |
| **Phase 2** | (1) Mobile/PWA offline hoạt động ổn định 4h offline · (2) IoT cảm biến sấy ghi log tự động không sai số · (3) Cupping score nhập được cho 100% lot xuất specialty |
| **Phase 3** | (1) Audit RFA / 4C đầu tiên PASS với hồ sơ tự động đóng gói · (2) EUDR đối soát vệ tinh tháng đầu chạy không lỗi · (3) Khách EU xác nhận hồ sơ đầy đủ |
| **Phase 4** | Onboard nhà máy thứ 2 trong 2 tuần |

### 6.9 Rủi ro & mitigation theo phase

| Phase | Rủi ro chính | Mitigation |
|---|---|---|
| Phase 0 | Khách chậm trả lời 18 câu hỏi → trễ kickoff | BA chủ động họp 30 phút từng nhóm câu hỏi · không chờ tất cả |
| Phase 1 | Công nhân không adopt UI (R1) | Onboarding 1 tuần · UI siêu đơn giản · cho phép ghi tay backup |
| Phase 1 | ERP team không support đúng hạn (R2) | Sprint W1 phải gặp ERP · fallback CSV import |
| Phase 1 | WiFi nhà máy không ổn định (R5) | PWA offline-first ngày đầu · KHÔNG đặt server chưa khảo sát |
| Phase 2 | IoT thiết bị không sẵn API | Khảo sát từng thiết bị trước Phase 2 · ưu tiên thiết bị có sẵn |
| Phase 3 | Sentinel-2 quota / cost | Cache aggressive · job tháng thay realtime · WRI fallback miễn phí |
| Phase 3 | EUDR rules thay đổi | Theo dõi EU portal hàng tuần · linh hoạt cấu hình evidence_checklist |
| Phase 4 | Onboarding nhà máy mới phát sinh customization | Template hóa setup script + master data import |

---

## 7. PHỤ LỤC

### 7.1 Glossary

| Term | Giải thích |
|---|---|
| **CPNX-MES** | Coffee Processing Manufacturing Execution System — hệ thống đặc tả ở tài liệu này |
| **Mã chế biến** | `production_lot.code` — entity cốt lõi MVP, format `PRD-YYMMDD-NCC-SEQ` |
| **Mã thứ phẩm** | `by_product.code`, format `BPR-...` |
| **Mã mẫu lưu** | `sample.code`, format `MLU-...` |
| **Mã bao TP** | `bag_item.code`, format `BAG-YYYYMMDD-NNNNNN` (in QR) |
| **Mã phiếu cân** | `truck_receipt.code`, format `CAN-YYYYMMDD-NNN` |
| **Mã silo batch** | `silo_batch.code`, format `SB-{silo}-YYYY-NNN` |
| **Mã đóng gói** | `packaging_run.code`, format `PKG-YYYYMMDD-NNN` |
| **Mã PO khách** | `sales_order.code` (kế thừa hoặc map ERP) |
| **CCP** | Critical Control Point — 5 điểm: CCP-0..4 (theo HACCP-CNBD) |
| **GMP** | Good Manufacturing Practice — 16 công đoạn HACCP + GMP13b Nhặt tay |
| **Yield** | Tỷ lệ thu hồi: qty_out / qty_in × 100% |
| **Blend** | Trộn NL từ nhiều xe/NCC trong cùng silo |
| **Split** | Chia lot mẹ thành nhiều lot con (vd theo cỡ sàng) |
| **Merge** | Gộp nhiều lot thành 1 lot mới |
| **FIFO** | First-In-First-Out — quy tắc rút silo lên line |
| **FEFO** | First-Expired-First-Out — quy tắc xuất kho TP |

### 7.2 Tài liệu liên quan

- [SRS_CPNX_MES_v2.0.docx](./SRS_CPNX_MES_v2.0.docx) — Đặc tả phiên bản 2.0
- [Bao_cao_BA_sau_hop_2026-05-08.docx](./Bao_cao_BA_sau_hop_2026-05-08.docx) — Báo cáo BA chi tiết
- [HACCP CÀ PHÊ NHÂN-CNBD.docx](./HACCP%20CÀ%20PHÊ%20NHÂN-CNBD.docx) — Tài liệu HACCP nội bộ SMC
- [demo.html](../demo.html) — Demo UI tương tác (Simexco Design System)

### 7.3 Lịch sử thay đổi

| Version | Ngày | Người sửa | Nội dung |
|---|---|---|---|
| 1.0 | 08/05/2026 | BA Bùi Tiến Thanh | Khởi tạo — Use Case + Data Flow + ERD + Phase plan |
| 1.1 | 18/05/2026 | BA Bùi Tiến Thanh | Bổ sung quản lý tồn kho linh hoạt, WIP, Reconciliation |
| 1.2 | 19/05/2026 | BA Bùi Tiến Thanh | Bổ sung từ khảo sát khách hàng: |
| | | | • Thông số kỹ thuật (mật độ cà phê, công thức chênh lệch ẩm) |
| | | | • Master data: `bag_types`, `product_codes` |
| | | | • Đơn giản hóa vai trò: 8 → 3 (director, operation, staff) |
| | | | • Cập nhật WIP: SMC chạy hết ca, WIP cuối ca = 0 |
| | | | • Cấu hình: 2 dây chuyền, 6 người/ca, chỉ tổ trưởng nhập liệu |
| 1.3 | 19/05/2026 | BA Bùi Tiến Thanh | Bổ sung mô hình Lô xuất hàng (CargoList, Container, Booking) từ khảo sát Q&A #11 |
| 1.4 | 19/05/2026 | BA Bùi Tiến Thanh | **Đóng kín 3 Data Flow Gap (đánh giá BA 8.1/10):** |
| | | | • Thêm `production_orders` (5.4.5a) — lưu lệnh SX format Zalo NM1/NM2/MẪU/TỊNH-XUẤT |
| | | | • Thêm `production_order_items` (5.4.5b) — chi tiết từng dòng input→output |
| | | | • Thêm `blend_formulas` (5.4.5c) — tỷ lệ % thành phần đấu trộn (`13XO+16XO+BIST` …) với CHECK sum=100% |
| | | | • Thêm `sample_requests` (5.5.5) — workflow yêu cầu mẫu khách (PENDING→SAMPLING→SENT→APPROVED/REJECTED) |
| | | | • `process_runs` thêm FK `production_order_id`, `production_order_item_id` (trace KH↔TT) |
| | | | • `samples` thêm FK `sample_request_id` |
| | | | • UI demo `index.html` đã có modal "Tạo Lệnh SX" và "Yêu cầu mẫu" sử dụng schema này |
| 1.5 | 19/05/2026 | BA Bùi Tiến Thanh | **Bổ sung tích hợp PM SMC KD + Sổ Ghi Mẫu (theo yêu cầu khách):** |
| | | | • Thêm `kd_processing_plans` (5.5.6) — Cache kế hoạch chế biến từ PM Kinh Doanh (API Pull + Webhook) |
| | | | • Thêm `sample_logs` (5.5.7) — Số hóa file Excel "NHẬT KÝ MẪU VỤ GIÁM ĐỊNH" với đầy đủ fields |
| | | | • Thêm `sample_product_reconciliations` (5.5.8) — So sánh Mẫu vs Thành Phẩm với ngưỡng cảnh báo |
| | | | • Luồng tích hợp: PM KD → Kế hoạch chế biến → Lệnh SX → Gửi mẫu → Phản hồi khách → Xuất hàng |
| | | | • API specs: Pull (customers, contracts, processing-plans) + Push (sample-results, confirm-stuffing) + Webhooks |
| | | | • Chi tiết xem: `KE_HOACH_TRIEN_KHAI_DATA_FLOW_GAPS.md` v1.1 |

---

*— Hết tài liệu —*

*Thiết kế hệ thống · CPNX-MES MVP · v1.4 · 19/05/2026 · Nội bộ Simexco Daklak*
