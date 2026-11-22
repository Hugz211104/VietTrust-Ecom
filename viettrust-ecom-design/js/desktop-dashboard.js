/**
 * VietTrust-Ecom Desktop Dashboard Controller
 * Forensic E-commerce Audit, 6-Aspect ABSA Radar & Bayesian Trust Ranking
 */

(function () {
  const ASPECT_ORDER = ["QUALITY", "AUTHENTICITY", "PRICE", "SERVICE", "PACKAGING", "SHIPPING"];
  const ASPECT_LABELS = {
    QUALITY: "Chất lượng",
    AUTHENTICITY: "Chính hãng",
    PRICE: "Giá cả",
    SERVICE: "Dịch vụ",
    PACKAGING: "Đóng gói",
    SHIPPING: "Giao hàng",
  };

  let dashboardState = null;
  let inspectedProduct = null;
  let activeReviewFilter = "ALL";

  document.addEventListener("DOMContentLoaded", () => {
    window.VietTrustApp.initSharedNavigation();
    bindDashboardEvents();
    fetchDashboardOverview();
    fetchExperimentsReport();
    executeSandboxAnalysis();
  });

  function bindDashboardEvents() {
    document.getElementById("filterPlatform")?.addEventListener("change", renderForensicLeaderboard);
    document.getElementById("filterCategory")?.addEventListener("change", renderForensicLeaderboard);
    document.getElementById("btnCrawlSubmit")?.addEventListener("click", handleCrawlProduct);
    document.getElementById("btnResetDataset")?.addEventListener("click", handleResetDataset);
    document.getElementById("btnStateRetry")?.addEventListener("click", () => fetchDashboardOverview());
    document.getElementById("btnStateLoadSample")?.addEventListener("click", () => {
      const input = document.getElementById("crawlUrlInput");
      if (input) input.value = "https://tiki.vn/tai-nghe-bluetooth-p273258825.html";
      handleCrawlProduct();
    });

    // Nút mẫu thu thập nhanh
    document.querySelectorAll("[data-sample-url]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const url = btn.getAttribute("data-sample-url");
        const input = document.getElementById("crawlUrlInput");
        if (input && url) {
          input.value = url;
          handleCrawlProduct();
        }
      });
    });

    // Bộ chuyển đổi trạng thái CJX (Loading / Empty / Error / Success)
    document.querySelectorAll("[data-trigger-state]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const st = btn.getAttribute("data-trigger-state");
        window.VietTrustApp.setSystemState(st);
      });
    });

    // Chọn sản phẩm trong Inspector
    document.getElementById("inspectorProductSelect")?.addEventListener("change", (e) => {
      fetchProductInspector(e.target.value);
    });

    // Thêm bình luận thực nghiệm vào sản phẩm
    document.getElementById("btnSubmitNewReview")?.addEventListener("click", handleAddProductReview);

    // Lọc bình luận theo nhãn phân loại
    document.querySelectorAll("[data-review-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-review-filter]").forEach((b) => {
          b.classList.remove("btn-secondary");
          b.classList.add("btn-ghost");
        });
        btn.classList.remove("btn-ghost");
        btn.classList.add("btn-secondary");
        activeReviewFilter = btn.getAttribute("data-review-filter") || "ALL";
        renderInspectorReviewStream();
      });
    });

    // Thanh trượt trọng số 6 khía cạnh trong Recommender
    ASPECT_ORDER.forEach((aspect) => {
      const slider = document.getElementById(`weight_${aspect}`);
      const out = document.getElementById(`val_${aspect}`);
      slider?.addEventListener("input", () => {
        if (out) out.textContent = `${slider.value}%`;
      });
    });

    const minTrustInput = document.getElementById("recMinTrust");
    minTrustInput?.addEventListener("input", () => {
      const out = document.getElementById("val_minTrust");
      if (out) out.textContent = `${minTrustInput.value}`;
    });

    document.querySelectorAll("[data-persona]").forEach((btn) => {
      btn.addEventListener("click", () => {
        applyPersonaWeights(btn.getAttribute("data-persona"));
      });
    });

    document.getElementById("btnRunRecommender")?.addEventListener("click", executeRecommendation);

    // Mẫu câu kiểm thử nhanh trong NLP Sandbox
    document.querySelectorAll("[data-sandbox-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        applySandboxPreset(btn.getAttribute("data-sandbox-preset"));
      });
    });

    document.getElementById("btnRunSandbox")?.addEventListener("click", executeSandboxAnalysis);
  }

  /* ========================================================================
     1. TỔNG QUAN HỆ THỐNG & BẢNG XẾP HẠNG TÍN NHIỆM (VIEW 1)
     ======================================================================== */
  async function fetchDashboardOverview(focusProductId = null) {
    window.VietTrustApp.setSystemState("loading", "Đang đồng bộ cơ sở dữ liệu kiểm định và mô hình phân loại");
    try {
      const res = await fetch("/api/dashboard");
      if (!res.ok) throw new Error("API status error");
      dashboardState = await res.json();

      renderStatStrip(dashboardState.kpis);
      populateFilterSelects(dashboardState.platforms, dashboardState.categories);
      renderForensicLeaderboard();
      renderCalibrationSideSummary(dashboardState.leaderboard, dashboardState.label_distribution);
      populateInspectorSelect(dashboardState.leaderboard, focusProductId);
      executeRecommendation();

      window.VietTrustApp.setSystemState(
        "success",
        `Đã kiểm định ${dashboardState.kpis.total_products} sản phẩm và ${dashboardState.kpis.total_reviews_analyzed} bình luận đa sàn`
      );
    } catch (err) {
      window.VietTrustApp.setSystemState("error", "Không thể kết nối tới máy chủ phân tích FastAPI");
    }
  }

  function renderStatStrip(kpis) {
    const container = document.getElementById("statStripContainer");
    if (!container) return;

    const authenticPct = ((kpis.authentic_reviews_count / Math.max(1, kpis.total_reviews_analyzed)) * 100).toFixed(1);
    const fakePct = Number(kpis.fake_detection_rate_pct || 0).toFixed(1);

    container.innerHTML = `
      <article class="stat-card" data-ai-id="stat-total-reviews">
        <span class="stat-label">Tổng bình luận đã kiểm định</span>
        <div class="stat-figure">${kpis.total_reviews_analyzed}</div>
        <span class="stat-compare">Trên ${kpis.total_products} sản phẩm Tiki, Shopee, Lazada</span>
      </article>
      <article class="stat-card" data-ai-id="stat-authentic-rate">
        <span class="stat-label">Đánh giá người mua thực chất</span>
        <div class="stat-figure">${kpis.authentic_reviews_count}</div>
        <span class="stat-compare">Chiếm ${authenticPct}% tổng lượng dữ liệu đầu vào</span>
      </article>
      <article class="stat-card" data-ai-id="stat-fake-detected">
        <span class="stat-label">Bình luận Seeding và rác kiếm xu</span>
        <div class="stat-figure accent">${kpis.fake_or_spam_detected}</div>
        <span class="stat-compare">Đã loại bỏ ${fakePct}% nhiễu khỏi phép tính điểm</span>
      </article>
      <article class="stat-card" data-ai-id="stat-trust-avg">
        <span class="stat-label">Chỉ số tín nhiệm trung bình</span>
        <div class="stat-figure">${Number(kpis.avg_system_trust_score).toFixed(1)}</div>
        <span class="stat-compare">Phát hiện ${kpis.manipulated_products_flagged} gian hàng thao túng điểm sao</span>
      </article>
    `;
  }

  function populateFilterSelects(platforms, categories) {
    const platEl = document.getElementById("filterPlatform");
    const catEl = document.getElementById("filterCategory");
    const recCatEl = document.getElementById("recCategorySelect");

    if (platEl) {
      const prev = platEl.value;
      platEl.innerHTML = `<option value="ALL">Tất cả sàn TMĐT</option>` +
        platforms.map((p) => `<option value="${p}">${p}</option>`).join("");
      if (platforms.includes(prev)) platEl.value = prev;
    }

    const catHtml = `<option value="ALL">Tất cả ngành hàng</option>` +
      categories.map((c) => `<option value="${c}">${c}</option>`).join("");

    if (catEl) {
      const prevC = catEl.value;
      catEl.innerHTML = catHtml;
      if (categories.includes(prevC)) catEl.value = prevC;
    }
    if (recCatEl) recCatEl.innerHTML = catHtml;
  }

  function buildDeltaCalibrationHtml(rawRating, trustRating, delta) {
    const trustPct = Math.max(0, Math.min(100, (trustRating / 5.0) * 100));
    const rawPct = Math.max(0, Math.min(100, (rawRating / 5.0) * 100));
    const infLeft = Math.min(trustPct, rawPct);
    const infWidth = Math.max(0, rawPct - trustPct);
    const deltaSign = delta > 0 ? `+${delta.toFixed(2)}` : delta.toFixed(2);
    const deltaColor = delta >= 0.45 ? "text-negative" : (delta >= 0.20 ? "text-warning" : "text-positive");

    return `
      <div class="delta-calibration">
        <div class="delta-calibration-header">
          <span class="text-primary">${trustRating.toFixed(2)} <span class="text-muted">/ ${rawRating.toFixed(2)} gốc</span></span>
          <span class="${deltaColor}">ΔR ${deltaSign}</span>
        </div>
        <div class="delta-track" title="Thanh xanh: Điểm thực chất Bayes | Vùng đỏ: Độ lệch ảo do Seeding">
          <div class="delta-fill-trust" style="width: ${trustPct.toFixed(1)}%;"></div>
          <div class="delta-fill-inflation" style="left: ${infLeft.toFixed(1)}%; width: ${infWidth.toFixed(1)}%;"></div>
        </div>
      </div>
    `;
  }

  function getTierTagClass(tier) {
    if (tier === "DIAMOND_TRUST") return "tag-positive";
    if (tier === "VERIFIED_GOOD") return "tag-neutral";
    if (tier === "SEEDING_WARNING") return "tag-warning";
    return "tag-negative";
  }

  function renderForensicLeaderboard() {
    if (!dashboardState) return;
    const plat = document.getElementById("filterPlatform")?.value || "ALL";
    const cat = document.getElementById("filterCategory")?.value || "ALL";
    const tbody = document.getElementById("leaderboardBody");
    if (!tbody) return;

    const list = dashboardState.leaderboard.filter((item) => {
      const mPlat = plat === "ALL" || item.platform === plat;
      const mCat = cat === "ALL" || item.category === cat;
      return mPlat && mCat;
    });

    if (list.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-muted" style="text-align:center; padding: 24px;">Không có sản phẩm nào khớp điều kiện lọc</td></tr>`;
      return;
    }

    tbody.innerHTML = list.map((prod, index) => {
      const fakePct = (prod.fake_ratio * 100).toFixed(1);
      const seedPct = (prod.seeding_ratio * 100).toFixed(0);
      const spamPct = (prod.spam_reward_ratio * 100).toFixed(0);
      const tierClass = getTierTagClass(prod.trust_tier);
      const isSelected = inspectedProduct && inspectedProduct.product_id === prod.product_id;

      return `
        <tr class="${isSelected ? 'selected-row' : ''}" data-product-row="${prod.product_id}">
          <td class="num-col text-muted">${String(index + 1).padStart(2, "0")}</td>
          <td>
            <div class="product-cell-title">${prod.name}</div>
            <div class="product-cell-meta">${prod.shop_name} · ${prod.category} · <span class="mono-num text-secondary">${window.VietTrustApp.formatVND(prod.price_vnd)}</span></div>
          </td>
          <td><span class="status-tag tag-neutral">${prod.platform}</span></td>
          <td>${buildDeltaCalibrationHtml(prod.raw_avg_rating, prod.trust_adjusted_rating, prod.rating_inflation_delta)}</td>
          <td class="num-col">
            <div class="${prod.fake_ratio >= 0.4 ? 'text-negative' : 'text-primary'}">${fakePct}%</div>
            <div class="text-muted" style="font-size:11px;">Seeding ${seedPct}% · Xu ${spamPct}%</div>
          </td>
          <td class="num-col">
            <div class="text-primary" style="font-size:15px; font-weight:500;">${prod.trust_score.toFixed(1)}</div>
            <span class="status-tag ${tierClass}"><span class="status-dot"></span>${prod.trust_tier_vi}</span>
          </td>
          <td style="text-align:right;">
            <button type="button" class="btn btn-secondary btn-sm" data-inspect-id="${prod.product_id}">
              Hồ sơ kiểm định
            </button>
          </td>
        </tr>
      `;
    }).join("");

    tbody.querySelectorAll("[data-inspect-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pid = btn.getAttribute("data-inspect-id");
        if (pid) {
          const sel = document.getElementById("inspectorProductSelect");
          if (sel) sel.value = pid;
          fetchProductInspector(pid);
          window.VietTrustApp.switchView("view-inspector");
        }
      });
    });
  }

  function renderCalibrationSideSummary(products, labelDist) {
    const container = document.getElementById("forensicSideSummary");
    if (!container) return;

    const totalRev = Object.values(labelDist || {}).reduce((a, b) => a + b, 0) || 1;
    const rows = [
      { key: "AUTHENTIC", label: "Đánh giá thực chất (Authentic)", count: labelDist.AUTHENTIC || 0, cls: "lead" },
      { key: "SEEDING", label: "Seeding tâng bốc / Buff đơn", count: labelDist.SEEDING || 0, cls: "low" },
      { key: "SPAM_REWARD", label: "Bình luận rác kiếm xu", count: labelDist.SPAM_REWARD || 0, cls: "" },
      { key: "UNVERIFIED_ATTACK", label: "Công kích chưa xác thực", count: labelDist.UNVERIFIED_ATTACK || 0, cls: "" },
    ];

    const mostManipulated = [...products].sort((a, b) => b.rating_inflation_delta - a.rating_inflation_delta)[0];

    container.innerHTML = `
      <div class="aspect-stack">
        ${rows.map((r) => {
          const pct = ((r.count / totalRev) * 100).toFixed(1);
          return `
            <div class="aspect-row">
              <div class="aspect-row-head">
                <span class="text-secondary">${r.label}</span>
                <span class="mono-num text-primary">${r.count} (${pct}%)</span>
              </div>
              <div class="aspect-track">
                <div class="aspect-fill ${r.cls}" style="width: ${pct}%;"></div>
              </div>
            </div>
          `;
        }).join("")}
      </div>

      ${mostManipulated ? `
        <div class="inset-panel" style="margin-top: 20px;">
          <div class="text-muted" style="font-size:12px; margin-bottom:4px;">Phát hiện độ lệch điểm sao lớn nhất</div>
          <div class="text-primary" style="font-weight:500; font-size:13px;">${mostManipulated.name}</div>
          <div class="mono-num text-negative" style="font-size:12px; margin-top:4px;">
            Sao gốc ${mostManipulated.raw_avg_rating.toFixed(2)} → Thực chất ${mostManipulated.trust_adjusted_rating.toFixed(2)} (ΔR +${mostManipulated.rating_inflation_delta.toFixed(2)})
          </div>
        </div>
      ` : ""}
    `;
  }

  async function handleCrawlProduct() {
    const input = document.getElementById("crawlUrlInput");
    const btn = document.getElementById("btnCrawlSubmit");
    const urlOrId = (input?.value || "").trim();

    if (!urlOrId) {
      window.VietTrustApp.setSystemState("empty", "Nhập đường dẫn sản phẩm Tiki, Shopee, Lazada hoặc mã Product ID để bắt đầu kiểm định");
      return;
    }

    if (btn) {
      btn.disabled = true;
      btn.textContent = "Đang thu thập...";
    }
    window.VietTrustApp.setSystemState("loading", `Đang thu thập dữ liệu từ ${urlOrId} và chạy mô hình Hybrid NLP`);

    try {
      const res = await fetch("/api/crawl", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url_or_id: urlOrId }),
      });
      if (!res.ok) throw new Error("Crawl error");
      const prod = await res.json();

      await fetchDashboardOverview(prod.product_id);
      window.VietTrustApp.setSystemState(
        "success",
        `Đã kiểm định ${prod.name} (${prod.total_reviews} bình luận · Nguồn ${prod.crawl_source} · Trust Score ${prod.trust_score.toFixed(1)})`
      );
      window.VietTrustApp.switchView("view-inspector");
    } catch (err) {
      window.VietTrustApp.setSystemState("error", "Không thể thu thập dữ liệu từ đường dẫn đã nhập");
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.textContent = "Thu thập và kiểm định";
      }
    }
  }

  async function handleResetDataset() {
    window.VietTrustApp.setSystemState("loading", "Đang khôi phục tập dữ liệu thực nghiệm gốc");
    await fetch("/api/reset-demo", { method: "POST" });
    await fetchDashboardOverview();
  }

  /* ========================================================================
     2. HỒ SƠ MỔ XẺ SẢN PHẨM & BIỂU ĐỒ RADAR 6 KHÍA CẠNH (VIEW 2)
     ======================================================================== */
  function populateInspectorSelect(products, selectedId = null) {
    const sel = document.getElementById("inspectorProductSelect");
    if (!sel || !products.length) return;

    const targetId = selectedId || (inspectedProduct ? inspectedProduct.product_id : products[0].product_id);
    sel.innerHTML = products.map((p) =>
      `<option value="${p.product_id}">[${p.platform}] ${p.name} — Trust ${p.trust_score.toFixed(1)}</option>`
    ).join("");
    sel.value = targetId;
    fetchProductInspector(targetId);
  }

  async function fetchProductInspector(productId) {
    try {
      const res = await fetch(`/api/products/${productId}`);
      if (!res.ok) return;
      inspectedProduct = await res.json();
      renderInspectorHeaderAndVerdict(inspectedProduct);
      renderInspectorRadarAndAspects(inspectedProduct.aspect_profile);
      renderInspectorReviewStream();
    } catch (err) {
      console.error("Inspector load failed", err);
    }
  }

  function renderInspectorHeaderAndVerdict(prod) {
    const box = document.getElementById("inspectorSummaryPanel");
    if (!box) return;

    const lc = prod.label_counts || {};
    const tierClass = getTierTagClass(prod.trust_tier);

    box.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap; margin-bottom:16px;">
        <div>
          <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
            <span class="status-tag tag-neutral">${prod.platform}</span>
            <span class="status-tag ${tierClass}"><span class="status-dot"></span>${prod.trust_tier_vi}</span>
            <span class="mono-num text-muted" style="font-size:12px;">ID: ${prod.product_id}</span>
          </div>
          <h3 style="font-size:18px; line-height:24px;">${prod.name}</h3>
          <div class="text-secondary" style="font-size:13px; margin-top:4px;">
            Gian hàng: ${prod.shop_name} · Thương hiệu: ${prod.brand} · Giá niêm yết: <span class="mono-num text-primary">${window.VietTrustApp.formatVND(prod.price_vnd)}</span>
          </div>
        </div>
        <div style="text-align:right;">
          <div class="text-muted" style="font-size:12px;">Điểm tín nhiệm tổng hợp</div>
          <div class="stat-figure accent">${prod.trust_score.toFixed(1)}<span class="text-muted" style="font-size:16px;">/100</span></div>
        </div>
      </div>

      <div class="grid-12" style="margin-bottom:16px; gap:12px;">
        <div class="col-4 inset-panel">
          <div class="text-muted" style="font-size:12px;">Điểm hiển thị gốc trên sàn</div>
          <div class="mono-num text-primary" style="font-size:22px; font-weight:500; margin-top:4px;">${prod.raw_avg_rating.toFixed(2)} / 5.00</div>
        </div>
        <div class="col-4 inset-panel">
          <div class="text-muted" style="font-size:12px;">Điểm thực chất hiệu chỉnh Bayes</div>
          <div class="mono-num text-positive" style="font-size:22px; font-weight:500; margin-top:4px;">${prod.trust_adjusted_rating.toFixed(2)} / 5.00</div>
        </div>
        <div class="col-4 inset-panel">
          <div class="text-muted" style="font-size:12px;">Độ lệch sao ảo (ΔR)</div>
          <div class="mono-num ${prod.rating_inflation_delta >= 0.45 ? 'text-negative' : 'text-secondary'}" style="font-size:22px; font-weight:500; margin-top:4px;">
            ${prod.rating_inflation_delta > 0 ? '+' : ''}${prod.rating_inflation_delta.toFixed(2)}
          </div>
        </div>
      </div>

      <div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:16px;">
        <span class="status-tag tag-positive"><span class="status-dot"></span>Thực chất: ${lc.AUTHENTIC || 0} (${(prod.authentic_ratio * 100).toFixed(0)}%)</span>
        <span class="status-tag tag-warning"><span class="status-dot"></span>Seeding: ${lc.SEEDING || 0} (${(prod.seeding_ratio * 100).toFixed(0)}%)</span>
        <span class="status-tag tag-negative"><span class="status-dot"></span>Rác nhận xu: ${lc.SPAM_REWARD || 0} (${(prod.spam_reward_ratio * 100).toFixed(0)}%)</span>
        <span class="status-tag tag-neutral"><span class="status-dot"></span>Công kích chưa xác thực: ${lc.UNVERIFIED_ATTACK || 0}</span>
      </div>

      <div class="inset-panel">
        <div class="text-muted" style="font-size:12px; margin-bottom:4px;">Kết luận kiểm định tự động</div>
        <div class="text-primary" style="font-size:13px; line-height:20px;">${prod.ai_verdict.replace(/[⚠️✅!]/g, "").trim()}</div>
      </div>
    `;
  }

  function renderInspectorRadarAndAspects(aspectProfile) {
    const radarBox = document.getElementById("radarSvgContainer");
    const barsBox = document.getElementById("aspectBarsContainer");
    if (!radarBox || !barsBox) return;

    const width = 360;
    const height = 260;
    const cx = width / 2;
    const cy = height / 2;
    const maxR = 78;
    const rings = [1, 2, 3, 4, 5];

    let gridSvg = "";
    rings.forEach((level) => {
      const r = (level / 5) * maxR;
      const pts = ASPECT_ORDER.map((_, idx) => {
        const ang = (Math.PI * 2 * idx) / ASPECT_ORDER.length - Math.PI / 2;
        return `${(cx + r * Math.cos(ang)).toFixed(1)},${(cy + r * Math.sin(ang)).toFixed(1)}`;
      }).join(" ");
      gridSvg += `<polygon points="${pts}" fill="none" stroke="rgba(237,237,237,0.08)" stroke-width="1" />`;
    });

    let axesSvg = "";
    let labelsSvg = "";
    const polyPts = [];

    ASPECT_ORDER.forEach((key, idx) => {
      const ang = (Math.PI * 2 * idx) / ASPECT_ORDER.length - Math.PI / 2;
      const x2 = cx + maxR * Math.cos(ang);
      const y2 = cy + maxR * Math.sin(ang);
      axesSvg += `<line x1="${cx}" y1="${cy}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="rgba(237,237,237,0.08)" stroke-width="1" />`;

      const score5 = Number(aspectProfile?.[key]?.score_5 || 3.5);
      const valR = (Math.max(1, Math.min(5, score5)) / 5) * maxR;
      const vx = cx + valR * Math.cos(ang);
      const vy = cy + valR * Math.sin(ang);
      polyPts.push(`${vx.toFixed(1)},${vy.toFixed(1)}`);

      const cosVal = Math.cos(ang);
      const sinVal = Math.sin(ang);
      const labelDist = maxR + 14;
      const lx = cx + labelDist * cosVal;
      const ly = cy + labelDist * sinVal;

      let anchor = "middle";
      if (cosVal > 0.25) anchor = "start";
      else if (cosVal < -0.25) anchor = "end";

      const dyOffset = Math.abs(sinVal) > 0.85 ? (sinVal < 0 ? -4 : 6) : 0;
      labelsSvg += `<text x="${lx.toFixed(1)}" y="${(ly + dyOffset).toFixed(1)}" text-anchor="${anchor}" dominant-baseline="middle" fill="#a1a1a6" font-size="11" font-family="var(--font-mono)">${ASPECT_LABELS[key]} ${score5.toFixed(1)}</text>`;
    });

    const dataShape = `<polygon points="${polyPts.join(" ")}" fill="rgba(245, 158, 11, 0.16)" stroke="#f59e0b" stroke-width="1.75" />`;
    const vertices = polyPts.map((pt) => {
      const [px, py] = pt.split(",");
      return `<circle cx="${px}" cy="${py}" r="3" fill="#f59e0b" />`;
    }).join("");

    radarBox.innerHTML = `
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="Biểu đồ Radar 6 khía cạnh ABSA">
        ${gridSvg}
        ${axesSvg}
        ${dataShape}
        ${vertices}
        ${labelsSvg}
      </svg>
    `;

    // Xác định khía cạnh điểm cao nhất để gán màu dẫn dắt (One accent per chart rule)
    let bestKey = ASPECT_ORDER[0];
    let bestVal = -1;
    ASPECT_ORDER.forEach((k) => {
      const sc = Number(aspectProfile?.[k]?.score_5 || 0);
      if (sc > bestVal) {
        bestVal = sc;
        bestKey = k;
      }
    });

    barsBox.innerHTML = ASPECT_ORDER.map((key) => {
      const a = aspectProfile?.[key];
      if (!a) return "";
      const fillCls = a.score_5 < 3.4 ? "low" : (key === bestKey ? "lead" : "");
      return `
        <div class="aspect-row">
          <div class="aspect-row-head">
            <span class="text-primary">${a.aspect_name_vi}</span>
            <span class="mono-num text-secondary">${a.score_5.toFixed(2)} / 5.00 <span class="text-muted">(+${a.positive_count} / -${a.negative_count})</span></span>
          </div>
          <div class="aspect-track">
            <div class="aspect-fill ${fillCls}" style="width: ${a.score_100}%;"></div>
          </div>
        </div>
      `;
    }).join("");
  }

  function renderInspectorReviewStream() {
    if (!inspectedProduct) return;
    const container = document.getElementById("inspectorReviewsList");
    if (!container) return;

    const allReviews = inspectedProduct.reviews || [];
    const filtered = allReviews.filter((r) => {
      if (activeReviewFilter === "ALL") return true;
      return r.predicted_label === activeReviewFilter;
    });

    if (filtered.length === 0) {
      container.innerHTML = `<div class="inset-panel text-muted" style="text-align:center; padding:24px;">Không có bình luận nào trong phân nhóm này</div>`;
      return;
    }

    container.innerHTML = filtered.map((rev) => {
      const tagClass = rev.predicted_label === "AUTHENTIC"
        ? "tag-positive"
        : (rev.predicted_label === "SEEDING" ? "tag-warning" : "tag-negative");

      const mentionedAspects = Object.values(rev.absa?.aspects || {}).filter((a) => a.mentioned);
      const aspectTags = mentionedAspects.map((a) => {
        const polCls = a.label === "POSITIVE" ? "tag-positive" : (a.label === "NEGATIVE" ? "tag-negative" : "tag-neutral");
        return `<span class="status-tag ${polCls}">${a.aspect_name_vi}: ${a.rating_equivalent?.toFixed(2) || "3.00"}</span>`;
      }).join(" ");

      const cleanReasons = (rev.explanation_reasons || []).map((r) =>
        `<div>· ${r.replace(/!/g, "")}</div>`
      ).join("");

      return `
        <article class="review-item ${rev.is_suspicious ? 'flagged' : ''}">
          <div class="review-item-head">
            <div class="review-author-line">
              <span class="text-primary" style="font-weight:500;">${rev.author_name}</span>
              <span class="mono-num text-secondary">${rev.star_rating}.0 sao</span>
              <span class="status-tag tag-neutral">${rev.is_verified_purchase ? "Đã xác thực mua" : "Chưa xác thực"}</span>
              <span class="mono-num text-muted" style="font-size:12px;">${rev.created_at}</span>
            </div>
            <div style="display:flex; align-items:center; gap:8px;">
              <span class="status-tag ${tagClass}"><span class="status-dot"></span>${rev.predicted_label_vi} · P_fake ${(rev.fake_probability * 100).toFixed(0)}%</span>
              <span class="keycap">w_i = ${rev.credibility_weight.toFixed(2)}</span>
            </div>
          </div>

          <p class="review-body-copy">${rev.raw_text}</p>

          <div style="display:flex; flex-wrap:wrap; gap:6px;">
            ${aspectTags || '<span class="text-muted" style="font-size:12px;">Không đề cập khía cạnh kỹ thuật cụ thể</span>'}
          </div>

          <div class="evidence-list">
            <div class="text-muted">Bằng chứng giải thích mô hình (XAI):</div>
            ${cleanReasons}
          </div>
        </article>
      `;
    }).join("");
  }

  async function handleAddProductReview() {
    if (!inspectedProduct) return;
    const textEl = document.getElementById("newRevText");
    const text = (textEl?.value || "").trim();
    if (!text) return;

    const payload = {
      author_name: document.getElementById("newRevAuthor")?.value.trim() || "Người mua kiểm thử",
      star_rating: parseInt(document.getElementById("newRevStar")?.value || "5", 10),
      is_verified: Boolean(document.getElementById("newRevVerified")?.checked),
      has_media: Boolean(document.getElementById("newRevMedia")?.checked),
      text: text,
    };

    const res = await fetch(`/api/products/${inspectedProduct.product_id}/reviews`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) return;
    const updated = await res.json();
    if (textEl) textEl.value = "";
    inspectedProduct = updated;
    renderInspectorHeaderAndVerdict(updated);
    renderInspectorRadarAndAspects(updated.aspect_profile);
    renderInspectorReviewStream();
    fetchDashboardOverview(updated.product_id);
  }

  /* ========================================================================
     3. ĐỀ XUẤT SẢN PHẨM THEO TRỌNG SỐ KHÍA CẠNH (VIEW 3)
     ======================================================================== */
  function applyPersonaWeights(persona) {
    const map = {
      BALANCED: { QUALITY: 20, AUTHENTICITY: 20, PRICE: 20, SERVICE: 15, PACKAGING: 12, SHIPPING: 13 },
      QUALITY_AUTH: { QUALITY: 45, AUTHENTICITY: 40, PRICE: 5, SERVICE: 5, PACKAGING: 2, SHIPPING: 3 },
      STUDENT_PRICE: { QUALITY: 35, AUTHENTICITY: 15, PRICE: 45, SERVICE: 2, PACKAGING: 1, SHIPPING: 2 },
      GIFT_FAST: { QUALITY: 20, AUTHENTICITY: 25, PRICE: 5, SERVICE: 10, PACKAGING: 20, SHIPPING: 20 },
    };
    const w = map[persona] || map.BALANCED;
    ASPECT_ORDER.forEach((k) => {
      const s = document.getElementById(`weight_${k}`);
      const o = document.getElementById(`val_${k}`);
      if (s) s.value = String(w[k]);
      if (o) o.textContent = `${w[k]}%`;
    });
    executeRecommendation();
  }

  async function executeRecommendation() {
    const weights = {};
    ASPECT_ORDER.forEach((k) => {
      weights[k] = parseFloat(document.getElementById(`weight_${k}`)?.value || "15");
    });

    const category = document.getElementById("recCategorySelect")?.value || "ALL";
    const minTrust = parseFloat(document.getElementById("recMinTrust")?.value || "60");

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
      renderRecommendationList(data.recommendations || []);
    } catch (err) {
      console.error("Recommender failed", err);
    }
  }

  function renderRecommendationList(items) {
    const container = document.getElementById("recommendationResults");
    if (!container) return;

    if (!items.length) {
      container.innerHTML = `<div class="inset-panel text-muted" style="text-align:center; padding:24px;">Không có sản phẩm nào thỏa mãn ngưỡng tín nhiệm tối thiểu đã chọn</div>`;
      return;
    }

    container.innerHTML = items.map((prod) => {
      const tierClass = getTierTagClass(prod.trust_tier);
      const aspectSummary = ASPECT_ORDER.map((k) => {
        const a = prod.aspect_profile?.[k];
        return a ? `<span class="keycap">${ASPECT_LABELS[k]} ${a.score_5.toFixed(1)}</span>` : "";
      }).join(" ");

      return `
        <article class="inset-panel" style="margin-bottom:12px; display:flex; justify-content:space-between; align-items:flex-start; gap:20px;">
          <div style="flex:1;">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:6px;">
              <span class="keycap">Hạng ${String(prod.recommendation_rank).padStart(2, "0")}</span>
              <span class="status-tag tag-neutral">${prod.platform}</span>
              <span class="status-tag ${tierClass}"><span class="status-dot"></span>${prod.trust_tier_vi}</span>
              <span class="mono-num text-secondary">${window.VietTrustApp.formatVND(prod.price_vnd)}</span>
            </div>
            <div class="text-primary" style="font-size:15px; font-weight:500; margin-bottom:6px;">${prod.name}</div>
            <div style="display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px;">${aspectSummary}</div>
            <div class="text-secondary" style="font-size:13px;">${prod.recommendation_reason.replace(/★/g, "")}</div>
          </div>
          <div style="text-align:right; min-width:128px;">
            <div class="text-muted" style="font-size:12px;">Điểm phù hợp</div>
            <div class="stat-figure accent" style="font-size:28px;">${prod.recommendation_score.toFixed(1)}</div>
            <button type="button" class="btn btn-secondary btn-sm" style="margin-top:8px;" data-rec-inspect="${prod.product_id}">
              Mổ xẻ hồ sơ
            </button>
          </div>
        </article>
      `;
    }).join("");

    container.querySelectorAll("[data-rec-inspect]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pid = btn.getAttribute("data-rec-inspect");
        if (pid) {
          const sel = document.getElementById("inspectorProductSelect");
          if (sel) sel.value = pid;
          fetchProductInspector(pid);
          window.VietTrustApp.switchView("view-inspector");
        }
      });
    });
  }

  /* ========================================================================
     4. PHÒNG THÍ NGHIỆM NLP TIẾNG VIỆT TRỰC TIẾP (VIEW 4)
     ======================================================================== */
  function applySandboxPreset(key) {
    const presets = {
      CONTRAST_AUTH: {
        text: "Sp dùng rất mượt, pin trâu, hàng auth nguyên seal nhưng giao hg qá chậm và vỏ hộp bị móp 1 góc, bù lại nv cskh tư vấn nhiệt tình",
        star: "4",
        verified: true,
        media: true,
      },
      SEEDING_PR: {
        text: "Sản phẩm tuyệt vời ông mặt trời 10 điểm không có nhưng, siêu phẩm của năm đây rồi, mọi người nên mua ngay kẻo lỡ nhé, shop uy tín nhất Việt Nam",
        star: "5",
        verified: false,
        media: false,
      },
      SPAM_COIN: {
        text: "Trăm năm trong cõi người ta, chữ tài chữ mệnh khéo là ghét nhau. Hình ảnh và video chỉ mang tính chất nhận xu đủ 50 ký tự thôi ạ",
        star: "5",
        verified: true,
        media: true,
      },
      UNVERIFIED_ATK: {
        text: "Shop lừa đảo treo đầu dê bán thịt chó, hàng rác rưởi tệ hại nhất từng thấy, mọi người tuyệt đối đừng mua ở đây kẻo mất tiền oan",
        star: "1",
        verified: false,
        media: false,
      },
    };
    const p = presets[key];
    if (!p) return;
    document.getElementById("sandboxTextInput").value = p.text;
    document.getElementById("sandboxStar").value = p.star;
    document.getElementById("sandboxVerified").checked = p.verified;
    document.getElementById("sandboxMedia").checked = p.media;
    executeSandboxAnalysis();
  }

  async function executeSandboxAnalysis() {
    const text = (document.getElementById("sandboxTextInput")?.value || "").trim();
    if (!text) return;

    const payload = {
      text: text,
      star_rating: parseInt(document.getElementById("sandboxStar")?.value || "5", 10),
      is_verified: Boolean(document.getElementById("sandboxVerified")?.checked),
      has_media: Boolean(document.getElementById("sandboxMedia")?.checked),
    };

    try {
      const res = await fetch("/api/analyze-review", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      renderSandboxResult(data);
    } catch (err) {
      console.error("Sandbox error", err);
    }
  }

  function renderSandboxResult(data) {
    const container = document.getElementById("sandboxOutputContainer");
    if (!container) return;

    const probs = data.class_probabilities || {};
    const tagClass = data.predicted_label === "AUTHENTIC"
      ? "tag-positive"
      : (data.predicted_label === "SEEDING" ? "tag-warning" : "tag-negative");

    const clausesHtml = (data.absa?.clauses || []).map((c, idx) => `
      <div class="inset-panel" style="padding:8px 12px;">
        <span class="mono-num text-muted">Mệnh đề 0${idx + 1}:</span>
        <span class="text-primary"> "${c.clause}"</span>
        <span class="mono-num text-secondary"> → [${c.detected_aspects.length ? c.detected_aspects.join(", ") : "GENERAL"}]</span>
      </div>
    `).join("");

    const aspectsGrid = ASPECT_ORDER.map((k) => {
      const a = data.absa?.aspects?.[k];
      if (!a) return "";
      const polCls = !a.mentioned
        ? "tag-neutral"
        : (a.label === "POSITIVE" ? "tag-positive" : (a.label === "NEGATIVE" ? "tag-negative" : "tag-warning"));
      return `
        <div class="inset-panel">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span class="text-primary" style="font-weight:500;">${a.aspect_name_vi}</span>
            <span class="status-tag ${polCls}">${a.label} ${a.rating_equivalent ? a.rating_equivalent.toFixed(2) : ""}</span>
          </div>
          ${a.evidence_clauses?.length ? `<div class="text-muted" style="font-size:12px; margin-top:6px;">"${a.evidence_clauses.join("; ")}"</div>` : ""}
        </div>
      `;
    }).join("");

    const topFeatures = Object.entries(data.behavioral_features || {})
      .slice(0, 12)
      .map(([k, v]) => `<span class="keycap">${k}: ${Number(v).toFixed(2)}</span>`)
      .join(" ");

    container.innerHTML = `
      <div class="grid-12">
        <div class="col-6 surface-card">
          <div class="card-header">
            <div>
              <h3 class="card-title">Phân loại độ tin cậy và giải thích XAI</h3>
              <p class="card-caption">Kết hợp biểu diễn ngữ nghĩa văn bản và 22 đặc trưng hành vi</p>
            </div>
            <span class="status-tag ${tagClass}"><span class="status-dot"></span>${data.predicted_label_vi}</span>
          </div>

          <div class="grid-12" style="gap:12px; margin-bottom:16px;">
            <div class="col-6 inset-panel">
              <div class="text-muted" style="font-size:12px;">Xác suất đánh giá ảo (P_fake)</div>
              <div class="mono-num text-primary" style="font-size:20px; font-weight:500;">${(data.fake_probability * 100).toFixed(1)}%</div>
            </div>
            <div class="col-6 inset-panel">
              <div class="text-muted" style="font-size:12px;">Trọng số tín nhiệm (w_i)</div>
              <div class="mono-num text-accent" style="font-size:20px; font-weight:500; color:var(--color-accent);">${data.credibility_weight.toFixed(4)}</div>
            </div>
          </div>

          <div class="aspect-stack" style="margin-bottom:16px;">
            <div class="aspect-row">
              <div class="aspect-row-head"><span>AUTHENTIC (Thực chất)</span><span class="mono-num">${((probs.AUTHENTIC || 0) * 100).toFixed(1)}%</span></div>
              <div class="aspect-track"><div class="aspect-fill lead" style="width:${(probs.AUTHENTIC || 0) * 100}%;"></div></div>
            </div>
            <div class="aspect-row">
              <div class="aspect-row-head"><span>SEEDING (Tâng bốc ảo / PR)</span><span class="mono-num">${((probs.SEEDING || 0) * 100).toFixed(1)}%</span></div>
              <div class="aspect-track"><div class="aspect-fill" style="width:${(probs.SEEDING || 0) * 100}%;"></div></div>
            </div>
            <div class="aspect-row">
              <div class="aspect-row-head"><span>SPAM_REWARD (Rác kiếm xu)</span><span class="mono-num">${((probs.SPAM_REWARD || 0) * 100).toFixed(1)}%</span></div>
              <div class="aspect-track"><div class="aspect-fill low" style="width:${(probs.SPAM_REWARD || 0) * 100}%;"></div></div>
            </div>
            <div class="aspect-row">
              <div class="aspect-row-head"><span>UNVERIFIED_ATTACK (Công kích ảo)</span><span class="mono-num">${((probs.UNVERIFIED_ATTACK || 0) * 100).toFixed(1)}%</span></div>
              <div class="aspect-track"><div class="aspect-fill" style="width:${(probs.UNVERIFIED_ATTACK || 0) * 100}%;"></div></div>
            </div>
          </div>

          <div class="inset-panel" style="margin-bottom:12px;">
            <div class="text-muted" style="font-size:12px; margin-bottom:6px;">Bằng chứng giải thích (Explainable AI)</div>
            ${(data.explanation_reasons || []).map((r) => `<div class="text-secondary" style="font-size:13px;">· ${r.replace(/!/g, "")}</div>`).join("")}
          </div>

          <div style="display:flex; flex-wrap:wrap; gap:6px;">${topFeatures}</div>
        </div>

        <div class="col-6 surface-card">
          <div class="card-header">
            <div>
              <h3 class="card-title">Chuẩn hóa Teencode, tách mệnh đề và 6 khía cạnh ABSA</h3>
              <p class="card-caption">Xử lý câu ghép tương phản tiếng Việt qua từ nối nhưng, tuy nhiên, bù lại</p>
            </div>
          </div>

          <div class="inset-panel" style="margin-bottom:12px;">
            <div class="text-muted" style="font-size:12px;">Văn bản sau khi giải mã Teencode và chuẩn hóa Unicode NFC</div>
            <div class="text-primary" style="margin-top:4px; font-weight:500;">"${data.normalized_text}"</div>
          </div>

          <div style="display:flex; flex-direction:column; gap:8px; margin-bottom:16px;">
            ${clausesHtml}
          </div>

          <div style="display:grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap:10px;">
            ${aspectsGrid}
          </div>
        </div>
      </div>
    `;
  }

  /* ========================================================================
     5. KẾT QUẢ THỰC NGHIỆM KHOA HỌC & CƠ SỞ TOÁN HỌC (VIEW 5)
     ======================================================================== */
  async function fetchExperimentsReport() {
    try {
      const res = await fetch("/api/experiments");
      const data = await res.json();
      renderExperimentsView(data);
    } catch (err) {
      console.error("Experiments load error", err);
    }
  }

  function renderExperimentsView(data) {
    const ev = data.evaluation;
    const arch = data.phobert_architecture;

    const ablationBody = document.getElementById("ablationTableBody");
    if (ablationBody && ev?.ablation_study) {
      ablationBody.innerHTML = ev.ablation_study.map((m, idx) => `
        <tr class="${idx >= 2 ? 'selected-row' : ''}">
          <td class="text-primary" style="font-weight:${idx >= 2 ? '500' : '400'};">${m.model_name}</td>
          <td class="num-col">${m.accuracy.toFixed(2)}%</td>
          <td class="num-col">${m.precision_macro.toFixed(2)}%</td>
          <td class="num-col">${m.recall_macro.toFixed(2)}%</td>
          <td class="num-col text-primary" style="font-weight:500;">${m.f1_macro.toFixed(2)}%</td>
        </tr>
      `).join("");
    }

    const perClassBody = document.getElementById("perClassTableBody");
    const perClass = ev?.proposed_model_metrics?.per_class || {};
    if (perClassBody) {
      perClassBody.innerHTML = Object.entries(perClass).map(([code, info]) => `
        <tr>
          <td><span class="mono-num text-primary">${code}</span> <span class="text-muted">(${info.label_vi})</span></td>
          <td class="num-col">${info.precision.toFixed(2)}%</td>
          <td class="num-col">${info.recall.toFixed(2)}%</td>
          <td class="num-col text-primary">${info.f1_score.toFixed(2)}%</td>
          <td class="num-col text-muted">${info.support}</td>
        </tr>
      `).join("");
    }

    const cmBox = document.getElementById("confusionMatrixContainer");
    const cm = ev?.proposed_model_metrics?.confusion_matrix || [];
    const labels = ev?.labels || [];
    if (cmBox && cm.length) {
      let html = `<table class="matrix-table"><thead><tr><th>Thực tế \\ Dự đoán</th>${labels.map((l) => `<th>${l}</th>`).join("")}</tr></thead><tbody>`;
      cm.forEach((row, rIdx) => {
        html += `<tr><th>${labels[rIdx]}</th>`;
        row.forEach((val, cIdx) => {
          html += `<td class="${rIdx === cIdx ? 'matrix-diag' : ''}">${val}</td>`;
        });
        html += `</tr>`;
      });
      html += `</tbody></table>`;
      cmBox.innerHTML = html;
    }

    const archBox = document.getElementById("phobertArchContainer");
    if (archBox && arch) {
      archBox.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:10px;">
          <div class="inset-panel">
            <div class="text-muted" style="font-size:12px;">Backbone ngôn ngữ tiền huấn luyện</div>
            <div class="mono-num text-primary" style="margin-top:2px;">${arch.backbone} (768 chiều)</div>
          </div>
          <div class="inset-panel">
            <div class="text-muted" style="font-size:12px;">Nhánh ánh xạ đặc trưng hành vi</div>
            <div class="mono-num text-primary" style="margin-top:2px;">${arch.behavioral_features_dim} đặc trưng định lượng → Linear(22, 64) + BatchNorm1d + ReLU</div>
          </div>
          <div class="inset-panel">
            <div class="text-muted" style="font-size:12px;">Biểu diễn hợp nhất đa phương thức (Late Fusion)</div>
            <div class="mono-num text-primary" style="margin-top:2px;">z = [h_CLS (768) || h_behav (64)] ∈ R^${arch.fused_representation_dim}</div>
          </div>
          <div class="inset-panel">
            <div class="text-muted" style="font-size:12px;">Hàm mất mát huấn luyện đa tác vụ</div>
            <div class="mono-num text-accent" style="margin-top:2px; color:var(--color-accent);">${arch.total_loss_function}</div>
          </div>
        </div>
      `;
    }
  }
})();
