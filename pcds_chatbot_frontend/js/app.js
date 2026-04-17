/**
 * PCDS Chatbot - Main Application Module
 * Author: PCDS Development Team
 * Version: 1.0.0
 */

class PCDSChatbot {
    constructor() {
        this.currentSession = null;
        this.messages = [];
        this.isTyping = false;
        this.init();
    }

    init() {
        // Initialize components
        this.setupEventListeners();
        this.loadChatHistory();
        this.initializeUI();

        // Check authentication
        if (typeof Auth !== 'undefined') {
            if (!window.auth?.isAuthenticated) {
                window.location.href = 'login.html';
                return;
            }
        }

        // Load initial data
        this.loadMockData();
    }

    setupEventListeners() {
        // Chat input
        const chatInput = Utils.$('#chat-input');
        const sendBtn = Utils.$('#send-btn');

        if (chatInput) {
            chatInput.addEventListener('input', () => this.handleInputChange());
            chatInput.addEventListener('keydown', (e) => this.handleKeyPress(e));
        }

        if (sendBtn) {
            sendBtn.addEventListener('click', () => this.sendMessage());
        }

        // Voice input
        const voiceBtn = Utils.$('#voice-btn');
        if (voiceBtn) {
            voiceBtn.addEventListener('click', () => this.toggleVoiceInput());
        }

        // File upload
        const fileBtn = Utils.$('#file-upload-btn');
        if (fileBtn) {
            fileBtn.addEventListener('change', (e) => this.handleFileUpload(e));
        }

        // New chat
        const newChatBtn = Utils.$('#new-chat-btn');
        if (newChatBtn) {
            newChatBtn.addEventListener('click', () => this.createNewChat());
        }

        // Quick replies
        Utils.delegate(document, 'click', '.quick-reply-btn', (e) => {
            const message = e.target.textContent;
            this.sendMessage(message);
        });

        // Message actions
        Utils.delegate(document, 'click', '.message-action-btn', (e) => {
            const action = e.target.dataset.action;
            const messageId = e.target.closest('.message').dataset.messageId;
            this.handleMessageAction(action, messageId);
        });

        // Chat session selection
        Utils.delegate(document, 'click', '.chat-session', (e) => {
            if (!e.target.classList.contains('chat-session-delete')) {
                const sessionId = e.target.closest('.chat-session').dataset.sessionId;
                this.loadChatSession(sessionId);
            }
        });

        // Delete chat session
        Utils.delegate(document, 'click', '.chat-session-delete', (e) => {
            const sessionId = e.target.closest('.chat-session').dataset.sessionId;
            this.deleteChatSession(sessionId);
        });

        // Window resize
        window.addEventListener('resize', Utils.debounce(() => this.handleResize(), 250));

        // Online/offline detection
        window.addEventListener('online', () => this.handleOnlineStatus(true));
        window.addEventListener('offline', () => this.handleOnlineStatus(false));
    }

    initializeUI() {
        // Set up initial UI state
        this.updateOnlineStatus();
        this.showWelcomeMessage();

        // Focus on input
        const chatInput = Utils.$('#chat-input');
        if (chatInput) {
            setTimeout(() => chatInput.focus(), 500);
        }
    }

    async loadMockData() {
        try {
            // Load mock data from JSON file
            const response = await fetch('../data/mock-data.json');
            if (response.ok) {
                const data = await response.json();
                this.mockData = data;
            }
        } catch (error) {
            console.error('Failed to load mock data:', error);
        }
    }

    showWelcomeMessage() {
        const welcomeMessage = {
            id: Utils.generateId(),
            type: 'bot',
            content: "Hello! I'm your PCDS School Assistant. How can I help you today?",
            timestamp: Utils.getCurrentTimestamp(),
            quickReplies: [
                "What are the admission requirements?",
                "When is the enrollment period?",
                "How do I reset my portal password?",
                "What programs do you offer?"
            ]
        };

        this.addMessage(welcomeMessage);
    }

    handleInputChange() {
        const input = Utils.$('#chat-input');
        const sendBtn = Utils.$('#send-btn');

        if (input && sendBtn) {
            const hasContent = input.value.trim().length > 0;
            sendBtn.disabled = !hasContent;

            // Auto-resize textarea
            this.autoResizeTextarea(input);
        }
    }

    handleKeyPress(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            this.sendMessage();
        }
    }

    autoResizeTextarea(textarea) {
        textarea.style.height = 'auto';
        textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
    }

    async sendMessage(messageText = null) {
        const input = Utils.$('#chat-input');
        const text = messageText || input.value.trim();

        if (!text) return;

        // Clear input
        if (input) input.value = '';

        // Reset input height
        if (input) this.autoResizeTextarea(input);

        // Create user message
        const userMessage = {
            id: Utils.generateId(),
            type: 'user',
            content: text,
            timestamp: Utils.getCurrentTimestamp()
        };

        this.addMessage(userMessage);

        // Show typing indicator
        this.showTypingIndicator();

        // Process message
        await this.processMessage(text);

        // Hide typing indicator
        this.hideTypingIndicator();

        // Update UI
        this.handleInputChange();
        this.scrollToBottom();
    }

    async processMessage(message) {
        try {
            // Check if it's a FAQ
            const faqResponse = this.checkFAQ(message);
            if (faqResponse) {
                this.addMessage({
                    id: Utils.generateId(),
                    type: 'bot',
                    content: faqResponse,
                    timestamp: Utils.getCurrentTimestamp()
                });
                return;
            }

            // Simulate AI processing delay
            await new Promise(resolve => setTimeout(resolve, 2000 + Math.random() * 1000));

            // Get AI response
            const aiResponse = await this.getAIResponse(message);

            this.addMessage({
                id: Utils.generateId(),
                type: 'bot',
                content: aiResponse,
                timestamp: Utils.getCurrentTimestamp()
            });

        } catch (error) {
            console.error('Error processing message:', error);
            this.addMessage({
                id: Utils.generateId(),
                type: 'bot',
                content: "I'm sorry, I encountered an error. Please try again.",
                timestamp: Utils.getCurrentTimestamp()
            });
        }
    }

    checkFAQ(message) {
        if (!this.mockData?.faqs) return null;

        const lowerMessage = message.toLowerCase();

        for (const faq of this.mockData.faqs) {
            const keywords = faq.keywords || [];
            const question = faq.question.toLowerCase();
            const answer = faq.answer;

            // Check keywords
            if (keywords.some(keyword => lowerMessage.includes(keyword.toLowerCase()))) {
                return answer;
            }

            // Check question similarity (simple approach)
            if (this.calculateSimilarity(lowerMessage, question) > 0.6) {
                return answer;
            }
        }

        return null;
    }

    calculateSimilarity(str1, str2) {
        // Simple Jaccard similarity
        const set1 = new Set(str1.split(' '));
        const set2 = new Set(str2.split(' '));

        const intersection = new Set([...set1].filter(x => set2.has(x)));
        const union = new Set([...set1, ...set2]);

        return intersection.size / union.size;
    }

    async getAIResponse(message) {
        try {
            // Use mock responses
            const responses = {
                admission: "For freshman applicants, you need to submit: Form 138, PSA Birth Certificate, 2x2 ID pictures, NCAE result, and Certificate of Good Moral Character. The deadline for submission is usually 2 weeks before the entrance exam.",
                enrollment: "The enrollment period for the next semester is from May 15 to June 15, 2024. Make sure to complete all requirements before the deadline to avoid penalties.",
                password: "To reset your portal password, click 'Forgot Password' on the login page and follow the instructions sent to your email. If you don't receive the email, check your spam folder.",
                programs: "PCDS offers various programs including Bachelor of Science in Computer Science, Information Technology, Business Administration, and Education. Each program has specific requirements and career paths.",
                courses: "PCDS courses include: BSIT, BSN, BSRT, BS Criminology, BSHM, and DHRT. Each course has its own curriculum and admission requirements.",
                schedule: "Class schedules are available on the student portal. You can view your schedule by logging into your account and navigating to the 'Schedule' section.",
                requirements: "General requirements include: completed application form, high school diploma, good moral character certificate, and medical certificate. Specific programs may have additional requirements."
            };

            const lowerMessage = message.toLowerCase();

            for (const [key, response] of Object.entries(responses)) {
                if (lowerMessage.includes(key)) {
                    return response;
                }
            }

            // Default response
            return "Thank you for your question. I'm here to help with information about PCDS admissions, enrollment, schedules, and other school-related inquiries. Could you please provide more details about what you're looking for?";

        } catch (error) {
            console.error('Error getting AI response:', error);
            return "I'm sorry, I encountered an error while processing your request. Please try again.";
        }
    }

    addMessage(message) {
        this.messages.push(message);
        this.renderMessage(message);
        this.saveCurrentSession();
    }

    renderMessage(message) {
        const messagesContainer = Utils.$('#chat-messages');
        if (!messagesContainer) return;

        const messageElement = this.createMessageElement(message);
        messagesContainer.appendChild(messageElement);

        // Use typing animation for bot messages
        if (message.type === 'bot') {
            this.typeText(messageElement.querySelector('.message-text'), message.content);
        } else {
            // Animate message for user messages
            setTimeout(() => {
                messageElement.classList.add('show');
            }, 10);
        }
    }

    typeText(element, text) {
        let index = 0;
        element.innerHTML = '';
        element.classList.add('typing');

        const typeInterval = setInterval(() => {
            if (index < text.length) {
                element.innerHTML += text.charAt(index);
                index++;
                // Auto-scroll during typing
                const messagesContainer = Utils.$('#chat-messages');
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            } else {
                clearInterval(typeInterval);
                element.classList.remove('typing');
                element.closest('.message').classList.add('show');
            }
        }, 80); // Slower typing speed for better visibility
    }

    createMessageElement(message) {
        const messageDiv = Utils.createElement('div', {
            className: `message ${message.type}`,
            'data-message-id': message.id
        });

        const avatar = Utils.createElement('div', {
            className: 'message-avatar'
        });

        if (message.type === 'user') {
            avatar.innerHTML = '<i class="fas fa-user"></i>';
        } else {
            avatar.innerHTML = '<i class="fas fa-robot"></i>';
        }

        const content = Utils.createElement('div', {
            className: 'message-content'
        });

        const text = Utils.createElement('div', {
            className: 'message-text',
            innerHTML: this.formatMessageContent(message.content)
        });

        content.appendChild(text);

        // Add timestamp
        const time = Utils.createElement('div', {
            className: 'message-time',
            textContent: Utils.formatTime(message.timestamp, { hour: '2-digit', minute: '2-digit' })
        });
        content.appendChild(time);

        // Add actions for bot messages
        if (message.type === 'bot') {
            const actions = Utils.createElement('div', {
                className: 'message-actions'
            });

            const copyBtn = Utils.createElement('button', {
                className: 'message-action-btn',
                'data-action': 'copy',
                innerHTML: '<i class="fas fa-copy"></i>',
                title: 'Copy message'
            });

            const feedbackBtn = Utils.createElement('button', {
                className: 'message-action-btn',
                'data-action': 'feedback',
                innerHTML: '<i class="fas fa-thumbs-up"></i>',
                title: 'Give feedback'
            });

            actions.appendChild(copyBtn);
            actions.appendChild(feedbackBtn);
            content.appendChild(actions);
        }

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);

        // Add quick replies if present
        if (message.quickReplies) {
            const quickReplies = Utils.createElement('div', {
                className: 'quick-replies'
            });

            message.quickReplies.forEach(reply => {
                const btn = Utils.createElement('button', {
                    className: 'quick-reply-btn',
                    textContent: reply
                });
                quickReplies.appendChild(btn);
            });

            messageDiv.appendChild(quickReplies);
        }

        return messageDiv;
    }

    formatMessageContent(content) {
        // Basic markdown-like formatting
        return content
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>');
    }

    showTypingIndicator() {
        this.isTyping = true;
        const messagesContainer = Utils.$('#chat-messages');
        if (!messagesContainer) return;

        const indicator = Utils.createElement('div', {
            className: 'message bot typing-indicator',
            id: 'typing-indicator',
            innerHTML: `
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <div class="typing-dots">
                        <span></span><span></span><span></span>
                    </div>
                </div>
            `
        });

        messagesContainer.appendChild(indicator);
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        this.isTyping = false;
        const indicator = Utils.$('#typing-indicator');
        if (indicator) {
            indicator.remove();
        }
    }

    scrollToBottom() {
        const messagesContainer = Utils.$('#chat-messages');
        if (messagesContainer) {
            setTimeout(() => {
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            }, 100);
        }
    }

    toggleVoiceInput() {
        const voiceBtn = Utils.$('#voice-btn');

        if (!this.isRecording) {
            this.startVoiceRecording();
            voiceBtn.classList.add('recording');
        } else {
            this.stopVoiceRecording();
            voiceBtn.classList.remove('recording');
        }
    }

    startVoiceRecording() {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            Utils.showNotification('Voice input is not supported in this browser', 'error');
            return;
        }

        this.isRecording = true;
        Utils.showNotification('Listening... Click the microphone again to stop', 'info');

        // Mock voice recording (would implement actual speech recognition)
        setTimeout(() => {
            if (this.isRecording) {
                this.stopVoiceRecording();
                this.sendMessage("Hello, I would like to know about admission requirements.");
            }
        }, 3000);
    }

    stopVoiceRecording() {
        this.isRecording = false;
        Utils.showNotification('Voice recording stopped', 'info');
    }

    handleFileUpload(e) {
        const file = e.target.files[0];
        if (!file) return;

        // Validate file
        if (file.size > 10 * 1024 * 1024) { // 10MB limit
            Utils.showNotification('File size must be less than 10MB', 'error');
            return;
        }

        // Show upload progress
        Utils.showNotification(`Uploading ${file.name}...`, 'info');

        // Mock file upload
        setTimeout(() => {
            this.addMessage({
                id: Utils.generateId(),
                type: 'user',
                content: `Uploaded file: ${file.name} (${Utils.formatFileSize(file.size)})`,
                timestamp: Utils.getCurrentTimestamp(),
                file: {
                    name: file.name,
                    size: file.size,
                    type: file.type
                }
            });

            Utils.showNotification('File uploaded successfully', 'success');
        }, 2000);

        // Reset file input
        e.target.value = '';
    }

    createNewChat() {
        // Save current session if exists
        if (this.currentSession && this.messages.length > 0) {
            this.saveCurrentSession();
        }

        // Create new session
        this.currentSession = {
            id: Utils.generateId(),
            title: 'New Chat',
            createdAt: Utils.getCurrentTimestamp(),
            messages: []
        };

        this.messages = [];
        this.clearMessages();
        this.showWelcomeMessage();
        this.updateChatHistory();
    }

    loadChatSession(sessionId) {
        const sessions = Utils.getStorage('chat_sessions', []);
        const session = sessions.find(s => s.id === sessionId);

        if (session) {
            this.currentSession = session;
            this.messages = session.messages || [];
            this.clearMessages();
            this.messages.forEach(message => this.renderMessage(message));
            this.updateChatHistory();
        }
    }

    deleteChatSession(sessionId) {
        const sessions = Utils.getStorage('chat_sessions', []);
        const updatedSessions = sessions.filter(s => s.id !== sessionId);

        Utils.setStorage('chat_sessions', updatedSessions);
        this.updateChatHistory();

        // If current session was deleted, create new one
        if (this.currentSession?.id === sessionId) {
            this.createNewChat();
        }
    }

    saveCurrentSession() {
        if (!this.currentSession) return;

        this.currentSession.messages = this.messages;
        this.currentSession.lastUpdated = Utils.getCurrentTimestamp();

        // Update title based on first message
        if (this.messages.length > 1 && this.currentSession.title === 'New Chat') {
            const firstUserMessage = this.messages.find(m => m.type === 'user');
            if (firstUserMessage) {
                this.currentSession.title = Utils.truncate(firstUserMessage.content, 30);
            }
        }

        const sessions = Utils.getStorage('chat_sessions', []);
        const existingIndex = sessions.findIndex(s => s.id === this.currentSession.id);

        if (existingIndex >= 0) {
            sessions[existingIndex] = this.currentSession;
        } else {
            sessions.unshift(this.currentSession); // Add to beginning
        }

        // Keep only last 50 sessions
        if (sessions.length > 50) {
            sessions.splice(50);
        }

        Utils.setStorage('chat_sessions', sessions);
    }

    loadChatHistory() {
        const sessions = Utils.getStorage('chat_sessions', []);

        if (sessions.length > 0) {
            // Load most recent session
            this.currentSession = sessions[0];
            this.messages = sessions[0].messages || [];
            this.messages.forEach(message => this.renderMessage(message));
        } else {
            this.createNewChat();
        }

        this.updateChatHistory();
    }

    updateChatHistory() {
        const historyContainer = Utils.$('#chat-history');
        if (!historyContainer) return;

        const sessions = Utils.getStorage('chat_sessions', []);

        historyContainer.innerHTML = '';

        sessions.forEach(session => {
            const sessionElement = Utils.createElement('div', {
                className: `chat-session ${this.currentSession?.id === session.id ? 'active' : ''}`,
                'data-session-id': session.id
            });

            const title = Utils.createElement('div', {
                className: 'chat-session-title',
                textContent: session.title
            });

            const time = Utils.createElement('div', {
                className: 'chat-session-time',
                textContent: Utils.formatRelativeTime(session.lastUpdated || session.createdAt)
            });

            const deleteBtn = Utils.createElement('button', {
                className: 'chat-session-delete',
                innerHTML: '<i class="fas fa-trash"></i>',
                title: 'Delete chat'
            });

            sessionElement.appendChild(title);
            sessionElement.appendChild(time);
            sessionElement.appendChild(deleteBtn);

            historyContainer.appendChild(sessionElement);
        });
    }

    clearMessages() {
        const messagesContainer = Utils.$('#chat-messages');
        if (messagesContainer) {
            messagesContainer.innerHTML = '';
        }
    }

    handleMessageAction(action, messageId) {
        const message = this.messages.find(m => m.id === messageId);
        if (!message) return;

        switch (action) {
            case 'copy':
                Utils.copyToClipboard(message.content).then(() => {
                    Utils.showNotification('Message copied to clipboard', 'success');
                });
                break;
            case 'feedback':
                this.showFeedbackModal(message);
                break;
        }
    }

    showFeedbackModal(message) {
        const modal = Utils.showModal(`
            <div class="text-center mb-4">
                <h5>Rate this response</h5>
                <p class="text-muted small">Help us improve by rating this answer</p>
            </div>
            <div class="rating-stars text-center mb-4">
                <i class="fas fa-star star-rating" data-rating="1"></i>
                <i class="fas fa-star star-rating" data-rating="2"></i>
                <i class="fas fa-star star-rating" data-rating="3"></i>
                <i class="fas fa-star star-rating" data-rating="4"></i>
                <i class="fas fa-star star-rating" data-rating="5"></i>
            </div>
            <div class="form-group">
                <label for="feedback-comment" class="form-label">Additional Comments (Optional)</label>
                <textarea id="feedback-comment" class="form-control" rows="3" placeholder="Tell us what we can improve..."></textarea>
            </div>
        `, {
            title: 'Feedback',
            footer: `
                <button type="button" class="btn btn-secondary" onclick="Utils.hideModal(this.closest('.modal-overlay'))">Cancel</button>
                <button type="button" class="btn btn-primary" id="submit-feedback">Submit Feedback</button>
            `
        });

        // Handle star rating
        let selectedRating = 0;
        Utils.$$('.star-rating').forEach(star => {
            star.addEventListener('click', () => {
                selectedRating = parseInt(star.dataset.rating);
                Utils.$$('.star-rating').forEach(s => {
                    s.classList.toggle('active', parseInt(s.dataset.rating) <= selectedRating);
                });
            });
        });

        // Handle feedback submission
        Utils.$('#submit-feedback').addEventListener('click', () => {
            const comment = Utils.$('#feedback-comment').value;

            // Mock feedback submission
            Utils.showNotification('Thank you for your feedback!', 'success');
            Utils.hideModal(modal);

            // Here you would send feedback to your backend
        });
    }

    handleResize() {
        // Handle responsive layout changes
        this.scrollToBottom();
    }

    handleOnlineStatus(isOnline) {
        this.updateOnlineStatus();
        Utils.showNotification(
            isOnline ? 'You are back online' : 'You are offline. Some features may not work.',
            isOnline ? 'success' : 'warning'
        );
    }

    updateOnlineStatus() {
        const statusIndicator = Utils.$('#online-status');
        if (statusIndicator) {
            const isOnline = navigator.onLine;
            statusIndicator.className = isOnline ? 'online' : 'offline';
            statusIndicator.title = isOnline ? 'Online' : 'Offline';
        }
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.chatbot = new PCDSChatbot();
});

// Export for use in other modules
window.PCDSChatbot = PCDSChatbot;