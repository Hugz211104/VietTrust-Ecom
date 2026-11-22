# 🛡️ VietTrust-Ecom: Hệ thống Thu thập Dữ liệu, Phát hiện Đánh giá Ảo (Spam/Seeding) và Phân tích Cảm xúc theo Khía cạnh (ABSA) nhằm Xếp hạng & Đề xuất Sản phẩm Uy tín trên Sàn TMĐT Việt Nam

> **Quy mô:** Đồ án Tốt nghiệp Đại học (Ngành Công nghệ Thông tin / Khoa học Dữ liệu / Trí tuệ Nhân tạo / Kỹ thuật Phần mềm)

---

## 📌 1. Tổng quan Đề tài (Project Overview)

Trên các sàn Thương mại điện tử (TMĐT) tại Việt Nam như **Tiki, Shopee, Lazada**, điểm đánh giá trung bình (Star Rating) thường bị sai lệch nghiêm trọng bởi hai hiện tượng:
1. **Đánh giá ảo / Seeding (Fake Positive Reviews):** Các chiến dịch "buff đơn", thuê người viết bình luận khen ngợi quá đà theo văn mẫu hoặc dùng tài khoản ảo đánh giá 5 sao dồn dập nhằm đẩy thứ hạng sản phẩm.
2. **Bình luận rác nhận xu (Reward-seeking Spam):** Người dùng viết bình luận vô nghĩa, sao chép lời bài hát, thơ, công thức nấu ăn hoặc lặp ký tự (*"Hình ảnh chỉ mang tính chất nhận xu..."*) chỉ để đủ 50 ký tự và nhận điểm thưởng của sàn, kèm theo chấm 5 sao mặc định.
3. **Bất cập của điểm sao tổng hợp:** Một sản phẩm có chất lượng rất tốt nhưng giao hàng chậm vẫn có thể bị chấm 1-2 sao, hoặc sản phẩm kém chất lượng nhưng được đóng gói đẹp và tặng quà nhỏ lại được chấm 5 sao.

Hệ thống **VietTrust-Ecom** giải quyết triệt để bài toán trên thông qua quy trình khép kín **4 giai đoạn**:

```
[Thu thập Dữ liệu Đa sàn: Tiki Live API / Shopee / Lazada]
                         │
                         ▼
[Tiền xử lý Tiếng Việt: Chuẩn hóa Unicode, Teencode, Tách mệnh đề tương phản]
                         │
          ┌──────────────┴──────────────┐
          ▼                             ▼
[Phân hệ 1: Phát hiện Spam/Seeding]   [Phân hệ 2: Phân tích Cảm xúc Khía cạnh (ABSA)]
 • Phân loại 4 nhãn:                   • 6 Khía cạnh TMĐT Việt Nam:
   - AUTHENTIC (Đánh giá thật)           1. Chất lượng (QUALITY)
   - SEEDING (Tâng bốc / Buff đơn)       2. Giá cả (PRICE)
   - SPAM_REWARD (Rác nhận xu)           3. Đóng gói (PACKAGING)
   - UNVERIFIED_ATTACK (Công kích ảo)    4. Giao hàng (SHIPPING)
 • Kết hợp Ngữ nghĩa (PhoBERT/TF-IDF)    5. Dịch vụ & Bảo hành (SERVICE)
   + 22 Đặc trưng Hành vi & Ngôn ngữ     6. Độ chính hãng (AUTHENTICITY)
 • Giải thích AI (Explainable AI - XAI)
          └──────────────┬──────────────┘
                         ▼
[Phân hệ 3: Tính điểm Tín nhiệm (Bayesian Trust Score) & Đề xuất Cá nhân hóa]
```

---

## 🏗️ 2. Kiến trúc Thư mục Dự án (`d:\CD2`)

```text
d:\CD2\
├── README.md                         # Tài liệu tổng quan & Hướng dẫn cài đặt, chạy hệ thống
├── requirements.txt                  # Danh sách thư viện Python cần thiết
├── run.py                            # Script khởi chạy nhanh toàn bộ hệ thống (Database + AI Model + Web Server)
├── docs\
│   ├── THESIS_REPORT_OUTLINE.md      # Đề cương chi tiết Báo cáo Đồ án Tốt nghiệp (5 Chương chuẩn học thuật)
│   └── MATHEMATICAL_FORMULATION.md   # Cơ sở toán học: Mô hình Hybrid Spam, ABSA và Công thức Bayesian Trust Ranking
├── data\
│   ├── seed_ecommerce_dataset.py     # Bộ tạo dữ liệu huấn luyện & dữ liệu sản phẩm thực tế đa sàn (Tiki/Shopee/Lazada)
│   ├── viettrust_ecom.db             # Cơ sở dữ liệu SQLite lưu trữ Sản phẩm, Đánh giá, Kết quả AI
│   └── models\                       # Thư mục lưu trọng số mô hình đã huấn luyện (.pkl / .pt)
├── backend\
│   ├── __init__.py
│   ├── database.py                   # Quản lý kết nối SQLite & Schema dữ liệu
│   ├── main.py                       # FastAPI Server cung cấp RESTful API & phục vụ giao diện Web Dashboard
│   ├── crawler\
│   │   ├── __init__.py
│   │   └── ecommerce_crawler.py      # Crawler thu thập dữ liệu thật từ Tiki Public API + Parser Shopee/Lazada
│   ├── nlp\
│   │   ├── __init__.py
│   │   ├── vietnamese_preprocessor.py# Chuẩn hóa tiếng Việt, từ điển Teencode TMĐT, tách mệnh đề tương phản
│   │   ├── spam_seeding_detector.py  # Mô hình Hybrid phát hiện Spam/Seeding (22 đặc trưng + ML + XAI)
│   │   ├── absa_analyzer.py          # Mô hình Phân tích cảm xúc theo 6 khía cạnh (Vietnamese ABSA)
│   │   └── phobert_trainer.py        # Mã nguồn huấn luyện chuyên sâu với PhoBERT (`vinai/phobert-base-v2`) trên PyTorch
│   └── ranking\
│       ├── __init__.py
│       └── trust_recommender.py      # Thuật toán Bayesian Trust Score & Đề xuất sản phẩm theo trọng số khía cạnh
├── frontend\
│   ├── index.html                    # Giao diện Web Dashboard hiện đại (5 phân hệ trực quan)
│   ├── styles.css                    # Thiết kế giao diện chuẩn Enterprise Dashboard
│   └── app.js                        # Logic tương tác API, biểu đồ Radar ABSA, Live Crawler & AI Sandbox
└── tests\
    └── test_pipeline.py              # Bộ kiểm thử tự động toàn bộ Pipeline (Preprocessor, Spam, ABSA, Ranking, API)
```

---

## 🚀 3. Hướng dẫn Cài đặt & Khởi chạy Nhanh

### Bước 1: Cài đặt thư viện
```powershell
cd d:\CD2
pip install -r requirements.txt
```

### Bước 2: Khởi chạy hệ thống (Tự động khởi tạo CSDL, Huấn luyện mô hình AI và mở Web Server)
```powershell
python run.py
```

Sau khi khởi chạy, truy cập giao diện Web Dashboard tại:
- **Giao diện Hệ thống (Web Dashboard):** `http://localhost:8000`
- **Tài liệu API tự động (Swagger UI):** `http://localhost:8000/docs`

### Bước 3: Chạy kiểm thử tự động (Unit & Integration Tests)
```powershell
python tests/test_pipeline.py
```
