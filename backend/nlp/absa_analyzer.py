"""
Phân hệ Phân tích Cảm xúc theo Khía cạnh Tiếng Việt (Vietnamese Aspect-Based Sentiment Analysis - ABSA)
Hỗ trợ 6 khía cạnh cốt lõi trên sàn Thương mại điện tử Việt Nam:
1. QUALITY (Chất lượng & Hiệu năng)
2. PRICE (Giá cả & Khuyến mãi)
3. PACKAGING (Đóng gói & Bao bì)
4. SHIPPING (Vận chuyển & Giao hàng)
5. SERVICE (Dịch vụ CSKH & Bảo hành)
6. AUTHENTICITY (Độ chính hãng & Uy tín)
"""

import re
import math
from typing import Dict, List, Any, Tuple
from backend.nlp.vietnamese_preprocessor import preprocessor


ASPECT_METADATA: Dict[str, Dict[str, str]] = {
    "QUALITY": {
        "name_vi": "Chất lượng & Hiệu năng",
        "icon": "⚡",
        "description": "Độ bền, hiệu năng, pin, màn hình, âm thanh, chất liệu, trải nghiệm sử dụng",
    },
    "PRICE": {
        "name_vi": "Giá cả & Khuyến mãi",
        "icon": "💰",
        "description": "Mức giá, độ đáng tiền (Price/Performance), mã giảm giá, chương trình khuyến mãi",
    },
    "PACKAGING": {
        "name_vi": "Đóng gói & Ngoại quan",
        "icon": "📦",
        "description": "Hộp sản phẩm, bọc chống sốc, tình trạng nguyên vẹn, hình thức bên ngoài",
    },
    "SHIPPING": {
        "name_vi": "Vận chuyển & Giao hàng",
        "icon": "🚚",
        "description": "Tốc độ giao hàng, thái độ shipper, thời gian nhận hàng",
    },
    "SERVICE": {
        "name_vi": "Dịch vụ & Bảo hành",
        "icon": "🎧",
        "description": "Tư vấn của shop, chăm sóc khách hàng, chính sách đổi trả & bảo hành",
    },
    "AUTHENTICITY": {
        "name_vi": "Độ chính hãng & Uy tín",
        "icon": "🛡️",
        "description": "Nguồn gốc chính hãng (Auth/Fake), tem mác, nguyên seal, đúng mô tả",
    },
}


# Từ điển nhận diện thực thể khía cạnh (Aspect Trigger Keywords)
ASPECT_KEYWORDS: Dict[str, List[str]] = {
    "QUALITY": [
        "chất lượng", "máy", "pin", "màn hình", "âm thanh", "bass", "treble", "mic",
        "nghe", "loa", "tai nghe", "cấu hình", "chạy", "mượt", "lag", "giật", "đơ",
        "nóng", "sạc", "camera", "chụp", "chất liệu", "vải", "nhựa", "kim loại",
        "bền", "chắc chắn", "cứng cáp", "ọp ẹp", "lỏng lẻo", "hỏng", "lỗi", "xài",
        "sử dụng", "dùng", "hiệu năng", "tốc độ", "kết nối", "bluetooth", "wifi",
        "phím", "bàn phím", "chuột", "cảm ứng", "màu sắc", "hương", "mùi", "thấm",
        "công suất", "lực hút", "êm", "ồn", "rung", "nhanh hết pin", "trâu",
        "máy ảnh", "body", "lens", "ống kính", "cảm biến", "sensor", "fullframe",
        "full-frame", "lấy nét", "af", "autofocus", "eye af", "khẩu độ", "tiêu cự",
        "bokeh", "độ nét", "nét căng", "quang sai", "viền tím", "chống rung", "ibis",
        "iso", "khử nhiễu", "quay 4k", "màu ảnh", "dynamic range", "thấu kính",
        "kính", "ngàm", "mount", "vòng zoom", "vòng lấy nét", "màn trập", "evf",
    ],
    "PRICE": [
        "giá", "tiền", "đắt", "rẻ", "mắc", "hời", "đáng tiền", "phải chăng",
        "hợp lý", "hợp túi tiền", "voucher", "mã giảm giá", "khuyến mãi", "sale",
        "săn sale", "flash sale", "chi phí", "tầm giá", "phân khúc", "bỏ tiền",
        "xứng đáng", "phí tiền", "uổng tiền", "trả góp", "hoàn xu",
    ],
    "PACKAGING": [
        "đóng gói", "gói hàng", "hộp", "vỏ hộp", "bao bì", "chống sốc", "xốp",
        "bọc", "móp", "méo", "rách", "nát", "bẹp", "ngoại quan", "hình thức",
        "cẩn thận", "kỹ càng", "sơ sài", "chỉnh chu", "chỉn chu", "đẹp mắt",
        "túi khí", "hút chân không", "hộp chống ẩm", "mốc", "rễ tre", "bụi",
    ],
    "SHIPPING": [
        "giao hàng", "vận chuyển", "người giao hàng", "shipper", "giao nhanh",
        "giao chậm", "hỏa tốc", "nhận hàng", "thời gian giao", "giao lâu",
        "trễ", "đúng hẹn", "ngâm đơn", "chờ lâu", "ship", "đồng kiểm",
    ],
    "SERVICE": [
        "chăm sóc khách hàng", "tư vấn", "nhân viên", "nhiệt tình", "thái độ",
        "trả lời", "nhắn tin", "phản hồi", "bảo hành", "đổi trả", "hỗ trợ",
        "phục vụ", "quà tặng", "tặng kèm", "chu đáo", "thân thiện", "vô trách nhiệm",
        "đem con bỏ chợ", "chặn tin nhắn", "thẻ nhớ", "túi máy ảnh", "filter",
    ],
    "AUTHENTICITY": [
        "chính hãng", "hàng giả", "hàng nhái", "nguyên seal", "seal", "tem",
        "mã vạch", "check code", "check mã", "uy tín", "đúng mô tả", "như hình",
        "giống hình", "khác hình", "lừa đảo", "treo đầu dê", "hàng dựng",
        "hàng cũ", "đã qua sử dụng", "bóc seal", "kích hoạt bảo hành",
        "sony việt nam", "lê bảo minh", "shutter count", "số shot", "0 shot",
        "seri", "serial", "trùng seri", "hàng xách tay", "bảo hành điện tử",
    ],
}

# Cụm từ đặc biệt vừa chỉ định khía cạnh vừa mang sẵn cực tính cảm xúc mạnh
ASPECT_SPECIFIC_PHRASES: Dict[str, List[Tuple[str, float]]] = {
    "QUALITY": [
        ("pin trâu", 1.6),
        ("pin khỏe", 1.5),
        ("dùng rất mượt", 1.6),
        ("chạy mượt", 1.5),
        ("âm thanh hay", 1.5),
        ("bass căng", 1.5),
        ("bass ấm", 1.4),
        ("chắc chắn", 1.3),
        ("lấy nét cực nhanh", 1.8),
        ("lấy nét nhanh", 1.6),
        ("bắt nét chuẩn", 1.6),
        ("nét căng", 1.8),
        ("nét ngay tại khẩu lớn", 1.8),
        ("bokeh mịn", 1.6),
        ("bokeh đẹp", 1.6),
        ("khử nhiễu tốt", 1.6),
        ("chống rung tốt", 1.6),
        ("chống rung hiệu quả", 1.6),
        ("thấu kính trong", 1.6),
        ("cảm biến full-frame", 1.5),
        ("màu ảnh đẹp", 1.6),
        ("dynamic range rộng", 1.6),
        ("bị front back focus", -1.7),
        ("lấy nét chậm", -1.5),
        ("viền tím nặng", -1.5),
        ("bị mốc", -1.8),
        ("rễ tre", -1.8),
        ("lọt bụi", -1.4),
        ("nhanh hết pin", -1.6),
        ("tụt pin", -1.6),
        ("pin yếu", -1.5),
        ("nóng máy", -1.4),
        ("giật lag", -1.6),
        ("hay đơ", -1.5),
        ("ọp ẹp", -1.5),
        ("lỏng lẻo", -1.4),
        ("nhanh hỏng", -1.7),
        ("bị lỗi", -1.6),
        ("rè", -1.5),
        ("mất kết nối", -1.5),
        ("kém chất lượng", -1.8),
        ("chất lượng kém", -1.8),
        ("chất lượng tốt", 1.5),
        ("chất lượng tuyệt vời", 1.8),
    ],
    "PRICE": [
        ("rẻ đáng tiền", 1.6),
        ("đáng đồng tiền", 1.7),
        ("đáng tiền", 1.5),
        ("giá hợp lý", 1.4),
        ("giá phải chăng", 1.4),
        ("giá rẻ", 1.4),
        ("giá tốt", 1.4),
        ("giá hời", 1.6),
        ("vượt tầm giá", 1.7),
        ("quá đắt", -1.5),
        ("giá đắt", -1.3),
        ("giá chát", -1.4),
        ("phí tiền", -1.8),
        ("uổng tiền", -1.8),
        ("không đáng tiền", -1.7),
    ],
    "PACKAGING": [
        ("đóng gói cẩn thận", 1.6),
        ("đóng gói kỹ", 1.5),
        ("bọc chống sốc dày", 1.6),
        ("chống sốc kỹ", 1.5),
        ("hộp nguyên vẹn", 1.4),
        ("đóng gói chỉn chu", 1.5),
        ("đóng gói sơ sài", -1.6),
        ("móp hộp", -1.4),
        ("hộp bị móp", -1.4),
        ("móp méo", -1.5),
        ("rách hộp", -1.5),
        ("không có chống sốc", -1.5),
    ],
    "SHIPPING": [
        ("giao hàng nhanh", 1.6),
        ("giao siêu nhanh", 1.8),
        ("giao thần tốc", 1.8),
        ("giao đúng hẹn", 1.4),
        ("shipper thân thiện", 1.5),
        ("shipper nhiệt tình", 1.5),
        ("giao hàng chậm", -1.6),
        ("giao quá chậm", -1.8),
        ("giao lâu", -1.5),
        ("ngâm đơn", -1.7),
        ("giao trễ", -1.6),
        ("shipper thái độ", -1.6),
    ],
    "SERVICE": [
        ("tư vấn nhiệt tình", 1.6),
        ("hỗ trợ nhiệt tình", 1.6),
        ("chăm sóc khách hàng tốt", 1.6),
        ("trả lời nhanh", 1.4),
        ("đổi trả nhanh", 1.6),
        ("có quà tặng", 1.3),
        ("không trả lời", -1.5),
        ("nhắn tin không trả lời", -1.6),
        ("vô trách nhiệm", -1.8),
        ("thái độ lồi lõm", -1.8),
        ("thái độ kém", -1.7),
        ("trốn bảo hành", -1.9),
        ("không hỗ trợ", -1.6),
    ],
    "AUTHENTICITY": [
        ("hàng chính hãng", 1.8),
        ("chuẩn chính hãng", 1.9),
        ("nguyên seal", 1.6),
        ("đúng mô tả", 1.5),
        ("giống mô tả", 1.4),
        ("tem chính hãng", 1.6),
        ("check được mã", 1.6),
        ("hàng giả", -2.0),
        ("hàng nhái", -2.0),
        ("hàng dựng", -1.9),
        ("lừa đảo", -2.0),
        ("không đúng mô tả", -1.8),
        ("khác mô tả", -1.7),
        ("mất seal", -1.6),
        ("bóc seal rồi", -1.6),
        ("hàng cũ", -1.6),
    ],
}

# Từ điển cảm xúc chung tiếng Việt
POSITIVE_LEXICON: Dict[str, float] = {
    "tốt": 1.0,
    "đẹp": 1.1,
    "ưng": 1.2,
    "hài lòng": 1.3,
    "thích": 1.1,
    "tuyệt vời": 1.5,
    "xuất sắc": 1.6,
    "ổn": 0.8,
    "ổn áp": 1.0,
    "ngon": 1.2,
    "xịn": 1.3,
    "xịn xò": 1.4,
    "mượt": 1.3,
    "nhanh": 1.1,
    "kỹ": 1.1,
    "cẩn thận": 1.2,
    "nhiệt tình": 1.3,
    "chu đáo": 1.3,
    "uy tín": 1.4,
    "chính hãng": 1.5,
    "rẻ": 1.0,
    "hời": 1.3,
    "êm": 1.1,
    "bền": 1.2,
    "chắc chắn": 1.2,
    "sắc nét": 1.3,
    "đáng mua": 1.3,
}

NEGATIVE_LEXICON: Dict[str, float] = {
    "kém": -1.3,
    "tệ": -1.5,
    "xấu": -1.2,
    "chậm": -1.3,
    "lâu": -1.1,
    "lỗi": -1.5,
    "hỏng": -1.6,
    "vỡ": -1.5,
    "móp": -1.3,
    "méo": -1.3,
    "rách": -1.4,
    "đắt": -1.1,
    "chát": -1.2,
    "giả": -1.8,
    "nhái": -1.8,
    "hàng giả": -1.9,
    "lừa đảo": -2.0,
    "thất vọng": -1.6,
    "chán": -1.3,
    "tụt": -1.2,
    "yếu": -1.2,
    "lag": -1.4,
    "giật": -1.3,
    "đơ": -1.4,
    "nóng": -1.1,
    "ồn": -1.1,
    "rè": -1.4,
    "sơ sài": -1.4,
    "trễ": -1.3,
    "cũ": -1.2,
    "bẩn": -1.3,
    "trầy": -1.3,
    "xước": -1.3,
}

NEGATION_WORDS = {"không", "chẳng", "chưa", "chả", "đâu có", "chứ không", "kém"}
INTENSIFIER_WORDS: Dict[str, float] = {
    "rất": 1.35,
    "cực kỳ": 1.55,
    "cực kì": 1.55,
    "cực": 1.45,
    "siêu": 1.5,
    "quá": 1.4,
    "vô cùng": 1.5,
    "khá": 0.9,
    "hơi": 0.65,
    "tạm": 0.55,
}


class VietnameseABSAAnalyzer:
    """
    Bộ phân tích cảm xúc theo 6 khía cạnh (Vietnamese Aspect-Based Sentiment Analysis)
    sử dụng thuật toán tách mệnh đề tương phản (Contrastive Clause Segmentation)
    kết hợp từ điển cực tính phụ thuộc ngữ cảnh tiếng Việt.
    """

    def __init__(self) -> None:
        self.aspects = list(ASPECT_METADATA.keys())

    def _detect_aspects_in_clause(self, clause: str) -> List[str]:
        """Xác định các khía cạnh xuất hiện trong một mệnh đề đơn."""
        detected: List[str] = []
        for aspect, keywords in ASPECT_KEYWORDS.items():
            for kw in keywords:
                if re.search(r"\b" + re.escape(kw) + r"\b", clause):
                    detected.append(aspect)
                    break
            if aspect not in detected:
                # Kiểm tra thêm trong các cụm đặc thù
                for phrase, _ in ASPECT_SPECIFIC_PHRASES.get(aspect, []):
                    if phrase in clause:
                        detected.append(aspect)
                        break
        return detected

    def _score_clause_for_aspect(self, clause: str, aspect: str) -> float:
        """
        Chấm điểm cảm xúc [-1.0, +1.0] của một mệnh đề cụ thể đối với khía cạnh `aspect`.
        Xử lý từ phủ định ('không', 'chưa', 'chẳng') và từ chỉ mức độ ('rất', 'cực kỳ', 'hơi').
        """
        raw_score = 0.0
        matched_phrases: List[str] = []

        # 1. Ưu tiên khớp cụm từ đặc thù của khía cạnh trước
        for phrase, weight in ASPECT_SPECIFIC_PHRASES.get(aspect, []):
            if phrase in clause:
                # Kiểm tra xem ngay trước cụm từ có từ phủ định không (VD: 'không bị lỗi', 'không móp hộp')
                idx = clause.find(phrase)
                prefix = clause[max(0, idx - 18):idx].strip()
                has_neg_prefix = any(
                    prefix.endswith(neg) or (neg + " bị") in prefix
                    for neg in ["không", "chẳng", "chưa", "không hề"]
                )
                if has_neg_prefix and not phrase.startswith("không"):
                    raw_score += -0.65 * weight
                else:
                    raw_score += weight
                matched_phrases.append(phrase)

        # 2. Quét từ vựng cảm xúc chung trên phần còn lại của mệnh đề
        clause_remaining = clause
        for mp in matched_phrases:
            clause_remaining = clause_remaining.replace(mp, " ")

        tokens = re.findall(r"[\wÀ-ỹ]+", clause_remaining)
        n_tokens = len(tokens)

        # Kiểm tra cụm 2 từ trước, sau đó từ đơn
        i = 0
        while i < n_tokens:
            bigram = f"{tokens[i]} {tokens[i + 1]}" if i + 1 < n_tokens else ""
            unigram = tokens[i]

            val = 0.0
            step = 1
            if bigram and (bigram in POSITIVE_LEXICON or bigram in NEGATIVE_LEXICON):
                val = POSITIVE_LEXICON.get(bigram, NEGATIVE_LEXICON.get(bigram, 0.0))
                step = 2
            elif unigram in POSITIVE_LEXICON or unigram in NEGATIVE_LEXICON:
                val = POSITIVE_LEXICON.get(unigram, NEGATIVE_LEXICON.get(unigram, 0.0))
                step = 1

            if val != 0.0:
                # Kiểm tra cửa sổ 2 từ phía trước để tìm từ phủ định hoặc từ nhấn mạnh
                window_start = max(0, i - 2)
                prev_tokens = tokens[window_start:i]
                prev_bigram = " ".join(prev_tokens)

                multiplier = 1.0
                for intens_word, intens_val in INTENSIFIER_WORDS.items():
                    if intens_word in prev_tokens or intens_word in prev_bigram:
                        multiplier *= intens_val
                        break

                is_negated = any(neg in prev_tokens for neg in NEGATION_WORDS)
                if is_negated:
                    # 'không tốt' -> âm, 'không tệ' -> dương nhẹ
                    val = -0.8 * val if val > 0 else -0.5 * val

                raw_score += val * multiplier

            i += step

        # Chuẩn hóa bằng hàm tanh về đoạn [-1.0, +1.0]
        normalized_score = math.tanh(raw_score * 0.55)
        return round(normalized_score, 4)

    def analyze(self, raw_text: str, star_rating: int = 5) -> Dict[str, Any]:
        """
        Phân tích cảm xúc theo 6 khía cạnh cho một bình luận tiếng Việt.
        Trả về điểm số, nhãn cực tính và mệnh đề bằng chứng cho từng khía cạnh.
        """
        prep = preprocessor.clean_and_normalize(raw_text)
        clauses = prep["clauses"]
        normalized_text = prep["normalized_text"]

        aspect_accum: Dict[str, List[float]] = {a: [] for a in self.aspects}
        aspect_evidence: Dict[str, List[str]] = {a: [] for a in self.aspects}

        clause_breakdowns: List[Dict[str, Any]] = []

        for clause in clauses:
            detected_aspects = self._detect_aspects_in_clause(clause)
            clause_scores: Dict[str, float] = {}

            if detected_aspects:
                for asp in detected_aspects:
                    sc = self._score_clause_for_aspect(clause, asp)
                    aspect_accum[asp].append(sc)
                    aspect_evidence[asp].append(clause)
                    clause_scores[asp] = sc
            else:
                # Nếu mệnh đề có từ cảm xúc rõ nhưng không nêu tên khía cạnh cụ thể
                # (VD: 'Rất hài lòng, sẽ ủng hộ tiếp'), gán nhẹ vào QUALITY hoặc SERVICE
                generic_score = self._score_clause_for_aspect(clause, "QUALITY")
                if abs(generic_score) >= 0.35 and len(clauses) == 1:
                    aspect_accum["QUALITY"].append(generic_score * 0.75)
                    aspect_evidence["QUALITY"].append(clause)
                    clause_scores["QUALITY"] = round(generic_score * 0.75, 4)

            clause_breakdowns.append({
                "clause": clause,
                "detected_aspects": detected_aspects,
                "aspect_scores": clause_scores,
            })

        # Tổng hợp kết quả cho 6 khía cạnh
        aspects_result: Dict[str, Dict[str, Any]] = {}
        mentioned_scores: List[float] = []

        for asp in self.aspects:
            scores = aspect_accum[asp]
            meta = ASPECT_METADATA[asp]
            if scores:
                avg_score = sum(scores) / len(scores)
                if avg_score >= 0.18:
                    label = "POSITIVE"
                elif avg_score <= -0.18:
                    label = "NEGATIVE"
                else:
                    label = "NEUTRAL"
                # Quy đổi sang thang điểm 1.0 - 5.0
                rating_equiv = round(((avg_score + 1.0) / 2.0) * 4.0 + 1.0, 2)
                mentioned_scores.append(avg_score)
                aspects_result[asp] = {
                    "aspect_code": asp,
                    "aspect_name_vi": meta["name_vi"],
                    "icon": meta["icon"],
                    "mentioned": True,
                    "label": label,
                    "score": round(avg_score, 4),
                    "rating_equivalent": rating_equiv,
                    "evidence_clauses": aspect_evidence[asp],
                }
            else:
                aspects_result[asp] = {
                    "aspect_code": asp,
                    "aspect_name_vi": meta["name_vi"],
                    "icon": meta["icon"],
                    "mentioned": False,
                    "label": "NOT_MENTIONED",
                    "score": 0.0,
                    "rating_equivalent": None,
                    "evidence_clauses": [],
                }

        # Điểm cảm xúc tổng thể của văn bản
        if mentioned_scores:
            overall_score = sum(mentioned_scores) / len(mentioned_scores)
        else:
            overall_score = self._score_clause_for_aspect(normalized_text, "QUALITY")

        if overall_score >= 0.18:
            overall_label = "POSITIVE"
        elif overall_score <= -0.18:
            overall_label = "NEGATIVE"
        else:
            overall_label = "NEUTRAL"

        mentioned_count = sum(1 for a in aspects_result.values() if a["mentioned"])

        return {
            "normalized_text": normalized_text,
            "clauses": clause_breakdowns,
            "aspects": aspects_result,
            "mentioned_aspects_count": mentioned_count,
            "overall_sentiment_score": round(overall_score, 4),
            "overall_sentiment_label": overall_label,
        }


# Singleton instance
absa_analyzer = VietnameseABSAAnalyzer()
