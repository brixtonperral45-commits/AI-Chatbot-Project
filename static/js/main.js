/**
 * PCDS Chatbot Main JavaScript
 */

// Global variables
let chatSocket = null;
let currentSessionId = null;
let currentRequest = null; // Track current request to cancel if needed

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeComponents();
    setupEventListeners();
});

/**
 * Initialize all components
 */
function initializeComponents() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
        alerts.forEach(function(alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // FAQ toggle functionality
    setupFAQToggle();

    // Chat functionality
    setupChatFunctionality();

    // Form validation
    setupFormValidation();

    // Search functionality
    setupSearchFunctionality();
}

/**
 * Setup FAQ toggle functionality
 */
function setupFAQToggle() {
    const faqQuestions = document.querySelectorAll('.faq-question');

    faqQuestions.forEach(function(question) {
        question.addEventListener('click', function() {
            const answer = this.nextElementSibling;
            const isExpanded = answer.classList.contains('show');

            // Close all other FAQ answers
            document.querySelectorAll('.faq-answer').forEach(function(ans) {
                ans.classList.remove('show');
            });

            // Toggle current answer
            if (!isExpanded) {
                answer.classList.add('show');
            }

            // Update ARIA attributes
            this.setAttribute('aria-expanded', !isExpanded);
            answer.setAttribute('aria-hidden', isExpanded);
        });
    });
}

/**
 * Setup chat functionality
 */
function setupChatFunctionality() {
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');

    if (chatForm && chatInput && chatMessages) {
        // Initialize WebSocket connection if available
        initializeWebSocket();

        // Handle form submission
        chatForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const message = chatInput.value.trim();

            if (message) {
                sendMessage(message);
                chatInput.value = '';
            }
        });

        // Handle Enter key
        chatInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                chatForm.dispatchEvent(new Event('submit'));
            }
        });

        // Auto-resize textarea
        chatInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });
    }
}

/**
 * Initialize WebSocket connection for real-time chat
 */
function initializeWebSocket() {
    if (typeof WebSocket !== 'undefined' && window.location.protocol === 'http:') {
        // For development, use ws://
        const wsUrl = `ws://${window.location.host}/ws/chat/`;
        chatSocket = new WebSocket(wsUrl);

        chatSocket.onopen = function(e) {
            console.log('WebSocket connection established');
        };

        chatSocket.onmessage = function(e) {
            const data = JSON.parse(e.data);
            receiveMessage(data);
        };

        chatSocket.onclose = function(e) {
            console.log('WebSocket connection closed');
        };

        chatSocket.onerror = function(e) {
            console.error('WebSocket error:', e);
        };
    }
}

/**
 * Send message to chatbot
 */
function sendMessage(message) {
    const chatMessages = document.getElementById('chat-messages');

    // Cancel any ongoing request
    if (currentRequest) {
        console.log('Cancelling previous request due to new message');
        currentRequest.abort();
    }

    // Add user message to UI
    addMessageToUI(message, 'user');

    // Show typing indicator
    showTypingIndicator();

    // Send via WebSocket if available, otherwise use AJAX
    if (chatSocket && chatSocket.readyState === WebSocket.OPEN) {
        chatSocket.send(JSON.stringify({
            'message': message,
            'session_id': currentSessionId
        }));
    } else {
        // Fallback to AJAX
        sendMessageAjax(message);
    }
}

/**
 * Check if user is authenticated
 */
function isUserAuthenticated() {
    // Check for logout link in navigation
    const logoutLink = document.querySelector('a[href*="logout"]');
    const loginLink = document.querySelector('a[href*="login"]');
    
    // If there's a logout link and no login link, user is authenticated
    return logoutLink !== null && loginLink === null;
}

/**
 * Send message via AJAX
 */
function sendMessageAjax(message) {
    console.log('Sending message:', message);
    
    // Cancel any previous request
    if (currentRequest) {
        console.log('Cancelling previous request');
        currentRequest.abort();
    }
    
    // Check if user is authenticated
    const isAuth = isUserAuthenticated();
    console.log('User authenticated:', isAuth);
    
    if (!isAuth) {
        console.log('User not authenticated, showing login message');
        addMessageToUI('Please log in to use the chatbot.', 'bot', true);
        return;
    }

    const csrfToken = getCSRFToken();
    console.log('CSRF token:', csrfToken ? 'present' : 'missing');

    // Create AbortController for this request
    const controller = new AbortController();
    currentRequest = controller;

    fetch('/chat/api/send-message/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({
            'message': message,
            'session_id': currentSessionId
        }),
        signal: controller.signal
        // No timeout - let the backend handle it
    })
    .then(response => {
        console.log('Response status:', response.status);
        console.log('Response headers:', response.headers.get('content-type'));
        
        // Check if response is HTML (redirect to login)
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('text/html')) {
            console.log('Received HTML response - likely redirect to login');
            throw new Error('AUTH_REQUIRED');
        }
        
        if (!response.ok) {
            console.log('Response not ok:', response.status, response.statusText);
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        console.log('Response data:', data);
        currentRequest = null; // Clear current request
        hideTypingIndicator();
        if (data.success) {
            currentSessionId = data.session_id;
            addMessageToUI(data.response, 'bot', true);
        } else if (data.error) {
            console.error('Server error:', data.error);
            addMessageToUI('Sorry, I encountered an error. Please try again.', 'bot', true);
        } else {
            console.error('Unexpected response:', data);
            addMessageToUI('Sorry, I encountered an error. Please try again.', 'bot', true);
        }
    })
    .catch(error => {
        currentRequest = null; // Clear current request
        console.error('Error caught:', error);
        hideTypingIndicator();
        
        if (error.name === 'AbortError') {
            console.log('Request was cancelled');
            return; // Don't show error message for cancelled requests
        }
        
        if (error.message === 'AUTH_REQUIRED') {
            console.log('Authentication required - session expired');
            addMessageToUI('Your session has expired. Please log in again to continue chatting.', 'bot', true);
        } else {
            console.log('Other error:', error.message);
            addMessageToUI('Sorry, I encountered an error. Please try again.', 'bot', true);
        }
    });
}

/**
 * Receive message from WebSocket
 */
function receiveMessage(data) {
    hideTypingIndicator();

    if (data.type === 'bot_response') {
        addMessageToUI(data.message, 'bot', true);
        currentSessionId = data.session_id;
    } else if (data.type === 'error') {
        addMessageToUI('Sorry, I encountered an error. Please try again.', 'bot', true);
    }
}

/**
 * Add message to UI
 */
function addMessageToUI(message, sender, useTypingAnimation = false) {
    console.log('addMessageToUI called:', { message: message.substring(0, 50) + '...', sender, useTypingAnimation });
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender} fade-in`;

    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';

    // Always append the element to DOM first
    messageDiv.appendChild(messageContent);
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    if (sender === 'bot' && useTypingAnimation) {
        console.log('Using typing animation for bot message');
        // Use typing animation for bot messages
        typeText(messageContent, message);
    } else {
        console.log('Using instant display');
        // Regular instant display
        messageContent.textContent = message;
    }
}

/**
 * Typing animation function
 */
function typeText(element, text) {
    console.log('Starting typing animation for text:', text.substring(0, 50) + '...');
    let index = 0;
    element.textContent = '';
    element.classList.add('typing');

    const typeInterval = setInterval(() => {
        if (index < text.length) {
            element.textContent += text.charAt(index);
            index++;
            // Auto-scroll during typing
            const chatMessages = document.getElementById('chat-messages');
            chatMessages.scrollTop = chatMessages.scrollHeight;
        } else {
            clearInterval(typeInterval);
            element.classList.remove('typing');
            console.log('Typing animation completed');
        }
    }, 80); // Slower typing speed for better visibility
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
    const chatMessages = document.getElementById('chat-messages');
    const indicator = document.createElement('div');
    indicator.className = 'message bot typing-indicator';
    indicator.id = 'typing-indicator';
    indicator.innerHTML = `
        <div class="message-content">
            <div class="spinner-border spinner-border-sm me-2" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            Thinking...
        </div>
    `;

    chatMessages.appendChild(indicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Hide typing indicator
 */
function hideTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) {
        indicator.remove();
    }
}

/**
 * Setup form validation
 */
function setupFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');

    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

/**
 * Setup search functionality
 */
function setupSearchFunctionality() {
    const searchInput = document.getElementById('search-input');
    const searchResults = document.getElementById('search-results');

    if (searchInput && searchResults) {
        let searchTimeout;

        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            const query = this.value.trim();

            if (query.length >= 2) {
                searchTimeout = setTimeout(function() {
                    performSearch(query);
                }, 300);
            } else {
                searchResults.innerHTML = '';
            }
        });
    }
}

/**
 * Perform search
 */
function performSearch(query) {
    const searchResults = document.getElementById('search-results');

    fetch(`/faq/search/?q=${encodeURIComponent(query)}`, {
        method: 'GET',
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        displaySearchResults(data.results);
    })
    .catch(error => {
        console.error('Search error:', error);
    });
}

/**
 * Display search results
 */
function displaySearchResults(results) {
    const searchResults = document.getElementById('search-results');
    searchResults.innerHTML = '';

    if (results.length === 0) {
        searchResults.innerHTML = '<p class="text-muted">No results found.</p>';
        return;
    }

    results.forEach(function(result) {
        const resultDiv = document.createElement('div');
        resultDiv.className = 'search-result-item mb-3 p-3 border rounded';
        resultDiv.innerHTML = `
            <h6><a href="${result.url}" class="text-decoration-none">${result.question}</a></h6>
            <p class="text-muted small mb-1">${result.preview}</p>
            <small class="text-primary">${result.category}</small>
        `;
        searchResults.appendChild(resultDiv);
    });
}

/**
 * Get CSRF token
 */
function getCSRFToken() {
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]');
    return csrfToken ? csrfToken.value : '';
}

/**
 * Utility function to show toast notifications
 */
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();

    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;

    toastContainer.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();

    // Remove toast after it's hidden
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}

/**
 * Create toast container if it doesn't exist
 */
function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}

/**
 * Utility function to copy text to clipboard
 */
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function() {
            showToast('Copied to clipboard!', 'success');
        });
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        showToast('Copied to clipboard!', 'success');
    }
}

// Export functions for global use
window.PCDSChatbot = {
    sendMessage: sendMessage,
    showToast: showToast,
    copyToClipboard: copyToClipboard
};