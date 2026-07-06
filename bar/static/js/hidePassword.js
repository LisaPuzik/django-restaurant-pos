document.addEventListener("DOMContentLoaded", function() {
        const togglePasswordBtn = document.getElementById("eye-button");
        const passwordInput = document.getElementById("password-field");

        if (togglePasswordBtn && passwordInput) {
            togglePasswordBtn.addEventListener("click", function() {
                const type = passwordInput.getAttribute("type") === "password" ? "text" : "password";
                passwordInput.setAttribute("type", type);
                
                this.style.opacity = type === "text" ? "0.5" : "1";
            });
        }
    });