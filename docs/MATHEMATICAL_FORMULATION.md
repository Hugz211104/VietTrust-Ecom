# 📐 CƠ SỞ TOÁN HỌC VÀ THUẬT TOÁN HỆ THỐNG VIETTRUST-ECOM

Tài liệu này trình bày các mô hình toán học được cài đặt trực tiếp trong mã nguồn hệ thống (`backend/nlp/` và `backend/ranking/`), phục vụ trực tiếp cho việc viết **Chương 2 (Cơ sở lý thuyết)** và **Chương 3 (Phương pháp đề xuất)** của Báo cáo Đồ án Tốt nghiệp.

---

## 1. Mô hình Lai Phát hiện Đánh giá Ảo (Hybrid Spam & Seeding Detection)

Giả sử một sản phẩm $p$ có tập hợp các đánh giá $\mathcal{R}_p = \{d_1, d_2, \dots, d_N\}$. Mỗi đánh giá $d_i$ là một bộ gồm:
$$d_i = (T_i, r_i, t_i, v_i, m_i, u_i)$$
Trong đó:
- $T_i$: Văn bản bình luận tiếng Việt (sau khi chuẩn hóa Teencode & Unicode NFC).
- $r_i \in \{1, 2, 3, 4, 5\}$: Điểm sao người dùng chấm.
- $t_i$: Thời điểm đăng bình luận (Timestamp).
- $v_i \in \{0, 1\}$: Trạng thái xác thực đã mua hàng (`is_verified_purchase`).
- $m_i \in \mathbb{N}$: Số lượng hình ảnh/video đính kèm.
- $u_i$: Định danh hoặc đặc trưng tài khoản người đánh giá.

### 1.1. Vector Đặc trưng Hành vi & Ngôn ngữ Học ($\mathbf{x}_{\text{behav}}^{(i)} \in \mathbb{R}^{22}$)

Hệ thống trích xuất 22 đặc trưng định lượng chia làm 4 nhóm:

1. **Nhóm đặc trưng Rác kiếm xu (Reward-Spam Indicators):**
   - $f_1$ (`coin_phrase_score`): Cường độ khớp các mẫu câu kiếm xu đặc thù TMĐT Việt Nam (*"mang tính chất nhận xu"*, *"kiếm xu"*, *"lấy xu"*, *"đủ 50 ký tự"*...).
   - $f_2$ (`off_topic_template_score`): Mức độ khớp với văn mẫu lạc đề (chép lời bài hát, thơ, công thức nấu ăn, văn bản ngẫu nhiên không chứa thực thể sản phẩm).
   - $f_3$ (`char_repetition_ratio`): Tỷ lệ ký tự lặp liên tiếp hoặc chuỗi bàn phím vô nghĩa (`asdfgh`, `hahahaha`, `okeeeee`):
     $$f_3(T_i) = \frac{\text{Số ký tự nằm trong chuỗi lặp } \ge 3}{|T_i| + 1}$$
   - $f_4$ (`lexical_diversity_ttr`): Độ đa dạng từ vựng (Type-Token Ratio):
     $$f_4(T_i) = \frac{|V(T_i)|}{|W(T_i)|}$$
     với $W(T_i)$ là danh sách các từ và $V(T_i)$ là tập các từ duy nhất. Bình luận spam lặp từ để đủ độ dài có $f_4$ rất thấp ($< 0.45$).

2. **Nhóm đặc trưng Seeding / Tâng bốc ảo (Promotional Seeding Indicators):**
   - $f_5$ (`hyperbolic_praise_density`): Mật độ các cụm từ tâng bốc cực đoan, sáo rỗng (*"tuyệt vời ông mặt trời"*, *"10 điểm không có nhưng"*, *"rất đáng mua nhé mọi người ơi"*, *"shop uy tín nhất vịnh bắc bộ"*).
   - $f_6$ (`cta_promo_score`): Điểm kêu gọi hành động quảng cáo (Call-To-Action: *"mọi người nên mua ngay"*, *"link mua ở đây"*, kèm SĐT/Zalo ngoài sàn).
   - $f_7$ (`aspect_specificity_score`): Mức độ đề cập chi tiết tới các thuộc tính kỹ thuật/thực tế của sản phẩm. Bình luận thật thường nêu rõ khía cạnh cụ thể, trong khi Seeding công nghiệp thường khen chung chung.
   - $f_8$ (`exclamation_caps_ratio`): Tỷ lệ dấu chấm than `!`, chữ IN HOA toàn bộ và chuỗi emoji lặp.

3. **Nhóm đặc trưng Bất đồng bộ Cảm xúc - Điểm sao (Sentiment-Rating Discrepancy):**
   - Gọi $s_{\text{lex}}(T_i) \in [-1, 1]$ là điểm cực tính cảm xúc ngôn ngữ của văn bản $T_i$, và điểm sao chuẩn hóa là $\tilde{r}_i = \frac{r_i - 3}{2} \in [-1, 1]$.
   - Độ lệch cảm xúc - điểm sao $f_9$:
     $$f_9(d_i) = \left| \tilde{r}_i - s_{\text{lex}}(T_i) \right|$$
     Khi người dùng chấm $r_i = 5$ sao ($\tilde{r}_i = +1$) nhưng nội dung văn bản không mang cảm xúc tích cực về sản phẩm (ví dụ: văn mẫu nhận xu hoặc phàn nàn), $f_9$ tăng cao.

4. **Nhóm đặc trưng Ngữ cảnh & Đám đông (Contextual & Collusive Burst Features):**
   - $f_{10}$ (`max_cosine_similarity`): Độ tương đồng Cosine lớn nhất giữa bình luận $d_i$ với các bình luận khác $d_j$ ($j \neq i$) trong cùng sản phẩm:
     $$f_{10}(d_i) = \max_{j \neq i} \frac{\mathbf{v}_{\text{tfidf}}(T_i) \cdot \mathbf{v}_{\text{tfidf}}(T_j)}{\|\mathbf{v}_{\text{tfidf}}(T_i)\|_2 \|\mathbf{v}_{\text{tfidf}}(T_j)\|_2}$$
     Nếu $f_{10}(d_i) \ge 0.72$, bình luận có dấu hiệu sao chép kịch bản Seeding hàng loạt.
   - $f_{11}$ (`temporal_burst_score`): Mật độ bình luận cùng mức sao xuất hiện dồn dập trong cửa sổ thời gian ngắn $\Delta t = 6\text{ giờ}$:
     $$f_{11}(d_i) = \frac{|\{d_j \in \mathcal{R}_p : |t_i - t_j| \le \Delta t \land r_j = r_i\}|}{\max(1, \bar{\lambda}_p)}$$
   - $f_{12}$ (`unverified_extreme_flag`): Biến chỉ thị đánh giá cực đoan ($r_i \in \{1, 5\}$) nhưng chưa xác thực mua hàng ($v_i = 0$).

### 1.2. Kết hợp Dự đoán Đa lớp (Hybrid Ensemble Probability)

Vectơ biểu diễn tổng hợp của bình luận $d_i$ là sự ghép nối (Concatenation) giữa biểu diễn ngữ nghĩa văn bản $\mathbf{h}_{\text{sem}}^{(i)}$ (từ lớp `[CLS]` của PhoBERT hoặc không gian đặc trưng Char/Word N-gram TF-IDF) và vectơ đặc trưng hành vi $\mathbf{x}_{\text{behav}}^{(i)}$:
$$\mathbf{z}_i = \left[ \mathbf{h}_{\text{sem}}^{(i)} \;\Vert\; \mathbf{x}_{\text{behav}}^{(i)} \right]$$

Xác suất phân phối trên 4 lớp $C = \{\text{AUTHENTIC}, \text{SEEDING}, \text{SPAM\_REWARD}, \text{UNVERIFIED\_ATTACK}\}$ được tính qua bộ phân loại kết hợp:
$$P(y_i = c \mid d_i) = \alpha \cdot P_{\text{ML}}(y_i = c \mid \mathbf{z}_i) + (1 - \alpha) \cdot P_{\text{Expert}}(y_i = c \mid \mathbf{x}_{\text{behav}}^{(i)})$$

Xác suất tổng hợp một bình luận là đánh giá ảo/rác ($P_{\text{fake}}$):
$$P_{\text{fake}}(d_i) = 1 - P(y_i = \text{AUTHENTIC} \mid d_i)$$

---

## 2. Mô hình Phân tích Cảm xúc theo Khía cạnh Tiếng Việt (Vietnamese ABSA)

Hệ thống định nghĩa tập 6 khía cạnh chuẩn cho TMĐT Việt Nam:
$$\mathcal{A} = \{\text{QUALITY}, \text{PRICE}, \text{PACKAGING}, \text{SHIPPING}, \text{SERVICE}, \text{AUTHENTICITY}\}$$

### 2.1. Thuật toán Tách Mệnh đề Tương phản (Contrastive Clause Segmentation)
Một bình luận tiếng Việt thường chứa nhiều mệnh đề mang cảm xúc trái chiều nối với nhau bởi tập từ nối tương phản $\mathcal{C}_{\text{conj}} = \{\text{"nhưng"}, \text{"tuy nhiên"}, \text{"mặc dù"}, \text{"bù lại"}, \text{"trừ việc"}, \text{"có điều"}, \text{"tiếc là"}\}$.
Hệ thống tách bình luận $T_i$ thành chuỗi các mệnh đề con $\{c_{i,1}, c_{i,2}, \dots, c_{i,m}\}$.

### 2.2. Chấm điểm Cực tính Khía cạnh (Aspect Polarity Scoring)
Với mỗi mệnh đề $c_{i,l}$ có đề cập tới khía cạnh $a \in \mathcal{A}$:
$$s(a, c_{i,l}) = \tanh\left( \sum_{w \in \mathcal{W}_{\text{opinion}}(c_{i,l}, a)} \text{pol}(w) \cdot \text{neg}(w) \cdot \text{intens}(w) + \mathbf{w}_a^\top \phi_{\text{ML}}(c_{i,l}) \right) \in [-1, 1]$$
Trong đó:
- $\text{pol}(w) \in [-2, +2]$: Trọng số cảm xúc gốc của từ/cụm từ tiếng Việt.
- $\text{neg}(w) \in \{-0.85, +1.0\}$: Hệ số đảo dấu khi có từ phủ định đứng trước trong phạm vi cửa sổ 3 từ (*"không"*, *"chẳng"*, *"chưa"*, *"kém"*, *"đâu có"*).
- $\text{intens}(w) \in \{0.6, 1.0, 1.35, 1.6\}$: Hệ số khuếch đại/giảm nhẹ mức độ (*"rất"*, *"cực kỳ"*, *"siêu"*, *"quá"* vs *"hơi"*, *"khá"*, *"tạm"*).

Điểm cảm xúc của khía cạnh $a$ trên toàn bộ sản phẩm $p$ được tổng hợp có trọng số theo độ tin cậy của từng bình luận (loại bỏ nhiễu từ các bình luận Seeding/Spam):
$$S_p(a) = \frac{\sum_{d_i \in \mathcal{R}_p(a)} w_i \cdot \left(\frac{s(a, d_i) + 1}{2} \times 4 + 1\right)}{\sum_{d_i \in \mathcal{R}_p(a)} w_i} \in [1.0, 5.0]$$

---

## 3. Thuật toán Xếp hạng Uy tín Bayesian & Đề xuất Cá nhân hóa

### 3.1. Trọng số Tín nhiệm của Từng Đánh giá ($w_i$)
Mỗi bình luận $d_i$ nhận một trọng số đóng góp $w_i \in [0, 1.5]$:
$$w_i = \underbrace{\left(1 - P_{\text{fake}}(d_i)\right)^2}_{\text{Hệ số lọc Spam/Seeding}} \times \underbrace{\left(0.65 + 0.35 \cdot v_i\right)}_{\text{Thưởng mua hàng xác thực}} \times \underbrace{\left(1 + 0.08 \cdot \min(4, |A(d_i)|)\right)}_{\text{Thưởng độ sâu phân tích khía cạnh}}$$
Nếu một bình luận bị xác định là `SPAM_REWARD` hoặc `SEEDING` với $P_{\text{fake}}(d_i) \ge 0.85$, trọng số $w_i \to 0$ (bị loại hoàn toàn khỏi phép tính điểm sản phẩm).

### 3.2. Điểm Đánh giá Thực chất Hiệu chỉnh Bayes (Bayesian Trust-Adjusted Rating - $R_{\text{trust}}$)
Để tránh hiện tượng sản phẩm mới chỉ có 2-3 đánh giá 5 sao đã đứng đầu bảng xếp hạng, hệ thống áp dụng ước lượng co rút Bayes (Bayesian Shrinkage):
$$R_{\text{trust}}(p) = \frac{C \cdot \mu_{\text{global}} + \sum_{i=1}^{N_p} w_i \cdot r_i^{\text{calibrated}}}{C + \sum_{i=1}^{N_p} w_i}$$
Trong đó:
- $C = 5.0$: Ngưỡng khối lượng tin cậy tối thiểu (Confidence Prior Weight).
- $\mu_{\text{global}} = 3.85$: Điểm trung bình tiên nghiệm toàn sàn.
- $r_i^{\text{calibrated}} = 0.75 \cdot r_i + 0.25 \cdot r_{\text{ABSA}}(d_i)$: Điểm sao đã hiệu chỉnh theo nội dung cảm xúc thực tế của các khía cạnh trong bình luận.

### 3.3. Chỉ số Tín nhiệm Tổng hợp của Sản phẩm (Product Trust Score - $TS(p) \in [0, 100]$)
$$TS(p) = 100 \times \Big( 0.45 \cdot \frac{R_{\text{trust}}(p)}{5.0} + 0.25 \cdot (1 - \rho_{\text{fake}}(p)) + 0.15 \cdot \text{Consistency}(p) + 0.15 \cdot \frac{S_p(\text{AUTHENTICITY})}{5.0} \Big) - \text{Penalty}_{\text{burst}}(p)$$
với $\rho_{\text{fake}}(p)$ là tỷ lệ đánh giá ảo trên sản phẩm $p$, $\text{Consistency}(p)$ là độ đồng thuận giữa điểm sao và văn bản, và $\text{Penalty}_{\text{burst}}(p)$ là mức phạt nếu phát hiện chiến dịch buff đơn bất thường.

### 3.4. Hàm Điểm Đề xuất Cá nhân hóa theo Khía cạnh (Personalized Recommendation Score)
Khi người dùng cung cấp vector trọng số ưu tiên cho 6 khía cạnh $\boldsymbol{\theta} = (\theta_1, \theta_2, \dots, \theta_6)$ với $\sum_{k=1}^6 \theta_k = 1, \theta_k \ge 0$:
$$\text{RecScore}(p \mid \boldsymbol{\theta}) = 0.55 \cdot \left( \sum_{a \in \mathcal{A}} \theta_a \cdot \frac{S_p(a)}{5.0} \times 100 \right) + 0.45 \cdot TS(p)$$
Công thức này đảm bảo sản phẩm được đề xuất vừa **khớp chính xác với khía cạnh người mua quan tâm nhất** (VD: Sinh viên ưu tiên Giá cả & Độ bền; Người mua quà ưu tiên Chính hãng & Đóng gói), vừa **đảm bảo độ uy tín cao, không bị thao túng bởi Seeding**.
