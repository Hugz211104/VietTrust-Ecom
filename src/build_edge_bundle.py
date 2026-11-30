"""
Sinh tự động:
1. `src/worker.mjs` (Cloudflare Worker Backend xử lý toàn bộ `/api/*` trên Edge + phục vụ Static Assets)
2. `frontend/js/edge-backend.js` & `viettrust-ecom-design/js/edge-backend.js` (Cơ chế Edge Serverless Fallback
   đảm bảo mọi lệnh `fetch('/api/...')` luôn trả về JSON chuẩn ngay cả khi deploy ở chế độ Static Assets).
"""

import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAPSHOT_PATH = os.path.join(BASE_DIR, "src", "seed_snapshot.json")
CORE_JS_PATH = os.path.join(BASE_DIR, "src", "edge-core.js")

with open(SNAPSHOT_PATH, "r", encoding="utf-8") as f:
    snapshot_data = json.load(f)

with open(CORE_JS_PATH, "r", encoding="utf-8") as f:
    core_js = f.read()

snapshot_json_str = json.dumps(snapshot_data, ensure_ascii=False)

SHARED_ROUTER_JS = """
function createStore() {
  const cloned = JSON.parse(JSON.stringify(SEED_SNAPSHOT));
  return {
    products: cloned.products,
    aspect_metadata: cloned.aspect_metadata,
    experiments: cloned.experiments
  };
}

let activeStore = createStore();

function buildDashboardOverview(store) {
  const products = [...store.products].sort((a, b) => b.trust_score - a.trust_score);
  const totalProducts = products.length;
  const totalReviews = products.reduce((s, p) => s + (p.total_reviews || 0), 0);
  const agg = { AUTHENTIC: 0, SEEDING: 0, SPAM_REWARD: 0, UNVERIFIED_ATTACK: 0 };
  for (const p of products) {
    const lc = p.label_counts || {};
    for (const k of Object.keys(agg)) agg[k] += Number(lc[k] || 0);
  }
  const fakeTotal = agg.SEEDING + agg.SPAM_REWARD + agg.UNVERIFIED_ATTACK;
  const avgTrust = totalProducts
    ? Number((products.reduce((s, p) => s + p.trust_score, 0) / totalProducts).toFixed(1))
    : 0;
  const highRisk = products.filter((p) => p.trust_tier === "SEEDING_WARNING" || p.trust_tier === "HIGH_RISK").length;
  const categories = Array.from(new Set(products.map((p) => p.category))).sort();
  const platforms = Array.from(new Set(products.map((p) => p.platform))).sort();

  return {
    kpis: {
      total_products: totalProducts,
      total_reviews_analyzed: totalReviews,
      authentic_reviews_count: agg.AUTHENTIC,
      fake_or_spam_detected: fakeTotal,
      fake_detection_rate_pct: Number(((fakeTotal / Math.max(1, totalReviews)) * 100).toFixed(1)),
      avg_system_trust_score: avgTrust,
      manipulated_products_flagged: highRisk
    },
    label_distribution: agg,
    categories,
    platforms,
    leaderboard: products.map((p) => {
      const copy = { ...p };
      delete copy.reviews;
      return copy;
    }),
    aspect_metadata: store.aspect_metadata
  };
}

function recommendProducts(store, body) {
  const weights = body?.aspect_weights || { QUALITY: 30, AUTHENTICITY: 25, PRICE: 20, SERVICE: 10, PACKAGING: 8, SHIPPING: 7 };
  const category = body?.category || "ALL";
  const platform = body?.platform || "ALL";
  const minTrust = Number(body?.min_trust_score || 0);

  const keys = Object.keys(ASPECT_META);
  const totalW = keys.reduce((s, k) => s + Math.max(0, Number(weights[k] || 0)), 0);
  const normW = {};
  for (const k of keys) {
    normW[k] = totalW > 0 ? Math.max(0, Number(weights[k] || 0)) / totalW : 1 / keys.length;
  }

  const candidates = [];
  for (const prod of store.products) {
    if (category !== "ALL" && prod.category !== category) continue;
    if (platform !== "ALL" && prod.platform !== platform) continue;
    if (prod.trust_score < minTrust) continue;

    let wAsp100 = 0;
    for (const k of keys) {
      const sc100 = Number(prod.aspect_profile?.[k]?.score_100 || 75);
      wAsp100 += normW[k] * sc100;
    }
    const topUserAspects = Object.entries(normW).sort((a, b) => b[1] - a[1]).slice(0, 3);
    const matchedNames = topUserAspects
      .filter(([, w]) => w >= 0.12)
      .map(([k]) => `${prod.aspect_profile[k].aspect_name_vi}: ${prod.aspect_profile[k].score_5}`);

    const recScore = Number((0.55 * wAsp100 + 0.45 * prod.trust_score).toFixed(1));
    const reason = `Đạt ${recScore}/100 điểm phù hợp (Điểm khớp khía cạnh: ${wAsp100.toFixed(1)}/100, Độ tín nhiệm chống Seeding: ${prod.trust_score}/100). Nổi bật ở khía cạnh bạn ưu tiên: ${matchedNames.join(", ")}.`;

    const copy = { ...prod };
    delete copy.reviews;
    candidates.push({
      ...copy,
      aspect_match_score: Number(wAsp100.toFixed(1)),
      recommendation_score: recScore,
      recommendation_reason: reason
    });
  }

  candidates.sort((a, b) => b.recommendation_score - a.recommendation_score);
  candidates.forEach((item, idx) => { item.recommendation_rank = idx + 1; });
  return { total_matched: candidates.length, recommendations: candidates };
}

async function handleApiRoute(pathname, method, bodyObj) {
  if (pathname === "/api/dashboard" && method === "GET") {
    return { status: 200, data: buildDashboardOverview(activeStore) };
  }
  if (pathname === "/api/products" && method === "GET") {
    return { status: 200, data: [...activeStore.products].sort((a, b) => b.trust_score - a.trust_score) };
  }
  if (pathname.startsWith("/api/products/") && pathname.endsWith("/reviews") && method === "POST") {
    const pid = decodeURIComponent(pathname.split("/")[3]);
    const prod = activeStore.products.find((p) => p.product_id === pid);
    if (!prod) return { status: 404, data: { detail: "Product not found" } };

    const rawRevs = (prod.reviews || []).map((r) => ({
      review_id: r.review_id,
      author_name: r.author_name,
      rating: r.star_rating,
      text: r.raw_text,
      is_verified: r.is_verified_purchase,
      has_media: r.has_media,
      created_at: r.created_at
    }));
    rawRevs.unshift({
      review_id: `live_${Date.now().toString(36)}`,
      author_name: bodyObj?.author_name || "Hội đồng chấm ĐATN",
      rating: Number(bodyObj?.star_rating || 5),
      text: bodyObj?.text || "",
      is_verified: bodyObj?.is_verified !== false,
      has_media: Boolean(bodyObj?.has_media),
      created_at: new Date().toISOString().slice(0, 16).replace("T", " ")
    });

    const updated = evaluateProduct({
      product_id: prod.product_id,
      name: prod.name,
      platform: prod.platform,
      category: prod.category,
      brand: prod.brand,
      shop_name: prod.shop_name,
      price_vnd: prod.price_vnd,
      url: prod.url,
      crawl_source: prod.crawl_source
    }, rawRevs);

    const idx = activeStore.products.findIndex((p) => p.product_id === pid);
    activeStore.products[idx] = updated;
    return { status: 200, data: updated };
  }
  if (pathname.startsWith("/api/products/") && method === "GET") {
    const pid = decodeURIComponent(pathname.replace("/api/products/", ""));
    const prod = activeStore.products.find((p) => p.product_id === pid);
    if (!prod) return { status: 404, data: { detail: "Product not found" } };
    return { status: 200, data: prod };
  }
  if (pathname === "/api/crawl" && method === "POST") {
    const urlOrId = (bodyObj?.url_or_id || "").trim();
    const crawled = buildCrawledProduct(urlOrId);
    const existingIdx = activeStore.products.findIndex((p) => p.product_id === crawled.product_id);
    if (existingIdx >= 0) activeStore.products[existingIdx] = crawled;
    else activeStore.products.unshift(crawled);
    return { status: 200, data: crawled };
  }
  if (pathname === "/api/analyze-review" && method === "POST") {
    const pred = predictReview(
      bodyObj?.text || "",
      Number(bodyObj?.star_rating || 5),
      bodyObj?.is_verified !== false,
      Boolean(bodyObj?.has_media)
    );
    return { status: 200, data: pred };
  }
  if (pathname === "/api/recommend" && method === "POST") {
    return { status: 200, data: recommendProducts(activeStore, bodyObj) };
  }
  if (pathname === "/api/experiments" && method === "GET") {
    return { status: 200, data: activeStore.experiments };
  }
  if (pathname === "/api/reset-demo" && method === "POST") {
    activeStore = createStore();
    return { status: 200, data: { status: "ok", message: "Đã khôi phục dữ liệu thực nghiệm gốc" } };
  }
  return null;
}
"""

# 1. Ghi tệp Cloudflare Worker (`src/worker.mjs`)
worker_code = f"""/**
 * Cloudflare Worker Entrypoint for VietTrust-Ecom (https://viettrust-ecom.nhokhungtg182.workers.dev/)
 * Serves both `/api/*` REST endpoints on Cloudflare Edge and static frontend assets from `./frontend`.
 */

const SEED_SNAPSHOT = {snapshot_json_str};

{core_js}

{SHARED_ROUTER_JS}

export default {{
  async fetch(request, env, ctx) {{
    const url = new URL(request.url);
    const pathname = url.pathname;

    if (pathname.startsWith("/api/")) {{
      const method = request.method.toUpperCase();
      if (method === "OPTIONS") {{
        return new Response(null, {{
          status: 204,
          headers: {{
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type"
          }}
        }});
      }}

      let bodyObj = {{}};
      if (method === "POST") {{
        try {{
          bodyObj = await request.json();
        }} catch (_) {{
          bodyObj = {{}};
        }}
      }}

      console.log(JSON.stringify({{ event: "api_request", method, pathname }}));
      const result = await handleApiRoute(pathname, method, bodyObj);
      if (result) {{
        return new Response(JSON.stringify(result.data), {{
          status: result.status,
          headers: {{
            "Content-Type": "application/json; charset=utf-8",
            "Access-Control-Allow-Origin": "*"
          }}
        }});
      }}

      return new Response(JSON.stringify({{ detail: "Not found" }}), {{
        status: 404,
        headers: {{ "Content-Type": "application/json; charset=utf-8" }}
      }});
    }}

    if (env && env.ASSETS) {{
      return env.ASSETS.fetch(request);
    }}

    return new Response("VietTrust-Ecom Worker Active", {{ status: 200 }});
  }}
}};
"""

with open(os.path.join(BASE_DIR, "src", "worker.mjs"), "w", encoding="utf-8") as f:
    f.write(worker_code)

# 2. Ghi tệp Browser Edge Fallback (`frontend/js/edge-backend.js` & `viettrust-ecom-design/js/edge-backend.js`)
browser_fallback_code = f"""/**
 * VietTrust-Ecom Browser Edge Serverless Fallback
 * Nếu trang web được deploy dưới dạng Static Assets (không có FastAPI hoặc chưa gắn Worker route),
 * bộ xử lý này tự động bắt các lệnh `fetch('/api/...')` bị lỗi/404 và thực thi trực tiếp toàn bộ
 * mô hình NLP, 6-Aspect ABSA, 22-Feature Spam/Seeding Detector & Bayesian Trust Ranker ngay trên trình duyệt.
 */
(function () {{
  const SEED_SNAPSHOT = {snapshot_json_str};

  {core_js}

  {SHARED_ROUTER_JS}

  const originalFetch = window.fetch.bind(window);

  window.fetch = async function (input, init) {{
    const urlStr = typeof input === "string" ? input : (input?.url || "");
    let pathname = urlStr;
    try {{
      if (urlStr.startsWith("http")) pathname = new URL(urlStr).pathname;
    }} catch (_) {{}}

    if (pathname.startsWith("/api/")) {{
      try {{
        const netRes = await originalFetch(input, init);
        const ct = netRes.headers.get("content-type") || "";
        if (netRes.ok && ct.includes("application/json")) {{
          return netRes;
        }}
      }} catch (_) {{
        // Chuyển sang thực thi trên Edge Engine nội bộ
      }}

      const method = (init?.method || "GET").toUpperCase();
      let bodyObj = {{}};
      if (init?.body && typeof init.body === "string") {{
        try {{ bodyObj = JSON.parse(init.body); }} catch (_) {{}}
      }}

      const localResult = await handleApiRoute(pathname, method, bodyObj);
      if (localResult) {{
        return new Response(JSON.stringify(localResult.data), {{
          status: localResult.status,
          headers: {{ "Content-Type": "application/json; charset=utf-8" }}
        }});
      }}
    }}

    return originalFetch(input, init);
  }};
}})();
"""

for target_dir in [
    os.path.join(BASE_DIR, "frontend", "js"),
    os.path.join(BASE_DIR, "viettrust-ecom-design", "js"),
]:
    os.makedirs(target_dir, exist_ok=True)
    with open(os.path.join(target_dir, "edge-backend.js"), "w", encoding="utf-8") as f:
        f.write(browser_fallback_code)

print("Generated src/worker.mjs and js/edge-backend.js successfully!")
