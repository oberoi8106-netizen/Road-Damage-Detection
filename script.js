/**
 * script.js
 * =========
 * Client-side UX enhancements for RoadGuard Portal
 * - Live image preview before upload
 * - Submit button loading state & double-submission prevention
 * - Auto-scroll to analysis results
 * - Mobile navigation menu toggle
 * - Clean modals for Track Reports, About, and Contact
 */

document.addEventListener("DOMContentLoaded", function () {
    // 1. Mobile Menu Toggle
    const mobileToggle = document.getElementById("mobileToggle");
    const navLinks = document.querySelector(".nav-links");

    if (mobileToggle && navLinks) {
        mobileToggle.addEventListener("click", function () {
            navLinks.classList.toggle("open");
        });
    }

    // 2. Live Image Preview
    const imageInput = document.getElementById("image");
    const previewContainer = document.getElementById("imagePreviewContainer");
    const previewImage = document.getElementById("imagePreview");

    if (imageInput && previewContainer && previewImage) {
        imageInput.addEventListener("change", function () {
            const file = this.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function (e) {
                    previewImage.src = e.target.result;
                    previewContainer.style.display = "block";
                };
                reader.readAsDataURL(file);
            } else {
                previewImage.src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'/%3E";
                previewContainer.style.display = "none";
            }
        });
    }

    // 3. Form Submit Loading Feedback
    const reportForm = document.getElementById("reportForm");
    const submitBtn = document.getElementById("submitBtn");

    if (reportForm && submitBtn) {
        reportForm.addEventListener("submit", function () {
            submitBtn.disabled = true;
            submitBtn.innerHTML = `
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" style="display:inline-block;animation:spin 0.8s linear infinite;margin-right:8px;vertical-align:-2px;" aria-hidden="true"><circle cx="12" cy="12" r="10" stroke-opacity="0.25"></circle><path d="M12 2a10 10 0 0 1 10 10"></path></svg>
                Running YOLO AI Detection &amp; Priority Analysis...
            `;
        });
    }

    // 4. Smooth scroll to results if present
    const resultBox = document.querySelector(".result");
    if (resultBox) {
        resultBox.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    // 5. Modals for Track Reports, About, and Contact
    const trackModal = document.getElementById("trackModal");
    const aboutModal = document.getElementById("aboutModal");
    const contactModal = document.getElementById("contactModal");

    function openModal(modal) {
        if (modal) {
            modal.classList.add("active");
            document.body.style.overflow = "hidden";
        }
    }

    function closeModal(modal) {
        if (modal) {
            modal.classList.remove("active");
            document.body.style.overflow = "";
        }
    }

    // Close buttons and overlay click
    document.querySelectorAll(".modal-overlay").forEach(overlay => {
        overlay.addEventListener("click", function (e) {
            if (e.target === overlay || e.target.classList.contains("modal-close-btn")) {
                closeModal(overlay);
            }
        });
    });

    // Escape key closes modals
    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") {
            document.querySelectorAll(".modal-overlay.active").forEach(closeModal);
        }
    });

    // Anchor link handlers
    document.querySelectorAll("a[href*='#track-section']").forEach(link => {
        link.addEventListener("click", function (e) {
            e.preventDefault();
            openModal(trackModal);
        });
    });

    document.querySelectorAll("a[href*='#about-section']").forEach(link => {
        link.addEventListener("click", function (e) {
            e.preventDefault();
            openModal(aboutModal);
        });
    });

    document.querySelectorAll("a[href*='#contact-section']").forEach(link => {
        link.addEventListener("click", function (e) {
            e.preventDefault();
            openModal(contactModal);
        });
    });

    // Auto-open track modal if URL has track_id query
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has("track_id") && trackModal) {
        openModal(trackModal);
    }

    // 6. Password Visibility Toggle (Show / Hide Eye)
    document.querySelectorAll(".btn-password-toggle").forEach(function (toggleBtn) {
        toggleBtn.addEventListener("click", function (e) {
            e.preventDefault();
            const targetId = this.getAttribute("data-target");
            const targetInput = targetId ? document.getElementById(targetId) : this.parentElement.querySelector("input");
            if (!targetInput) return;

            const eyeOpen = this.querySelector(".eye-open-icon");
            const eyeClosed = this.querySelector(".eye-closed-icon");

            if (targetInput.type === "password") {
                targetInput.type = "text";
                this.setAttribute("aria-label", "Hide password");
                this.setAttribute("title", "Hide password");
                if (eyeOpen) eyeOpen.style.display = "none";
                if (eyeClosed) eyeClosed.style.display = "inline-block";
            } else {
                targetInput.type = "password";
                this.setAttribute("aria-label", "Show password");
                this.setAttribute("title", "Show password");
                if (eyeOpen) eyeOpen.style.display = "inline-block";
                if (eyeClosed) eyeClosed.style.display = "none";
            }
            targetInput.focus();
        });
    });
});
