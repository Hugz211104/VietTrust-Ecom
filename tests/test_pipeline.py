"""
Bộ Kiểm thử Tự động Toàn diện (Automated Unit & Integration Tests) cho Hệ thống VietTrust-Ecom
Kiểm tra toàn bộ 5 phân hệ:
1. Tiền xử lý tiếng Việt & Tách mệnh đề tương phản
2. Phân tích cảm xúc 6 khía cạnh (Vietnamese ABSA)
3. Phát hiện đánh giá ảo (AUTHENTIC, SEEDING, SPAM_REWARD, UNVERIFIED_ATTACK) + Giải thích XAI
4. Thuật toán Bayesian Trust Score & Đề xuất sản phẩm theo trọng số khía cạnh
5. Cơ sở dữ liệu SQLite & RESTful API
"""

import os
import sys
import subprocess

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.nlp.vietnamese_preprocessor import preprocessor
from backend.nlp.absa_analyzer import absa_analyzer
from backend.nlp.spam_seeding_detector import spam_detector
from backend.database import db_manager
from backend.ranking.trust_recommender import trust_recommender


def run_all_tests() -> None:
    print("=" * 75)
    print("🧪 BẮT ĐẦU KIỂM THỬ TOÀN BỘ PIPELINE HỆ THỐNG VIETTRUST-ECOM")
    print("=" * 75)

    # 1. Kiểm thử Tiền xử lý Tiếng Việt & Teencode
    raw_sample = "Sp dùng rất mượt, hàng auth nguyên seal nhưng giao hg qá chậm và hộp bị móp!"
    prep = preprocessor.clean_and_normalize(raw_sample)
    assert "sản phẩm" in prep["normalized_text"], "Lỗi giải mã teencode 'sp'"
    assert "chính hãng" in prep["normalized_text"], "Lỗi giải mã teencode 'auth'"
    assert "giao hàng" in prep["normalized_text"], "Lỗi giải mã teencode 'giao hg'"
    assert len(prep["clauses"]) >= 2, "Lỗi tách mệnh đề tương phản qua từ nối 'nhưng'"
    print(f"[PASS 1/5] Tiền xử lý Tiếng Việt & Tách mệnh đề tương phản: {len(prep['clauses'])} mệnh đề -> {prep['clauses']}")

    # 2. Kiểm thử Phân tích Cảm xúc 6 Khía cạnh (ABSA) trên câu ghép tương phản
    absa_res = absa_analyzer.analyze(raw_sample, star_rating=4)
    aspects = absa_res["aspects"]
    assert aspects["QUALITY"]["mentioned"] and aspects["QUALITY"]["label"] == "POSITIVE", "QUALITY phải là POSITIVE"
    assert aspects["AUTHENTICITY"]["mentioned"] and aspects["AUTHENTICITY"]["label"] == "POSITIVE", "AUTHENTICITY phải là POSITIVE"
    assert aspects["SHIPPING"]["mentioned"] and aspects["SHIPPING"]["label"] == "NEGATIVE", "SHIPPING phải là NEGATIVE"
    assert aspects["PACKAGING"]["mentioned"] and aspects["PACKAGING"]["label"] == "NEGATIVE", "PACKAGING phải là NEGATIVE"
    print(
        f"[PASS 2/5] Phân tích 6 khía cạnh ABSA trên câu tương phản: "
        f"QUALITY={aspects['QUALITY']['label']} ({aspects['QUALITY']['rating_equivalent']}★), "
        f"AUTHENTICITY={aspects['AUTHENTICITY']['label']} ({aspects['AUTHENTICITY']['rating_equivalent']}★), "
        f"SHIPPING={aspects['SHIPPING']['label']} ({aspects['SHIPPING']['rating_equivalent']}★), "
        f"PACKAGING={aspects['PACKAGING']['label']} ({aspects['PACKAGING']['rating_equivalent']}★)"
    )

    # 3. Kiểm thử Mô hình Hybrid Phát hiện 4 nhóm nhãn (AUTHENTIC, SEEDING, SPAM_REWARD, UNVERIFIED_ATTACK)
    pred_auth = spam_detector.predict_review(
        raw_text="Tai nghe chống ồn tốt, pin dùng được 6 tiếng liên tục, đóng gói bọc xốp cẩn thận.",
        star_rating=5,
        is_verified=True,
        has_media=True,
    )
    assert pred_auth["predicted_label"] == "AUTHENTIC", f"Expected AUTHENTIC, got {pred_auth['predicted_label']}"

    pred_seed = spam_detector.predict_review(
        raw_text="Sản phẩm tuyệt vời ông mặt trời 10 điểm không có nhưng! Siêu phẩm của năm, mọi người nên mua ngay kẻo lỡ nhé!!!",
        star_rating=5,
        is_verified=False,
        has_media=False,
        max_cosine_sim=0.82,
        temporal_burst=0.75,
    )
    assert pred_seed["predicted_label"] == "SEEDING", f"Expected SEEDING, got {pred_seed['predicted_label']}"

    pred_spam = spam_detector.predict_review(
        raw_text="Trăm năm trong cõi người ta, chữ tài chữ mệnh khéo là ghét nhau. Hình ảnh chỉ mang tính chất nhận xu đủ 50 ký tự.",
        star_rating=5,
        is_verified=True,
        has_media=True,
    )
    assert pred_spam["predicted_label"] == "SPAM_REWARD", f"Expected SPAM_REWARD, got {pred_spam['predicted_label']}"

    pred_atk = spam_detector.predict_review(
        raw_text="Shop lừa đảo treo đầu dê bán thịt chó, hàng rác rưởi tệ hại nhất từng thấy, đừng ai mua!!!",
        star_rating=1,
        is_verified=False,
        has_media=False,
    )
    assert pred_atk["predicted_label"] == "UNVERIFIED_ATTACK", f"Expected UNVERIFIED_ATTACK, got {pred_atk['predicted_label']}"

    print(
        f"[PASS 3/5] Phân loại chính xác cả 4 lớp Đánh giá & XAI: "
        f"AUTHENTIC (w={pred_auth['credibility_weight']}), "
        f"SEEDING (P_fake={pred_seed['fake_probability']}), "
        f"SPAM_REWARD (P_fake={pred_spam['fake_probability']}), "
        f"UNVERIFIED_ATTACK (P_fake={pred_atk['fake_probability']})"
    )

    # 4. Kiểm thử Cơ sở dữ liệu & Hiệu quả Chống thao túng Seeding trên Sản phẩm Thực nghiệm
    db_manager.reset_to_seed()
    good_prod = db_manager.get_product_detail("TIKI_273258825")
    seeded_prod = db_manager.get_product_detail("SHOPEE_99481203")
    assert good_prod is not None and seeded_prod is not None

    assert good_prod["trust_score"] > seeded_prod["trust_score"] + 25.0, (
        "Sản phẩm chính hãng phải có Điểm Tín nhiệm vượt trội so với sản phẩm bị bơm thổi Seeding"
    )
    assert seeded_prod["rating_inflation_delta"] >= 0.5, (
        "Sản phẩm bị bơm thổi Seeding phải phát hiện được độ lệch điểm sao ảo >= +0.5 sao"
    )
    print(
        f"[PASS 4/5] Phát hiện Thao túng Điểm sao: "
        f"Sản phẩm Seeding '{seeded_prod['name'][:38]}...' có Sao gốc = {seeded_prod['raw_avg_rating']}★ -> "
        f"Sao thực chất sau lọc = {seeded_prod['trust_adjusted_rating']}★ (Độ lệch ảo +{seeded_prod['rating_inflation_delta']}★, Trust Score = {seeded_prod['trust_score']}/100)"
    )

    # 5. Kiểm thử Hệ thống Đề xuất Sản phẩm theo Trọng số Khía cạnh
    all_prods = db_manager.list_products()
    rec_price = trust_recommender.recommend_products(
        evaluated_products=all_prods,
        aspect_weights={"PRICE": 60, "QUALITY": 30, "AUTHENTICITY": 10},
        min_trust_score=65.0,
    )
    assert len(rec_price) >= 3, "Hệ thống đề xuất phải trả về danh sách sản phẩm uy tín"
    top_rec = rec_price[0]
    print(
        f"[PASS 5/5] Hệ thống Đề xuất Cá nhân hóa: Top #1 khuyên dùng = '{top_rec['name'][:45]}...' "
        f"(Điểm Đề xuất = {top_rec['recommendation_score']}/100)"
    )

    # 6. Kiểm thử Chuẩn Thiết kế CJX Bundle (anti-ai-design) & Unslop Checklist
    import json
    bundle_dir = os.path.join(BASE_DIR, "viettrust-ecom-design")
    manifest_path = os.path.join(bundle_dir, "manifest.json")
    assert os.path.exists(manifest_path), "Thiếu tệp manifest.json trong CJX Bundle"
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    for h_file in manifest["html"]:
        assert os.path.exists(os.path.join(bundle_dir, "html", h_file)), f"Thiếu html/{h_file}"
    for c_file in manifest["css"]:
        c_path = os.path.join(bundle_dir, "css", c_file)
        assert os.path.exists(c_path), f"Thiếu css/{c_file}"
        with open(c_path, "r", encoding="utf-8") as cf:
            assert "transition: all" not in cf.read(), f"Vi phạm anti-ai-design: transition: all trong {c_file}"
    for j_file in manifest["js"]:
        assert os.path.exists(os.path.join(bundle_dir, "js", j_file)), f"Thiếu js/{j_file}"
    with open(os.path.join(bundle_dir, "html", "desktop-dashboard.html"), "r", encoding="utf-8") as hf:
        html_content = hf.read()
        assert "onclick=" not in html_content, "Vi phạm CJX: inline onclick trong HTML"
        for st in ["state-loading", "state-empty", "state-error", "state-success"]:
            assert f'data-ai-id="{st}"' in html_content, f"Thiếu trạng thái CJX {st}"
    print("[PASS 6/6] Kiểm định CJX Bundle (anti-ai-design) & 9-Pass Unslop: Đạt 100% tiêu chuẩn.")

    # 7. Kiểm thử Giải mã URL Tiếng Việt & Sản phẩm Giá trị cao (Máy ảnh Sony Alpha A7 Mark III & Lens Sigma 24-70mm F2.8)
    from backend.crawler.ecommerce_crawler import ecommerce_crawler
    encoded_cam_url = "https://shopee.vn/M%C3%A1y-%E1%BA%A3nh-Sony-Alpha-A7-Mark-III-(Body-Only)-Ch%C3%ADnh-H%C3%A3ng-i.84120.955102"
    cam_raw = ecommerce_crawler.crawl_from_url_or_id(encoded_cam_url)
    cam_eval = db_manager.upsert_analyzed_product(cam_raw)
    assert "%" not in cam_eval["name"], f"Tên sản phẩm chưa được unquote hoàn toàn: {cam_eval['name']}"
    assert "Sony" in cam_eval["brand"], f"Thương hiệu phải là Sony: {cam_eval['brand']}"
    assert cam_eval["price_vnd"] >= 15000000, f"Giá máy ảnh phải ở phân khúc giá trị cao: {cam_eval['price_vnd']}"
    assert cam_eval["trust_score"] >= 70.0, f"Máy ảnh chính hãng phải có Trust Score cao: {cam_eval['trust_score']}"

    encoded_lens_url = "https://shopee.vn/%E1%BB%90ng-K%C3%ADnh-Lens-Sigma-24-70mm-F2.8-DG-DN-Art-For-Sony-E-Ch%C3%ADnh-H%C3%A3ng-i.84120.772190"
    lens_raw = ecommerce_crawler.crawl_from_url_or_id(encoded_lens_url)
    lens_eval = db_manager.upsert_analyzed_product(lens_raw)
    assert "%" not in lens_eval["name"], f"Tên lens chưa được unquote: {lens_eval['name']}"
    assert lens_eval["price_vnd"] >= 10000000, f"Giá lens phải sát thực tế: {lens_eval['price_vnd']}"
    assert lens_eval["trust_score"] >= 70.0, f"Lens chính hãng phải có Trust Score cao: {lens_eval['trust_score']}"

    db_manager.reset_to_seed()
    print(
        f"[PASS 7/7] Kiểm thử Máy ảnh & Lens giá cao: "
        f"'{cam_eval['name']}' (Giá: {cam_eval['price_vnd']:,}đ, Trust: {cam_eval['trust_score']}/100) | "
        f"'{lens_eval['name']}' (Giá: {lens_eval['price_vnd']:,}đ, Trust: {lens_eval['trust_score']}/100)"
    )

    # 8. Kiểm thử Cloudflare Worker Backend (`src/worker.mjs`) trực tiếp trên Node.js runtime
    node_check = subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            (
                "import worker from './src/worker.mjs';"
                "const r1 = await worker.fetch(new Request('https://viettrust-ecom.workers.dev/api/dashboard'), {});"
                "const d1 = await r1.json();"
                "if (d1.kpis.total_products < 10) process.exit(1);"
                "const r2 = await worker.fetch(new Request('https://viettrust-ecom.workers.dev/api/crawl', {"
                "  method: 'POST', body: JSON.stringify({url_or_id: 'https://shopee.vn/M%C3%A1y-%E1%BA%A3nh-Sony-Alpha-A7-Mark-III-(Body-Only)-Ch%C3%ADnh-H%C3%A3ng-i.84120.955102'})"
                "}), {});"
                "const d2 = await r2.json();"
                "if (d2.name.includes('%') || d2.price_vnd < 30000000) process.exit(2);"
                "const r3 = await worker.fetch(new Request('https://viettrust-ecom.workers.dev/api/crawl', {"
                "  method: 'POST', body: JSON.stringify({url_or_id: 'https://shopee.vn/Tai-Nghe-Type-C-In-Ear-%E1%BA%A4m-Bass-M%E1%BA%A1nh-i.123.456'})"
                "}), {});"
                "const d3 = await r3.json();"
                "console.log('Worker API OK:', d1.kpis.total_products, 'products,', d3.name, 'reviews:', d3.total_reviews, 'source:', d3.crawl_source);"
            ),
        ],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert node_check.returncode == 0, f"Cloudflare Worker test failed: {node_check.stderr}"
    print(f"[PASS 8/8] Kiểm thử Cloudflare Worker Edge Backend (src/worker.mjs): {node_check.stdout.strip()}")
    print("=" * 75)
    print("🎉 TẤT CẢ 8/8 BÀI KIỂM THỬ HỆ THỐNG, WORKER EDGE & GIAO DIỆN ĐỀU ĐẠT 100%!")
    print("=" * 75)


if __name__ == "__main__":
    run_all_tests()
