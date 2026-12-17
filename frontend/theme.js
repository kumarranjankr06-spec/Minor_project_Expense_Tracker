(function () {
    const STORAGE_KEY = "expenso_theme";

    function getSavedTheme() {
        try {
            const saved = localStorage.getItem(STORAGE_KEY);
            if (saved === "dark" || saved === "light") return saved;
        } catch (err) {
            // Ignore storage access errors
        }
        return "light";
    }

    function applyTheme(theme) {
        const normalized = theme === "dark" ? "dark" : "light";
        document.documentElement.setAttribute("data-theme", normalized);
        try {
            localStorage.setItem(STORAGE_KEY, normalized);
        } catch (err) {
            // Ignore storage access errors
        }
        updateToggleUI(normalized);
        window.dispatchEvent(new CustomEvent("expenso:themechange", { detail: { theme: normalized } }));
    }

    function updateToggleUI(theme) {
        const btn = document.getElementById("themeToggle");
        if (!btn) return;
        const isDark = theme === "dark";
        btn.setAttribute("aria-pressed", String(isDark));
        btn.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");

        const sunIcon = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>';
        const moonIcon = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';

        btn.innerHTML = isDark
            ? `${sunIcon}<span>Light</span>`
            : `${moonIcon}<span>Dark</span>`;
    }

    // Apply immediately before first paint
    const initialTheme = getSavedTheme();
    document.documentElement.setAttribute("data-theme", initialTheme);

    document.addEventListener("DOMContentLoaded", function () {
        updateToggleUI(getSavedTheme());
        const btn = document.getElementById("themeToggle");
        if (btn) {
            btn.addEventListener("click", function () {
                const current = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
                applyTheme(current === "dark" ? "light" : "dark");
            });
        }
    });
})();
