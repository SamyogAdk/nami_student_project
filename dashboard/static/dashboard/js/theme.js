(() => {
    const buttons = document.querySelectorAll("[data-theme-toggle]");

    function updateButtons(isDark) {
        buttons.forEach((button) => {
            button.setAttribute("aria-checked", String(isDark));
            const label = isDark ? "Switch to light mode" : "Switch to dark mode";
            button.setAttribute("aria-label", label);
            button.setAttribute("title", label);
        });
    }

    const isDark = document.documentElement.dataset.theme === "dark";
    updateButtons(isDark);

    buttons.forEach((button) => {
        button.addEventListener("click", () => {
            const useDarkTheme = document.documentElement.dataset.theme !== "dark";
            document.documentElement.dataset.theme = useDarkTheme ? "dark" : "light";
            updateButtons(useDarkTheme);

            try {
                localStorage.setItem("nami-theme", useDarkTheme ? "dark" : "light");
            } catch (error) {
                console.warn("Could not save the theme preference.", error);
            }
        });
    });
})();
