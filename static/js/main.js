
"use strict";

/* =========================================================
   SECUREVAULT - MAIN JAVASCRIPT
   Common frontend functionality
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    /* -----------------------------------------
       1. MOBILE SIDEBAR
    ----------------------------------------- */

    const sidebar = document.querySelector(".sidebar");
    const menuToggle = document.querySelector(".menu-toggle");

    if (sidebar && menuToggle) {

        menuToggle.addEventListener("click", function () {

            const isOpen = sidebar.classList.toggle("open");

            menuToggle.setAttribute(
                "aria-expanded",
                String(isOpen)
            );

        });

        document.addEventListener("click", function (event) {

            const clickedInsideSidebar = sidebar.contains(event.target);
            const clickedMenuButton = menuToggle.contains(event.target);

            if (
                window.innerWidth <= 850 &&
                !clickedInsideSidebar &&
                !clickedMenuButton
            ) {
                sidebar.classList.remove("open");
                menuToggle.setAttribute("aria-expanded", "false");
            }

        });

    }


    /* -----------------------------------------
       2. FLASH MESSAGE DISMISSAL
    ----------------------------------------- */

    document.querySelectorAll(".flash-close").forEach(function (button) {

        button.addEventListener("click", function () {

            const message = button.closest(".flash-message");

            if (message) {
                message.remove();
            }

        });

    });


    /* -----------------------------------------
       3. PASSWORD VISIBILITY
    ----------------------------------------- */

    document.querySelectorAll("[data-toggle-password]").forEach(
        function (button) {

            button.addEventListener("click", function () {

                const targetId = button.dataset.togglePassword;
                const passwordInput = document.getElementById(targetId);

                if (!passwordInput) {
                    return;
                }

                const isPassword =
                    passwordInput.type === "password";

                passwordInput.type = isPassword ? "text" : "password";

                button.textContent = isPassword ? "Hide" : "Show";

                button.setAttribute(
                    "aria-label",
                    isPassword ? "Hide password" : "Show password"
                );

            });

        }
    );


    /* -----------------------------------------
       4. CONFIRMATION DIALOGS
    ----------------------------------------- */

    document.querySelectorAll("[data-confirm]").forEach(
        function (element) {

            element.addEventListener("click", function (event) {

                const message =
                    element.dataset.confirm ||
                    "Are you sure you want to continue?";

                const confirmed = window.confirm(message);

                if (!confirmed) {
                    event.preventDefault();
                }

            });

        }
    );


    /* -----------------------------------------
       5. FILE NAME DISPLAY
    ----------------------------------------- */

    document.querySelectorAll('input[type="file"]').forEach(
        function (input) {

            input.addEventListener("change", function () {

                const display = document.querySelector(
                    `[data-file-name="${input.id}"]`
                );

                if (!display) {
                    return;
                }

                if (input.files.length > 0) {
                    display.textContent = input.files[0].name;
                } else {
                    display.textContent = "No file selected";
                }

            });

        }
    );


    /* -----------------------------------------
       6. FORM SUBMISSION PROTECTION
    ----------------------------------------- */

    document.querySelectorAll("form[data-disable-submit]").forEach(
        function (form) {

            form.addEventListener("submit", function () {

                if (!form.checkValidity()) {
                    return;
                }

                const submitButton = form.querySelector(
                    'button[type="submit"], input[type="submit"]'
                );

                if (submitButton) {

                    submitButton.disabled = true;

                    if (submitButton.tagName === "BUTTON") {
                        submitButton.textContent = "Processing...";
                    }

                }

            });

        }
    );


    /* -----------------------------------------
       7. ACTIVE NAVIGATION LINK
    ----------------------------------------- */

    const currentPath = window.location.pathname;

    document.querySelectorAll(".sidebar .nav-link").forEach(
        function (link) {

            try {

                const linkUrl = new URL(
                    link.href,
                    window.location.origin
                );

                if (linkUrl.pathname === currentPath) {

                    link.classList.add("active");

                    link.setAttribute("aria-current", "page");

                }

            } catch (error) {

                console.warn(
                    "SecureVault: Unable to process navigation link."
                );

            }

        }
    );


    /* -----------------------------------------
       8. RESPONSIVE SIDEBAR RESET
    ----------------------------------------- */

    window.addEventListener("resize", function () {

        if (window.innerWidth > 850 && sidebar) {

            sidebar.classList.remove("open");

            if (menuToggle) {
                menuToggle.setAttribute("aria-expanded", "false");
            }

        }

    });


    /* -----------------------------------------
       9. INITIALIZATION
    ----------------------------------------- */

    console.info("SecureVault frontend initialized.");

});
