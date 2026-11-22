"""
Phân hệ Tiền xử lý Ngôn ngữ Tự nhiên Tiếng Việt chuyên biệt cho Bình luận TMĐT
(Vietnamese E-commerce NLP Preprocessor)
"""

import re
import unicodedata
from typing import Dict, List, Any


# Từ điển chuẩn hóa Teencode & Từ viết tắt phổ biến trên Shopee, Tiki, Lazada
VIETNAMESE_ECOM_TEENCODE_DICT: Dict[str, str] = {
    "sp": "sản phẩm",
    "spham": "sản phẩm",
    "ko": "không",
    "k": "không",
    "kh": "không",
    "hong": "không",
    "hok": "không",
    "hum": "không",
    "đc": "được",
    "dc": "được",
    "dk": "được",
    "đk": "được",
    "nc": "nói chung",
    "nch": "nói chung",
    "mk": "mình",
    "mik": "mình",
    "m": "mình",
    "mn": "mọi người",
    "mng": "mọi người",
    "ae": "anh em",
    "nv": "nhân viên",
    "cskh": "chăm sóc khách hàng",
    "shopp": "shop",
    "sop": "shop",
    "giao hg": "giao hàng",
    "gh": "giao hàng",
    "vc": "vận chuyển",
    "ship": "giao hàng",
    "shiper": "người giao hàng",
    "shipper": "người giao hàng",
    "đg": "đóng gói",
    "auth": "chính hãng",
    "aut": "chính hãng",
    "real": "chính hãng",
    "fake": "hàng giả",
    "pha ke": "hàng giả",
    "phake": "hàng giả",
    "rep": "trả lời",
    "ib": "nhắn tin",
    "inbox": "nhắn tin",
    "sz": "kích cỡ",
    "size": "kích cỡ",
    "ok": "tốt",
    "oke": "tốt",
    "okie": "tốt",
    "okela": "rất tốt",
    "okla": "tốt",
    "good": "tốt",
    "gud": "tốt",
    "nice": "đẹp",
    "sd": "sử dụng",
    "xài": "sử dụng",
    "sài": "sử dụng",
    "cx": "cũng",
    "cug": "cũng",
    "bt": "bình thường",
    "bth": "bình thường",
    "bthg": "bình thường",
    "vs": "với",
    "v": "vậy",
    "z": "vậy",
    "zậy": "vậy",
    "j": "gì",
    "r": "rồi",
    "rùi": "rồi",
    "lun": "luôn",
    "luon": "luôn",
    "thik": "thích",
    "thich": "thích",
    "iu": "yêu",
    "ưng": "hài lòng",
    "đẹp": "đẹp",
    "xấu": "xấu",
    "tệ": "kém",
    "chất lg": "chất lượng",
    "clg": "chất lượng",
    "qá": "quá",
    "wa": "quá",
    "wá": "quá",
    "nhìu": "nhiều",
    "nhiu": "nhiều",
    "ít": "ít",
    "đắt": "đắt",
    "mắc": "đắt",
    "rẻ": "rẻ",
    "hời": "rẻ đáng tiền",
    "sale": "khuyến mãi",
    "fls": "khuyến mãi",
    "voucher": "mã giảm giá",
    "bh": "bảo hành",
    "đổi trả": "đổi trả",
    "tks": "cảm ơn",
    "thanks": "cảm ơn",
    "thank": "cảm ơn",
    "10đ": "mười điểm tuyệt vời",
    "5*": "năm sao",
    "1*": "một sao",
}

# Các liên từ tương phản dùng để tách mệnh đề trong câu ghép tiếng Việt (phục vụ ABSA)
CONTRASTIVE_CONJUNCTIONS: List[str] = [
    "nhưng mà",
    "nhưng",
    "tuy nhiên",
    "bù lại",
    "trừ việc",
    "chỉ có điều",
    "có điều là",
    "có điều",
    "tiếc là",
    "chỉ tiếc là",
    "điểm trừ là",
    "điểm cộng là",
    "mặt khác",
    "ngược lại",
]


class VietnameseEcomPreprocessor:
    """
    Bộ tiền xử lý văn bản tiếng Việt cho dữ liệu đánh giá Thương mại điện tử.
    Thực hiện chuẩn hóa Unicode NFC, giải mã Teencode, xử lý ký tự lặp và tách mệnh đề.
    """

    def __init__(self) -> None:
        self.teencode_dict = VIETNAMESE_ECOM_TEENCODE_DICT
        # Biên dịch sẵn biểu thức chính quy cho các từ đơn
        sorted_keys = sorted(self.teencode_dict.keys(), key=len, reverse=True)
        escaped_keys = [re.escape(k) for k in sorted_keys]
        self.teencode_pattern = re.compile(
            r"\b(" + "|".join(escaped_keys) + r")\b", re.IGNORECASE
        )
        self.elongated_pattern = re.compile(r"([^\W\d_])\1{2,}", re.UNICODE)
        self.url_pattern = re.compile(r"(https?://\S+|www\.\S+|shopee\.vn/\S+|tiki\.vn/\S+)", re.IGNORECASE)
        self.phone_pattern = re.compile(r"(\+84|0)[35789]\d[\s\.\-]?\d{3}[\s\.\-]?\d{3,4}")
        self.keyboard_smash_pattern = re.compile(
            r"\b([asdfghjklqwertyuiopzxcvbnm]{6,}|[0-9]{7,}|([a-z]{1,2})\2{3,})\b",
            re.IGNORECASE,
        )

    def normalize_unicode(self, text: str) -> str:
        """Chuẩn hóa bảng mã Unicode tiếng Việt về chuẩn dựng sẵn NFC."""
        if not text:
            return ""
        return unicodedata.normalize("NFC", text)

    def compress_elongated_chars(self, text: str) -> str:
        """Thu gọn các ký tự kéo dài cảm thán: 'đẹpppppp quááá' -> 'đẹp quá'."""
        return self.elongated_pattern.sub(r"\1", text)

    def replace_teencode(self, text: str) -> str:
        """Thay thế các từ viết tắt, teencode TMĐT bằng từ tiếng Việt chuẩn."""
        def _repl(match: re.Match) -> str:
            word = match.group(0).lower()
            return self.teencode_dict.get(word, word)

        return self.teencode_pattern.sub(_repl, text)

    def clean_and_normalize(self, raw_text: str) -> Dict[str, Any]:
        """
        Thực hiện toàn bộ pipeline tiền xử lý và trích xuất các chỉ số thống kê bề mặt.
        Trả về cả văn bản đã chuẩn hóa và tập chỉ số ngôn ngữ.
        """
        if not raw_text:
            raw_text = ""

        text_nfc = self.normalize_unicode(raw_text.strip())

        # Thống kê trước khi làm sạch
        char_len = len(text_nfc)
        alpha_chars = [c for c in text_nfc if c.isalpha()]
        upper_chars = [c for c in alpha_chars if c.isupper()]
        uppercase_ratio = len(upper_chars) / max(1, len(alpha_chars))
        exclamation_count = text_nfc.count("!")
        question_count = text_nfc.count("?")

        elongated_matches = list(self.elongated_pattern.finditer(text_nfc))
        elongated_char_count = sum(len(m.group(0)) for m in elongated_matches)
        elongated_ratio = elongated_char_count / max(1, char_len)

        has_url = bool(self.url_pattern.search(text_nfc))
        has_phone = bool(self.phone_pattern.search(text_nfc))
        keyboard_smash_matches = self.keyboard_smash_pattern.findall(text_nfc)
        keyboard_smash_count = len(keyboard_smash_matches)

        # Bắt đầu chuẩn hóa văn bản
        normalized = text_nfc.lower()
        # Loại bỏ HTML tags nếu có
        normalized = re.sub(r"<[^>]+>", " ", normalized)
        # Thu gọn ký tự lặp
        normalized = self.compress_elongated_chars(normalized)
        # Giải mã teencode
        normalized = self.replace_teencode(normalized)
        # Chuẩn hóa khoảng trắng nhưng giữ lại dấu câu phục vụ tách mệnh đề
        normalized = re.sub(r"\s+", " ", normalized).strip()

        # Tách từ đơn giản để tính độ đa dạng từ vựng (Type-Token Ratio)
        tokens = re.findall(r"[\wÀ-ỹ]+", normalized)
        word_count = len(tokens)
        unique_words = set(tokens)
        lexical_diversity_ttr = len(unique_words) / max(1, word_count)

        # Tỷ lệ từ lặp liên tiếp hoặc spam từ
        repeated_token_count = 0
        for idx in range(1, len(tokens)):
            if tokens[idx] == tokens[idx - 1]:
                repeated_token_count += 1
        repeated_word_ratio = repeated_token_count / max(1, word_count)

        clauses = self.split_contrastive_clauses(normalized)

        return {
            "raw_text": raw_text,
            "normalized_text": normalized,
            "tokens": tokens,
            "clauses": clauses,
            "stats": {
                "char_length": char_len,
                "word_count": word_count,
                "unique_word_count": len(unique_words),
                "lexical_diversity_ttr": round(lexical_diversity_ttr, 4),
                "uppercase_ratio": round(uppercase_ratio, 4),
                "exclamation_count": exclamation_count,
                "question_count": question_count,
                "elongated_ratio": round(elongated_ratio, 4),
                "repeated_word_ratio": round(repeated_word_ratio, 4),
                "has_url": has_url,
                "has_phone": has_phone,
                "keyboard_smash_count": keyboard_smash_count,
            },
        }

    def split_contrastive_clauses(self, normalized_text: str) -> List[str]:
        """
        Tách câu bình luận phức thành các mệnh đề đơn dựa trên dấu câu và từ nối tương phản
        (VD: 'Máy dùng rất mượt, pin khỏe nhưng giao hàng quá chậm và hộp bị móp')
        -> ['máy dùng rất mượt', 'pin khỏe', 'giao hàng quá chậm', 'hộp bị móp']
        """
        if not normalized_text:
            return []

        # Bước 1: Tách theo dấu chấm, chấm phẩy, xuống dòng hoặc liên từ tương phản
        conj_regex = "|".join([r"\b" + re.escape(c) + r"\b" for c in CONTRASTIVE_CONJUNCTIONS])
        split_pattern = re.compile(rf"(?:[\.\;\!\?\n]+|,\s*(?={conj_regex})|{conj_regex})", re.IGNORECASE)

        raw_segments = split_pattern.split(normalized_text)
        clauses: List[str] = []

        for seg in raw_segments:
            seg_clean = seg.strip(" ,.-;!?")
            if not seg_clean:
                continue
            # Nếu mệnh đề vẫn dài và có dấu phẩy ngăn cách các ý độc lập, tách tiếp theo dấu phẩy
            sub_parts = [p.strip(" ,.-;!?") for p in seg_clean.split(",") if len(p.strip()) >= 3]
            if len(sub_parts) > 1:
                clauses.extend(sub_parts)
            else:
                clauses.append(seg_clean)

        return clauses if clauses else [normalized_text]


# Singleton instance tiện dụng
preprocessor = VietnameseEcomPreprocessor()
