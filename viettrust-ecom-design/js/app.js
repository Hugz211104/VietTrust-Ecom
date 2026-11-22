/**
 * VietTrust-Ecom Shared UI Primitives, Navigation & CJX State Manager
 * Follows Unslop (Damir Sokolovsky, CC BY 4.0) & Anti-AI-Design Contracts
 */

window.VietTrustApp = (function () {
  const LUCIDE_PATHS = {
    shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    table: '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/><path d="M9 9v12"/>',
    radar: '<path d="M19.07 4.93A10 10 0 0 0 6.99 3.34"/><path d="M4 6h.01"/><path d="M2.29 9.62A10 10 0 1 0 21.31 8.35"/><path d="M16.24 7.76A6 6 0 1 0 8.23 16.67"/><path d="M12 18h.01"/><path d="M17.99 11.66A6 6 0 0 1 15.77 16.67"/><circle cx="12" cy="12" r="2"/><path d="m13.41 10.59 5.66-5.66"/>',
    sliders: '<line x1="4" x2="4" y1="21" y2="14"/><line x1="4" x2="4" y1="10" y2="3"/><line x1="12" x2="12" y1="21" y2="12"/><line x1="12" x2="12" y1="8" y2="3"/><line x1="20" x2="20" y1="21" y2="16"/><line x1="20" x2="20" y1="12" y2="3"/><line x1="2" x2="6" y1="14" y2="14"/><line x1="10" x2="14" y1="8" y2="8"/><line x1="18" x2="22" y1="16" y2="16"/>',
    terminal: '<polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/>',
    chart: '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/>',
    search: '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    refresh: '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    external: '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    alert: '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    plus: '<path d="M5 12h14"/><path d="M12 5v14"/>',
    arrowRight: '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
  };

  function icon(name, extraClass = "") {
    const body = LUCIDE_PATHS[name] || LUCIDE_PATHS.shield;
    const cls = extraClass ? `icon ${extraClass}` : "icon";
    return `<svg class="${cls}" viewBox="0 0 24 24" aria-hidden="true">${body}</svg>`;
  }

  function formatVND(amount) {
    return new Intl.NumberFormat("vi-VN").format(Math.round(amount || 0)) + " ₫";
  }

  function formatFixed(num, digits = 2) {
    return Number(num || 0).toFixed(digits);
  }

  function switchView(viewId) {
    document.querySelectorAll(".desktop-nav-link[data-view]").forEach((btn) => {
      const isMatch = btn.getAttribute("data-view") === viewId;
      btn.classList.toggle("active", isMatch);
      btn.setAttribute("aria-current", isMatch ? "page" : "false");
    });

    document.querySelectorAll(".view-section").forEach((sec) => {
      sec.classList.toggle("active", sec.id === viewId);
    });
  }

  function setSystemState(state, message = "") {
    const shells = {
      loading: document.getElementById("stateShellLoading"),
      empty: document.getElementById("stateShellEmpty"),
      error: document.getElementById("stateShellError"),
      success: document.getElementById("stateShellSuccess"),
    };

    Object.entries(shells).forEach(([key, el]) => {
      if (!el) return;
      el.classList.toggle("hidden", key !== state);
    });

    if (message && shells[state]) {
      const textEl = shells[state].querySelector("[data-state-text]");
      if (textEl) textEl.textContent = message;
    }
  }

  function initSharedNavigation() {
    document.querySelectorAll(".desktop-nav-link[data-view]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-view");
        if (target) switchView(target);
      });
    });

    // Phím tắt bàn phím cho điều hướng nhanh (Alt+1..5 và phím / để tìm kiếm/crawl)
    document.addEventListener("keydown", (e) => {
      if (e.altKey && ["1", "2", "3", "4", "5"].includes(e.key)) {
        e.preventDefault();
        const map = {
          "1": "view-leaderboard",
          "2": "view-inspector",
          "3": "view-recommender",
          "4": "view-sandbox",
          "5": "view-experiments",
        };
        switchView(map[e.key]);
      } else if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)) {
        e.preventDefault();
        const crawlInput = document.getElementById("crawlUrlInput");
        if (crawlInput) crawlInput.focus();
      }
    });
  }

  return {
    icon,
    formatVND,
    formatFixed,
    switchView,
    setSystemState,
    initSharedNavigation,
  };
})();
