/**
 * PCDS Chatbot - Profile Page Module
 * Author: PCDS Development Team
 * Version: 1.0.0
 */

class ProfileManager {
    constructor() {
        this.user = null;
        this.preferences = null;
        this.init();
    }

    init() {
        // Check authentication
        if (typeof Auth !== 'undefined') {
            if (!window.auth?.isAuthenticated) {
                window.location.href = 'login.html';
                return;
            }
            this.user = window.auth.currentUser;
        }

        this.loadPreferences();
        this.setupEventListeners();
        this.loadUserData();
        this.loadActiveSessions();
    }

    setupEventListeners() {
        // Profile form
        const profileForm = Utils.$('#profile-form');
        if (profileForm) {
            profileForm.addEventListener('submit', (e) => this.handleProfileUpdate(e));
        }

        // Preferences form
        const preferencesForm = Utils.$('#preferences-form');
        if (preferencesForm) {
            preferencesForm.addEventListener('submit', (e) => this.handlePreferencesUpdate(e));
        }

        // Password form
        const passwordForm = Utils.$('#password-form');
        if (passwordForm) {
            passwordForm.addEventListener('submit', (e) => this.handlePasswordChange(e));
        }

        // Avatar change
        const changeAvatarBtn = Utils.$('#change-avatar');
        const avatarInput = Utils.$('#avatar-input');

        if (changeAvatarBtn && avatarInput) {
            changeAvatarBtn.addEventListener('click', () => avatarInput.click());
            avatarInput.addEventListener('change', (e) => this.handleAvatarChange(e));
        }

        // Password strength indicator
        const newPasswordInput = Utils.$('#new-password');
        if (newPasswordInput) {
            newPasswordInput.addEventListener('input', () => this.updatePasswordStrength());
        }

        // Theme toggle
        const themeToggle = Utils.$('#theme-toggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', (e) => {
                e.preventDefault();
                if (typeof Auth !== 'undefined' && window.auth) {
                    window.auth.toggleTheme();
                }
            });
        }

        // Dark mode toggle
        const darkModeToggle = Utils.$('#dark-mode-toggle');
        if (darkModeToggle) {
            darkModeToggle.addEventListener('change', () => {
                const theme = darkModeToggle.checked ? 'dark' : 'light';
                Utils.setTheme(theme);
                if (typeof Auth !== 'undefined' && window.auth) {
                    window.auth.toggleTheme();
                }
            });
        }

        // Logout
        const logoutBtn = Utils.$('#logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                if (typeof Auth !== 'undefined' && window.auth) {
                    window.auth.logout();
                }
            });
        }

        // 2FA
        const enable2FABtn = Utils.$('#enable-2fa');
        if (enable2FABtn) {
            enable2FABtn.addEventListener('click', () => this.handleEnable2FA());
        }

        // Danger zone actions
        const deleteAccountBtn = Utils.$('#delete-account');
        if (deleteAccountBtn) {
            deleteAccountBtn.addEventListener('click', () => this.showDeleteAccountConfirmation());
        }

        const exportDataBtn = Utils.$('#export-data');
        if (exportDataBtn) {
            exportDataBtn.addEventListener('click', () => this.exportUserData());
        }

        // Session management
        Utils.delegate(document, 'click', '.revoke-session', (e) => {
            const sessionId = e.target.closest('.session-item').dataset.sessionId;
            this.revokeSession(sessionId);
        });
    }

    loadUserData() {
        if (!this.user) return;

        // Populate profile form
        Utils.$('#first-name').value = this.user.firstName || '';
        Utils.$('#last-name').value = this.user.lastName || '';
        Utils.$('#email').value = this.user.email || '';
        Utils.$('#phone').value = this.user.phone || '';
        Utils.$('#bio').value = this.user.bio || '';

        // Update avatar
        const avatarImg = Utils.$('#profile-avatar');
        if (avatarImg) {
            avatarImg.src = this.user.avatar || 'https://via.placeholder.com/120x120';
        }

        // Update username display
        const usernameDisplay = Utils.$('#username-display');
        if (usernameDisplay) {
            usernameDisplay.textContent = this.user.firstName;
        }
    }

    loadPreferences() {
        this.preferences = Utils.getStorage('user_preferences', {
            theme: 'light',
            language: 'en',
            emailNotifications: true,
            chatNotifications: true,
            autoSave: true,
            typingIndicators: true
        });

        // Populate preferences form
        Utils.$('#dark-mode-toggle').checked = this.preferences.theme === 'dark';
        Utils.$('#language').value = this.preferences.language;
        Utils.$('#email-notifications').checked = this.preferences.emailNotifications;
        Utils.$('#chat-notifications').checked = this.preferences.chatNotifications;
        Utils.$('#auto-save').checked = this.preferences.autoSave;
        Utils.$('#typing-indicators').checked = this.preferences.typingIndicators;
    }

    async handleProfileUpdate(e) {
        e.preventDefault();

        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;

        // Get form data
        const firstName = Utils.$('#first-name').value.trim();
        const lastName = Utils.$('#last-name').value.trim();
        const phone = Utils.$('#phone').value.trim();
        const bio = Utils.$('#bio').value.trim();

        // Validate
        if (!firstName || !lastName) {
            Utils.showNotification('First name and last name are required', 'error');
            return;
        }

        // Show loading
        submitBtn.innerHTML = '<div class="spinner"></div> Saving...';
        submitBtn.disabled = true;

        try {
            // Update user data
            this.user.firstName = firstName;
            this.user.lastName = lastName;
            this.user.phone = phone;
            this.user.bio = bio;

            // Save to storage (in real app, this would be an API call)
            Utils.setStorage('user', this.user);

            // Update auth instance
            if (window.auth) {
                window.auth.currentUser = this.user;
                window.auth.updateUI();
            }

            Utils.showNotification('Profile updated successfully', 'success');

        } catch (error) {
            console.error('Error updating profile:', error);
            Utils.showNotification('Failed to update profile', 'error');
        } finally {
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }
    }

    async handlePreferencesUpdate(e) {
        e.preventDefault();

        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;

        // Get form data
        const preferences = {
            theme: Utils.$('#dark-mode-toggle').checked ? 'dark' : 'light',
            language: Utils.$('#language').value,
            emailNotifications: Utils.$('#email-notifications').checked,
            chatNotifications: Utils.$('#chat-notifications').checked,
            autoSave: Utils.$('#auto-save').checked,
            typingIndicators: Utils.$('#typing-indicators').checked
        };

        // Show loading
        submitBtn.innerHTML = '<div class="spinner"></div> Saving...';
        submitBtn.disabled = true;

        try {
            // Save preferences
            this.preferences = preferences;
            Utils.setStorage('user_preferences', preferences);

            // Apply theme
            Utils.setTheme(preferences.theme);

            Utils.showNotification('Preferences updated successfully', 'success');

        } catch (error) {
            console.error('Error updating preferences:', error);
            Utils.showNotification('Failed to update preferences', 'error');
        } finally {
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }
    }

    async handlePasswordChange(e) {
        e.preventDefault();

        const currentPassword = Utils.$('#current-password').value;
        const newPassword = Utils.$('#new-password').value;
        const confirmPassword = Utils.$('#confirm-password').value;

        // Validate
        if (!currentPassword || !newPassword || !confirmPassword) {
            Utils.showNotification('All password fields are required', 'error');
            return;
        }

        if (newPassword !== confirmPassword) {
            Utils.showNotification('New passwords do not match', 'error');
            return;
        }

        if (!Utils.isStrongPassword(newPassword)) {
            Utils.showNotification('Password must be at least 8 characters with uppercase, lowercase, number, and special character', 'error');
            return;
        }

        // Show loading
        const submitBtn = e.target.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<div class="spinner"></div> Changing...';
        submitBtn.disabled = true;

        try {
            // Mock password change (in real app, this would verify current password and update)
            await new Promise(resolve => setTimeout(resolve, 2000));

            Utils.showNotification('Password changed successfully', 'success');

            // Clear form
            e.target.reset();
            this.updatePasswordStrength();

        } catch (error) {
            console.error('Error changing password:', error);
            Utils.showNotification('Failed to change password', 'error');
        } finally {
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }
    }

    handleAvatarChange(e) {
        const file = e.target.files[0];
        if (!file) return;

        // Validate file
        if (!file.type.startsWith('image/')) {
            Utils.showNotification('Please select a valid image file', 'error');
            return;
        }

        if (file.size > 2 * 1024 * 1024) { // 2MB limit
            Utils.showNotification('Image size must be less than 2MB', 'error');
            return;
        }

        // Show loading
        Utils.showNotification('Uploading avatar...', 'info');

        // Mock upload (in real app, this would upload to server)
        const reader = new FileReader();
        reader.onload = (event) => {
            const avatarImg = Utils.$('#profile-avatar');
            if (avatarImg) {
                avatarImg.src = event.target.result;
                this.user.avatar = event.target.result;
                Utils.setStorage('user', this.user);
                Utils.showNotification('Avatar updated successfully', 'success');
            }
        };
        reader.readAsDataURL(file);
    }

    updatePasswordStrength() {
        const password = Utils.$('#new-password').value;
        const strength = Utils.getPasswordStrength(password);

        const strengthBar = Utils.$('.password-strength-fill');
        const strengthText = Utils.$('.password-strength-text');

        if (strengthBar && strengthText) {
            strengthBar.className = `password-strength-fill ${strength}`;
            strengthText.textContent = Utils.capitalize(strength);
            strengthText.className = `password-strength-text ${strength}`;
        }
    }

    async handleEnable2FA() {
        const modal = Utils.showModal(`
            <div class="text-center mb-4">
                <i class="fas fa-mobile-alt fa-3x text-primary mb-3"></i>
                <h5>Enable Two-Factor Authentication</h5>
                <p class="text-muted">Add an extra layer of security to your account</p>
            </div>

            <div class="mb-4">
                <label class="form-label">Scan QR Code</label>
                <div class="text-center">
                    <img src="https://via.placeholder.com/200x200?text=QR+Code" alt="QR Code" class="img-fluid mb-3">
                    <small class="text-muted">Scan this QR code with your authenticator app</small>
                </div>
            </div>

            <div class="mb-3">
                <label for="verification-code" class="form-label">Verification Code</label>
                <input type="text" class="form-control text-center" id="verification-code" placeholder="000000" maxlength="6" pattern="[0-9]{6}">
                <small class="text-muted">Enter the 6-digit code from your authenticator app</small>
            </div>
        `, {
            title: 'Setup 2FA',
            footer: `
                <button type="button" class="btn btn-secondary" onclick="Utils.hideModal(this.closest('.modal-overlay'))">Cancel</button>
                <button type="button" class="btn btn-primary" id="verify-2fa">
                    <i class="fas fa-check me-1"></i>Verify & Enable
                </button>
            `
        });

        Utils.$('#verify-2fa').addEventListener('click', async () => {
            const code = Utils.$('#verification-code').value;

            if (!code || code.length !== 6 || !/^\d{6}$/.test(code)) {
                Utils.showNotification('Please enter a valid 6-digit code', 'error');
                return;
            }

            // Mock verification
            Utils.showNotification('2FA enabled successfully', 'success');
            Utils.$('#2fa-status').textContent = 'Enabled';
            Utils.$('#2fa-status').className = 'text-success';
            Utils.$('#enable-2fa').textContent = 'Disable 2FA';
            Utils.hideModal(modal);
        });
    }

    loadActiveSessions() {
        // Mock active sessions (in real app, this would come from API)
        const sessions = [
            {
                id: 'current',
                device: 'Current Session',
                browser: navigator.userAgent,
                ip: '192.168.1.1',
                location: 'Manila, Philippines',
                lastActive: new Date().toISOString(),
                current: true
            },
            {
                id: 'session-1',
                device: 'Chrome on Windows',
                browser: 'Chrome 120.0.0.0',
                ip: '192.168.1.2',
                location: 'Manila, Philippines',
                lastActive: new Date(Date.now() - 3600000).toISOString(),
                current: false
            }
        ];

        const sessionsContainer = Utils.$('#active-sessions');
        if (!sessionsContainer) return;

        sessionsContainer.innerHTML = sessions.map(session => `
            <div class="d-flex justify-content-between align-items-center border-bottom py-3 session-item" data-session-id="${session.id}">
                <div class="flex-grow-1">
                    <div class="d-flex align-items-center">
                        <i class="fas fa-${session.current ? 'desktop' : 'laptop'} me-2 text-primary"></i>
                        <div>
                            <strong>${session.device}</strong>
                            ${session.current ? '<span class="badge bg-success ms-2">Current</span>' : ''}
                            <br>
                            <small class="text-muted">${Utils.formatRelativeTime(session.lastActive)} • ${session.location}</small>
                        </div>
                    </div>
                </div>
                ${!session.current ? `
                    <button class="btn btn-sm btn-outline-danger revoke-session">
                        <i class="fas fa-times me-1"></i>Revoke
                    </button>
                ` : ''}
            </div>
        `).join('');
    }

    revokeSession(sessionId) {
        // Mock session revocation
        Utils.showNotification('Session revoked successfully', 'success');
        this.loadActiveSessions(); // Reload sessions
    }

    showDeleteAccountConfirmation() {
        Utils.showModal(`
            <div class="text-center mb-4">
                <i class="fas fa-exclamation-triangle text-danger fa-3x mb-3"></i>
                <h4 class="text-danger">Delete Account</h4>
                <p class="text-muted">This action cannot be undone. All your data will be permanently deleted.</p>
            </div>

            <div class="alert alert-danger">
                <strong>What will be deleted:</strong>
                <ul class="mb-0 mt-2">
                    <li>Your profile information</li>
                    <li>All chat conversations</li>
                    <li>Account preferences</li>
                    <li>Uploaded files and media</li>
                </ul>
            </div>

            <div class="mb-3">
                <label for="delete-confirmation" class="form-label">Type "DELETE" to confirm</label>
                <input type="text" class="form-control" id="delete-confirmation" placeholder="DELETE">
            </div>
        `, {
            title: 'Confirm Account Deletion',
            footer: `
                <button type="button" class="btn btn-secondary" onclick="Utils.hideModal(this.closest('.modal-overlay'))">Cancel</button>
                <button type="button" class="btn btn-danger" id="confirm-delete-account">
                    <i class="fas fa-trash me-1"></i>Delete Account
                </button>
            `
        });

        Utils.$('#confirm-delete-account').addEventListener('click', () => {
            const confirmation = Utils.$('#delete-confirmation').value;

            if (confirmation !== 'DELETE') {
                Utils.showNotification('Please type "DELETE" to confirm', 'error');
                return;
            }

            this.deleteAccount();
            Utils.hideModal(document.querySelector('.modal-overlay'));
        });
    }

    async deleteAccount() {
        // Show loading
        Utils.showNotification('Deleting account...', 'info');

        try {
            // Mock account deletion (in real app, this would call API)
            await new Promise(resolve => setTimeout(resolve, 3000));

            // Clear all user data
            Utils.removeStorage('user');
            Utils.removeStorage('auth_token');
            Utils.removeStorage('chat_sessions');
            Utils.removeStorage('user_preferences');

            Utils.showNotification('Account deleted successfully', 'success');

            // Redirect to home
            setTimeout(() => {
                window.location.href = '../index.html';
            }, 2000);

        } catch (error) {
            console.error('Error deleting account:', error);
            Utils.showNotification('Failed to delete account', 'error');
        }
    }

    exportUserData() {
        const exportData = {
            user: this.user,
            preferences: this.preferences,
            chatSessions: Utils.getStorage('chat_sessions', []),
            exportDate: new Date().toISOString()
        };

        // Create and download file
        const dataStr = JSON.stringify(exportData, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });

        const link = document.createElement('a');
        link.href = URL.createObjectURL(dataBlob);
        link.download = `pcds-user-data-${this.user.email}-${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        Utils.showNotification('Data exported successfully', 'success');
    }
}

// Initialize profile page when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.profileManager = new ProfileManager();
});

// Export for use in other modules
window.ProfileManager = ProfileManager;