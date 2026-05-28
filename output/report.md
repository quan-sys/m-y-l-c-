# VN Stock Pipeline Report

Generated from `output/*.csv` after L0-L7 run. L8-L10 were not run.

## Summary

| metric | count |
| --- | --- |
| SHORTLIST | 5 |
| WATCHLIST | 111 |
| FILTERED | 1627 |
| PASS L7 / final_candidates | 235 |
| Universe processed | 1743 |

## Checkpoints

```text
[2026-05-27 12:43:51] ✅ L0 done | macro_score loaded | time: 0.0s
[2026-05-27 12:44:26] ✅ L1 done | A:352 B:252 C:701 D:2 unknown:436 | time: 35.4s
[2026-05-27 12:44:29] ✅ L2 done | killed:0 | soft_flag:1743 | not_found:1731 | time: 2.9s
[2026-05-27 12:44:32] ✅ L3 done | killed:0 | remaining:1743 | time: 2.9s
[2026-05-27 14:12:38] ✅ L4 done | killed:1145 | avg_health:3.8 | time: 5286.2s
[2026-05-27 14:12:43] ✅ L5 done | killed:24 | avg_quality:8.7 | time: 5.0s
[2026-05-27 14:50:59] ✅ L6 done | killed:334 | avg_MoS:45.6% | time: 2295.7s
[2026-05-27 14:58:59] ✅ L7 done | killed:5 | final_candidates:235 | time: 480.5s
[2026-05-27 14:58:59] Outputs ready in output | elapsed:8108.8s
```

## Shortlist

| rank | ticker | exchange | company_name | sector | group | profile | price | fair_value | mos | health_score | quality_score | rr | rsi_14 | composite_score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | VNX | UPCoM | Công ty Cổ phần Quảng cáo và Hội chợ Thương mại Vinexad | Dịch vụ Tiêu dùng / Truyền thông / Truyền thông / Dịch vụ truyền thông | UNKNOWN | Defensive | 0.3 | 160.9321 | 0.9981 | 5.48 | 9.0 | 6693.0042 |  | 7.44 |
| 2 | NET | HNX | Công ty Cổ phần Bột giặt Net | Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng cá nhân / Hàng cá nhân | D | IncomePower | 64.5 | 222.2222 | 0.7097 | 5.2 | 9.0 | 30.5663 |  | 7.33 |
| 3 | GPC | UPCoM | Công ty Cổ phần Tập đoàn Green+ | Dược phẩm và Y tế / Y tế / Dược phẩm / Dược phẩm | A | Defensive | 1.9 | 4.4233 | 0.5705 | 5.81 | 9.0 | 16.6007 |  | 7.31 |
| 4 | VCP | UPCoM | Công ty Cổ phần Xây dựng và Năng lượng VCP | Tiện ích Cộng đồng / Điện, nước & xăng dầu khí đốt / Sản xuất & Phân phối Điện / Sản xuất & Phân phối Điện | B | Defensive | 23.3 | 55.2646 | 0.5784 | 5.52 | 9.0 | 17.1484 |  | 7.27 |
| 5 | ACS | UPCoM | Công ty Cổ phần Xây lắp Thương mại 2 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 2.3 | 21.804 | 0.8945 | 5.0 | 9.0 | 106.0 |  | 7.25 |

## Watchlist

Full table is also available in `watchlist.md`.

| rank | ticker | exchange | company_name | sector | group | profile | price | fair_value | mos | health_score | quality_score | rr | rsi_14 | composite_score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 6 | AMD | UPCoM | Công ty Cổ phần Đầu tư và Khoáng sản FLC Stone | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 1.1 | 12.48 | 0.9119 | 5.0 | 9.0 | 129.3182 |  | 7.25 |
| 7 | ATB | UPCoM | Công ty Cổ phần An Thịnh | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 0.5 | 2.46 | 0.7967 | 5.0 | 9.0 | 49.0 |  | 7.25 |
| 8 | B82 | HOSE | Công ty Cổ phần 482 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 0.5 | 12.156 | 0.9589 | 5.0 | 9.0 | 291.4 |  | 7.25 |
| 9 | BCC | HNX | Công ty Cổ phần Xi măng Bỉm Sơn | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 7.1 | 17.964 | 0.6048 | 5.0 | 9.0 | 19.1268 |  | 7.25 |
| 10 | BCR | UPCoM | Công ty Cổ phần BCG Land | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 1.1 | 13.116 | 0.9161 | 5.0 | 9.0 | 136.5455 |  | 7.25 |
| 11 | BII | UPCoM | Công ty Cổ phần Đầu tư và Phát triển Công nghiệp Bảo Thư | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 0.4 | 9.828 | 0.9593 | 5.0 | 9.0 | 294.625 |  | 7.25 |
| 12 | C12 | UPCoM | Công ty Cổ phần Cầu 12 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 3.2 | 19.56 | 0.8364 | 5.0 | 9.0 | 63.9063 |  | 7.25 |
| 13 | C21 | UPCoM | Công ty Cổ phần Thế kỷ 21 | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 16.9 | 58.284 | 0.71 | 5.0 | 9.0 | 30.6095 |  | 7.25 |
| 14 | C92 | UPCoM | Công ty Cổ phần Xây dựng và Đầu tư 492 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 3.8 | 14.544 | 0.7387 | 5.0 | 9.0 | 35.3421 |  | 7.25 |
| 15 | CCL | HOSE | Công ty Cổ phần Đầu tư và Phát triển Đô thị Dầu khí Cửu Long | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 4.36 | 14.664 | 0.7027 | 5.0 | 9.0 | 29.5413 | 15.56 | 7.25 |
| 16 | CCM | UPCoM | Công ty Cổ phần Khoáng sản và Xi măng Cần Thơ | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 34.2 | 109.464 | 0.6876 | 5.0 | 9.0 | 27.5088 |  | 7.25 |
| 17 | CDG | UPCoM | Công ty Cổ phần Cầu Đuống | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 3.5 | 15.36 | 0.7721 | 5.0 | 9.0 | 42.3571 |  | 7.25 |
| 18 | CDO | UPCoM | Công ty Cổ phần Tư vấn Thiết kế và Phát triển Đô thị | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 1.5 | 8.016 | 0.8129 | 5.0 | 9.0 | 54.3 |  | 7.25 |
| 19 | CDR | UPCoM | Công ty Cổ phần Xây dựng Cao su Đồng Nai | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 4.4 | 14.448 | 0.6955 | 5.0 | 9.0 | 28.5455 |  | 7.25 |
| 20 | CGV | UPCoM | Công ty Cổ phần Vinaceglass | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 3.2 | 11.16 | 0.7133 | 5.0 | 9.0 | 31.0938 |  | 7.25 |
| 21 | CHC | UPCoM | Công ty Cổ phần Cẩm Hà | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 5.6 | 15.144 | 0.6302 | 5.0 | 9.0 | 21.3036 |  | 7.25 |
| 22 | CI5 | UPCoM | Công ty Cổ phần Đầu tư Xây dựng số 5 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 3.6 | 15.9 | 0.7736 | 5.0 | 9.0 | 42.7083 |  | 7.25 |
| 23 | CLG | UPCoM | Công ty Cổ phần Đầu tư và Phát triển Nhà đất Cotec | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 0.5 | 1.5 | 0.6667 | 5.0 | 9.0 | 25.0 |  | 7.25 |
| 24 | CTA | HOSE | Công ty Cổ phần Vinavico | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 1.4 | 5.628 | 0.7512 | 5.0 | 9.0 | 37.75 |  | 7.25 |
| 25 | CTX | UPCoM | Tổng Công ty Cổ phần Đầu tư Xây dựng và Thương mại Việt Nam | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 5.3 | 14.64 | 0.638 | 5.0 | 9.0 | 22.0283 |  | 7.25 |
| 81 | D11 | HNX | Công ty Cổ phần Địa ốc 11 | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 12.3 | 28.632 | 0.5704 | 5.0 | 9.0 | 16.5976 |  | 6.99 |
| 82 | FIR | HOSE | Công ty Cổ phần Địa ốc First Real | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 5.45 | 12.684 | 0.5703 | 5.0 | 9.0 | 16.5917 | 42.44 | 6.99 |
| 83 | BMN | UPCoM | Công ty Cổ phần 715 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 5.6 | 12.972 | 0.5683 | 5.0 | 9.0 | 16.4554 |  | 6.97 |
| 84 | CNT | UPCoM | Công ty Cổ phần Tập đoàn CNT | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 5.6 | 12.924 | 0.5667 | 5.0 | 9.0 | 16.3482 |  | 6.95 |
| 85 | UDC | UPCoM | Công ty Cổ phần Đầu tư Xây dựng UDCons | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 2.9 | 6.804 | 0.5738 | 5.8 | 8.4 | 16.8276 |  | 6.89 |
| 86 | VNI | UPCoM | Công ty Cổ phần Đầu tư Bất động sản Việt Nam | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 6.3 | 14.196 | 0.5562 | 5.05 | 9.0 | 15.6667 |  | 6.88 |
| 87 | ITC | HOSE | Công ty Cổ phần Đầu tư - Kinh doanh nhà | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 12.5 | 27.804 | 0.5504 | 5.0 | 9.0 | 15.304 | 62.96 | 6.81 |
| 88 | V15 | UPCoM | Công ty Cổ phần Xây dựng số 15 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 0.4 | 0.888 | 0.5495 | 5.0 | 9.0 | 15.25 |  | 6.8 |
| 89 | AGG | HOSE | Công ty Cổ phần Đầu tư và Phát triển Bất động sản An Gia | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 11.9 | 25.992 | 0.5422 | 5.0 | 9.0 | 14.8025 | 14.29 | 6.74 |
| 90 | EVG | HOSE | Công ty Cổ phần Tập đoàn Everland | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 6.01 | 13.152 | 0.543 | 5.0 | 9.0 | 14.8544 | 17.65 | 6.74 |
| 91 | CH5 | UPCoM | Công ty Cổ phần Xây dựng số 5 Hà Nội | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 11.8 | 25.488 | 0.537 | 5.0 | 9.0 | 14.5 |  | 6.69 |
| 92 | CMS | HNX | Công ty Cổ phần Tập đoàn CMH Việt Nam | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 6.4 | 13.764 | 0.535 | 5.0 | 9.0 | 14.3828 |  | 6.67 |
| 93 | INC | HNX | Công ty Cổ phần Tư vấn Đầu tư IDICO | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 13.0 | 27.924 | 0.5345 | 5.0 | 9.0 | 14.35 |  | 6.67 |
| 94 | NDX | HNX | Công ty Cổ phần Xây lắp Phát triển Nhà Đà Nẵng | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 6.7 | 14.412 | 0.5351 | 5.0 | 9.0 | 14.3881 |  | 6.67 |
| 95 | DC2 | HNX | Công ty Cổ phần Đầu tư Phát triển - Xây dựng (DIC) số 2 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 6.1 | 13.08 | 0.5336 | 5.0 | 9.0 | 14.3033 |  | 6.66 |
| 96 | NRC | HNX | Công ty Cổ phần Tập đoàn NRC | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 6.2 | 13.26 | 0.5324 | 5.0 | 9.0 | 14.2339 |  | 6.65 |
| 97 | YBC | UPCoM | Công ty Cổ phần Xi măng và Khoáng sản Yên Bái | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 7.2 | 14.796 | 0.5134 | 5.52 | 8.95 | 13.1875 |  | 6.65 |
| 98 | HDA | HNX | Công ty Cổ phần Hãng sơn Đông Á | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 6.8 | 14.472 | 0.5301 | 5.0 | 9.0 | 14.1029 |  | 6.63 |
| 99 | DX2 | UPCoM | Công ty Cổ phần Đầu tư và Xây dựng 319.2 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 5.8 | 12.252 | 0.5266 | 5.0 | 9.0 | 13.9052 |  | 6.6 |
| 100 | HVH | HOSE | Công ty Cổ phần Đầu tư và Công nghệ HVC | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 11.45 | 24.228 | 0.5274 | 5.0 | 9.0 | 13.9498 | 40.91 | 6.6 |
| 101 | LIX | HOSE | Công ty Cổ phần Bột Giặt LIX | Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng cá nhân / Hàng cá nhân | D | IncomePower | 29.0 | 60.0 | 0.5167 | 5.2 | 9.0 | 13.3621 | 35.87 | 6.59 |
| 102 | API | HNX | Công ty Cổ phần Đầu tư Châu Á - Thái Bình Dương | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 6.1 | 12.744 | 0.5213 | 5.0 | 9.0 | 13.6148 |  | 6.55 |
| 103 | HHV | HOSE | Công ty Cổ phần Đầu tư Hạ tầng Giao thông Đèo Cả | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 11.95 | 24.972 | 0.5215 | 5.0 | 9.0 | 13.6213 | 22.22 | 6.55 |
| 104 | HEV | HNX | Công ty Cổ phần Sách Đại học - Dạy nghề | Dịch vụ Tiêu dùng / Truyền thông / Truyền thông / Sách, ấn bản & sản phẩm văn hóa | UNKNOWN | Defensive | 5.9 | 11.2476 | 0.4754 | 6.0 | 9.0 | 11.3297 |  | 6.54 |
| 105 | DSH | UPCoM | Công ty Cổ phần Đông Sơn Holdings | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 15.6 | 32.172 | 0.5151 | 5.0 | 9.0 | 13.2788 |  | 6.5 |
| 106 | BTS | HNX | Công ty Cổ phần Xi măng VICEM Bút Sơn | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 5.2 | 10.668 | 0.5126 | 5.0 | 9.0 | 13.1442 |  | 6.47 |
| 107 | MST | HNX | Công ty Cổ phần Đầu tư MST | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 7.9 | 16.188 | 0.512 | 5.0 | 9.0 | 13.1139 |  | 6.47 |
| 108 | TNM | UPCoM | Công ty Cổ phần Xuất nhập khẩu và Xây dựng Công trình | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 4.1 | 10.128 | 0.5952 | 5.0 | 8.0 | 18.378 |  | 6.46 |
| 109 | CKG | HOSE | Công ty Cổ phần Tập đoàn CIC | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 7.35 | 14.892 | 0.5064 | 5.0 | 9.0 | 12.8265 | 17.14 | 6.42 |
| 110 | HUB | HOSE | Công ty Cổ phần Xây lắp Thừa Thiên Huế | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 12.85 | 25.8 | 0.5019 | 5.0 | 9.0 | 12.5973 | 11.32 | 6.38 |
| 111 | LDG | HOSE | Công ty Cổ phần Đầu tư LDG | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 3.01 | 6.036 | 0.5013 | 5.0 | 9.0 | 12.5664 | 15.69 | 6.37 |
| 112 | HD8 | UPCoM | Công ty Cổ phần Đầu tư Phát triển Nhà và Đô thị HUD8 | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 6.7 | 13.392 | 0.4997 | 5.0 | 9.0 | 12.4851 |  | 6.36 |
| 113 | TA3 | UPCoM | Công ty cổ phần Đầu tư và Xây lắp Thành An 386 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 7.9 | 15.744 | 0.4982 | 5.0 | 9.0 | 12.4114 |  | 6.35 |
| 114 | HCI | UPCoM | Công ty Cổ phần Đầu tư - Xây dựng Hà Nội | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 7.3 | 14.496 | 0.4964 | 5.0 | 9.0 | 12.3219 |  | 6.33 |
| 115 | ALV | UPCoM | Công ty Cổ phần Tập đoàn MCST | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 7.2 | 14.1 | 0.4894 | 5.0 | 9.0 | 11.9792 |  | 6.27 |
| 116 | GND | UPCoM | Công ty Cổ phần Gạch ngói Đồng Nai | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 23.5 | 45.948 | 0.4886 | 5.0 | 9.0 | 11.9404 |  | 6.26 |
| 117 | LMI | UPCoM | Công ty Cổ phần Đầu tư Xây dựng Lắp máy IDICO | Công nghiệp / Hàng & Dịch vụ Công nghiệp / Công nghiệp nặng / Máy công nghiệp | C | RealEstate | 9.8 | 19.104 | 0.487 | 5.0 | 9.0 | 11.8673 |  | 6.25 |
| 118 | HPM | UPCoM | Công ty Cổ phần Xây dựng Thương mại và Khoáng sản Hoàng Phúc | Nguyên vật liệu / Tài nguyên Cơ bản / Khai khoáng / Khai khoáng | C | RealEstate | 6.3 | 12.228 | 0.4848 | 5.0 | 9.0 | 11.7619 |  | 6.23 |
| 119 | NDN | HNX | Công ty Cổ phần Đầu tư Phát triển Nhà Đà Nẵng | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 10.6 | 20.592 | 0.4852 | 5.0 | 9.0 | 11.783 |  | 6.23 |
| 120 | AMS | UPCoM | Công ty Cổ phần Cơ khí Xây dựng AMECC | Công nghiệp / Hàng & Dịch vụ Công nghiệp / Tư vấn & Hỗ trợ Kinh doanh / Nhà cung cấp thiết bị | C | RealEstate | 9.1 | 17.592 | 0.4827 | 5.0 | 9.0 | 11.6648 |  | 6.21 |
| 121 | DC4 | HOSE | Công ty Cổ phần Dicera Holdings | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 8.4 | 16.248 | 0.483 | 5.0 | 9.0 | 11.6786 | 13.89 | 6.21 |
| 122 | BTD | UPCoM | Công ty Cổ phần Bê tông ly tâm Thủ Đức | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 17.9 | 34.548 | 0.4819 | 5.0 | 9.0 | 11.6257 |  | 6.2 |
| 123 | VE3 | HNX | Công ty Cổ phần Xây dựng điện VNECO 3 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | B | Defensive | 6.8 | 16.5083 | 0.5881 | 5.73 | 7.35 | 17.8461 |  | 6.2 |
| 124 | C4G | UPCoM | Công ty Cổ phần Tập Đoàn Cienco4 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 7.0 | 13.488 | 0.481 | 5.0 | 9.0 | 11.5857 |  | 6.19 |
| 125 | HMR | HNX | Công ty Cổ phần Đá Hoàng Mai | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 9.0 | 17.316 | 0.4802 | 5.0 | 9.0 | 11.55 |  | 6.19 |
| 126 | KSB | HOSE | Công ty Cổ phần Khoáng sản và Xây dựng Bình Dương | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 15.4 | 29.4 | 0.4762 | 5.0 | 9.0 | 11.3636 | 31.58 | 6.15 |
| 127 | VMC | HNX | Công ty Cổ phần VIMECO | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 4.2 | 14.496 | 0.7103 | 6.5 | 6.73 | 30.6429 |  | 6.15 |
| 128 | ILA | UPCoM | Công ty Cổ phần ILA | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 5.6 | 10.572 | 0.4703 | 5.0 | 9.0 | 11.0982 |  | 6.1 |
| 129 | CRE | HOSE | Công ty Cổ phần Bất động sản Thế Kỷ | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 7.9 | 14.772 | 0.4652 | 5.0 | 9.0 | 10.8734 | 57.61 | 6.05 |
| 130 | BDT | UPCoM | Công ty Cổ phần Xây lắp và Vật liệu xây dựng Đồng Tháp | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 9.0 | 16.764 | 0.4631 | 5.0 | 9.0 | 10.7833 |  | 6.03 |
| 131 | HU4 | UPCoM | Công ty Cổ phần Đầu tư và Xây dựng HUD4 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 9.5 | 17.7 | 0.4633 | 5.0 | 9.0 | 10.7895 |  | 6.03 |
| 132 | ITS | UPCoM | Công ty Cổ phần Đầu tư, Thương mại và Dịch vụ - Vinacomin | Công nghiệp / Hàng & Dịch vụ Công nghiệp / Công nghiệp nặng / Máy công nghiệp | UNKNOWN | Defensive | 3.8 | 6.9907 | 0.4564 | 5.05 | 9.0 | 10.4957 |  | 5.99 |
| 133 | C32 | HOSE | Công ty Cổ phần Đầu tư và Xây dựng 3-2 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 12.6 | 23.028 | 0.4528 | 5.0 | 9.0 | 10.3452 | 35.34 | 5.94 |
| 134 | NVL | HOSE | Công ty Cổ phần Tập đoàn Đầu tư Địa ốc No Va | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 15.15 | 27.6 | 0.4511 | 5.0 | 9.0 | 10.2723 | 35.45 | 5.93 |
| 135 | THT | HNX | Công ty Cổ phần Than Hà Tu - Vinacomin | Nguyên vật liệu / Tài nguyên Cơ bản / Khai khoáng / Khai thác Than | C | Cyclical | 9.0 | 16.4 | 0.4512 | 5.0 | 9.0 | 10.2778 |  | 5.93 |
| 136 | CT6 | UPCoM | Công ty Cổ phần Công trình 6 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 7.2 | 12.972 | 0.445 | 5.0 | 9.0 | 10.0208 |  | 5.87 |
| 137 | V21 | HNX | Công ty Cổ phần Vinaconex 21 | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 5.9 | 12.156 | 0.5146 | 6.26 | 7.48 | 13.2542 |  | 5.85 |
| 138 | GMH | HOSE | Công ty Cổ phần Minh Hưng Quảng Trị | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 7.35 | 13.14 | 0.4406 | 5.0 | 9.0 | 9.8469 | 38.76 | 5.83 |
| 139 | DQC | HOSE | Công ty Cổ phần Tập đoàn Điện Quang | Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng gia dụng / Thiết bị gia dụng | B | Defensive | 10.6 | 18.7528 | 0.4347 | 5.04 | 9.0 | 9.6142 | 36.59 | 5.8 |
| 140 | ICI | UPCoM | Công ty Cổ phần Đầu tư và Xây dựng Công nghiệp | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 8.5 | 15.0 | 0.4333 | 5.0 | 9.0 | 9.5588 |  | 5.77 |
| 141 | BBH | UPCoM | Công ty Cổ phần Bao bì Hoàng Thạch | Công nghiệp / Hàng & Dịch vụ Công nghiệp / Hàng công nghiệp / Containers & Đóng gói | UNKNOWN | Defensive | 10.4 | 16.9911 | 0.3879 | 6.0 | 9.0 | 7.922 |  | 5.76 |
| 142 | AAV | HNX | Công ty Cổ phần AAV Group | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 7.0 | 12.288 | 0.4303 | 5.0 | 9.0 | 9.4429 |  | 5.74 |
| 143 | BCE | HOSE | Công ty Cổ phần Xây dựng và Giao thông Bình Dương | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 8.99 | 15.564 | 0.4224 | 5.0 | 9.0 | 9.1407 | 13.46 | 5.67 |
| 144 | TNW | UPCoM | Công ty Cổ phần Nước sạch Thái Nguyên | Tiện ích Cộng đồng / Điện, nước & xăng dầu khí đốt / Nước & Khí đốt / Nước | A | Defensive | 13.0 | 21.0812 | 0.3833 | 5.87 | 9.0 | 7.7704 |  | 5.67 |
| 145 | C47 | HOSE | Công ty Cổ phần Xây dựng 47 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 9.32 | 15.996 | 0.4174 | 5.0 | 9.0 | 8.9539 | 52.14 | 5.63 |
| 146 | LCG | HOSE | Công ty Cổ phần Lizen | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 9.19 | 15.78 | 0.4176 | 5.0 | 9.0 | 8.9635 | 6.98 | 5.63 |
| 147 | LHG | HOSE | Công ty Cổ phần Long Hậu | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 27.3 | 46.764 | 0.4162 | 5.0 | 9.0 | 8.9121 | 10.71 | 5.62 |
| 148 | HMS | UPCoM | Công ty Cổ phần Xây dựng Bảo tàng Hồ Chí Minh | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 33.9 | 58.008 | 0.4156 | 5.0 | 9.0 | 8.8894 |  | 5.61 |
| 149 | TS3 | UPCoM | Công ty Cổ phần Trường Sơn 532 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 5.7 | 12.492 | 0.5437 | 6.72 | 6.55 | 14.8947 |  | 5.6 |
| 150 | SRB | UPCoM | Công ty Cổ phần Tập đoàn Sara | Công nghệ Thông tin / Công nghệ Thông tin / Phần mềm & Dịch vụ Máy tính / Phần mềm | A | Defensive | 1.8 | 3.022 | 0.4044 | 5.2 | 9.0 | 8.4861 |  | 5.59 |
| 151 | DXS | HOSE | Công ty Cổ phần Dịch vụ Bất động sản Đất Xanh | Tài chính / Bất động sản / Bất động sản / Tư Vấn, Định giá, Môi giới Bất động sản | C | RealEstate | 8.06 | 13.656 | 0.4098 | 5.0 | 9.0 | 8.6787 | 57.64 | 5.56 |
| 152 | VW3 | UPCoM | Công ty Cổ phần VIWASEEN3 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 9.3 | 26.868 | 0.6539 | 6.02 | 6.18 | 23.6129 |  | 5.54 |
| 153 | CCS | UPCoM | Công ty Cổ phần Chíp Sáng | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 7.6 | 12.696 | 0.4014 | 5.0 | 9.0 | 8.3816 |  | 5.48 |
| 154 | CC4 | UPCoM | Công ty Cổ phần Đầu tư và Xây dựng số 4 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 8.3 | 13.8 | 0.3986 | 5.0 | 9.0 | 8.2831 |  | 5.46 |
| 155 | DTD | HNX | Công ty Cổ phần Đầu tư Phát triển Thành Đạt | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 14.4 | 23.904 | 0.3976 | 5.0 | 9.0 | 8.25 |  | 5.45 |
| 156 | TOW | UPCoM | Công ty Cổ phần Cấp nước Trà Nóc - Ô Môn | Tiện ích Cộng đồng / Điện, nước & xăng dầu khí đốt / Nước & Khí đốt / Nước | A | Defensive | 33.6 | 51.0949 | 0.3424 | 6.2 | 9.0 | 6.5085 |  | 5.44 |
| 157 | DDB | UPCoM | Công ty Cổ Phần Thương Mại Và Xây Dựng Đông Dương | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 9.2 | 15.228 | 0.3958 | 5.0 | 9.0 | 8.1902 |  | 5.43 |
| 158 | XMD | UPCoM | Công ty Cổ phần Xuân Mai - Đạo Tú | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 5.9 | 13.98 | 0.578 | 6.33 | 6.07 | 17.1186 |  | 5.39 |
| 159 | TBX | HNX | Công ty Cổ phần Xi măng Thái Bình | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 10.0 | 16.344 | 0.3882 | 5.0 | 9.0 | 7.93 |  | 5.37 |
| 160 | TTL | HNX | Tổng Công ty Thăng Long - Công ty Cổ phần | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 8.4 | 17.004 | 0.506 | 6.67 | 6.66 | 12.8036 |  | 5.33 |
| 161 | ASM | HOSE | Công ty Cổ phần Tập đoàn Sao Mai | Hàng Tiêu dùng / Thực phẩm và đồ uống / Sản xuất thực phẩm / Nuôi trồng nông & hải sản | A | Defensive | 5.91 | 9.2598 | 0.3618 | 5.47 | 9.0 | 7.085 | 30.23 | 5.32 |
| 162 | CQT | UPCoM | Công ty Cổ phần Xi măng Quán Triều VVMI | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 7.7 | 12.468 | 0.3824 | 5.0 | 9.0 | 7.7403 |  | 5.32 |
| 163 | CEG | UPCoM | Công ty Cổ phần Tập đoàn Xây dựng và Thiết bị Công nghiệp | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 13.2 | 21.144 | 0.3757 | 5.0 | 9.0 | 7.5227 |  | 5.26 |
| 164 | TTB | UPCoM | Công ty Cổ phần TTBGROUP | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 1.8 | 12.324 | 0.8539 | 5.38 | 6.14 | 73.0833 |  | 5.26 |
| 165 | DND | UPCoM | Công ty Cổ phần Đầu tư Xây dựng và Vật liệu Đồng Nai | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | C | RealEstate | 7.9 | 12.636 | 0.3748 | 5.0 | 9.0 | 7.4937 |  | 5.25 |
| 166 | CTI | HOSE | Công ty Cổ phần Đầu tư Phát triển Cường Thuận IDICO | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 20.45 | 32.592 | 0.3725 | 5.0 | 9.0 | 7.4218 | 29.82 | 5.23 |
| 167 | IJC | HOSE | Công ty Cổ phần Phát triển Hạ tầng Kỹ thuật | Tài chính / Bất động sản / Bất động sản / Bất động sản | C | RealEstate | 9.81 | 15.564 | 0.3697 | 5.0 | 9.0 | 7.3318 | 28.89 | 5.2 |
| 168 | MDF | UPCoM | Công ty Cổ phần Gỗ MDF VRG - Quảng Trị | Nguyên vật liệu / Tài nguyên Cơ bản / Lâm nghiệp và Giấy / Lâm sản và Chế biến gỗ | UNKNOWN | Defensive | 4.5 | 6.5425 | 0.3122 | 5.96 | 9.0 | 5.6736 |  | 5.08 |
| 169 | BIG | UPCoM | Công ty Cổ phần Đầu tư BIG Group Holdings | Hàng Tiêu dùng / Thực phẩm và đồ uống / Sản xuất thực phẩm / Nuôi trồng nông & hải sản | A | Defensive | 6.4 | 9.1318 | 0.2992 | 6.2 | 9.0 | 5.3355 |  | 5.06 |
| 170 | TDI | UPCoM | Công ty Cổ phần Tập đoàn TDI | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 7.2 | 14.364 | 0.4987 | 6.85 | 6.3 | 12.4375 |  | 5.06 |
| 171 | CIG | HOSE | Công ty Cổ phần COMA 18 | Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | C | RealEstate | 5.93 | 9.132 | 0.3506 | 5.0 | 9.0 | 6.7496 | 42.86 | 5.03 |

## Filter Reasons

| reason_code | count |
| --- | --- |
| L4_HEALTH | 1145 |
| L6_VALUATION | 334 |
| LOW_COMPOSITE | 64 |
| NOT_TOP25 | 55 |
| L5_QUALITY | 24 |
| L7_RSI | 5 |

## Layer Failed Counts

| layer_failed | count |
| --- | --- |
| L4 | 1145 |
| L6 | 334 |
| RANK | 119 |
| L5 | 24 |
| L7 | 5 |

## Sector Breakdown

| sector | total | shortlist_watchlist | pass_rate |
| --- | --- | --- | --- |
| Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Xây dựng | 237 | 49 | 20.7% |
| Tài chính / Bất động sản / Bất động sản / Bất động sản | 128 | 25 | 19.5% |
| Công nghiệp / Xây dựng và Vật liệu / Xây dựng và Vật liệu / Vật liệu xây dựng & Nội thất | 121 | 22 | 18.2% |
| Tiện ích Cộng đồng / Điện, nước & xăng dầu khí đốt / Nước & Khí đốt / Nước | 68 | 2 | 2.9% |
| Hàng Tiêu dùng / Thực phẩm và đồ uống / Sản xuất thực phẩm / Nuôi trồng nông & hải sản | 61 | 2 | 3.3% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Vận tải / Kho bãi, hậu cần và bảo dưỡng | 60 | 0 | 0.0% |
| Hàng Tiêu dùng / Thực phẩm và đồ uống / Sản xuất thực phẩm / Thực phẩm | 57 | 0 | 0.0% |
| Tiện ích Cộng đồng / Điện, nước & xăng dầu khí đốt / Sản xuất & Phân phối Điện / Sản xuất & Phân phối Điện | 54 | 1 | 1.9% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng cá nhân / Hàng May mặc | 51 | 0 | 0.0% |
| Dược phẩm và Y tế / Y tế / Dược phẩm / Dược phẩm | 50 | 1 | 2.0% |
| Nguyên vật liệu / Tài nguyên Cơ bản / Kim loại / Thép và sản phẩm thép | 45 | 0 | 0.0% |
| Tài chính / Dịch vụ tài chính / Dịch vụ tài chính / Môi giới chứng khoán | 41 | 0 | 0.0% |
| Nguyên vật liệu / Hóa chất / Hóa chất / Sản phẩm hóa dầu, Nông dược & Hóa chất khác | 38 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Tư vấn & Hỗ trợ Kinh doanh / Chất thải & Môi trường | 38 | 0 | 0.0% |
| Nguyên vật liệu / Hóa chất / Hóa chất / Nhựa, cao su & sợi | 37 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Truyền thông / Truyền thông / Sách, ấn bản & sản phẩm văn hóa | 34 | 1 | 2.9% |
| Tiện ích Cộng đồng / Điện, nước & xăng dầu khí đốt / Nước & Khí đốt / Phân phối xăng dầu & khí đốt | 34 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Công nghiệp nặng / Máy công nghiệp | 33 | 2 | 6.1% |
| Nguyên vật liệu / Tài nguyên Cơ bản / Khai khoáng / Khai khoáng | 31 | 1 | 3.2% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Hàng công nghiệp / Containers & Đóng gói | 30 | 1 | 3.3% |
| Dịch vụ Tiêu dùng / Du lịch và Giải trí / Du lịch & Giải trí / Vận tải hành khách & Du lịch | 29 | 0 | 0.0% |
| Ngân hàng / Ngân hàng / Ngân hàng / Ngân hàng | 27 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Vận tải / Vận tải Thủy | 27 | 0 | 0.0% |
| Hàng Tiêu dùng / Thực phẩm và đồ uống / Bia và đồ uống / Sản xuất bia | 26 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Vận tải / Dịch vụ vận tải | 25 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Tư vấn & Hỗ trợ Kinh doanh / Tư vấn & Hỗ trợ KD | 18 | 0 | 0.0% |
| Hàng Tiêu dùng / Thực phẩm và đồ uống / Bia và đồ uống / Đồ uống & giải khát | 18 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Điện tử & Thiết bị điện / Thiết bị điện | 16 | 0 | 0.0% |
| Nguyên vật liệu / Tài nguyên Cơ bản / Lâm nghiệp và Giấy / Lâm sản và Chế biến gỗ | 14 | 1 | 7.1% |
| Nguyên vật liệu / Tài nguyên Cơ bản / Khai khoáng / Khai thác Than | 13 | 1 | 7.7% |
| Dịch vụ Tiêu dùng / Bán lẻ / Bán lẻ / Bán lẻ phức hợp | 13 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Điện tử & Thiết bị điện / Hàng điện & điện tử | 13 | 0 | 0.0% |
| Hàng Tiêu dùng / Ô tô và phụ tùng / Ô tô và phụ tùng / Sản xuất ô tô | 13 | 0 | 0.0% |
| Công nghệ Thông tin / Công nghệ Thông tin / Thiết bị và Phần cứng / Thiết bị viễn thông | 11 | 0 | 0.0% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng cá nhân / Hàng cá nhân | 10 | 2 | 20.0% |
| Tài chính / Bảo hiểm / Bảo hiểm phi nhân thọ / Bảo hiểm phi nhân thọ | 10 | 0 | 0.0% |
| Công nghệ Thông tin / Công nghệ Thông tin / Phần mềm & Dịch vụ Máy tính / Phần mềm | 9 | 1 | 11.1% |
| Dịch vụ Tiêu dùng / Bán lẻ / Bán lẻ / Phân phối hàng chuyên dụng | 9 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Du lịch và Giải trí / Du lịch & Giải trí / Khách sạn | 9 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Du lịch và Giải trí / Du lịch & Giải trí / Dịch vụ giải trí | 9 | 0 | 0.0% |
| Dầu khí / Dầu khí / Thiết bị, Dịch vụ và Phân phối Dầu khí / Thiết bị và Dịch vụ Dầu khí | 9 | 0 | 0.0% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng gia dụng / Thiết bị gia dụng | 8 | 1 | 12.5% |
| Tài chính / Bất động sản / Bất động sản / Tư Vấn, Định giá, Môi giới Bất động sản | 8 | 1 | 12.5% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Tư vấn & Hỗ trợ Kinh doanh / Đào tạo & Việc làm | 8 | 0 | 0.0% |
| Nguyên vật liệu / Tài nguyên Cơ bản / Lâm nghiệp và Giấy / Sản xuất giấy | 7 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Tư vấn & Hỗ trợ Kinh doanh / Nhà cung cấp thiết bị | 6 | 1 | 16.7% |
| Dược phẩm và Y tế / Y tế / Thiết bị và Dịch vụ Y tế / Thiết bị y tế | 6 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Vận tải / Đường sắt | 6 | 0 | 0.0% |
| Tài chính / Dịch vụ tài chính / Dịch vụ tài chính / Tài chính đặc biệt | 5 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Truyền thông / Truyền thông / Giải trí & Truyền thông | 5 | 0 | 0.0% |
| Viễn thông / Viễn thông / Viễn thông cố định / Viễn thông cố định | 5 | 0 | 0.0% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng cá nhân / Giầy dép | 4 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Bán lẻ / Phân phối thực phẩm & dược phẩm / Phân phối thực phẩm | 4 | 0 | 0.0% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Thuốc lá / Thuốc lá | 4 | 0 | 0.0% |
| Hàng Tiêu dùng / Ô tô và phụ tùng / Ô tô và phụ tùng / Lốp xe | 4 | 0 | 0.0% |
| Công nghiệp / Dịch vụ thương mại và chuyên nghiệp / Dịch vụ và thiết bị thương mại | 4 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Công nghiệp nặng / Xe tải & Đóng tàu | 4 | 0 | 0.0% |
| Hàng Tiêu dùng / Thực phẩm và đồ uống / Bia và đồ uống / Vang & Rượu mạnh | 4 | 0 | 0.0% |
| Công nghệ Thông tin / Công nghệ Thông tin / Thiết bị và Phần cứng / Phần cứng | 4 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Hàng công nghiệp / Công nghiệp phức hợp | 4 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Truyền thông / Truyền thông / Dịch vụ truyền thông | 3 | 1 | 33.3% |
| Viễn thông / Viễn thông / Viễn thông di động / Viễn thông di động | 3 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Du lịch và Giải trí / Du lịch & Giải trí / Nhà hàng và quán bar | 3 | 0 | 0.0% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng hóa giải trí / Điện tử tiêu dùng | 3 | 0 | 0.0% |
| Dầu khí / Dầu khí / Sản xuất Dầu khí / Sản xuất và Khai thác dầu khí | 3 | 0 | 0.0% |
| Tiện ích Cộng đồng / Điện, nước & xăng dầu khí đốt / Nước & Khí đốt / Tiện ích khác | 3 | 0 | 0.0% |
| Nguyên vật liệu / Tài nguyên Cơ bản / Kim loại / Kim Loại màu | 3 | 0 | 0.0% |
| Công nghệ Thông tin / Công nghệ Thông tin / Phần mềm & Dịch vụ Máy tính / Dịch vụ Máy tính | 3 | 0 | 0.0% |
| Dược phẩm và Y tế / Y tế / Thiết bị và Dịch vụ Y tế / Dụng cụ y tế | 3 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Du lịch và Giải trí / Du lịch & Giải trí / Hàng không | 3 | 0 | 0.0% |
| Dịch vụ Tiêu dùng / Bán lẻ / Bán lẻ / Dịch vụ tiêu dùng chuyên ngành | 2 | 0 | 0.0% |
| Công nghiệp / Hàng hóa công nghiệp / Kỹ thuật xây dựng | 2 | 0 | 0.0% |
| Tài chính / Dịch vụ tài chính / Dịch vụ tài chính / Quản lý tài sản | 2 | 0 | 0.0% |
| Công nghiệp / Hàng & Dịch vụ Công nghiệp / Vận tải / Chuyển phát nhanh | 2 | 0 | 0.0% |
| Tài chính / Dịch vụ tài chính / Dịch vụ tài chính / Tài chính cá nhân | 2 | 0 | 0.0% |
| Công nghiệp / Vận tải / Vận tải mặt đất | 2 | 0 | 0.0% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng gia dụng / Đồ gia dụng lâu bền | 2 | 0 | 0.0% |
| Tiêu dùng thiết yếu / Thực phẩm, đồ uống và thuốc lá / Thực phẩm | 2 | 0 | 0.0% |
| Nguyên vật liệu / Tài nguyên Cơ bản / Kim loại / Nhôm | 2 | 0 | 0.0% |
| Tài chính / Bảo hiểm / Bảo hiểm phi nhân thọ / Tái bảo hiểm | 2 | 0 | 0.0% |
| Năng lượng / Năng lượng / Dầu khí | 2 | 0 | 0.0% |
| Dược phẩm và Y tế / Y tế / Thiết bị và Dịch vụ Y tế / Chăm sóc y tế | 2 | 0 | 0.0% |
| Dược phẩm và Y tế / Y tế / Dược phẩm / Công nghệ sinh học | 1 | 0 | 0.0% |
| Tiện ích / Tiện ích / Nước | 1 | 0 | 0.0% |
| Tài chính / Bảo hiểm / Bảo hiểm nhân thọ / Bảo hiểm nhân thọ | 1 | 0 | 0.0% |
| Nguyên vật liệu / Nguyên vật liệu / Hóa chất | 1 | 0 | 0.0% |
| Hàng Tiêu dùng / Ô tô và phụ tùng / Ô tô và phụ tùng / Phụ tùng ô tô | 1 | 0 | 0.0% |
| Nguyên vật liệu / Tài nguyên Cơ bản / Khai khoáng / Khai thác vàng | 1 | 0 | 0.0% |
| Công nghiệp / Dịch vụ thương mại và chuyên nghiệp / Dịch vụ chuyên nghiệp | 1 | 0 | 0.0% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng hóa giải trí / Đồ chơi | 1 | 0 | 0.0% |
| Công nghệ Thông tin / Công nghệ Thông tin / Phần mềm & Dịch vụ Máy tính / Internet | 1 | 0 | 0.0% |
| Công nghệ Thông tin / Công nghệ Thông tin / Thiết bị và Phần cứng / Thiết bị văn phòng | 1 | 0 | 0.0% |
| Tiêu dùng không thiết yếu / Thương mại hàng không thiết yếu / Nhà phân phối | 1 | 0 | 0.0% |
| Hàng Tiêu dùng / Hàng cá nhân & Gia dụng / Hàng gia dụng / Đồ gia dụng một lần | 1 | 0 | 0.0% |
| Tài chính / Dịch vụ tài chính / Quỹ đầu tư / Quỹ đầu tư | 1 | 0 | 0.0% |

## File Index

- `shortlist.md`: full shortlist table
- `watchlist.md`: full watchlist table
- `filtered.md`: full filtered table with reason/layer
- `run.md`: full run log wrapped as Markdown
