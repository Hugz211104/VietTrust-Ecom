"""
Phân hệ Quản lý Cơ sở Dữ liệu Quan hệ SQLite (Database Persistence Layer)
Lưu trữ toàn bộ Sản phẩm, Bình luận gốc, Kết quả phát hiện Spam/Seeding,
Giải thích XAI, Điểm cảm xúc 6 khía cạnh ABSA và Chỉ số Tín nhiệm Bayesian.
"""

import os
import json
import sqlite3
from typing import Dict, List, Any, Optional

from data.seed_ecommerce_dataset import INITIAL_PRODUCTS_DATASET
from backend.nlp.spam_seeding_detector import spam_detector
from backend.ranking.trust_recommender import trust_recommender


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "viettrust_ecom.db")


class VietTrustDatabase:
    """
    Quản lý lưu trữ SQLite cho hệ thống VietTrust-Ecom.
    """

    def __init__(self, db_path: str = DB_PATH) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_schema()
        self._seed_if_empty()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        conn = self._get_connection()
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                platform TEXT NOT NULL,
                category TEXT NOT NULL,
                brand TEXT,
                shop_name TEXT,
                price_vnd INTEGER DEFAULT 0,
                url TEXT,
                crawl_source TEXT,
                total_reviews INTEGER DEFAULT 0,
                raw_avg_rating REAL DEFAULT 0.0,
                trust_adjusted_rating REAL DEFAULT 0.0,
                rating_inflation_delta REAL DEFAULT 0.0,
                trust_score REAL DEFAULT 0.0,
                trust_tier TEXT,
                trust_tier_vi TEXT,
                trust_badge_color TEXT,
                authentic_ratio REAL DEFAULT 0.0,
                fake_ratio REAL DEFAULT 0.0,
                seeding_ratio REAL DEFAULT 0.0,
                spam_reward_ratio REAL DEFAULT 0.0,
                label_counts_json TEXT,
                aspect_profile_json TEXT,
                ai_verdict TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                review_id TEXT PRIMARY KEY,
                product_id TEXT NOT NULL,
                author_name TEXT,
                star_rating INTEGER NOT NULL,
                raw_text TEXT NOT NULL,
                normalized_text TEXT,
                is_verified_purchase INTEGER DEFAULT 1,
                has_media INTEGER DEFAULT 0,
                created_at TEXT,
                predicted_label TEXT NOT NULL,
                predicted_label_vi TEXT,
                badge_color TEXT,
                is_suspicious INTEGER DEFAULT 0,
                authentic_probability REAL DEFAULT 1.0,
                fake_probability REAL DEFAULT 0.0,
                credibility_weight REAL DEFAULT 1.0,
                class_probabilities_json TEXT,
                explanation_reasons_json TEXT,
                behavioral_features_json TEXT,
                absa_json TEXT,
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        """)

        conn.commit()
        conn.close()

    def upsert_analyzed_product(self, raw_product: Dict[str, Any]) -> Dict[str, Any]:
        """
        Thực thi toàn bộ Pipeline AI (Tiền xử lý -> Phát hiện Spam/Seeding -> 6-Aspect ABSA -> Bayesian Trust Score)
        trên một sản phẩm và lưu kết quả vào SQLite.
        """
        raw_reviews = raw_product.get("reviews", [])
        analyzed_reviews = spam_detector.analyze_product_reviews(raw_reviews)

        product_info = {
            "product_id": raw_product["product_id"],
            "name": raw_product["name"],
            "platform": raw_product.get("platform", "Tiki"),
            "category": raw_product.get("category", "Thiết bị Điện tử & Công nghệ"),
            "brand": raw_product.get("brand", "Official"),
            "shop_name": raw_product.get("shop_name", "Official Store"),
            "price_vnd": int(raw_product.get("price_vnd", 0)),
            "url": raw_product.get("url", ""),
            "crawl_source": raw_product.get("crawl_source", "DATASET"),
        }

        evaluated_product = trust_recommender.evaluate_product(product_info, analyzed_reviews)

        conn = self._get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT OR REPLACE INTO products (
                product_id, name, platform, category, brand, shop_name, price_vnd, url, crawl_source,
                total_reviews, raw_avg_rating, trust_adjusted_rating, rating_inflation_delta,
                trust_score, trust_tier, trust_tier_vi, trust_badge_color,
                authentic_ratio, fake_ratio, seeding_ratio, spam_reward_ratio,
                label_counts_json, aspect_profile_json, ai_verdict, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            evaluated_product["product_id"],
            evaluated_product["name"],
            evaluated_product["platform"],
            evaluated_product["category"],
            evaluated_product["brand"],
            evaluated_product["shop_name"],
            evaluated_product["price_vnd"],
            evaluated_product["url"],
            evaluated_product["crawl_source"],
            evaluated_product["total_reviews"],
            evaluated_product["raw_avg_rating"],
            evaluated_product["trust_adjusted_rating"],
            evaluated_product["rating_inflation_delta"],
            evaluated_product["trust_score"],
            evaluated_product["trust_tier"],
            evaluated_product["trust_tier_vi"],
            evaluated_product["trust_badge_color"],
            evaluated_product["authentic_ratio"],
            evaluated_product["fake_ratio"],
            evaluated_product["seeding_ratio"],
            evaluated_product["spam_reward_ratio"],
            json.dumps(evaluated_product["label_counts"], ensure_ascii=False),
            json.dumps(evaluated_product["aspect_profile"], ensure_ascii=False),
            evaluated_product["ai_verdict"],
        ))

        # Xóa bình luận cũ của sản phẩm này trước khi ghi mới
        cur.execute("DELETE FROM reviews WHERE product_id = ?", (evaluated_product["product_id"],))

        for rev in analyzed_reviews:
            cur.execute("""
                INSERT OR REPLACE INTO reviews (
                    review_id, product_id, author_name, star_rating, raw_text, normalized_text,
                    is_verified_purchase, has_media, created_at,
                    predicted_label, predicted_label_vi, badge_color, is_suspicious,
                    authentic_probability, fake_probability, credibility_weight,
                    class_probabilities_json, explanation_reasons_json, behavioral_features_json, absa_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                rev["review_id"],
                evaluated_product["product_id"],
                rev["author_name"],
                rev["star_rating"],
                rev["raw_text"],
                rev["normalized_text"],
                1 if rev["is_verified_purchase"] else 0,
                1 if rev["has_media"] else 0,
                rev["created_at"],
                rev["predicted_label"],
                rev["predicted_label_vi"],
                rev["badge_color"],
                1 if rev["is_suspicious"] else 0,
                rev["authentic_probability"],
                rev["fake_probability"],
                rev["credibility_weight"],
                json.dumps(rev["class_probabilities"], ensure_ascii=False),
                json.dumps(rev["explanation_reasons"], ensure_ascii=False),
                json.dumps(rev["behavioral_features"], ensure_ascii=False),
                json.dumps(rev["absa"], ensure_ascii=False),
            ))

        conn.commit()
        conn.close()

        evaluated_product["reviews"] = analyzed_reviews
        return evaluated_product

    def _seed_if_empty(self) -> None:
        conn = self._get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM products")
        count = cur.fetchone()[0]
        conn.close()

        if count == 0:
            for prod in INITIAL_PRODUCTS_DATASET:
                self.upsert_analyzed_product(prod)

    def reset_to_seed(self) -> None:
        conn = self._get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM reviews")
        cur.execute("DELETE FROM products")
        conn.commit()
        conn.close()
        for prod in INITIAL_PRODUCTS_DATASET:
            self.upsert_analyzed_product(prod)

    def _row_to_product(self, row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "product_id": row["product_id"],
            "name": row["name"],
            "platform": row["platform"],
            "category": row["category"],
            "brand": row["brand"],
            "shop_name": row["shop_name"],
            "price_vnd": row["price_vnd"],
            "url": row["url"],
            "crawl_source": row["crawl_source"],
            "total_reviews": row["total_reviews"],
            "raw_avg_rating": row["raw_avg_rating"],
            "trust_adjusted_rating": row["trust_adjusted_rating"],
            "rating_inflation_delta": row["rating_inflation_delta"],
            "trust_score": row["trust_score"],
            "trust_tier": row["trust_tier"],
            "trust_tier_vi": row["trust_tier_vi"],
            "trust_badge_color": row["trust_badge_color"],
            "authentic_ratio": row["authentic_ratio"],
            "fake_ratio": row["fake_ratio"],
            "seeding_ratio": row["seeding_ratio"],
            "spam_reward_ratio": row["spam_reward_ratio"],
            "label_counts": json.loads(row["label_counts_json"] or "{}"),
            "aspect_profile": json.loads(row["aspect_profile_json"] or "{}"),
            "ai_verdict": row["ai_verdict"],
        }

    def _row_to_review(self, row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "review_id": row["review_id"],
            "product_id": row["product_id"],
            "author_name": row["author_name"],
            "star_rating": row["star_rating"],
            "raw_text": row["raw_text"],
            "normalized_text": row["normalized_text"],
            "is_verified_purchase": bool(row["is_verified_purchase"]),
            "has_media": bool(row["has_media"]),
            "created_at": row["created_at"],
            "predicted_label": row["predicted_label"],
            "predicted_label_vi": row["predicted_label_vi"],
            "badge_color": row["badge_color"],
            "is_suspicious": bool(row["is_suspicious"]),
            "authentic_probability": row["authentic_probability"],
            "fake_probability": row["fake_probability"],
            "credibility_weight": row["credibility_weight"],
            "class_probabilities": json.loads(row["class_probabilities_json"] or "{}"),
            "explanation_reasons": json.loads(row["explanation_reasons_json"] or "[]"),
            "behavioral_features": json.loads(row["behavioral_features_json"] or "{}"),
            "absa": json.loads(row["absa_json"] or "{}"),
        }

    def list_products(self) -> List[Dict[str, Any]]:
        conn = self._get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products ORDER BY trust_score DESC")
        rows = cur.fetchall()
        conn.close()
        return [self._row_to_product(r) for r in rows]

    def get_product_detail(self, product_id: str) -> Optional[Dict[str, Any]]:
        conn = self._get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
        prod_row = cur.fetchone()
        if not prod_row:
            conn.close()
            return None

        prod = self._row_to_product(prod_row)
        cur.execute(
            "SELECT * FROM reviews WHERE product_id = ? ORDER BY created_at DESC",
            (product_id,),
        )
        rev_rows = cur.fetchall()
        conn.close()

        prod["reviews"] = [self._row_to_review(r) for r in rev_rows]
        return prod

    def get_dashboard_overview(self) -> Dict[str, Any]:
        products = self.list_products()
        total_products = len(products)
        total_reviews = sum(p["total_reviews"] for p in products)

        agg_labels = {
            "AUTHENTIC": 0,
            "SEEDING": 0,
            "SPAM_REWARD": 0,
            "UNVERIFIED_ATTACK": 0,
        }
        for p in products:
            for k, v in p.get("label_counts", {}).items():
                agg_labels[k] = agg_labels.get(k, 0) + int(v)

        fake_reviews_total = (
            agg_labels["SEEDING"]
            + agg_labels["SPAM_REWARD"]
            + agg_labels["UNVERIFIED_ATTACK"]
        )
        avg_trust_score = (
            round(sum(p["trust_score"] for p in products) / total_products, 1)
            if total_products > 0
            else 0.0
        )
        high_risk_products = sum(
            1 for p in products if p["trust_tier"] in ("SEEDING_WARNING", "HIGH_RISK")
        )

        categories = sorted(list({p["category"] for p in products}))
        platforms = sorted(list({p["platform"] for p in products}))

        return {
            "kpis": {
                "total_products": total_products,
                "total_reviews_analyzed": total_reviews,
                "authentic_reviews_count": agg_labels["AUTHENTIC"],
                "fake_or_spam_detected": fake_reviews_total,
                "fake_detection_rate_pct": round((fake_reviews_total / max(1, total_reviews)) * 100, 1),
                "avg_system_trust_score": avg_trust_score,
                "manipulated_products_flagged": high_risk_products,
            },
            "label_distribution": agg_labels,
            "categories": categories,
            "platforms": platforms,
            "leaderboard": products,
        }


# Singleton database instance
db_manager = VietTrustDatabase()
