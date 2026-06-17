/**
 * PCDS Chatbot Main JavaScript
 */

console.log('main.js loaded successfully');

// Global variables
let chatSocket = null;
let currentSessionId = null;
let currentRequest = null; // Track current request to cancel if needed
let selectedFile = null; // Track selected file for upload
const DEFAULT_REQUEST_TIMEOUT_MS = 300000; // 5 minutes for slow hardware
const SLOW_MODEL_TIMEOUT_MS = 600000; // 10 minutes for very slow models
let selectedModel = 'tinyllama:latest'; // Default model

// Initialize when DOM is loaded
function initializeMain() {
    // Set currentSessionId from template if available
    if (typeof window.currentSessionId !== 'undefined' && window.currentSessionId) {
        currentSessionId = window.currentSessionId;
        console.log('Initialized currentSessionId from template:', currentSessionId);
    }
    
    initializeComponents();
    setupEventListeners();
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeMain);
} else {
    initializeMain();
}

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
    setupSuggestedQuestions();
    setupModelSelector();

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
    const attachBtn = document.getElementById('attach-btn');
    const fileInput = document.getElementById('file-input');
    const removeFileBtn = document.getElementById('remove-file-btn');
    const filePreviewContainer = document.getElementById('file-preview-container');
    const fileNameDisplay = document.getElementById('file-name-display');

    console.log('Setting up chat functionality:', { chatForm, chatInput, chatMessages });

    if (chatForm && chatInput && chatMessages) {
        console.log('Chat elements found, setting up event listeners');

        // Handle form submission
        chatForm.addEventListener('submit', function(e) {
            console.log('Form submit event triggered');
            e.preventDefault();
            const message = chatInput.value.trim();
            
            if (message || selectedFile) {
                sendMessage(message, selectedFile);
                chatInput.value = '';
                // Clear file
                selectedFile = null;
                if (fileInput) fileInput.value = '';
                if (filePreviewContainer) filePreviewContainer.classList.add('d-none');
            }
        });

        // File attachment logic
        if (attachBtn && fileInput) {
            attachBtn.addEventListener('click', () => fileInput.click());
            
            fileInput.addEventListener('change', function() {
                if (this.files && this.files[0]) {
                    selectedFile = this.files[0];
                    if (fileNameDisplay) fileNameDisplay.textContent = selectedFile.name;
                    if (filePreviewContainer) filePreviewContainer.classList.remove('d-none');
                    console.log('File selected:', selectedFile.name);
                }
            });
        }

        if (removeFileBtn) {
            removeFileBtn.addEventListener('click', function() {
                selectedFile = null;
                if (fileInput) fileInput.value = '';
                if (filePreviewContainer) filePreviewContainer.classList.add('d-none');
            });
        }

        // Voice input logic
        const voiceBtn = document.getElementById('voice-btn');
        if (voiceBtn) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (SpeechRecognition) {
                const recognition = new SpeechRecognition();
                recognition.continuous = false;
                recognition.lang = 'en-US';
                recognition.interimResults = false;
                recognition.maxAlternatives = 1;

                let isRecognizing = false;

                voiceBtn.addEventListener('click', function() {
                    if (isRecognizing) {
                        recognition.stop();
                        return;
                    }
                    recognition.start();
                });

                recognition.onstart = function() {
                    isRecognizing = true;
                    voiceBtn.classList.add('btn-danger');
                    voiceBtn.classList.remove('btn-outline-secondary');
                    chatInput.placeholder = 'Listening...';
                };

                recognition.onresult = function(event) {
                    const transcript = event.results[0][0].transcript;
                    chatInput.value = transcript;
                    chatInput.style.height = 'auto';
                    chatInput.style.height = chatInput.scrollHeight + 'px';
                };

                recognition.onerror = function(event) {
                    console.error('Speech recognition error:', event.error);
                    showToast('Voice input error: ' + event.error, 'danger');
                };

                recognition.onend = function() {
                    isRecognizing = false;
                    voiceBtn.classList.remove('btn-danger');
                    voiceBtn.classList.add('btn-outline-secondary');
                    chatInput.placeholder = 'Type your message here...';
                };
            } else {
                voiceBtn.title = 'Voice input not supported in this browser';
                voiceBtn.disabled = true;
            }
        }

        // Handle Enter key
        chatInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                console.log('Enter key pressed');
                e.preventDefault();
                chatForm.dispatchEvent(new Event('submit'));
            }
        });

        // Auto-resize textarea
        chatInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });
    } else {
        console.error('Chat elements not found:', { chatForm, chatInput, chatMessages });
    }
}

/**
 * Setup suggested questions click behavior
 */
function setupSuggestedQuestions() {
    // Remove any existing event listeners to prevent duplicates
    const container = document.getElementById('suggested-questions-container');
    
    if (!container) {
        console.warn('Suggested questions container not found, falling back to document listener');
    }

    const target = container || document;
    
    // Use event delegation with better error handling
    const handleSuggestedQuestionClick = function(e) {
        const button = e.target.closest('.suggested-question-btn');
        if (!button) return;

        e.preventDefault();
        e.stopPropagation();
        
        const question = button.getAttribute('data-question') || button.dataset.question;
        console.log('Suggested question clicked:', question);
        
        if (!question) {
            console.error('No question text found on button');
            return;
        }

        // Visual feedback
        button.classList.add('active');
        setTimeout(() => button.classList.remove('active'), 200);

        const chatInput = document.getElementById('chat-input');
        if (chatInput) {
            chatInput.value = question;
            // Force textarea resize
            chatInput.style.height = 'auto';
            chatInput.style.height = chatInput.scrollHeight + 'px';
            chatInput.focus();
        }

        // Send the message with a small delay to show the input being filled
        setTimeout(() => {
            try {
                console.log('Sending message from suggested question');
                sendMessage(question);
                
                // Clear input after a short delay to ensure UI shows it's been sent
                if (chatInput) {
                    setTimeout(() => {
                        if (chatInput.value === question) {
                            chatInput.value = '';
                            chatInput.style.height = 'auto';
                        }
                    }, 100);
                }
            } catch (error) {
                console.error('Error sending message from suggested question:', error);
                // Fallback: try to just submit the form if sendMessage failed
                const chatForm = document.getElementById('chat-form');
                if (chatForm) {
                    chatForm.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
                }
            }
        }, 50);
    };

    // Remove existing listener if any
    target.removeEventListener('click', handleSuggestedQuestionClick);
    
    // Add the event listener
    target.addEventListener('click', handleSuggestedQuestionClick);
    
    console.log('Suggested questions event listener setup complete');
}

/**
 * Setup model selector text and defaults
 */
function setupModelSelector() {
    const modelSelect = document.getElementById('model-select');
    const modelDescription = document.getElementById('model-description');

    if (!modelSelect) {
        return;
    }

    const availableModels = window.availableChatModels || {};
    const updateModelDescription = () => {
        selectedModel = modelSelect.value;
        const selectedModelMeta = availableModels[selectedModel];
        if (modelDescription && selectedModelMeta) {
            modelDescription.textContent = `${selectedModelMeta.description} ${
                selectedModel === 'deepseek-v3.1:671b-cloud'
                    ? 'This cloud model may take a few more seconds.'
                    : ''
            }`.trim();
        }
    };

    selectedModel = modelSelect.value;
    modelSelect.addEventListener('change', updateModelDescription);
    updateModelDescription();
}

/**
 * Initialize WebSocket connection for real-time chat
 */
function initializeWebSocket() {
    // Temporarily disable WebSocket to use AJAX for title generation
    chatSocket = null;  // Force null to ensure AJAX is used
    console.log('WebSocket disabled - using AJAX for title generation');
}

/**
 * Send message to chatbot
 */
function sendMessage(message, file = null) {
    console.log('sendMessage called with:', { message, file: file ? file.name : 'none' });
    const chatMessages = document.getElementById('chat-messages');

    // Cancel any ongoing request
    if (currentRequest) {
        console.log('Cancelling previous request due to new message');
        currentRequest.abort();
    }

    // Add user message to UI
    const displayMessage = file ? `${message}\n\n📎 Attached: ${file.name}`.trim() : message;
    addMessageToUI(displayMessage, 'user');

    // Show typing indicator
    showTypingIndicator();

    // Send via WebSocket if available (currently files only supported via AJAX)
    if (!file && chatSocket && chatSocket.readyState === WebSocket.OPEN) {
        chatSocket.send(JSON.stringify({
            'message': message,
            'session_id': currentSessionId
        }));
    } else {
        // Fallback to AJAX or use AJAX for files
        sendMessageAjax(message, file);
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
function sendMessageAjax(message, file = null) {
    console.log('Sending message via AJAX:', { message, file: file ? file.name : 'none' });
    
    // Cancel any previous request
    if (currentRequest) {
        console.log('Cancelling previous request');
        currentRequest.abort();
    }
    
    // Check if user is authenticated
    const isAuth = isUserAuthenticated();
    
    // Note: Guest chat is allowed via demo sessions in the backend
    if (!isAuth) {
        console.log('User not authenticated, using guest mode');
    }

    const csrfToken = getCSRFToken();
    let body;
    let headers = {
        'X-CSRFToken': csrfToken
    };

    if (file) {
        // Use FormData for file uploads
        body = new FormData();
        body.append('message', message);
        body.append('session_id', currentSessionId || '');
        body.append('model', selectedModel || 'llama3:8b');
        body.append('file', file);
        // Do NOT set Content-Type header when using FormData, 
        // the browser will set it automatically with the boundary
    } else {
        // Use JSON for regular messages
        headers['Content-Type'] = 'application/json';
        body = JSON.stringify({
            message: message,
            session_id: currentSessionId,
            model: selectedModel || 'llama3:8b'
        });
    }

    const requestTimeoutMs = (selectedModel || '').includes('llama3:8b') || 
                             (selectedModel || '').includes('tinyllama')
        ? SLOW_MODEL_TIMEOUT_MS
        : DEFAULT_REQUEST_TIMEOUT_MS;

    const controller = new AbortController();
    currentRequest = controller;
    const timeoutId = setTimeout(() => {
        if (currentRequest === controller) {
            console.warn('Request timed out after', requestTimeoutMs, 'ms');
            controller.abort('timeout');
        }
    }, requestTimeoutMs);

    const fetchPromise = fetch('/chat/api/send-message/', {
        method: 'POST',
        headers: headers,
        body: body,
        signal: controller.signal
    });
    console.log('Fetch promise created:', fetchPromise);

    fetchPromise
    .then(response => {
        console.log('Fetch promise resolved with response');
        console.log('Raw response received:', response);
        console.log('Response status:', response.status);
        console.log('Response headers:', [...response.headers.entries()]);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        console.log('Parsed response data:', data);
        clearTimeout(timeoutId);
        if (currentRequest === controller) {
            currentRequest = null;
        }
        hideTypingIndicator();
        if (data.success) {
            currentSessionId = data.session_id;
            addMessageToUI(data.response, 'bot', true, { model: data.model });
            
            // Update session title if provided
            console.log('Session title received:', data.session_title);
            if (data.session_title) {
                updateSessionTitle(data.session_title);
            }
            
            // Update suggested FAQs
            if (data.suggested_faqs && data.suggested_faqs.length > 0) {
                updateSuggestedQuestions(data.suggested_faqs);
            }
            
            // Display follow-up questions
            if (data.follow_up_questions && data.follow_up_questions.length > 0) {
                displayFollowUpQuestions(data.follow_up_questions);
            }
        } else {
            addMessageToUI('Sorry, I encountered an error. Please try again.', 'bot', true);
        }
    })
    .catch(error => {
        console.error('Fetch completely failed:', error);
        clearTimeout(timeoutId);
        if (currentRequest === controller) {
            currentRequest = null;
        }
        hideTypingIndicator();
        if (error.name === 'AbortError') {
            addMessageToUI('The selected model is still thinking and the request timed out in the browser. Please try again, or switch to Best Quality mode if Llama 3 stays too slow on this computer.', 'bot', true);
            return;
        }
        addMessageToUI('Sorry, I encountered an error. Please try again.', 'bot', true);
    });
}

/**
 * Receive message from WebSocket
 */
function receiveMessage(data) {
    hideTypingIndicator();

    if (data.type === 'bot_response') {
        addMessageToUI(data.message, 'bot', true, { model: data.model });
        currentSessionId = data.session_id;
    } else if (data.type === 'error') {
        addMessageToUI('Sorry, I encountered an error. Please try again.', 'bot', true);
    }
}

/**
 * Add message to UI
 */
function addMessageToUI(message, sender, useTypingAnimation = false, metadata = {}) {
    console.log('addMessageToUI called:', { message: message.substring(0, 50) + '...', sender, useTypingAnimation, metadata });
    const chatMessages = document.getElementById('chat-messages');
    console.log('chatMessages element:', chatMessages);

    if (!chatMessages) {
        console.error('chatMessages element not found!');
        return;
    }

    // Create message container with same structure as template
    const messageContainer = document.createElement('div');
    messageContainer.className = `d-flex mb-3 ${sender === 'user' ? 'justify-content-end' : 'justify-content-start'}`;
    console.log('Created message container with class:', messageContainer.className);

    const messageDiv = document.createElement('div');
    messageDiv.className = `${sender === 'user' ? 'bg-primary text-white' : 'bg-white border'} rounded-lg p-3 chat-bubble`;

    const messageContent = document.createElement('div');
    messageContent.className = 'message-content mb-0';
    messageContent.style.whiteSpace = 'pre-wrap';
    messageContent.style.wordWrap = 'break-word';
    messageContent.style.overflowWrap = 'anywhere';

    // Add timestamp
    const timestamp = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    const timestampElement = document.createElement('small');
    timestampElement.className = sender === 'user' ? 'text-light' : 'text-muted';
    timestampElement.textContent = timestamp;

    let debugModelElement = null;
    if (sender === 'bot' && metadata.model) {
        debugModelElement = document.createElement('div');
        debugModelElement.className = 'chat-debug-model';
        debugModelElement.textContent = `Answered by: ${metadata.model}`;
    }

    // Append elements
    messageDiv.appendChild(messageContent);
    messageDiv.appendChild(document.createElement('br')); // Add line break
    messageDiv.appendChild(timestampElement);
    if (debugModelElement) {
        messageDiv.appendChild(debugModelElement);
    }
    messageContainer.appendChild(messageDiv);
    chatMessages.appendChild(messageContainer);
    console.log('Message appended to chatMessages');

    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;

    const shouldAnimate = sender === 'bot' && useTypingAnimation && message.length <= 220;
    if (shouldAnimate) {
        console.log('Using typing animation for bot message');
        // Use typing animation for bot messages
        typeText(messageContent, message);
    } else {
        console.log('Using instant display');
        // Regular instant display - convert line breaks to <br> for HTML
        messageContent.innerHTML = message.replace(/\n/g, '<br>');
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
    }, 12); // Faster typing to avoid feeling "stuck"
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
    const chatMessages = document.getElementById('chat-messages');
    const indicatorContainer = document.createElement('div');
    indicatorContainer.className = 'd-flex mb-3 justify-content-start';
    indicatorContainer.id = 'typing-indicator';

    const indicatorDiv = document.createElement('div');
    indicatorDiv.className = 'bg-white border rounded-lg p-3 chat-bubble';

    const thinkingMessage = selectedModel === 'llama3:8b'
        ? 'Llama 3 is thinking... this may take up to 2 minutes on local hardware.'
        : selectedModel === 'deepseek-v3.1:671b-cloud'
            ? 'DeepSeek is thinking... this may take a few more seconds.'
            : 'Thinking...';

    indicatorDiv.innerHTML = `
        <div class="spinner-border spinner-border-sm me-2" role="status">
            <span class="visually-hidden">Loading...</span>
        </div>
        ${thinkingMessage}
    `;

    indicatorContainer.appendChild(indicatorDiv);
    chatMessages.appendChild(indicatorContainer);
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
 * Debug function to check current state
 */
window.debugChat = () => {
    console.log('Current session ID:', currentSessionId);
    console.log('Window session ID:', window.currentSessionId);
    console.log('Chat messages element:', document.getElementById('chat-messages'));
    const messages = document.getElementById('chat-messages');
    console.log('Message count:', messages ? messages.children.length : 0);
    console.log('WebSocket state:', chatSocket ? chatSocket.readyState : 'No WebSocket');
    console.log('User authenticated:', isUserAuthenticated());
    console.log('CSRF token:', getCSRFToken() ? 'present' : 'missing');
};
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

/**
 * Update session title in UI
 */
function updateSessionTitle(title) {
    console.log('Updating session title to:', title);
    
    // Update main chat header
    const titleElement = document.getElementById('current-chat-title');
    if (titleElement) {
        titleElement.textContent = title;
    }
    
    // Update sidebar if current session is visible
    const currentSessionLink = document.querySelector('.list-group-item.active');
    if (currentSessionLink) {
        const titleDiv = currentSessionLink.querySelector('.fw-bold');
        if (titleDiv) {
            titleDiv.textContent = title;
        }
    }
}

/**
 * Debug function for suggested questions
 */
window.debugSuggestedQuestions = () => {
    const container = document.getElementById('suggested-questions-container');
    const buttons = document.querySelectorAll('.suggested-question-btn');
    const chatInput = document.getElementById('chat-input');
    
    console.log('=== Suggested Questions Debug ===');
    console.log('Container found:', !!container);
    console.log('Container element:', container);
    console.log('Buttons found:', buttons.length);
    buttons.forEach((btn, index) => {
        console.log(`Button ${index + 1}:`, {
            text: btn.textContent,
            question: btn.getAttribute('data-question'),
            dataset: btn.dataset.question
        });
    });
    console.log('Chat input found:', !!chatInput);
    console.log('Event listeners attached:', container ? 'Yes (delegated)' : 'No container, using document');
};

/**
 * Select AI model
 */
window.selectModel = (modelId, displayName) => {
    selectedModel = modelId;
    const displayElement = document.getElementById('current-model-display');
    if (displayElement) {
        displayElement.textContent = displayName;
    }
    console.log('Model selected:', modelId, displayName);
    showToast(`Switched to ${displayName} model`, 'info');
};

/**
 * Update suggested questions
 */
function updateSuggestedQuestions(suggestedFaqs) {
    const container = document.getElementById('suggested-questions-container');
    if (!container) return;
    
    container.innerHTML = '';
    
    suggestedFaqs.forEach(faq => {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'btn btn-outline-primary btn-sm suggested-question-btn';
        button.setAttribute('data-question', faq.question);
        button.textContent = faq.question;
        container.appendChild(button);
    });
    
    console.log('Updated suggested questions:', suggestedFaqs.length);
}

/**
 * Display follow-up questions
 */
function displayFollowUpQuestions(questions) {
    const chatMessages = document.getElementById('chat-messages');
    if (!chatMessages || !questions || questions.length === 0) return;
    
    // Create follow-up container
    const followUpDiv = document.createElement('div');
    followUpDiv.className = 'follow-up-questions mt-3 mb-3';
    followUpDiv.innerHTML = `
        <div class="text-muted small mb-2">You might also ask:</div>
        <div class="d-flex flex-wrap gap-2">
            ${questions.map(q => `<button type="button" class="btn btn-sm btn-outline-secondary follow-up-btn" data-question="${q}">${q}</button>`).join('')}
        </div>
    `;
    
    chatMessages.appendChild(followUpDiv);
    
    // Add click handlers for follow-up buttons
    followUpDiv.querySelectorAll('.follow-up-btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const question = this.getAttribute('data-question');
            if (question) {
                sendMessage(question);
            }
        });
    });
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    console.log('Displayed follow-up questions:', questions.length);
}

// Export functions for global use
window.PCDSChatbot = {
    sendMessage: sendMessage,
    showToast: showToast,
    copyToClipboard: copyToClipboard,
    debugSuggestedQuestions: window.debugSuggestedQuestions,
    selectModel: window.selectModel
};