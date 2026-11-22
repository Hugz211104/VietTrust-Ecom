/**
 * VietTrust-Ecom Frontend Application Logic
 * Phục vụ Đồ án Tốt nghiệp Đại học: Phát hiện Spam/Seeding, Phân tích 6 Khía cạnh ABSA & Đề xuất Sản phẩm Uy tín
 */

let globalDashboardData = null;
let currentInspectedProduct = null;
let currentReviewFilter = "ALL";

const ASPECT_KEYS = ["QUALITY", "AUTHENTICITY", "PRICE", "SERVICE", "PACKAGING", "SHIPPING"];

document.addEventListener("DOMContentLoaded", () => {
    initTabNavigation();
    bindEventListeners();
    loadDashboardData();
    loadExperimentsData();
    runSandboxAnalysis();
});

/* ==========================================================================
   1. ĐIỀU HƯỚNG TAB & SỰ KIỆN
   ========================================================================== */
function initTabNavigation() {
    const tabs = document.querySelectorAll(".nav-tab");
    tabs.forEach((btn) => {
        btn.addEventListener("click", () => {
            const targetId = btn.getAttribute("data-tab");
            switchTab(targetId);
        });
    });
}

function switchTab(targetId) {
    document.querySelectorAll(".nav-tab").forEach((b) => {
        b.classList.toggle("active", b.getAttribute("data-tab") === targetId);
    });
    document.querySelectorAll(".tab-panel").forEach((panel) => {
        panel.classList.toggle("active", panel.id === targetId);
    });
}

function bindEventListeners() {
    // Bộ lọc trên Bảng xếp hạng
    document.getElementById("filterPlatform").addEventListener("change", renderLeaderboardTable);
    document.getElementById("filterCategory").addEventListener("change", renderLeaderboardTable);

    // Thu thập dữ liệu trực tiếp
    document.getElementById("btnCrawlSubmit").addEventListener("click", handleLiveCrawl);

    // Khôi phục dữ liệu mẫu
    document.getElementById("btnResetDemo").addEventListener("click", handleResetDemo);

    // Chọn sản phẩm trong Tab 2 (Inspector)
    document.getElementById("inspectorProductSelect").addEventListener("change", (e) => {
        loadProductDetail(e.target.value);
    });

    // Thêm bình luận mới vào sản phẩm trong Tab 2
    document.getElementById("btnAddReviewProduct").addEventListener("click", handleAddReviewToProduct);

    // Bộ lọc nhãn bình luận trong Tab 2
    document.querySelectorAll("#reviewFilterPills .pill-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            document.querySelectorAll("#reviewFilterPills .pill-btn").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            currentReviewFilter = btn.getAttribute("data-rev-filter");
            renderInspectorReviews();
        });
    });

    // Thanh trượt trọng số 6 khía cạnh trong Tab 3 (Recommender)
    ASPECT_KEYS.forEach((key) => {
        const slider = document.getElementById(`weight_${key}`);
        const label = document.getElementById(`val_${key}`);
        slider.addEventListener("input", () => {
            label.textContent = `${slider.value}%`;
        });
    });

    const minTrustSlider = document.getElementById("recMinTrust");
    minTrustSlider.addEventListener("input", () => {
        document.getElementById("val_minTrust").textContent = minTrustSlider.value;
    });

    document.getElementById("btnRunRecommend").addEventListener("click", runRecommendation);

    // Phòng thí nghiệm AI trong Tab 4
    document.getElementById("btnRunSandbox").addEventListener("click", runSandboxAnalysis);
}

/* ==========================================================================
   2. TAB 1: TỔNG QUAN & BẢNG XẾP HẠNG TÍN NHIỆM
   ========================================================================== */
async function loadDashboardData(selectProductId = null) {
    try {
        const res = await fetch("/api/dashboard");
        globalDashboardData = await res.json();

        renderKPICards(globalDashboardData.kpis);
        populateFilterDropdowns(globalDashboardData.platforms, globalDashboardData.categories);
        renderLeaderboardTable();
        populateInspectorDropdown(globalDashboardData.leaderboard, selectProductId);
        runRecommendation();
    } catch (err) {
        console.error("Lỗi tải dữ liệu Dashboard:", err);
    }
}

function renderKPICards(kpis) {
    const grid = document.getElementById("kpiGrid");
    grid.innerHTML = `
        <div class="kpi-card">
            <span class="kpi-label">📦 Sản phẩm Đã Phân tích</span>
            <div class="kpi-value" style="color: var(--primary);">${kpis.total_products}</div>
            <span class="kpi-sub">Đa sàn: Tiki, Shopee, Lazada</span>
        </div>
        <div class="kpi-card">
            <span class="kpi-label">💬 Tổng Bình luận Đã Quét</span>
            <div class="kpi-value">${kpis.total_reviews_analyzed}</div>
            <span class="kpi-sub">${kpis.authentic_reviews_count} đánh giá người mua thật</span>
        </div>
        <div class="kpi-card">
            <span class="kpi-label">🎭 Phát hiện Seeding & Rác</span>
            <div class="kpi-value" style="color: var(--rose);">${kpis.fake_or_spam_detected} (${kpis.fake_detection_rate_pct}%)</div>
            <span class="kpi-sub">Đã loại bỏ khỏi điểm sao thực chất</span>
        </div>
        <div class="kpi-card">
            <span class="kpi-label">🛡️ Điểm Tín nhiệm TB Hệ thống</span>
            <div class="kpi-value" style="color: var(--emerald);">${kpis.avg_system_trust_score}/100</div>
            <span class="kpi-sub">Chuẩn hóa Bayesian Shrinkage</span>
        </div>
        <div class="kpi-card">
            <span class="kpi-label">⚠️ Sản phẩm Nghi vấn Bơm Thổi</span>
            <div class="kpi-value" style="color: var(--amber);">${kpis.manipulated_products_flagged}</div>
            <span class="kpi-sub">Cảnh báo độ lệch điểm sao lớn</span>
        </div>
    `;
}

function populateFilterDropdowns(platforms, categories) {
    const platSelect = document.getElementById("filterPlatform");
    const catSelect = document.getElementById("filterCategory");
    const recCatSelect = document.getElementById("recCategorySelect");

    const curPlat = platSelect.value;
    const curCat = catSelect.value;

    platSelect.innerHTML = `<option value="ALL">Tất cả Sàn TMĐT (${platforms.join(", ")})</option>` +
        platforms.map((p) => `<option value="${p}">${p}</option>`).join("");

    const catOptions = `<option value="ALL">Tất cả Ngành hàng</option>` +
        categories.map((c) => `<option value="${c}">${c}</option>`).join("");

    catSelect.innerHTML = catOptions;
    recCatSelect.innerHTML = catOptions;

    if (platforms.includes(curPlat)) platSelect.value = curPlat;
    if (categories.includes(curCat)) catSelect.value = curCat;
}

function formatVND(price) {
    return new Intl.NumberFormat("vi-VN").format(price || 0) + " ₫";
}

function renderLeaderboardTable() {
    if (!globalDashboardData) return;
    const platFilter = document.getElementById("filterPlatform").value;
    const catFilter = document.getElementById("filterCategory").value;

    const filtered = globalDashboardData.leaderboard.filter((p) => {
        const matchPlat = platFilter === "ALL" || p.platform === platFilter;
        const matchCat = catFilter === "ALL" || p.category === catFilter;
        return matchPlat && matchCat;
    });

    const tbody = document.getElementById("leaderboardBody");
    if (filtered.length === 0) {
        tbody.innerHTML = `<tr><td colspan="9" style="text-align:center; padding: 20px;">Không có sản phẩm nào khớp bộ lọc.</td></tr>`;
        return;
    }

    tbody.innerHTML = filtered.map((prod, idx) => {
        const delta = prod.rating_inflation_delta;
        let deltaBadge = `<span class="badge badge-emerald">Ổn định (${delta >= 0 ? "+" + delta : delta}★)</span>`;
        if (delta >= 0.45) {
            deltaBadge = `<span class="badge badge-rose">⚠️ Ảo +${delta}★</span>`;
        } else if (delta >= 0.20) {
            deltaBadge = `<span class="badge badge-amber">Nhiễu +${delta}★</span>`;
        }

        const fakePct = Math.round(prod.fake_ratio * 100);
        const seedPct = Math.round(prod.seeding_ratio * 100);
        const spamPct = Math.round(prod.spam_reward_ratio * 100);

        const miniAspectsHtml = ASPECT_KEYS.map((k) => {
            const a = prod.aspect_profile[k];
            if (!a) return "";
            const color = a.score_5 >= 4.0 ? "#059669" : (a.score_5 < 3.4 ? "#e11d48" : "#d97706");
            return `<span class="mini-aspect-chip" title="${a.aspect_name_vi}">${a.icon} <strong style="color:${color}">${a.score_5}★</strong></span>`;
        }).join("");

        return `
            <tr>
                <td><strong>#${idx + 1}</strong></td>
                <td>
                    <div style="font-weight: 700; color: var(--text-main); max-width: 310px;">${prod.name}</div>
                    <div class="text-muted" style="font-size: 12px;">🏪 ${prod.shop_name} • 🏷️ ${prod.category} • <strong style="color:#1e40af">${formatVND(prod.price_vnd)}</strong></div>
                </td>
                <td><span class="platform-tag platform-${prod.platform}">${prod.platform}</span></td>
                <td>
                    <div style="font-size: 12.5px; color: var(--text-muted);">Hiển thị gốc: <strike>${prod.raw_avg_rating} ⭐</strike></div>
                    <div style="font-size: 15px; font-weight: 800; color: var(--primary);">Thực chất: ${prod.trust_adjusted_rating} ⭐</div>
                </td>
                <td>${deltaBadge}</td>
                <td>
                    <div style="font-weight: 700; color: ${fakePct >= 40 ? 'var(--rose)' : 'var(--text-main)'};">Tổng ảo/rác: ${fakePct}%</div>
                    <div class="text-muted" style="font-size: 11.5px;">Seeding: ${seedPct}% | Nhận xu: ${spamPct}%</div>
                </td>
                <td><div class="mini-aspects">${miniAspectsHtml}</div></td>
                <td>
                    <div style="font-size: 17px; font-weight: 800;">${prod.trust_score}<span style="font-size:12px; font-weight:500;">/100</span></div>
                    <span class="badge badge-${prod.trust_badge_color}">${prod.trust_tier_vi}</span>
                </td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="inspectProductFromTable('${prod.product_id}')">
                        🔍 Mổ xẻ Chi tiết
                    </button>
                </td>
            </tr>
        `;
    }).join("");
}

function quickFillCrawl(url) {
    document.getElementById("crawlUrlInput").value = url;
    handleLiveCrawl();
}

async function handleLiveCrawl() {
    const input = document.getElementById("crawlUrlInput");
    const statusBox = document.getElementById("crawlStatusMsg");
    const btn = document.getElementById("btnCrawlSubmit");
    const urlOrId = input.value.trim();

    if (!urlOrId) {
        statusBox.className = "status-msg info";
        statusBox.textContent = "⚠️ Vui lòng nhập đường dẫn URL sản phẩm (Tiki/Shopee/Lazada) hoặc mã Product ID.";
        return;
    }

    btn.disabled = true;
    btn.textContent = "⏳ Đang thu thập & chạy AI...";
    statusBox.className = "status-msg info";
    statusBox.textContent = `🔄 Đang kết nối thu thập bình luận từ "${urlOrId}" và chạy mô hình Hybrid Spam/Seeding + 6-Aspect ABSA...`;

    try {
        const res = await fetch("/api/crawl", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url_or_id: urlOrId }),
        });
        const analyzedProd = await res.json();

        statusBox.className = "status-msg success";
        statusBox.innerHTML = `✅ Đã thu thập & phân tích thành công sản phẩm <strong>${analyzedProd.name}</strong> (${analyzedProd.total_reviews} bình luận • Nguồn: <code>${analyzedProd.crawl_source}</code> • Điểm Tín nhiệm: <strong>${analyzedProd.trust_score}/100</strong>).`;

        await loadDashboardData(analyzedProd.product_id);
        switchTab("tab-inspector");
    } catch (err) {
        statusBox.className = "status-msg info";
        statusBox.textContent = "❌ Không thể thu thập sản phẩm. Vui lòng kiểm tra lại đường dẫn.";
    } finally {
        btn.disabled = false;
        btn.textContent = "🚀 Thu thập & Phân tích AI";
    }
}

async function handleResetDemo() {
    await fetch("/api/reset-demo", { method: "POST" });
    await loadDashboardData();
}

/* ==========================================================================
   3. TAB 2: PHÂN TÍCH CHI TIẾT SẢN PHẨM & BIỂU ĐỒ RADAR 6 KHÍA CẠNH
   ========================================================================== */
function populateInspectorDropdown(products, selectedId = null) {
    const sel = document.getElementById("inspectorProductSelect");
    if (!products || products.length === 0) return;

    const targetId = selectedId || (currentInspectedProduct ? currentInspectedProduct.product_id : products[0].product_id);
    sel.innerHTML = products.map((p) =>
        `<option value="${p.product_id}">[${p.platform}] ${p.name} (Trust: ${p.trust_score}/100)</option>`
    ).join("");

    sel.value = targetId;
    loadProductDetail(targetId);
}

function inspectProductFromTable(productId) {
    const sel = document.getElementById("inspectorProductSelect");
    sel.value = productId;
    loadProductDetail(productId);
    switchTab("tab-inspector");
}

async function loadProductDetail(productId) {
    try {
        const res = await fetch(`/api/products/${productId}`);
        currentInspectedProduct = await res.json();
        renderInspectorOverview(currentInspectedProduct);
        renderRadarAndAspectBars(currentInspectedProduct.aspect_profile);
        renderInspectorReviews();
    } catch (err) {
        console.error("Lỗi tải chi tiết sản phẩm:", err);
    }
}

function renderInspectorOverview(prod) {
    const badgeGroup = document.getElementById("inspectorProductBadgeGroup");
    badgeGroup.innerHTML = `
        <span class="platform-tag platform-${prod.platform}">${prod.platform}</span>
        <span class="badge badge-${prod.trust_badge_color}">${prod.trust_tier_vi} (${prod.trust_score}/100)</span>
    `;

    const lc = prod.label_counts || {};
    const card = document.getElementById("inspectorOverviewCard");
    card.innerHTML = `
        <h3>📌 Hồ sơ Tín nhiệm & Phân bố Đánh giá: ${prod.name}</h3>
        <div class="text-muted" style="margin-bottom: 12px;">
            Gian hàng: <strong>${prod.shop_name}</strong> • Thương hiệu: <strong>${prod.brand}</strong> • Giá tham khảo: <strong style="color:var(--primary)">${formatVND(prod.price_vnd)}</strong>
        </div>

        <div class="kpi-grid" style="margin-bottom: 12px;">
            <div class="kpi-card" style="padding:12px;">
                <span class="kpi-label">Sao Hiển thị Gốc</span>
                <div class="kpi-value" style="font-size:21px;">${prod.raw_avg_rating} ⭐</div>
                <span class="kpi-sub">Khi chưa lọc Seeding</span>
            </div>
            <div class="kpi-card" style="padding:12px; border-color:#93c5fd; background:#eff6ff;">
                <span class="kpi-label">Sao Thực Chất (Bayes)</span>
                <div class="kpi-value" style="font-size:21px; color:var(--primary);">${prod.trust_adjusted_rating} ⭐</div>
                <span class="kpi-sub">Độ lệch ảo: ${prod.rating_inflation_delta >= 0 ? "+" + prod.rating_inflation_delta : prod.rating_inflation_delta}★</span>
            </div>
            <div class="kpi-card" style="padding:12px;">
                <span class="kpi-label">Chỉ số Trust Score</span>
                <div class="kpi-value" style="font-size:21px; color:var(--emerald);">${prod.trust_score}/100</div>
                <span class="kpi-sub">${prod.trust_tier_vi}</span>
            </div>
        </div>

        <div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
            <span class="badge badge-emerald">✅ Người mua thật: ${lc.AUTHENTIC || 0} (${Math.round(prod.authentic_ratio*100)}%)</span>
            <span class="badge badge-amber">🎭 Seeding / Buff đơn: ${lc.SEEDING || 0} (${Math.round(prod.seeding_ratio*100)}%)</span>
            <span class="badge badge-rose">🪙 Spam Nhận xu: ${lc.SPAM_REWARD || 0} (${Math.round(prod.spam_reward_ratio*100)}%)</span>
            <span class="badge badge-purple">⚡ Công kích chưa xác thực: ${lc.UNVERIFIED_ATTACK || 0}</span>
        </div>

        <div class="verdict-box">
            <strong>🤖 Nhận định Tổng hợp từ AI (Executive Verdict):</strong><br/>
            ${prod.ai_verdict}
        </div>
    `;
}

function renderRadarAndAspectBars(aspectProfile) {
    // 1. Vẽ biểu đồ Radar 6 trục bằng SVG thuần (Hoạt động 100% không phụ thuộc CDN mạng)
    const size = 260;
    const cx = size / 2;
    const cy = size / 2;
    const maxR = 92;
    const levels = [1, 2, 3, 4, 5];

    let gridPolygons = "";
    levels.forEach((lvl) => {
        const r = (lvl / 5) * maxR;
        const pts = ASPECT_KEYS.map((_, i) => {
            const angle = (Math.PI * 2 * i) / ASPECT_KEYS.length - Math.PI / 2;
            return `${(cx + r * Math.cos(angle)).toFixed(1)},${(cy + r * Math.sin(angle)).toFixed(1)}`;
        }).join(" ");
        gridPolygons += `<polygon points="${pts}" fill="none" stroke="#cbd5e1" stroke-width="1" />`;
    });

    let axesLines = "";
    let labelsSvg = "";
    const dataPoints = [];

    ASPECT_KEYS.forEach((key, i) => {
        const angle = (Math.PI * 2 * i) / ASPECT_KEYS.length - Math.PI / 2;
        const xEnd = cx + maxR * Math.cos(angle);
        const yEnd = cy + maxR * Math.sin(angle);
        axesLines += `<line x1="${cx}" y1="${cy}" x2="${xEnd}" y2="${yEnd}" stroke="#cbd5e1" stroke-width="1" />`;

        const asp = aspectProfile[key] || { score_5: 3.5, icon: "•", aspect_name_vi: key };
        const valR = (Math.max(1, Math.min(5, asp.score_5)) / 5) * maxR;
        const vx = cx + valR * Math.cos(angle);
        const vy = cy + valR * Math.sin(angle);
        dataPoints.push(`${vx.toFixed(1)},${vy.toFixed(1)}`);

        const lx = cx + (maxR + 25) * Math.cos(angle);
        const ly = cy + (maxR + 20) * Math.sin(angle);
        const shortLabels = {
            QUALITY: "Chất lượng",
            AUTHENTICITY: "Chính hãng",
            PRICE: "Giá cả",
            SERVICE: "Dịch vụ",
            PACKAGING: "Đóng gói",
            SHIPPING: "Giao hàng",
        };
        labelsSvg += `<text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="middle" dominant-baseline="middle" font-size="11" font-weight="700" fill="#1e293b">${shortLabels[key]} (${asp.score_5}★)</text>`;
    });

    const dataPolygon = `<polygon points="${dataPoints.join(" ")}" fill="rgba(37, 99, 235, 0.25)" stroke="#2563eb" stroke-width="2.5" />`;
    const dotsSvg = dataPoints.map((pt) => {
        const [px, py] = pt.split(",");
        return `<circle cx="${px}" cy="${py}" r="4" fill="#2563eb" />`;
    }).join("");

    document.getElementById("radarSvgContainer").innerHTML = `
        <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
            ${gridPolygons}
            ${axesLines}
            ${dataPolygon}
            ${dotsSvg}
            ${labelsSvg}
        </svg>
    `;

    // 2. Vẽ thanh tiến trình 6 khía cạnh kèm số lượt Khen/Chê
    const barsHtml = ASPECT_KEYS.map((key) => {
        const a = aspectProfile[key];
        if (!a) return "";
        const fillColor = a.score_5 >= 4.0 ? "var(--emerald)" : (a.score_5 < 3.4 ? "var(--rose)" : "var(--amber)");
        return `
            <div class="aspect-bar-row">
                <div class="aspect-bar-header">
                    <span>${a.icon} ${a.aspect_name_vi}</span>
                    <span><strong>${a.score_5}★/5.0</strong> <small class="text-muted">(+${a.positive_count} khen / -${a.negative_count} chê)</small></span>
                </div>
                <div class="progress-track">
                    <div class="progress-fill" style="width: ${a.score_100}%; background: ${fillColor};"></div>
                </div>
            </div>
        `;
    }).join("");

    document.getElementById("aspectBarsContainer").innerHTML = barsHtml;
}

function renderInspectorReviews() {
    if (!currentInspectedProduct) return;
    const container = document.getElementById("inspectorReviewsList");
    const reviews = currentInspectedProduct.reviews || [];

    const filtered = reviews.filter((r) => {
        if (currentReviewFilter === "ALL") return true;
        return r.predicted_label === currentReviewFilter;
    });

    if (filtered.length === 0) {
        container.innerHTML = `<div style="padding: 18px; text-align:center; color:var(--text-muted);">Không có bình luận nào thuộc nhóm nhãn này.</div>`;
        return;
    }

    container.innerHTML = filtered.map((rev) => {
        const starsStr = "⭐".repeat(rev.star_rating);
        const verifiedBadge = rev.is_verified_purchase
            ? `<span class="badge badge-blue">✓ Đã mua hàng</span>`
            : `<span class="badge badge-amber">⚠ Chưa xác thực mua</span>`;

        // Thẻ cảm xúc các khía cạnh được nhắc đến trong bình luận này
        const mentionedAspects = Object.values(rev.absa?.aspects || {}).filter((a) => a.mentioned);
        const aspectChips = mentionedAspects.map((a) => {
            const c = a.label === "POSITIVE" ? "emerald" : (a.label === "NEGATIVE" ? "rose" : "amber");
            const sign = a.label === "POSITIVE" ? "Tích cực" : (a.label === "NEGATIVE" ? "Tiêu cực" : "Trung lập");
            return `<span class="badge badge-${c}">${a.icon} ${a.aspect_name_vi}: ${sign} (${a.rating_equivalent}★)</span>`;
        }).join(" ");

        const reasonsList = (rev.explanation_reasons || []).map((rs) => `<li>${rs}</li>`).join("");

        return `
            <div class="review-card ${rev.is_suspicious ? 'suspicious' : ''}">
                <div class="review-header">
                    <div class="review-author-group">
                        <strong>👤 ${rev.author_name}</strong>
                        <span>${starsStr}</span>
                        ${verifiedBadge}
                        <span class="text-muted" style="font-size:12px;">🕒 ${rev.created_at}</span>
                    </div>
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span class="badge badge-${rev.badge_color}">🏷️ ${rev.predicted_label_vi} (P_fake: ${Math.round(rev.fake_probability*100)}%)</span>
                        <span class="mini-aspect-chip" title="Trọng số đóng góp vào điểm sản phẩm">Trọng số w_i = <strong>${rev.credibility_weight}</strong></span>
                    </div>
                </div>
                <div class="review-text">"${rev.raw_text}"</div>
                <div style="display:flex; flex-wrap:wrap; gap:6px; margin-bottom:6px;">
                    ${aspectChips || '<span class="text-muted" style="font-size:12px;">(Không đề cập trực tiếp khía cạnh kỹ thuật cụ thể)</span>'}
                </div>
                <div class="xai-box">
                    <strong>🔍 Giải thích AI (Explainable AI - XAI Evidence):</strong>
                    <ul>${reasonsList}</ul>
                </div>
            </div>
        `;
    }).join("");
}

async function handleAddReviewToProduct() {
    if (!currentInspectedProduct) return;
    const textInput = document.getElementById("newRevText");
    const text = textInput.value.trim();
    if (!text) return;

    const payload = {
        author_name: document.getElementById("newRevAuthor").value.trim() || "Khách hàng thử nghiệm",
        star_rating: parseInt(document.getElementById("newRevStar").value, 10),
        is_verified: document.getElementById("newRevVerified").checked,
        has_media: document.getElementById("newRevMedia").checked,
        text: text,
    };

    const res = await fetch(`/api/products/${currentInspectedProduct.product_id}/reviews`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
    const updatedProd = await res.json();
    textInput.value = "";
    currentInspectedProduct = updatedProd;
    renderInspectorOverview(updatedProd);
    renderRadarAndAspectBars(updatedProd.aspect_profile);
    renderInspectorReviews();
    loadDashboardData(updatedProd.product_id);
}

/* ==========================================================================
   4. TAB 3: HỆ THỐNG ĐỀ XUẤT CÁ NHÂN HÓA THEO KHÍA CẠNH
   ========================================================================== */
function applyPersonaPreset(preset) {
    const presets = {
        BALANCED: { QUALITY: 20, AUTHENTICITY: 20, PRICE: 20, SERVICE: 15, PACKAGING: 12, SHIPPING: 13 },
        QUALITY_AUTH: { QUALITY: 45, AUTHENTICITY: 40, PRICE: 5, SERVICE: 5, PACKAGING: 2, SHIPPING: 3 },
        STUDENT_PRICE: { QUALITY: 35, AUTHENTICITY: 15, PRICE: 45, SERVICE: 2, PACKAGING: 1, SHIPPING: 2 },
        GIFT_FAST: { QUALITY: 20, AUTHENTICITY: 25, PRICE: 5, SERVICE: 10, PACKAGING: 20, SHIPPING: 20 },
    };
    const weights = presets[preset] || presets.BALANCED;
    ASPECT_KEYS.forEach((k) => {
        document.getElementById(`weight_${k}`).value = weights[k];
        document.getElementById(`val_${k}`).textContent = `${weights[k]}%`;
    });
    runRecommendation();
}

async function runRecommendation() {
    const weights = {};
    ASPECT_KEYS.forEach((k) => {
        weights[k] = parseFloat(document.getElementById(`weight_${k}`).value || "0");
    });

    const category = document.getElementById("recCategorySelect").value;
    const minTrust = parseFloat(document.getElementById("recMinTrust").value || "0");

    try {
        const res = await fetch("/api/recommend", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                aspect_weights: weights,
                category: category,
                platform: "ALL",
                min_trust_score: minTrust,
            }),
        });
        const data = await res.json();
        renderRecommendations(data.recommendations || []);
    } catch (err) {
        console.error("Lỗi chạy gợi ý:", err);
    }
}

function renderRecommendations(items) {
    const box = document.getElementById("recommendationResults");
    if (items.length === 0) {
        box.innerHTML = `<div style="padding:20px; text-align:center;" class="text-muted">Không có sản phẩm nào vượt qua ngưỡng Điểm Tín nhiệm tối thiểu bạn chọn. Hãy thử giảm thanh trượt ngưỡng Trust Score.</div>`;
        return;
    }

    box.innerHTML = items.map((prod) => {
        const aspectPills = ASPECT_KEYS.map((k) => {
            const a = prod.aspect_profile[k];
            return `<span class="mini-aspect-chip">${a.icon} ${a.aspect_name_vi}: <strong>${a.score_5}★</strong></span>`;
        }).join(" ");

        return `
            <div class="recommendation-card">
                <div style="display:flex; gap:14px; align-items:flex-start;">
                    <div class="rec-rank-circle">#${prod.recommendation_rank}</div>
                    <div>
                        <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                            <span class="platform-tag platform-${prod.platform}">${prod.platform}</span>
                            <strong style="font-size:15.5px;">${prod.name}</strong>
                            <span class="badge badge-${prod.trust_badge_color}">${prod.trust_tier_vi}</span>
                        </div>
                        <div class="text-muted" style="font-size:12.5px; margin: 4px 0 8px;">
                            Gian hàng: <strong>${prod.shop_name}</strong> • Giá: <strong style="color:var(--primary)">${formatVND(prod.price_vnd)}</strong> • Sao thực chất: <strong>${prod.trust_adjusted_rating}⭐</strong> (Sao gốc: ${prod.raw_avg_rating}⭐)
                        </div>
                        <div style="display:flex; flex-wrap:wrap; gap:5px; margin-bottom:8px;">${aspectPills}</div>
                        <div style="font-size:13px; background:#eff6ff; padding:8px 12px; border-radius:8px; color:#1e3a8a;">
                            💡 <strong>Lý do AI Đề xuất:</strong> ${prod.recommendation_reason}
                        </div>
                    </div>
                </div>
                <div style="text-align:right; min-width:130px;">
                    <div class="text-muted" style="font-size:11.5px; font-weight:700;">ĐIỂM ĐỀ XUẤT</div>
                    <div style="font-size:26px; font-weight:800; color:var(--primary);">${prod.recommendation_score}<small style="font-size:13px;">/100</small></div>
                    <button class="btn btn-secondary btn-sm" style="margin-top:8px;" onclick="inspectProductFromTable('${prod.product_id}')">Xem Chi tiết</button>
                </div>
            </div>
        `;
    }).join("");
}

/* ==========================================================================
   5. TAB 4: PHÒNG THÍ NGHIỆM AI TRỰC TIẾP (LIVE NLP SANDBOX)
   ========================================================================== */
function loadSandboxSample(type) {
    const samples = {
        CONTRAST_AUTH: {
            text: "Sp dùng rất mượt, pin trâu, hàng auth nguyên seal nhưng giao hg qá chậm và vỏ hộp bị móp 1 góc, bù lại nv cskh tư vấn nhiệt tình.",
            star: "4",
            verified: true,
            media: true,
        },
        SEEDING_PR: {
            text: "Sản phẩm tuyệt vời ông mặt trời 10 điểm không có nhưng!! Siêu phẩm của năm đây rồi, mọi người nên mua ngay kẻo lỡ nhé, shop uy tín nhất Việt Nam!!!",
            star: "5",
            verified: false,
            media: false,
        },
        SPAM_COIN: {
            text: "Trăm năm trong cõi người ta, chữ tài chữ mệnh khéo là ghét nhau. Hình ảnh và video chỉ mang tính chất nhận xu đủ 50 ký tự thôi ạ.",
            star: "5",
            verified: true,
            media: true,
        },
        UNVERIFIED_ATK: {
            text: "Shop lừa đảo treo đầu dê bán thịt chó, hàng rác rưởi tệ hại nhất từng thấy, mọi người tuyệt đối đừng mua ở đây kẻo mất tiền oan!!!",
            star: "1",
            verified: false,
            media: false,
        },
    };
    const s = samples[type];
    if (!s) return;
    document.getElementById("sandboxTextInput").value = s.text;
    document.getElementById("sandboxStar").value = s.star;
    document.getElementById("sandboxVerified").checked = s.verified;
    document.getElementById("sandboxMedia").checked = s.media;
    runSandboxAnalysis();
}

async function runSandboxAnalysis() {
    const text = document.getElementById("sandboxTextInput").value.trim();
    if (!text) return;

    const payload = {
        text: text,
        star_rating: parseInt(document.getElementById("sandboxStar").value, 10),
        is_verified: document.getElementById("sandboxVerified").checked,
        has_media: document.getElementById("sandboxMedia").checked,
    };

    try {
        const res = await fetch("/api/analyze-review", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await res.json();
        renderSandboxOutput(data);
    } catch (err) {
        console.error("Lỗi phân tích Sandbox:", err);
    }
}

function renderSandboxOutput(data) {
    const container = document.getElementById("sandboxOutputContainer");
    const probs = data.class_probabilities || {};

    const clausesHtml = (data.absa?.clauses || []).map((c, idx) => `
        <li>
            <strong>Mệnh đề #${idx + 1}:</strong> <code>"${c.clause}"</code>
            → Khía cạnh phát hiện: <strong>${c.detected_aspects.length ? c.detected_aspects.join(", ") : "Chung"}</strong>
        </li>
    `).join("");

    const aspectsHtml = ASPECT_KEYS.map((k) => {
        const a = data.absa?.aspects?.[k];
        if (!a) return "";
        const badgeClass = !a.mentioned ? "blue" : (a.label === "POSITIVE" ? "emerald" : (a.label === "NEGATIVE" ? "rose" : "amber"));
        return `
            <div style="padding:10px; border:1px solid var(--border-color); border-radius:8px; background:${a.mentioned ? '#ffffff' : '#f8fafc'};">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong>${a.icon} ${a.aspect_name_vi}</strong>
                    <span class="badge badge-${badgeClass}">${a.label} ${a.rating_equivalent ? `(${a.rating_equivalent}★)` : ""}</span>
                </div>
                ${a.evidence_clauses?.length ? `<div class="text-muted" style="font-size:12px; margin-top:4px;">Bằng chứng: "${a.evidence_clauses.join("; ")}"</div>` : ""}
            </div>
        `;
    }).join("");

    const topFeatures = Object.entries(data.behavioral_features || {})
        .slice(0, 12)
        .map(([k, v]) => `<span class="mini-aspect-chip"><code>${k}</code>: <strong>${v}</strong></span>`)
        .join(" ");

    container.innerHTML = `
        <div class="grid-2-col">
            <div class="card">
                <h3>🛡️ 1. Kết quả Phát hiện Đánh giá Ảo (Spam / Seeding Classification)</h3>
                <div style="margin: 12px 0; display:flex; align-items:center; gap:12px; flex-wrap:wrap;">
                    <span class="badge badge-${data.badge_color}" style="font-size:15px; padding:7px 14px;">
                        Kết luận AI: ${data.predicted_label_vi} (${data.predicted_label})
                    </span>
                    <span>Xác suất Ảo/Rác ($P_{\\text{fake}}$): <strong style="color:var(--rose)">${Math.round(data.fake_probability * 100)}%</strong></span>
                    <span>Trọng số Tín nhiệm ($w_i$): <strong style="color:var(--primary)">${data.credibility_weight}</strong></span>
                </div>

                <div style="margin: 14px 0;">
                    <div class="aspect-bar-row">
                        <div class="aspect-bar-header"><span>✅ AUTHENTIC (Đánh giá người mua thật)</span><strong>${Math.round((probs.AUTHENTIC||0)*100)}%</strong></div>
                        <div class="progress-track"><div class="progress-fill" style="width:${(probs.AUTHENTIC||0)*100}%; background:var(--emerald);"></div></div>
                    </div>
                    <div class="aspect-bar-row">
                        <div class="aspect-bar-header"><span>🎭 SEEDING (Tâng bốc ảo / Buff đơn PR)</span><strong>${Math.round((probs.SEEDING||0)*100)}%</strong></div>
                        <div class="progress-track"><div class="progress-fill" style="width:${(probs.SEEDING||0)*100}%; background:var(--amber);"></div></div>
                    </div>
                    <div class="aspect-bar-row">
                        <div class="aspect-bar-header"><span>🪙 SPAM_REWARD (Rác kiếm xu / Lạc đề)</span><strong>${Math.round((probs.SPAM_REWARD||0)*100)}%</strong></div>
                        <div class="progress-track"><div class="progress-fill" style="width:${(probs.SPAM_REWARD||0)*100}%; background:var(--rose);"></div></div>
                    </div>
                    <div class="aspect-bar-row">
                        <div class="aspect-bar-header"><span>⚡ UNVERIFIED_ATTACK (Công kích chưa xác thực)</span><strong>${Math.round((probs.UNVERIFIED_ATTACK||0)*100)}%</strong></div>
                        <div class="progress-track"><div class="progress-fill" style="width:${(probs.UNVERIFIED_ATTACK||0)*100}%; background:var(--purple);"></div></div>
                    </div>
                </div>

                <div class="xai-box">
                    <strong>🔍 Giải thích Lý do Phát hiện (Explainable AI - XAI):</strong>
                    <ul>${(data.explanation_reasons || []).map((r) => `<li>${r}</li>`).join("")}</ul>
                </div>

                <div style="margin-top: 12px;">
                    <strong style="font-size:13px;">Vector Đặc trưng Hành vi & Ngôn ngữ tiêu biểu:</strong>
                    <div style="display:flex; flex-wrap:wrap; gap:5px; margin-top:6px;">${topFeatures}</div>
                </div>
            </div>

            <div class="card">
                <h3>🧩 2. Chuẩn hóa Tiếng Việt, Tách Mệnh đề & 6 Khía cạnh ABSA</h3>
                <div style="background:#f8fafc; padding:10px 12px; border-radius:8px; margin-bottom:10px; font-size:13px;">
                    <div><strong>Văn bản sau khi giải mã Teencode & Chuẩn hóa NFC:</strong></div>
                    <div style="color:var(--primary); font-weight:600; margin-top:3px;">"${data.normalized_text}"</div>
                </div>

                <div style="font-size:13px; margin-bottom:12px;">
                    <strong>Thuật toán Tách Mệnh đề Tương phản (Contrastive Clause Splitting):</strong>
                    <ul style="margin-left:18px; margin-top:4px;">${clausesHtml}</ul>
                </div>

                <div style="display:grid; grid-template-columns: 1fr 1fr; gap:8px;">
                    ${aspectsHtml}
                </div>
            </div>
        </div>
    `;
}

/* ==========================================================================
   6. TAB 5: BÁO CÁO THỰC NGHIỆM KHOA HỌC ĐỒ ÁN TỐT NGHIỆP
   ========================================================================== */
async function loadExperimentsData() {
    try {
        const res = await fetch("/api/experiments");
        const data = await res.json();
        renderExperimentsTab(data);
    } catch (err) {
        console.error("Lỗi tải dữ liệu thực nghiệm:", err);
    }
}

function renderExperimentsTab(data) {
    const ev = data.evaluation;
    const arch = data.phobert_architecture;

    // 1. Bảng Ablation Study
    const ablationRows = (ev.ablation_study || []).map((m, idx) => {
        const isBest = idx >= 2;
        return `
            <tr style="${isBest ? 'background:#eff6ff; font-weight:700;' : ''}">
                <td>${m.model_name}</td>
                <td>${m.accuracy}%</td>
                <td>${m.precision_macro}%</td>
                <td>${m.recall_macro}%</td>
                <td><span class="badge ${isBest ? 'badge-emerald' : 'badge-blue'}">${m.f1_macro}%</span></td>
            </tr>
        `;
    }).join("");

    document.getElementById("ablationTableContainer").innerHTML = `
        <table class="data-table" style="margin-top:12px;">
            <thead>
                <tr>
                    <th>Phương pháp / Kiến trúc Mô hình</th>
                    <th>Accuracy</th>
                    <th>Macro-Precision</th>
                    <th>Macro-Recall</th>
                    <th>Macro-F1 Score</th>
                </tr>
            </thead>
            <tbody>${ablationRows}</tbody>
        </table>
    `;

    // 2. Độ đo từng lớp
    const perClass = ev.proposed_model_metrics?.per_class || {};
    const perClassRows = Object.entries(perClass).map(([code, info]) => `
        <tr>
            <td><strong>${code}</strong> (${info.label_vi})</td>
            <td>${info.precision}%</td>
            <td>${info.recall}%</td>
            <td><strong>${info.f1_score}%</strong></td>
            <td>${info.support} mẫu</td>
        </tr>
    `).join("");

    document.getElementById("perClassMetricsContainer").innerHTML = `
        <table class="data-table" style="margin-top:10px;">
            <thead>
                <tr>
                    <th>Nhãn Phân loại</th>
                    <th>Precision</th>
                    <th>Recall</th>
                    <th>F1-Score</th>
                    <th>Support</th>
                </tr>
            </thead>
            <tbody>${perClassRows}</tbody>
        </table>
    `;

    // 3. Confusion Matrix
    const cm = ev.proposed_model_metrics?.confusion_matrix || [];
    const labels = ev.labels || [];
    let cmHtml = `<table class="cm-table"><thead><tr><th>Thực tế \\ Dự đoán</th>${labels.map((l) => `<th>${l}</th>`).join("")}</tr></thead><tbody>`;
    cm.forEach((row, rIdx) => {
        cmHtml += `<tr><th>${labels[rIdx]}</th>`;
        row.forEach((val, cIdx) => {
            cmHtml += `<td class="${rIdx === cIdx ? 'cm-cell-diag' : ''}">${val}</td>`;
        });
        cmHtml += `</tr>`;
    });
    cmHtml += `</tbody></table>`;
    document.getElementById("confusionMatrixContainer").innerHTML = cmHtml;

    // 4. Thông số kiến trúc PhoBERT
    document.getElementById("phobertArchContainer").innerHTML = `
        <div class="formula-box">
            <div class="formula-item">
                <strong>Backbone Ngôn ngữ Tiếng Việt:</strong>
                <code>${arch.backbone} (Hidden size: ${arch.hidden_dim})</code>
            </div>
            <div class="formula-item">
                <strong>Nhánh Đặc trưng Hành vi (Behavioral Encoder):</strong>
                <code>${arch.behavioral_features_dim} Đặc trưng định lượng → Linear(22, 64) + BatchNorm + ReLU</code>
            </div>
            <div class="formula-item">
                <strong>Vector Hợp nhất Đa phương thức (Fused Representation):</strong>
                <code>z = [h_[CLS] (768) || h_behav (64)] ∈ R^${arch.fused_representation_dim}</code>
            </div>
            <div class="formula-item">
                <strong>Hàm Mất mát Đa tác vụ (Multi-Task Loss):</strong>
                <code>${arch.total_loss_function}</code>
            </div>
        </div>
    `;
}
