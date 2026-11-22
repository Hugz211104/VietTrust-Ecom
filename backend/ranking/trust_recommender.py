"""
Phân hệ Xếp hạng Uy tín Bayesian & Đề xuất Sản phẩm Cá nhân hóa theo Khía cạnh
(Bayesian Trust-Adjusted Product Ranking & Aspect-Personalized Recommendation Engine)
"""

from typing import Dict, List, Any, Optional
from backend.nlp.absa_analyzer import ASPECT_METADATA


TRUST_TIERS: Dict[str, Dict[str, str]] = {
    "DIAMOND_TRUST": {
        "name_vi": "Uy tín Cao - Đáng mua",
        "badge_color": "emerald",
        "description": "Tỷ lệ đánh giá người mua thật cao, cảm xúc khía cạnh đồng thuận với điểm sao",
    },
    "VERIFIED_GOOD": {
        "name_vi": "Khá Uy tín - Cân nhắc khía cạnh",
        "badge_color": "blue",
        "description": "Đa số đánh giá thật nhưng có một số khía cạnh cần lưu ý hoặc có ít bình luận nhận xu",
    },
    "SEEDING_WARNING": {
        "name_vi": "Cảnh báo Nhiễu Seeding / Spam",
        "badge_color": "amber",
        "description": "Điểm sao gốc bị thổi phồng bởi bình luận Seeding hoặc bình luận rác kiếm xu",
    },
    "HIGH_RISK": {
        "name_vi": "Rủi ro Cao - Nghi vấn Thao túng",
        "badge_color": "rose",
        "description": "Tỷ lệ đánh giá ảo rất cao hoặc nhiều phản hồi tiêu cực về chất lượng & độ chính hãng",
    },
}


class BayesianTrustRecommender:
    """
    Tính toán điểm sao thực chất sau khi loại bỏ đánh giá ảo (Bayesian Trust-Adjusted Rating),
    Chỉ số tín nhiệm sản phẩm (Trust Score 0-100) và Gợi ý cá nhân hóa theo trọng số 6 khía cạnh.
    """

    def __init__(self, prior_weight_c: float = 3.5, global_mean_m: float = 3.85) -> None:
        self.prior_weight_c = prior_weight_c
        self.global_mean_m = global_mean_m
        self.aspects = list(ASPECT_METADATA.keys())

    def evaluate_product(
        self,
        product_info: Dict[str, Any],
        analyzed_reviews: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Tổng hợp toàn bộ chỉ số tín nhiệm, thống kê Spam/Seeding và hồ sơ 6 khía cạnh ABSA cho 1 sản phẩm.
        """
        total_reviews = len(analyzed_reviews)
        if total_reviews == 0:
            return {
                **product_info,
                "total_reviews": 0,
                "raw_avg_rating": 0.0,
                "trust_adjusted_rating": 0.0,
                "rating_inflation_delta": 0.0,
                "trust_score": 50.0,
                "trust_tier": "VERIFIED_GOOD",
                "trust_tier_vi": TRUST_TIERS["VERIFIED_GOOD"]["name_vi"],
                "fake_ratio": 0.0,
                "seeding_ratio": 0.0,
                "spam_reward_ratio": 0.0,
                "aspect_profile": {},
                "ai_verdict": "Chưa có dữ liệu đánh giá cho sản phẩm này.",
            }

        # 1. Thống kê phân bố 4 nhãn đánh giá
        label_counts = {
            "AUTHENTIC": 0,
            "SEEDING": 0,
            "SPAM_REWARD": 0,
            "UNVERIFIED_ATTACK": 0,
        }
        raw_stars: List[float] = []
        weighted_sum = 0.0
        weight_total = 0.0
        consistency_scores: List[float] = []

        # Bộ tích lũy điểm cho 6 khía cạnh ABSA (chỉ tính hoặc ưu tiên trọng số từ đánh giá tin cậy)
        aspect_weighted_sum: Dict[str, float] = {a: 0.0 for a in self.aspects}
        aspect_weight_total: Dict[str, float] = {a: 0.0 for a in self.aspects}
        aspect_polarity_counts: Dict[str, Dict[str, int]] = {
            a: {"POSITIVE": 0, "NEUTRAL": 0, "NEGATIVE": 0, "MENTIONED": 0}
            for a in self.aspects
        }

        for rev in analyzed_reviews:
            lbl = rev["predicted_label"]
            label_counts[lbl] = label_counts.get(lbl, 0) + 1

            star = float(rev["star_rating"])
            raw_stars.append(star)

            w_i = float(rev["credibility_weight"])
            absa_sent = float(rev["absa"]["overall_sentiment_score"])  # [-1, +1]
            absa_star_equiv = ((absa_sent + 1.0) / 2.0) * 4.0 + 1.0    # [1, 5]

            # Điểm sao hiệu chỉnh nội dung của từng bình luận
            r_calibrated = 0.72 * star + 0.28 * absa_star_equiv
            weighted_sum += w_i * r_calibrated
            weight_total += w_i

            # Độ đồng thuận giữa điểm sao và cảm xúc văn bản của đánh giá thật
            if lbl == "AUTHENTIC":
                disc = abs(((star - 3.0) / 2.0) - absa_sent) / 2.0
                consistency_scores.append(max(0.0, 1.0 - disc))

            # Tích lũy điểm 6 khía cạnh ABSA
            for asp, asp_data in rev["absa"]["aspects"].items():
                if asp_data["mentioned"]:
                    # Nếu bình luận là SEEDING hoặc SPAM_REWARD nặng thì giảm mạnh ảnh hưởng lên điểm khía cạnh
                    asp_w = w_i if lbl == "AUTHENTIC" else w_i * 0.20
                    asp_rating = float(asp_data["rating_equivalent"])
                    aspect_weighted_sum[asp] += asp_w * asp_rating
                    aspect_weight_total[asp] += asp_w
                    aspect_polarity_counts[asp]["MENTIONED"] += 1
                    pol_lbl = asp_data["label"]
                    if pol_lbl in ("POSITIVE", "NEUTRAL", "NEGATIVE"):
                        aspect_polarity_counts[asp][pol_lbl] += 1

        raw_avg_rating = round(sum(raw_stars) / total_reviews, 2)

        # 2. Tính Bayesian Trust-Adjusted Rating (Công thức 3.2)
        # Khi đánh giá thật chiếm ưu thế, sử dụng prior nhẹ để phản ánh sát chất lượng thực
        effective_c = min(self.prior_weight_c, max(0.8, total_reviews * 0.15))
        if weight_total > 0:
            pure_weighted_avg = weighted_sum / weight_total
            trust_adjusted_rating = round(
                (effective_c * pure_weighted_avg * 0.96 + weighted_sum)
                / (effective_c + weight_total),
                2,
            )
        else:
            trust_adjusted_rating = round(self.global_mean_m, 2)

        trust_adjusted_rating = max(1.0, min(5.0, trust_adjusted_rating))
        rating_inflation_delta = round(raw_avg_rating - trust_adjusted_rating, 2)

        # 3. Tính hồ sơ 6 khía cạnh ABSA của sản phẩm
        aspect_profile: Dict[str, Dict[str, Any]] = {}
        for asp in self.aspects:
            meta = ASPECT_METADATA[asp]
            w_tot = aspect_weight_total[asp]
            cnts = aspect_polarity_counts[asp]
            if w_tot > 0:
                asp_score_5 = round(aspect_weighted_sum[asp] / w_tot, 2)
            else:
                # Nếu khía cạnh ít được nhắc trực tiếp, lấy xấp xỉ theo điểm thực chất
                asp_score_5 = round(trust_adjusted_rating * 0.95, 2)
            asp_score_5 = max(1.0, min(5.0, asp_score_5))

            aspect_profile[asp] = {
                "aspect_code": asp,
                "aspect_name_vi": meta["name_vi"],
                "icon": meta["icon"],
                "score_5": asp_score_5,
                "score_100": round((asp_score_5 / 5.0) * 100, 1),
                "mentioned_count": cnts["MENTIONED"],
                "positive_count": cnts["POSITIVE"],
                "neutral_count": cnts["NEUTRAL"],
                "negative_count": cnts["NEGATIVE"],
            }

        # 4. Tính tỷ lệ đánh giá ảo & Chỉ số Tín nhiệm Tổng hợp (Product Trust Score 0-100)
        authentic_count = label_counts["AUTHENTIC"]
        seeding_count = label_counts["SEEDING"]
        spam_count = label_counts["SPAM_REWARD"]
        attack_count = label_counts["UNVERIFIED_ATTACK"]

        fake_count = seeding_count + spam_count + attack_count
        fake_ratio = round(fake_count / total_reviews, 4)
        seeding_ratio = round(seeding_count / total_reviews, 4)
        spam_reward_ratio = round(spam_count / total_reviews, 4)
        authentic_ratio = round(authentic_count / total_reviews, 4)

        avg_consistency = (
            sum(consistency_scores) / len(consistency_scores)
            if consistency_scores
            else 0.65
        )
        authenticity_aspect_score = aspect_profile["AUTHENTICITY"]["score_5"] / 5.0
        quality_aspect_score = aspect_profile["QUALITY"]["score_5"] / 5.0

        # Công thức Mục 3.3: Product Trust Score
        base_trust = 100.0 * (
            0.38 * (trust_adjusted_rating / 5.0)
            + 0.27 * (1.0 - fake_ratio)
            + 0.15 * avg_consistency
            + 0.12 * authenticity_aspect_score
            + 0.08 * quality_aspect_score
        )
        # Phạt bổ sung nếu tỷ lệ Seeding bơm thổi quá cao (>= 30%)
        seeding_penalty = max(0.0, (seeding_ratio - 0.20) * 38.0)
        inflation_penalty = max(0.0, rating_inflation_delta * 7.5)

        trust_score = round(max(12.0, min(99.0, base_trust - seeding_penalty - inflation_penalty)), 1)

        if trust_score >= 82.0 and seeding_ratio < 0.22:
            trust_tier = "DIAMOND_TRUST"
        elif trust_score >= 68.0 and seeding_ratio < 0.35:
            trust_tier = "VERIFIED_GOOD"
        elif trust_score >= 50.0:
            trust_tier = "SEEDING_WARNING"
        else:
            trust_tier = "HIGH_RISK"

        # 5. Sinh nhận định tổng hợp tự động từ AI (AI Executive Verdict)
        sorted_aspects = sorted(
            aspect_profile.values(),
            key=lambda x: (x["mentioned_count"] > 0, x["score_5"]),
            reverse=True,
        )
        top_strengths = [a for a in sorted_aspects if a["score_5"] >= 4.0][:2]
        weaknesses = [a for a in sorted_aspects if a["score_5"] < 3.5]

        verdict_parts: List[str] = []
        if rating_inflation_delta >= 0.45:
            verdict_parts.append(
                f"⚠️ Cảnh báo: Điểm hiển thị gốc ({raw_avg_rating}★) bị thổi phồng +{rating_inflation_delta}★ so với chất lượng thực ({trust_adjusted_rating}★) do có {round(fake_ratio*100)}% bình luận Seeding/Spam."
            )
        else:
            verdict_parts.append(
                f"✅ Độ tin cậy tốt: {round(authentic_ratio*100)}% đánh giá là từ người mua thực chất, điểm thực tế đạt {trust_adjusted_rating}★/5.0."
            )

        if top_strengths:
            str_names = ", ".join([f"{a['aspect_name_vi']} ({a['score_5']}★)" for a in top_strengths])
            verdict_parts.append(f"Điểm mạnh nổi bật: {str_names}.")
        if weaknesses:
            weak_names = ", ".join([f"{a['aspect_name_vi']} ({a['score_5']}★)" for a in weaknesses])
            verdict_parts.append(f"Điểm cần lưu ý: {weak_names}.")

        return {
            **product_info,
            "total_reviews": total_reviews,
            "label_counts": label_counts,
            "authentic_ratio": authentic_ratio,
            "fake_ratio": fake_ratio,
            "seeding_ratio": seeding_ratio,
            "spam_reward_ratio": spam_reward_ratio,
            "raw_avg_rating": raw_avg_rating,
            "trust_adjusted_rating": trust_adjusted_rating,
            "rating_inflation_delta": rating_inflation_delta,
            "trust_score": trust_score,
            "trust_tier": trust_tier,
            "trust_tier_vi": TRUST_TIERS[trust_tier]["name_vi"],
            "trust_badge_color": TRUST_TIERS[trust_tier]["badge_color"],
            "aspect_profile": aspect_profile,
            "ai_verdict": " ".join(verdict_parts),
        }

    def recommend_products(
        self,
        evaluated_products: List[Dict[str, Any]],
        aspect_weights: Optional[Dict[str, float]] = None,
        category: Optional[str] = None,
        platform: Optional[str] = None,
        min_trust_score: float = 0.0,
    ) -> List[Dict[str, Any]]:
        """
        Tái xếp hạng & Đề xuất sản phẩm dựa trên Vector trọng số ưu tiên 6 khía cạnh của người dùng
        kết hợp với Chỉ số Tín nhiệm (Trust Score).
        """
        if not aspect_weights:
            aspect_weights = {a: 1.0 for a in self.aspects}

        total_w = sum(max(0.0, float(v)) for v in aspect_weights.values())
        if total_w <= 0:
            norm_weights = {a: 1.0 / len(self.aspects) for a in self.aspects}
        else:
            norm_weights = {
                a: max(0.0, float(aspect_weights.get(a, 0.0))) / total_w
                for a in self.aspects
            }

        candidates: List[Dict[str, Any]] = []
        for prod in evaluated_products:
            if category and category != "ALL" and prod.get("category") != category:
                continue
            if platform and platform != "ALL" and prod.get("platform") != platform:
                continue
            if float(prod.get("trust_score", 0.0)) < min_trust_score:
                continue

            asp_prof = prod.get("aspect_profile", {})
            weighted_aspect_score_100 = 0.0
            top_matched_aspects: List[str] = []

            # Sắp xếp các khía cạnh người dùng ưu tiên cao nhất
            user_top_aspects = sorted(
                norm_weights.items(), key=lambda x: x[1], reverse=True
            )

            for asp, w in norm_weights.items():
                sc_100 = float(asp_prof.get(asp, {}).get("score_100", 75.0))
                weighted_aspect_score_100 += w * sc_100

            for asp, w in user_top_aspects[:3]:
                if w >= 0.15 and asp in asp_prof:
                    a_info = asp_prof[asp]
                    top_matched_aspects.append(
                        f"{a_info['aspect_name_vi']}: {a_info['score_5']}★"
                    )

            trust_sc = float(prod.get("trust_score", 50.0))
            # Công thức 3.4: RecScore(p | theta) = 0.55 * AspectMatchScore + 0.45 * TrustScore
            rec_score = round(0.55 * weighted_aspect_score_100 + 0.45 * trust_sc, 1)

            recommendation_reason = (
                f"Đạt {rec_score}/100 điểm phù hợp (Điểm khớp khía cạnh: {round(weighted_aspect_score_100, 1)}/100, "
                f"Độ tín nhiệm chống Seeding: {trust_sc}/100). "
                f"Nổi bật ở khía cạnh bạn ưu tiên: {', '.join(top_matched_aspects)}."
            )

            candidates.append({
                **prod,
                "aspect_match_score": round(weighted_aspect_score_100, 1),
                "recommendation_score": rec_score,
                "recommendation_reason": recommendation_reason,
                "applied_weights": {k: round(v * 100, 1) for k, v in norm_weights.items()},
            })

        candidates.sort(key=lambda x: x["recommendation_score"], reverse=True)
        for rank_idx, item in enumerate(candidates, start=1):
            item["recommendation_rank"] = rank_idx

        return candidates


# Singleton instance
trust_recommender = BayesianTrustRecommender()
