(() => {
    const dialog = document.querySelector("[data-delete-dialog]");
    if (!dialog) return;

    let pendingForm = null;
    let confirmedForm = null;
    const courseName = dialog.querySelector("[data-delete-course-name]");

    document.addEventListener("submit", (event) => {
        const form = event.target;
        if (!(form instanceof HTMLFormElement) || !form.matches("[data-delete-form]")) return;

        if (form === confirmedForm) {
            confirmedForm = null;
            return;
        }

        event.preventDefault();
        pendingForm = form;
        courseName.textContent = form.dataset.courseName || "this course";
        dialog.showModal();
    });

    dialog.querySelector("[data-delete-cancel]").addEventListener("click", () => {
        dialog.close();
    });

    dialog.querySelector("[data-delete-confirm]").addEventListener("click", () => {
        const form = pendingForm;
        if (!form) return;

        pendingForm = null;
        confirmedForm = form;
        dialog.close();
        form.requestSubmit();
    });

    dialog.addEventListener("close", () => {
        pendingForm = null;
    });
})();
