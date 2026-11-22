# 🎓 ĐỀ CƯƠNG CHI TIẾT ĐỒ ÁN TỐT NGHIỆP ĐẠI HỌC

**Tên đề tài:** Xây dựng hệ thống thu thập dữ liệu, phát hiện đánh giá ảo (Spam/Seeding) và phân tích cảm xúc theo khía cạnh (ABSA) nhằm xếp hạng & đề xuất sản phẩm uy tín trên sàn Thương mại điện tử Việt Nam

---

## CHƯƠNG 1: TỔNG QUAN VỀ ĐỀ TÀI VÀ BÀI TOÁN NGHIÊN CỨU

### 1.1. Đặt vấn đề và Tính cấp thiết của đề tài
- Sự bùng nổ của Thương mại điện tử (TMĐT) tại Việt Nam (Shopee, Tiki, Lazada) và vai trò quyết định của đánh giá người dùng (Customer Reviews - eWOM) đối với hành vi mua hàng.
- **Thách thức 1 - Vấn nạn Đánh giá ảo (Seeding / Fake Reviews):** Các gian hàng thuê dịch vụ "buff đơn", sử dụng đội ngũ seeding hoặc bot để đăng tải hàng loạt bình luận khen ngợi 5 sao theo văn mẫu nhằm thao túng thuật toán xếp hạng.
- **Thách thức 2 - Bình luận rác kiếm xu (Reward-seeking Spam):** Đặc thù của TMĐT Việt Nam là cơ chế thưởng Xu khi bình luận đủ 50 ký tự kèm ảnh/video, dẫn đến hàng triệu bình luận copy-paste vô nghĩa (*"Hình ảnh chỉ mang tính chất nhận xu..."*, chép lời bài hát, thơ) nhưng vẫn chấm 5 sao, làm nhiễu loạn điểm trung bình.
- **Thách thức 3 - Hạn chế của Điểm sao trung bình (Overall Star Rating):** Điểm sao đơn lẻ không phản ánh được chất lượng từng khía cạnh (VD: Sản phẩm chính hãng, chất lượng tốt nhưng đơn vị vận chuyển giao chậm vẫn bị đánh giá 1 sao; hoặc ngược lại).

### 1.2. Mục tiêu nghiên cứu
1. **Mục tiêu khoa học / học thuật:**
   - Xây dựng quy trình tiền xử lý ngôn ngữ tự nhiên tiếng Việt chuyên biệt cho miền dữ liệu bình luận TMĐT (chuẩn hóa Teencode, viết tắt, emoji, tách mệnh đề tương phản).
   - Đề xuất kiến trúc lai (**Hybrid Architecture**) kết hợp biểu diễn ngữ nghĩa sâu (PhoBERT / N-gram TF-IDF) với **22 đặc trưng hành vi và ngôn ngữ học (Behavioral & Linguistic Features)** để phân loại 4 nhóm bình luận: `AUTHENTIC`, `SEEDING`, `SPAM_REWARD`, `UNVERIFIED_ATTACK`.
   - Xây dựng mô hình Phân tích cảm xúc theo khía cạnh (**Vietnamese Aspect-Based Sentiment Analysis - ABSA**) trên 6 khía cạnh cốt lõi: *Chất lượng (Quality), Giá cả (Price), Đóng gói (Packaging), Giao hàng (Shipping), Dịch vụ & Bảo hành (Service), Độ chính hãng (Authenticity)*.
   - Đề xuất công thức toán học **Bayesian Trust-Adjusted Product Ranking** và thuật toán đề xuất cá nhân hóa theo trọng số khía cạnh.
2. **Mục tiêu thực tiễn / ứng dụng:**
   - Xây dựng hệ thống Web Application Full-stack hoàn chỉnh (**VietTrust-Ecom**) cho phép thu thập dữ liệu thật từ Tiki API, phân tích đa sàn (Tiki, Shopee, Lazada), giải thích lý do phát hiện đánh giá ảo (Explainable AI) và gợi ý sản phẩm theo nhu cầu người mua.

### 1.3. Đối tượng và Phạm vi nghiên cứu
- **Đối tượng:** Dữ liệu sản phẩm và đánh giá người dùng tiếng Việt trên các sàn TMĐT (Tiki, Shopee, Lazada).
- **Phạm vi ngành hàng thực nghiệm:** Thiết bị Điện tử - Công nghệ (Điện thoại, Tai nghe, Phụ kiện, Laptop), Mỹ phẩm & Gia dụng.

---

## CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ CÁC NGHIÊN CỨU LIÊN QUAN

### 2.1. Xử lý ngôn ngữ tự nhiên tiếng Việt trên miền dữ liệu Mạng xã hội & TMĐT
- Đặc điểm ngôn ngữ bình luận TMĐT Việt Nam: Từ viết tắt, Teencode, không dấu, kéo dài ký tự cảm thán (*"đẹpppp quááá"*), câu ghép tương phản (*"máy mượt nhưng pin hơi yếu"*).
- Các kỹ thuật chuẩn hóa Unicode NFC, tách từ tiếng Việt (Vietnamese Word Segmentation) và tách mệnh đề dựa trên từ nối tương phản (*nhưng, tuy nhiên, mặc dù, bù lại, trừ việc...*).

### 2.2. Bài toán Phát hiện Đánh giá Ảo (Opinion Spam & Seeding Detection)
- Phân류 học đánh giá ảo theo Jindal & Liu (2008) và mở rộng cho đặc thù TMĐT Việt Nam:
  - **Untruthful Opinions (Seeding / Phá hoại):** Bình luận cố tình khen khống hoặc dìm hàng đối thủ.
  - **Non-reviews / Reward Spam:** Bình luận kiếm xu, quảng cáo chéo, văn bản không liên quan đến sản phẩm.
- Nhóm đặc trưng văn bản (Content-based features): N-grams, TF-IDF, Contextual Embeddings từ mô hình ngôn ngữ tiền huấn luyện **PhoBERT (`vinai/phobert-base-v2`)**.
- Nhóm đặc trưng hành vi & siêu dữ liệu (Behavioral & Metadata features): Mật độ thời gian bất thường (*Temporal Burstiness*), độ tương đồng văn bản trong cùng sản phẩm (*Content Duplication Cosine Similarity*), độ lệch cảm xúc - điểm sao (*Sentiment-Rating Discrepancy*), trạng thái xác thực mua hàng (*Verified Purchase*).

### 2.3. Bài toán Phân tích Cảm xúc theo Khía cạnh (Aspect-Based Sentiment Analysis - ABSA)
- Hai tác vụ con của ABSA (SemEval / VLSP ABSA Benchmark):
  1. **Aspect Category Detection (ACD):** Nhận diện các khía cạnh được nhắc đến trong bình luận $A = \{a_1, a_2, \dots, a_6\}$.
  2. **Aspect Sentiment Classification (ASC):** Phân loại cực tính cảm xúc $P \in \{\text{Positive}, \text{Neutral}, \text{Negative}\}$ cho từng khía cạnh được phát hiện.
- Kiến trúc Multi-Task PhoBERT và phương pháp lai Clause-level Hybrid Ensemble.

### 2.4. Lý thuyết Xếp hạng Tín nhiệm và Hệ thống Gợi ý (Trust-Aware Recommender Systems)
- Hạn chế của trung bình cộng (Arithmetic Mean) và giải pháp **Ước lượng Trung bình Thực nghiệm Bayes (Bayesian Shrinkage / IMDb Weighted Rating)**.
- Tích hợp độ tin cậy của bình luận (Review Credibility Weight) và hồ sơ ưu tiên khía cạnh của người dùng (User Aspect Preference Vector).

---

## CHƯƠNG 3: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG VIETTRUST-ECOM

### 3.1. Kiến trúc tổng thể hệ thống
- Kiến trúc phân tầng (Layered Micro-modular Architecture):
  1. **Data Acquisition Layer:** Tiki Live REST API Crawler + Shopee/Lazada Parser & Importer.
  2. **Vietnamese NLP & AI Core Layer:** Preprocessor -> Hybrid Spam/Seeding Detector -> 6-Aspect ABSA Analyzer -> Bayesian Trust Ranker.
  3. **Persistence Layer:** Cơ sở dữ liệu quan hệ SQLite/PostgreSQL lưu trữ Products, Reviews, Aspect Scores, Trust Metrics.
  4. **Service & Presentation Layer:** FastAPI RESTful Backend + Interactive Enterprise Web Dashboard.

### 3.2. Thiết kế Cơ sở dữ liệu (ERD)
- Bảng `products`: Lưu thông tin sản phẩm, sàn TMĐT, giá, điểm sao gốc, điểm sao thực chất sau lọc (`trust_adjusted_rating`), điểm tín nhiệm (`trust_score`), tỷ lệ Seeding/Spam, vector điểm 6 khía cạnh.
- Bảng `reviews`: Lưu nội dung gốc, nội dung đã chuẩn hóa, trạng thái xác thực mua hàng, thời gian, nhãn phân loại (`AUTHENTIC`, `SEEDING`, `SPAM_REWARD`, `UNVERIFIED_ATTACK`), xác suất đánh giá ảo (`fake_probability`), danh sách bằng chứng giải thích XAI (`explanation_reasons`), kết quả cảm xúc 6 khía cạnh.

### 3.3. Thiết kế chi tiết 22 Đặc trưng Phát hiện Spam/Seeding
*(Chi tiết công thức toán học trình bày trong tài liệu `docs/MATHEMATICAL_FORMULATION.md`)*

---

## CHƯƠNG 4: THỰC NGHIỆM VÀ ĐÁNH GIÁ KẾT QUẢ

### 4.1. Bộ dữ liệu thực nghiệm (Dataset Construction)
- Quy trình thu thập và gán nhãn dữ liệu từ Tiki, Shopee, Lazada.
- Phân bố các nhãn trong tập dữ liệu phát hiện Spam/Seeding và tập dữ liệu 6 khía cạnh ABSA.

### 4.2. Độ đo đánh giá (Evaluation Metrics)
- **Bài toán phát hiện Spam/Seeding:** Precision, Recall, Macro-F1, Weighted-F1, ROC-AUC.
- **Bài toán ABSA:** Aspect Detection F1-score, Sentiment Polarity Accuracy & Macro-F1 trên 6 khía cạnh.
- **Bài toán Xếp hạng Uy tín:** Độ tương quan thứ hạng Spearman ($\rho$), NDCG@K và phân tích tình huống thực tế (Case Studies) khi sản phẩm bị Seeding thao túng điểm sao.

### 4.3. Kịch bản so sánh và Ablation Study
- So sánh giữa các mô hình:
  1. `Baseline 1`: Luật Heuristic thuần túy (Rule-based).
  2. `Baseline 2`: TF-IDF + Logistic Regression / Linear SVM.
  3. `Baseline 3`: Đặc trưng văn bản thuần túy (Text-only Classifier).
  4. `Proposed Hybrid Model`: Kết hợp biểu diễn ngữ nghĩa tiếng Việt + 22 đặc trưng hành vi/ngôn ngữ + Gradient Boosting / Ensemble (và nhánh Fine-tuned PhoBERT).

---

## CHƯƠNG 5: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

### 5.1. Các kết quả đạt được
- Hoàn thiện trọn bộ pipeline từ thu thập dữ liệu tự động, tiền xử lý tiếng Việt, nhận diện đánh giá ảo có giải thích (Explainable AI), phân tích 6 khía cạnh ABSA đến tái xếp hạng & đề xuất sản phẩm.
- Xây dựng ứng dụng Web Dashboard trực quan, tốc độ phản hồi nhanh, hỗ trợ thu thập trực tiếp từ link sản phẩm Tiki thật và kiểm thử trực tiếp mô hình AI.

### 5.2. Hướng phát triển tương lai
- Mở rộng phân tích đa phương thức (Multimodal Fake Review Detection): Kiểm tra độ trùng lặp ảnh/video đánh giá bằng Computer Vision (CLIP / perceptual hashing) để phát hiện ảnh đánh cắp.
- Phân tích đồ thị người dùng - gian hàng (Graph Neural Networks - GNN) để phát hiện các cụm tài khoản Seeding hoạt động theo băng nhóm (Collusive Spammer Groups).
