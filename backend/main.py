"""
FastAPI Backend Server cho Hệ thống VietTrust-Ecom
Cung cấp RESTful API và phục vụ trực tiếp Giao diện Web Dashboard Đồ án Tốt nghiệp.
"""

import os
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.database import db_manager
from backend.crawler.ecommerce_crawler import ecommerce_crawler
from backend.nlp.spam_seeding_detector import spam_detector
from backend.nlp.absa_analyzer import ASPECT_METADATA
from backend.nlp.phobert_trainer import get_phobert_architecture_summary
from backend.ranking.trust_recommender import trust_recommender


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = FastAPI(
    title="VietTrust-Ecom API - Đồ án Tốt nghiệp Đại học",
    description=(
        "Hệ thống Thu thập dữ liệu, Phát hiện đánh giá ảo (Spam/Seeding) và "
        "Phân tích cảm xúc theo khía cạnh (ABSA) nhằm Xếp hạng & Đề xuất sản phẩm uy tín trên sàn TMĐT Việt Nam."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Pydantic Request Schemas
# ============================================================================

class CrawlRequest(BaseModel):
    url_or_id: str = Field(
        ...,
        description="URL sản phẩm Tiki/Shopee/Lazada hoặc mã Product ID của Tiki",
        examples=["https://tiki.vn/tai-nghe-bluetooth-p273258825.html"],
    )


class SingleReviewAnalyzeRequest(BaseModel):
    text: str = Field(
        ...,
        description="Nội dung bình luận tiếng Việt cần kiểm thử AI",
    )
    star_rating: int = Field(default=5, ge=1, le=5)
    is_verified: bool = Field(default=True)
    has_media: bool = Field(default=False)


class AddProductReviewRequest(BaseModel):
    author_name: str = Field(default="Người mua thử nghiệm (Hội đồng)")
    text: str = Field(..., description="Nội dung đánh giá mới")
    star_rating: int = Field(default=5, ge=1, le=5)
    is_verified: bool = Field(default=True)
    has_media: bool = Field(default=False)


class RecommendationRequest(BaseModel):
    aspect_weights: Dict[str, float] = Field(
        default_factory=lambda: {
            "QUALITY": 30.0,
            "AUTHENTICITY": 25.0,
            "PRICE": 20.0,
            "SERVICE": 10.0,
            "PACKAGING": 8.0,
            "SHIPPING": 7.0,
        }
    )
    category: Optional[str] = Field(default="ALL")
    platform: Optional[str] = Field(default="ALL")
    min_trust_score: float = Field(default=0.0, ge=0.0, le=100.0)


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/api/dashboard")
def get_dashboard_overview() -> Dict[str, Any]:
    """Lấy toàn bộ KPI tổng quan, phân bố Spam/Seeding và Bảng xếp hạng Tín nhiệm."""
    data = db_manager.get_dashboard_overview()
    data["aspect_metadata"] = ASPECT_METADATA
    return data


@app.get("/api/products")
def list_products(
    platform: Optional[str] = None,
    category: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Danh sách sản phẩm đã phân tích, sắp xếp theo Trust Score giảm dần."""
    prods = db_manager.list_products()
    if platform and platform != "ALL":
        prods = [p for p in prods if p["platform"].lower() == platform.lower()]
    if category and category != "ALL":
        prods = [p for p in prods if p["category"] == category]
    return prods


@app.get("/api/products/{product_id}")
def get_product_detail(product_id: str) -> Dict[str, Any]:
    """Chi tiết sản phẩm, hồ sơ Radar 6 khía cạnh ABSA và danh sách bình luận kèm nhãn XAI."""
    prod = db_manager.get_product_detail(product_id)
    if not prod:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy sản phẩm {product_id}")
    return prod


@app.post("/api/crawl")
def crawl_and_analyze_product(req: CrawlRequest) -> Dict[str, Any]:
    """
    Thu thập dữ liệu trực tiếp từ URL/ID sản phẩm (hỗ trợ Tiki Public API v2 thời gian thực + Shopee/Lazada),
    chạy toàn bộ mô hình phát hiện Spam/Seeding + 6-Aspect ABSA + Bayesian Trust Score và lưu vào CSDL.
    """
    url_or_id = req.url_or_id.strip()
    if not url_or_id:
        raise HTTPException(status_code=400, detail="Vui lòng nhập URL hoặc Product ID hợp lệ.")

    raw_product = ecommerce_crawler.crawl_from_url_or_id(url_or_id)
    evaluated = db_manager.upsert_analyzed_product(raw_product)
    return evaluated


@app.post("/api/products/{product_id}/reviews")
def add_review_to_product(product_id: str, req: AddProductReviewRequest) -> Dict[str, Any]:
    """
    Thêm một bình luận mới vào sản phẩm để demo trực tiếp sự thay đổi của
    nhãn Spam/Seeding, điểm 6 khía cạnh ABSA và điểm Bayesian Trust Score.
    """
    prod = db_manager.get_product_detail(product_id)
    if not prod:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy sản phẩm {product_id}")

    existing_reviews = [
        {
            "review_id": r["review_id"],
            "author_name": r["author_name"],
            "rating": r["star_rating"],
            "text": r["raw_text"],
            "is_verified": r["is_verified_purchase"],
            "has_media": r["has_media"],
            "created_at": r["created_at"],
        }
        for r in prod.get("reviews", [])
    ]

    new_rev = {
        "review_id": f"live_{uuid.uuid4().hex[:8]}",
        "author_name": req.author_name.strip() or "Người mua thử nghiệm",
        "rating": req.star_rating,
        "text": req.text.strip(),
        "is_verified": req.is_verified,
        "has_media": req.has_media,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    existing_reviews.insert(0, new_rev)

    raw_product = {
        "product_id": prod["product_id"],
        "name": prod["name"],
        "platform": prod["platform"],
        "category": prod["category"],
        "brand": prod["brand"],
        "shop_name": prod["shop_name"],
        "price_vnd": prod["price_vnd"],
        "url": prod["url"],
        "crawl_source": prod["crawl_source"],
        "reviews": existing_reviews,
    }
    return db_manager.upsert_analyzed_product(raw_product)


@app.post("/api/analyze-review")
def analyze_single_review(req: SingleReviewAnalyzeRequest) -> Dict[str, Any]:
    """
    Phòng thí nghiệm AI trực tiếp (AI Sandbox):
    Phân tích 1 câu bình luận tiếng Việt bất kỳ, trả về quá trình chuẩn hóa Teencode,
    tách mệnh đề tương phản, 22 đặc trưng hành vi, xác suất Spam/Seeding, giải thích XAI và 6 khía cạnh ABSA.
    """
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Nội dung bình luận không được để trống.")

    result = spam_detector.predict_review(
        raw_text=req.text,
        star_rating=req.star_rating,
        is_verified=req.is_verified,
        has_media=req.has_media,
    )
    return result


@app.post("/api/recommend")
def get_personalized_recommendations(req: RecommendationRequest) -> Dict[str, Any]:
    """
    Đề xuất & Tái xếp hạng sản phẩm cá nhân hóa dựa trên trọng số 6 khía cạnh của người mua
    kết hợp với Chỉ số Tín nhiệm chống Seeding.
    """
    products = db_manager.list_products()
    ranked = trust_recommender.recommend_products(
        evaluated_products=products,
        aspect_weights=req.aspect_weights,
        category=req.category,
        platform=req.platform,
        min_trust_score=req.min_trust_score,
    )
    return {
        "total_matched": len(ranked),
        "recommendations": ranked,
    }


@app.get("/api/experiments")
def get_thesis_experiments() -> Dict[str, Any]:
    """
    Lấy dữ liệu báo cáo thực nghiệm khoa học cho Đồ án Tốt nghiệp:
    - Confusion Matrix, Precision, Recall, Macro-F1 trên 4 lớp
    - Bảng Ablation Study so sánh các mô hình
    - Thông số kiến trúc Deep Learning PhoBERT-base-v2 Multi-Task
    """
    return {
        "evaluation": spam_detector.evaluation_report,
        "phobert_architecture": get_phobert_architecture_summary(),
        "feature_names": spam_detector.FEATURE_NAMES,
    }


@app.post("/api/reset-demo")
def reset_demo_database() -> Dict[str, Any]:
    """Khôi phục cơ sở dữ liệu về bộ 8 sản phẩm thực nghiệm chuẩn ban đầu."""
    db_manager.reset_to_seed()
    return {"status": "ok", "message": "Đã khôi phục bộ dữ liệu thực nghiệm gốc thành công."}


# ============================================================================
# Static Frontend & CJX Bundle Serving
# ============================================================================

DESIGN_BUNDLE_DIR = os.path.join(BASE_DIR, "viettrust-ecom-design")

if os.path.exists(DESIGN_BUNDLE_DIR):
    app.mount("/css", StaticFiles(directory=os.path.join(DESIGN_BUNDLE_DIR, "css")), name="cjx_css")
    app.mount("/js", StaticFiles(directory=os.path.join(DESIGN_BUNDLE_DIR, "js")), name="cjx_js")
    app.mount("/html", StaticFiles(directory=os.path.join(DESIGN_BUNDLE_DIR, "html")), name="cjx_html")

if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    cjx_path = os.path.join(DESIGN_BUNDLE_DIR, "html", "desktop-dashboard.html")
    if os.path.exists(cjx_path):
        return FileResponse(cjx_path)
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    return FileResponse(index_path)
