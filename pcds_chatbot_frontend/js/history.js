/**
 * PCDS Chatbot - History Page Module
 * Author: PCDS Development Team
 * Version: 1.0.0
 */

class ChatHistory {
    constructor() {
        this.sessions = [];
        this.filteredSessions = [];
        this.currentPage = 1;
        this.itemsPerPage = 10;
        this.searchTerm = '';
        this.dateFilter = 'all';
        this.sortBy = 'newest';
        this.init();
    }

    init() {
        // Check authentication
        if (typeof Auth !== 'undefined') {
            if (!window.auth?.isAuthenticated) {
                window.location.href = 'login.html';
                return;
            }
        }

        this.setupEventListeners();
        this.loadHistory();
    }

    setupEventListeners() {
        // Search
        const searchInput = Utils.$('#search-history');
        if (searchInput) {
            searchInput.addEventListener('input', Utils.debounce(() => {
                this.searchTerm = searchInput.value.trim();
                this.filterAndSortSessions();
                this.renderHistory();
            }, 300));
        }

        // Filters
        const dateFilter = Utils.$('#filter-date');
        if (dateFilter) {
            dateFilter.addEventListener('change', () => {
                this.dateFilter = dateFilter.value;
                this.filterAndSortSessions();
                this.renderHistory();
            });
        }

        const sortBy = Utils.$('#sort-by');
        if (sortBy) {
            sortBy.addEventListener('change', () => {
                this.sortBy = sortBy.value;
                this.filterAndSortSessions();
                this.renderHistory();
            });
        }

        // Actions
        const refreshBtn = Utils.$('#refresh-history');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => this.loadHistory());
        }

        const clearAllBtn = Utils.$('#clear-all-history');
        if (clearAllBtn) {
            clearAllBtn.addEventListener('click', () => this.showClearAllConfirmation());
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

        // Logout
        const logoutBtn = Utils.$('#logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                if (typeof Auth !== 'undefined' && window.auth) {
                    window.auth.logout();
                }
            });
        }

        // Delegate events for dynamic content
        Utils.delegate(document, 'click', '.continue-chat', (e) => {
            const sessionId = e.target.closest('.history-item').dataset.sessionId;
            this.continueChat(sessionId);
        });

        Utils.delegate(document, 'click', '.delete-session', (e) => {
            const sessionId = e.target.closest('.history-item').dataset.sessionId;
            this.showDeleteConfirmation(sessionId);
        });

        Utils.delegate(document, 'click', '.export-session', (e) => {
            const sessionId = e.target.closest('.history-item').dataset.sessionId;
            this.exportSession(sessionId);
        });
    }

    async loadHistory() {
        this.showLoading(true);

        try {
            // Load from localStorage (in real app, this would be an API call)
            this.sessions = Utils.getStorage('chat_sessions', []);

            this.filterAndSortSessions();
            this.renderHistory();

        } catch (error) {
            console.error('Error loading history:', error);
            Utils.showNotification('Failed to load chat history', 'error');
        } finally {
            this.showLoading(false);
        }
    }

    filterAndSortSessions() {
        let filtered = [...this.sessions];

        // Apply search filter
        if (this.searchTerm) {
            const term = this.searchTerm.toLowerCase();
            filtered = filtered.filter(session =>
                session.title.toLowerCase().includes(term) ||
                session.messages.some(msg => msg.content.toLowerCase().includes(term))
            );
        }

        // Apply date filter
        if (this.dateFilter !== 'all') {
            const now = new Date();
            const filterDate = new Date();

            switch (this.dateFilter) {
                case 'today':
                    filterDate.setHours(0, 0, 0, 0);
                    break;
                case 'week':
                    filterDate.setDate(now.getDate() - 7);
                    break;
                case 'month':
                    filterDate.setMonth(now.getMonth() - 1);
                    break;
            }

            filtered = filtered.filter(session => {
                const sessionDate = new Date(session.lastUpdated || session.createdAt);
                return sessionDate >= filterDate;
            });
        }

        // Apply sorting
        filtered.sort((a, b) => {
            switch (this.sortBy) {
                case 'oldest':
                    return new Date(a.createdAt) - new Date(b.createdAt);
                case 'most-messages':
                    return (b.messages?.length || 0) - (a.messages?.length || 0);
                case 'newest':
                default:
                    return new Date(b.lastUpdated || b.createdAt) - new Date(a.lastUpdated || a.createdAt);
            }
        });

        this.filteredSessions = filtered;
        this.currentPage = 1; // Reset to first page when filtering
    }

    renderHistory() {
        const container = Utils.$('#history-list');
        const emptyState = Utils.$('#empty-state');
        const paginationNav = Utils.$('#pagination-nav');

        if (!container) return;

        if (this.filteredSessions.length === 0) {
            container.innerHTML = '';
            emptyState.classList.remove('d-none');
            paginationNav.classList.add('d-none');
            return;
        }

        emptyState.classList.add('d-none');

        // Calculate pagination
        const totalPages = Math.ceil(this.filteredSessions.length / this.itemsPerPage);
        const startIndex = (this.currentPage - 1) * this.itemsPerPage;
        const endIndex = startIndex + this.itemsPerPage;
        const pageSessions = this.filteredSessions.slice(startIndex, endIndex);

        // Render sessions
        container.innerHTML = pageSessions.map(session => this.createHistoryItem(session)).join('');

        // Render pagination
        this.renderPagination(totalPages);
        paginationNav.classList.toggle('d-none', totalPages <= 1);
    }

    createHistoryItem(session) {
        const messageCount = session.messages?.length || 0;
        const lastMessage = session.messages?.[messageCount - 1];
        const createdDate = Utils.formatDate(session.createdAt);
        const lastUpdated = Utils.formatRelativeTime(session.lastUpdated || session.createdAt);

        return `
            <div class="card history-item mb-3" data-session-id="${session.id}">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                        <h5 class="card-title mb-1">${Utils.escapeHtml(session.title)}</h5>
                        <small class="text-muted">${lastUpdated}</small>
                    </div>

                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <div class="session-meta">
                            <small class="text-muted me-3">
                                <i class="fas fa-calendar me-1"></i>${createdDate}
                            </small>
                            <small class="text-muted">
                                <i class="fas fa-comments me-1"></i>${messageCount} messages
                            </small>
                        </div>

                        <div class="session-actions">
                            <button class="btn btn-sm btn-outline-primary me-2 continue-chat" title="Continue chat">
                                <i class="fas fa-play"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-info me-2 export-session" title="Export chat">
                                <i class="fas fa-download"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-danger delete-session" title="Delete chat">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </div>

                    ${lastMessage ? `
                        <div class="last-message">
                            <small class="text-muted">
                                <strong>Last message:</strong>
                                ${Utils.escapeHtml(Utils.truncate(lastMessage.content, 100))}
                            </small>
                        </div>
                    ` : ''}
                </div>
            </div>
        `;
    }

    renderPagination(totalPages) {
        const paginationNav = Utils.$('#pagination-nav .pagination');
        if (!paginationNav) return;

        let paginationHtml = '';

        // Previous button
        paginationHtml += `
            <li class="page-item ${this.currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" data-page="${this.currentPage - 1}">Previous</a>
            </li>
        `;

        // Page numbers
        const startPage = Math.max(1, this.currentPage - 2);
        const endPage = Math.min(totalPages, this.currentPage + 2);

        if (startPage > 1) {
            paginationHtml += `<li class="page-item"><a class="page-link" href="#" data-page="1">1</a></li>`;
            if (startPage > 2) {
                paginationHtml += `<li class="page-item disabled"><span class="page-link">...</span></li>`;
            }
        }

        for (let i = startPage; i <= endPage; i++) {
            paginationHtml += `
                <li class="page-item ${i === this.currentPage ? 'active' : ''}">
                    <a class="page-link" href="#" data-page="${i}">${i}</a>
                </li>
            `;
        }

        if (endPage < totalPages) {
            if (endPage < totalPages - 1) {
                paginationHtml += `<li class="page-item disabled"><span class="page-link">...</span></li>`;
            }
            paginationHtml += `<li class="page-item"><a class="page-link" href="#" data-page="${totalPages}">${totalPages}</a></li>`;
        }

        // Next button
        paginationHtml += `
            <li class="page-item ${this.currentPage === totalPages ? 'disabled' : ''}">
                <a class="page-link" href="#" data-page="${this.currentPage + 1}">Next</a>
            </li>
        `;

        paginationNav.innerHTML = paginationHtml;

        // Add click handlers
        Utils.$$('.page-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const page = parseInt(e.target.dataset.page);
                if (page && page !== this.currentPage && page >= 1 && page <= totalPages) {
                    this.currentPage = page;
                    this.renderHistory();
                    // Scroll to top of results
                    Utils.$('#history-list').scrollIntoView({ behavior: 'smooth' });
                }
            });
        });
    }

    continueChat(sessionId) {
        // Store the session ID to load in chat page
        Utils.setStorage('continue_session', sessionId, true);
        window.location.href = 'chat.html';
    }

    showDeleteConfirmation(sessionId) {
        const session = this.sessions.find(s => s.id === sessionId);
        if (!session) return;

        const deleteModal = new bootstrap.Modal(Utils.$('#deleteModal'));
        const confirmBtn = Utils.$('#confirm-delete');

        // Update modal content
        Utils.$('#deleteModal .modal-title').innerHTML =
            `<i class="fas fa-trash text-danger me-2"></i>Delete "${Utils.escapeHtml(session.title)}"`;

        // Handle confirmation
        const handleConfirm = () => {
            this.deleteSession(sessionId);
            deleteModal.hide();
            confirmBtn.removeEventListener('click', handleConfirm);
        };

        confirmBtn.addEventListener('click', handleConfirm);
        deleteModal.show();
    }

    deleteSession(sessionId) {
        // Remove from sessions array
        this.sessions = this.sessions.filter(s => s.id !== sessionId);

        // Update localStorage
        Utils.setStorage('chat_sessions', this.sessions);

        // Update filtered sessions and re-render
        this.filterAndSortSessions();
        this.renderHistory();

        Utils.showNotification('Conversation deleted successfully', 'success');
    }

    showClearAllConfirmation() {
        if (this.sessions.length === 0) {
            Utils.showNotification('No conversations to delete', 'info');
            return;
        }

        Utils.showModal(`
            <div class="text-center mb-4">
                <i class="fas fa-exclamation-triangle text-warning fa-3x mb-3"></i>
                <h4>Clear All History</h4>
                <p class="text-muted">This will permanently delete all your chat conversations. This action cannot be undone.</p>
            </div>
            <div class="alert alert-danger">
                <strong>Warning:</strong> You will lose ${this.sessions.length} conversation${this.sessions.length !== 1 ? 's' : ''}.
            </div>
        `, {
            title: 'Confirm Clear All',
            footer: `
                <button type="button" class="btn btn-secondary" onclick="Utils.hideModal(this.closest('.modal-overlay'))">Cancel</button>
                <button type="button" class="btn btn-danger" id="confirm-clear-all">
                    <i class="fas fa-trash me-1"></i>Clear All History
                </button>
            `
        });

        Utils.$('#confirm-clear-all').addEventListener('click', () => {
            this.clearAllHistory();
            Utils.hideModal(document.querySelector('.modal-overlay'));
        });
    }

    clearAllHistory() {
        // Clear all sessions
        this.sessions = [];
        Utils.setStorage('chat_sessions', []);

        // Update UI
        this.filterAndSortSessions();
        this.renderHistory();

        Utils.showNotification('All chat history cleared', 'success');
    }

    exportSession(sessionId) {
        const session = this.sessions.find(s => s.id === sessionId);
        if (!session) return;

        // Create export data
        const exportData = {
            title: session.title,
            createdAt: session.createdAt,
            lastUpdated: session.lastUpdated,
            messages: session.messages.map(msg => ({
                type: msg.type,
                content: msg.content,
                timestamp: msg.timestamp
            }))
        };

        // Create and download file
        const dataStr = JSON.stringify(exportData, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });

        const link = document.createElement('a');
        link.href = URL.createObjectURL(dataBlob);
        link.download = `chat-${session.title.replace(/[^a-z0-9]/gi, '_').toLowerCase()}-${new Date(session.createdAt).toISOString().split('T')[0]}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        Utils.showNotification('Chat exported successfully', 'success');
    }

    showLoading(show) {
        const loadingState = Utils.$('#loading-state');
        const historyList = Utils.$('#history-list');

        if (show) {
            loadingState.classList.remove('d-none');
            if (historyList) historyList.classList.add('d-none');
        } else {
            loadingState.classList.add('d-none');
            if (historyList) historyList.classList.remove('d-none');
        }
    }
}

// Initialize history page when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.chatHistory = new ChatHistory();
});

// Export for use in other modules
window.ChatHistory = ChatHistory;