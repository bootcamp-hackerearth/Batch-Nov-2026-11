/* RET-CP-05 Sprint 3 Shared Base Script (Theme Toggle, Active Nav, Toast Helper) */

(() => {
  "use strict";

  const THEME_STORAGE_KEY = "ret_cp_05_theme";
  const ROOT = document.documentElement;

  /**
   * Apply light or dark theme and persist choice in localStorage.
   * @param {"light" | "dark"} theme
   */
  function applyTheme(theme) {
    const normalized = theme === "dark" ? "dark" : "light";
    ROOT.setAttribute("data-theme", normalized);

    const toggleBtn = document.getElementById("theme-toggle");
    const icon = document.getElementById("theme-toggle-icon");
    const label = document.getElementById("theme-toggle-label");

    if (toggleBtn) {
      const isDark = normalized === "dark";
      toggleBtn.setAttribute("aria-pressed", String(isDark));
      toggleBtn.setAttribute(
        "aria-label",
        isDark ? "Switch to light mode" : "Switch to dark mode"
      );
      if (icon) {
        icon.className = isDark ? "bi bi-sun-fill theme-icon" : "bi bi-moon-stars-fill theme-icon";
      }
      if (label) {
        label.textContent = isDark ? "Light" : "Dark";
      }
    }

    try {
      window.localStorage.setItem(THEME_STORAGE_KEY, normalized);
    } catch {
      // Ignore storage errors (e.g., restricted browser privacy modes).
    }
  }

  /**
   * Initialize theme from localStorage or OS preference.
   */
  function initTheme() {
    let saved = null;
    try {
      saved = window.localStorage.getItem(THEME_STORAGE_KEY);
    } catch {
      saved = null;
    }

    if (saved === "light" || saved === "dark") {
      applyTheme(saved);
    } else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
      applyTheme("dark");
    } else {
      applyTheme("light");
    }

    const toggleBtn = document.getElementById("theme-toggle");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", () => {
        const next = ROOT.getAttribute("data-theme") === "dark" ? "light" : "dark";
        applyTheme(next);
      });
    }
  }

  /**
   * Highlight the active navigation link matching the current pathname.
   */
  function initActiveNav() {
    const path = window.location.pathname;
    const links = document.querySelectorAll("[data-nav-path]");
    if (!links.length) return;

    let matched = false;
    links.forEach((link) => {
      const target = link.getAttribute("data-nav-path");
      if (target && path.startsWith(target)) {
        link.classList.add("active");
        link.setAttribute("aria-current", "page");
        matched = true;
      } else if (path !== "/" && !path.endsWith(".html")) {
        link.classList.remove("active");
        link.removeAttribute("aria-current");
      }
    });

    // Keep Dashboard active when opened standalone (e.g., file://.../base.html).
    if (!matched && links[0]) {
      links[0].classList.add("active");
      links[0].setAttribute("aria-current", "page");
    }
  }

  /**
   * Reusable Bootstrap 5 toast helper for future fetch() API responses.
   * @param {string} message - Toast body message.
   * @param {"info" | "success" | "warning" | "danger"} [variant="info"]
   * @param {string} [title="Notification"]
   */
  function showToast(message, variant = "info", title = "Notification") {
    const container = document.getElementById("toast-container");
    if (!container || typeof bootstrap === "undefined") return;

    const allowed = new Set(["info", "success", "warning", "danger"]);
    const level = allowed.has(variant) ? variant : "info";
    const bgClass = level === "info" ? "text-bg-primary" : `text-bg-${level}`;

    const toastEl = document.createElement("div");
    toastEl.className = `toast align-items-center border-0 ${bgClass}`;
    toastEl.setAttribute("role", level === "danger" ? "alert" : "status");
    toastEl.setAttribute("aria-live", level === "danger" ? "assertive" : "polite");
    toastEl.setAttribute("aria-atomic", "true");

    const wrapper = document.createElement("div");
    wrapper.className = "d-flex";

    const body = document.createElement("div");
    body.className = "toast-body";
    const strong = document.createElement("strong");
    strong.className = "me-1";
    strong.textContent = `${title}:`;
    body.appendChild(strong);
    body.appendChild(document.createTextNode(message));

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "btn-close btn-close-white me-2 m-auto";
    closeBtn.setAttribute("data-bs-dismiss", "toast");
    closeBtn.setAttribute("aria-label", "Close notification");

    wrapper.appendChild(body);
    wrapper.appendChild(closeBtn);
    toastEl.appendChild(wrapper);
    container.appendChild(toastEl);

    const toast = new bootstrap.Toast(toastEl, { delay: 4000 });
    toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
    toast.show();
  }

  // Expose minimal shared API for downstream Sprint 3 feature pages.
  window.RetApp = Object.freeze({
    applyTheme,
    showToast,
  });

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initActiveNav();
  });
})();
