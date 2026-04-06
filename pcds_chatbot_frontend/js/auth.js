/**
 * PCDS Chatbot - Authentication Module
 * Author: PCDS Development Team
 * Version: 1.0.0
 */

class Auth {
    constructor() {
        this.currentUser = null;
        this.isAuthenticated = false;
        this.init();
    }

    init() {
        // Check for existing session
        this.checkAuthStatus();

        // Initialize theme
        Utils.initTheme();

        // Setup event listeners
        this.setupEventListeners();

        // Update UI based on auth status
        this.updateUI();
    }

    setupEventListeners() {
        // Login form
        const loginForm = Utils.$('#login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }

        // Register form
        const registerForm = Utils.$('#register-form');
        if (registerForm) {
            registerForm.addEventListener('submit', (e) => this.handleRegister(e));
        }

        // Logout button
        const logoutBtn = Utils.$('#logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => this.logout());
        }

        // Theme toggle
        const themeToggle = Utils.$('#theme-toggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', (e) => {
                e.preventDefault();
                this.toggleTheme();
            });
        }

        // Password visibility toggle
        Utils.$$('.password-toggle').forEach(btn => {
            btn.addEventListener('click', (e) => this.togglePasswordVisibility(e));
        });

        // Forgot password
        const forgotPasswordLink = Utils.$('#forgot-password-link');
        if (forgotPasswordLink) {
            forgotPasswordLink.addEventListener('click', (e) => this.showForgotPassword());
        }

        // Social login buttons
        Utils.$$('.social-btn').forEach(btn => {
            btn.addEventListener('click', (e) => this.handleSocialLogin(e));
        });
    }

    async handleLogin(e) {
        e.preventDefault();

        const form = e.target;
        const submitBtn = form.querySelector('.auth-btn');
        const originalText = submitBtn.textContent;

        // Get form data
        const email = Utils.$('#login-email').value.trim();
        const password = Utils.$('#login-password').value;
        const rememberMe = Utils.$('#remember-me').checked;

        // Validate form
        if (!this.validateLoginForm(email, password)) {
            return;
        }

        // Show loading state
        this.setLoadingState(submitBtn, true);

        try {
            // Simulate API call (replace with actual API)
            const response = await this.mockLoginAPI(email, password);

            if (response.success) {
                // Store user data
                this.currentUser = response.user;
                this.isAuthenticated = true;

                // Store session
                Utils.setStorage('user', response.user, !rememberMe);
                Utils.setStorage('auth_token', response.token, !rememberMe);

                // Update UI
                this.updateUI();

                // Show success message
                Utils.showNotification('Login successful! Welcome back.', 'success');

                // Redirect to chat or home
                setTimeout(() => {
                    window.location.href = 'pages/chat.html';
                }, 1000);

            } else {
                throw new Error(response.message);
            }

        } catch (error) {
            Utils.showNotification(error.message || 'Login failed. Please try again.', 'error');
            form.classList.add('shake');
            setTimeout(() => form.classList.remove('shake'), 500);
        } finally {
            this.setLoadingState(submitBtn, false, originalText);
        }
    }

    async handleRegister(e) {
        e.preventDefault();

        const form = e.target;
        const submitBtn = form.querySelector('.auth-btn');
        const originalText = submitBtn.textContent;

        // Get form data
        const firstName = Utils.$('#register-firstname').value.trim();
        const lastName = Utils.$('#register-lastname').value.trim();
        const email = Utils.$('#register-email').value.trim();
        const password = Utils.$('#register-password').value;
        const confirmPassword = Utils.$('#register-confirm-password').value;
        const agreeTerms = Utils.$('#agree-terms').checked;

        // Validate form
        if (!this.validateRegisterForm(firstName, lastName, email, password, confirmPassword, agreeTerms)) {
            return;
        }

        // Show loading state
        this.setLoadingState(submitBtn, true);

        try {
            // Simulate API call (replace with actual API)
            const response = await this.mockRegisterAPI({
                firstName, lastName, email, password
            });

            if (response.success) {
                Utils.showNotification('Registration successful! Please check your email to verify your account.', 'success');

                // Switch to login form
                this.showLoginForm();

            } else {
                throw new Error(response.message);
            }

        } catch (error) {
            Utils.showNotification(error.message || 'Registration failed. Please try again.', 'error');
            form.classList.add('shake');
            setTimeout(() => form.classList.remove('shake'), 500);
        } finally {
            this.setLoadingState(submitBtn, false, originalText);
        }
    }

    validateLoginForm(email, password) {
        let isValid = true;

        // Clear previous errors
        Utils.$$('.invalid-feedback').forEach(el => el.remove());
        Utils.$$('.form-control').forEach(el => el.classList.remove('is-invalid'));

        // Email validation
        if (!email) {
            this.showFieldError('login-email', 'Email is required');
            isValid = false;
        } else if (!Utils.isValidEmail(email)) {
            this.showFieldError('login-email', 'Please enter a valid email address');
            isValid = false;
        }

        // Password validation
        if (!password) {
            this.showFieldError('login-password', 'Password is required');
            isValid = false;
        }

        return isValid;
    }

    validateRegisterForm(firstName, lastName, email, password, confirmPassword, agreeTerms) {
        let isValid = true;

        // Clear previous errors
        Utils.$$('.invalid-feedback').forEach(el => el.remove());
        Utils.$$('.form-control').forEach(el => el.classList.remove('is-invalid'));

        // First name validation
        if (!firstName) {
            this.showFieldError('register-firstname', 'First name is required');
            isValid = false;
        } else if (firstName.length < 2) {
            this.showFieldError('register-firstname', 'First name must be at least 2 characters');
            isValid = false;
        }

        // Last name validation
        if (!lastName) {
            this.showFieldError('register-lastname', 'Last name is required');
            isValid = false;
        } else if (lastName.length < 2) {
            this.showFieldError('register-lastname', 'Last name must be at least 2 characters');
            isValid = false;
        }

        // Email validation
        if (!email) {
            this.showFieldError('register-email', 'Email is required');
            isValid = false;
        } else if (!Utils.isValidEmail(email)) {
            this.showFieldError('register-email', 'Please enter a valid email address');
            isValid = false;
        }

        // Password validation
        if (!password) {
            this.showFieldError('register-password', 'Password is required');
            isValid = false;
        } else if (!Utils.isStrongPassword(password)) {
            this.showFieldError('register-password', 'Password must be at least 8 characters with uppercase, lowercase, number, and special character');
            isValid = false;
        }

        // Confirm password validation
        if (!confirmPassword) {
            this.showFieldError('register-confirm-password', 'Please confirm your password');
            isValid = false;
        } else if (password !== confirmPassword) {
            this.showFieldError('register-confirm-password', 'Passwords do not match');
            isValid = false;
        }

        // Terms agreement
        if (!agreeTerms) {
            Utils.showNotification('Please agree to the Terms and Conditions', 'error');
            isValid = false;
        }

        return isValid;
    }

    showFieldError(fieldId, message) {
        const field = Utils.$(`#${fieldId}`);
        const feedback = Utils.createElement('div', {
            className: 'invalid-feedback',
            textContent: message
        });

        field.classList.add('is-invalid');
        field.parentNode.appendChild(feedback);
    }

    setLoadingState(button, isLoading, originalText = '') {
        const spinner = button.querySelector('.spinner');

        if (isLoading) {
            button.disabled = true;
            button.innerHTML = '<div class="spinner"></div> Processing...';
        } else {
            button.disabled = false;
            button.innerHTML = originalText;
        }
    }

    async mockLoginAPI(email, password) {
        // Simulate API delay
        await new Promise(resolve => setTimeout(resolve, 1500));

        // Mock validation
        if (email === 'demo@pcds.edu.ph' && password === 'Demo123!') {
            return {
                success: true,
                user: {
                    id: 1,
                    firstName: 'John',
                    lastName: 'Doe',
                    email: email,
                    avatar: null,
                    role: 'student'
                },
                token: 'mock-jwt-token-' + Date.now()
            };
        }

        // Mock error for demo
        if (email && password) {
            return {
                success: false,
                message: 'Invalid email or password'
            };
        }

        return {
            success: false,
            message: 'Please enter your credentials'
        };
    }

    async mockRegisterAPI(userData) {
        // Simulate API delay
        await new Promise(resolve => setTimeout(resolve, 2000));

        // Mock successful registration
        return {
            success: true,
            message: 'Account created successfully'
        };
    }

    logout() {
        // Clear stored data
        Utils.removeStorage('user');
        Utils.removeStorage('auth_token');

        // Reset state
        this.currentUser = null;
        this.isAuthenticated = false;

        // Update UI
        this.updateUI();

        // Show message
        Utils.showNotification('You have been logged out successfully', 'info');

        // Redirect to home
        setTimeout(() => {
            window.location.href = '../index.html';
        }, 500);
    }

    checkAuthStatus() {
        const user = Utils.getStorage('user');
        const token = Utils.getStorage('auth_token');

        if (user && token) {
            this.currentUser = user;
            this.isAuthenticated = true;
        }
    }

    updateUI() {
        const usernameDisplay = Utils.$('#username-display');
        const logoutBtn = Utils.$('#logout-btn');
        const loginLinks = Utils.$$('.login-required');

        if (this.isAuthenticated && this.currentUser) {
            // Show user info
            if (usernameDisplay) {
                usernameDisplay.textContent = this.currentUser.firstName;
            }

            // Show logout button
            if (logoutBtn) {
                logoutBtn.style.display = 'block';
            }

            // Hide login links
            loginLinks.forEach(link => {
                link.style.display = 'none';
            });

        } else {
            // Show guest
            if (usernameDisplay) {
                usernameDisplay.textContent = 'Guest';
            }

            // Hide logout button
            if (logoutBtn) {
                logoutBtn.style.display = 'none';
            }

            // Show login links
            loginLinks.forEach(link => {
                link.style.display = 'block';
            });
        }
    }

    toggleTheme() {
        const newTheme = Utils.toggleTheme();
        const themeToggle = Utils.$('#theme-toggle');

        if (themeToggle) {
            const icon = themeToggle.querySelector('i');
            const text = themeToggle.querySelector('span');

            if (newTheme === 'dark') {
                icon.className = 'fas fa-sun me-2';
                text.textContent = 'Light Mode';
            } else {
                icon.className = 'fas fa-moon me-2';
                text.textContent = 'Dark Mode';
            }
        }

        Utils.showNotification(`Switched to ${Utils.capitalize(newTheme)} mode`, 'info');
    }

    togglePasswordVisibility(e) {
        const button = e.currentTarget;
        const input = button.previousElementSibling;
        const icon = button.querySelector('i');

        if (input.type === 'password') {
            input.type = 'text';
            icon.className = 'fas fa-eye-slash';
        } else {
            input.type = 'password';
            icon.className = 'fas fa-eye';
        }
    }

    showForgotPassword() {
        const modal = Utils.showModal(`
            <form id="forgot-password-form">
                <div class="form-group">
                    <label for="reset-email" class="form-label">Email Address</label>
                    <input type="email" id="reset-email" class="form-control" placeholder="Enter your email" required>
                </div>
                <button type="submit" class="auth-btn">
                    <i class="fas fa-paper-plane me-2"></i>Send Reset Link
                </button>
            </form>
        `, {
            title: 'Reset Password',
            footer: '<button type="button" class="btn btn-secondary" onclick="Utils.hideModal(this.closest(\'.modal-overlay\'))">Cancel</button>'
        });

        // Handle form submission
        const form = Utils.$('#forgot-password-form');
        if (form) {
            form.addEventListener('submit', async (e) => {
                e.preventDefault();
                const email = Utils.$('#reset-email').value;

                if (!Utils.isValidEmail(email)) {
                    Utils.showNotification('Please enter a valid email address', 'error');
                    return;
                }

                // Mock API call
                Utils.showNotification('Password reset link sent to your email', 'success');
                Utils.hideModal(modal);
            });
        }
    }

    showLoginForm() {
        // Hide register form, show login form
        const registerForm = Utils.$('#register-form');
        const loginForm = Utils.$('#login-form');

        if (registerForm) registerForm.style.display = 'none';
        if (loginForm) loginForm.style.display = 'block';

        // Update form toggle links
        const showRegisterLink = Utils.$('#show-register');
        const showLoginLink = Utils.$('#show-login');

        if (showRegisterLink) showRegisterLink.style.display = 'inline';
        if (showLoginLink) showLoginLink.style.display = 'none';
    }

    showRegisterForm() {
        // Hide login form, show register form
        const loginForm = Utils.$('#login-form');
        const registerForm = Utils.$('#register-form');

        if (loginForm) loginForm.style.display = 'none';
        if (registerForm) registerForm.style.display = 'block';

        // Update form toggle links
        const showRegisterLink = Utils.$('#show-register');
        const showLoginLink = Utils.$('#show-login');

        if (showRegisterLink) showRegisterLink.style.display = 'none';
        if (showLoginLink) showLoginLink.style.display = 'inline';
    }

    async handleSocialLogin(e) {
        e.preventDefault();

        const button = e.currentTarget;
        const provider = button.className.includes('google') ? 'Google' :
                        button.className.includes('facebook') ? 'Facebook' :
                        button.className.includes('microsoft') ? 'Microsoft' : 'Social';

        // Show loading state
        const originalText = button.innerHTML;
        button.innerHTML = '<div class="spinner"></div> Connecting...';
        button.disabled = true;

        try {
            // Simulate social login
            await new Promise(resolve => setTimeout(resolve, 2000));

            Utils.showNotification(`${provider} login successful!`, 'success');

            // Mock user data
            this.currentUser = {
                id: Date.now(),
                firstName: 'Social',
                lastName: 'User',
                email: `social@${provider.toLowerCase()}.com`,
                avatar: null,
                role: 'student'
            };
            this.isAuthenticated = true;

            Utils.setStorage('user', this.currentUser);
            Utils.setStorage('auth_token', 'social-token-' + Date.now());

            this.updateUI();

            setTimeout(() => {
                window.location.href = 'pages/chat.html';
            }, 1000);

        } catch (error) {
            Utils.showNotification(`${provider} login failed. Please try again.`, 'error');
        } finally {
            button.innerHTML = originalText;
            button.disabled = false;
        }
    }

    // Password strength indicator
    updatePasswordStrength(password) {
        const strength = Utils.getPasswordStrength(password);
        const strengthBar = Utils.$('.password-strength-fill');
        const strengthText = Utils.$('.password-strength-text');

        if (strengthBar && strengthText) {
            strengthBar.className = `password-strength-fill ${strength}`;
            strengthText.textContent = Utils.capitalize(strength);
            strengthText.className = `password-strength-text ${strength}`;
        }
    }
}

// Initialize auth when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.auth = new Auth();
});

// Export for use in other modules
window.Auth = Auth;