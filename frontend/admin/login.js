"use strict";

const API_BASE_URL = window.API_BASE_URL;
const loginForm = document.getElementById("loginForm");
const loginButton = document.getElementById("loginButton");
const loginError = document.getElementById("loginError");
const passwordInput = document.getElementById("password");
const togglePassword = document.getElementById("togglePassword");

// CHECK EXISTING SESSION
if (sessionStorage.getItem("admin_token")) {
    window.location.replace("./admin.html");
}

// PASSWORD VISIBILITY
togglePassword.addEventListener("click", function () {
    const isPassword = passwordInput.type === "password";
    passwordInput.type = isPassword ? "text" : "password";
    togglePassword.innerHTML = isPassword
        ? '<i class="fa-regular fa-eye-slash"></i>'
        : '<i class="fa-regular fa-eye"></i>';
});

// DISPLAY ERROR
function showError(message) {
    loginError.textContent = message;
    loginError.hidden = false;
}

// HIDE ERROR
function hideError() {
    loginError.textContent = "";
    loginError.hidden = true;
}

// LOGIN FORM SUBMISSION
loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    hideError();
    
    const username = document.getElementById("username").value.trim();
    const password = passwordInput.value;

    if (!username || !password) {
        showError("Please enter your username and password.");
        return;
    }

    loginButton.disabled = true;
    loginButton.innerHTML = `
        <span>Authenticating...</span>
        <i class="fa-solid fa-spinner fa-spin"></i>
    `;

    try {
        const formData = new URLSearchParams();
        formData.append("username", username);
        formData.append("password", password);

        const response = await fetch(
            `${API_BASE_URL}/api/admin/login`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                body: formData.toString()
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Invalid username or password."
            );
        }


        if (!data.access_token) {
            throw new Error("Authentication token was not received.");
        }

        // STORE JWT TOKEN FOR CURRENT SESSION
        sessionStorage.setItem(
            "admin_token",
            data.access_token
        );

        // REDIRECT TO DASHBOARD
        window.location.replace("./admin.html");

    } catch (error) {
        showError(
            error.message || "Unable to connect to the server."
        );

    } finally {
        loginButton.disabled = false;
        loginButton.innerHTML = `
            <span>Sign In</span>
            <i class="fa-solid fa-arrow-right"></i>
        `;
    }
});