// Chat functionality
class ChatApp {
    constructor() {
        this.currentConversation = null;
        this.conversations = [];
        this.isLoading = false;
        this.init();
    }

    async init() {
        // Check authentication
        if (!requireAuth()) return;

        // Initialize elements
        this.initElements();
        
        // Bind events
        this.bindEvents();
        
        // Load user info
        this.loadUserInfo();
        
        // Load conversations
        await this.loadConversations();
    }

    initElements() {
        this.conversationsList = document.getElementById('conversationsList');
        this.messagesContainer = document.getElementById('messagesContainer');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.conversationTitle = document.getElementById('conversationTitle');
        this.newChatBtn = document.getElementById('newChatBtn');
        this.logoutBtn = document.getElementById('logoutBtn');
        this.userDisplayName = document.getElementById('userDisplayName');
        this.inputArea = document.getElementById('inputArea');
        this.editTitleBtn = document.getElementById('editTitleBtn');
        this.deleteChatBtn = document.getElementById('deleteChatBtn');
        
        // Modal elements
        this.editTitleModal = document.getElementById('editTitleModal');
        this.newTitleInput = document.getElementById('newTitleInput');
        this.saveTitleBtn = document.getElementById('saveTitleBtn');
        this.cancelEditBtn = document.getElementById('cancelEditBtn');
        this.closeEditModal = document.getElementById('closeEditModal');
    }

    bindEvents() {
        // Send message
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Auto resize textarea
        this.messageInput.addEventListener('input', () => {
            autoResizeTextarea(this.messageInput);
            this.updateSendButton();
        });

        // New chat
        this.newChatBtn.addEventListener('click', () => this.startNewChat());

        // Logout
        this.logoutBtn.addEventListener('click', () => {
            if (confirm('Bạn có chắc chắn muốn đăng xuất?')) {
                logout();
            }
        });

        // Edit title
        this.editTitleBtn.addEventListener('click', () => this.showEditTitleModal());
        this.saveTitleBtn.addEventListener('click', () => this.saveTitle());
        this.cancelEditBtn.addEventListener('click', () => this.hideEditTitleModal());
        this.closeEditModal.addEventListener('click', () => this.hideEditTitleModal());

        // Delete conversation
        this.deleteChatBtn.addEventListener('click', () => this.deleteConversation());

        // Modal background click
        this.editTitleModal.addEventListener('click', (e) => {
            if (e.target === this.editTitleModal) {
                this.hideEditTitleModal();
            }
        });

        // Enter key in title input
        this.newTitleInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                this.saveTitle();
            }
        });
    }

    loadUserInfo() {
        const userInfo = getUserInfo();
        if (userInfo) {
            this.userDisplayName.textContent = userInfo.username;
        }
    }

    updateSendButton() {
        const hasText = this.messageInput.value.trim().length > 0;
        this.sendBtn.disabled = !hasText || this.isLoading;
    }

    async loadConversations() {
        try {
            const response = await authenticatedFetch('/api/chat/conversations');
            
            if (response && response.ok) {
                const data = await response.json();
                this.conversations = data.conversations || [];
                this.renderConversations();
            }
        } catch (error) {
            console.error('Error loading conversations:', error);
            this.showError('Không thể tải danh sách hội thoại');
        }
    }

    renderConversations() {
        if (this.conversations.length === 0) {
            this.conversationsList.innerHTML = `
                <div class="loading">
                    Chưa có hội thoại nào<br>
                    <small>Nhấn "Hội thoại mới" để bắt đầu</small>
                </div>
            `;
            return;
        }

        this.conversationsList.innerHTML = this.conversations.map(conv => `
            <div class="conversation-item ${conv.id === this.currentConversation?.id ? 'active' : ''}" 
                 data-conversation-id="${conv.id}">
                <div class="conversation-title">${escapeHtml(conv.title)}</div>
                <div class="conversation-meta">
                    <span>${formatTimestamp(conv.updated_at)}</span>
                    <span class="message-count">${conv.message_count} tin nhắn</span>
                </div>
            </div>
        `).join('');

        // Bind conversation click events
        this.conversationsList.querySelectorAll('.conversation-item').forEach(item => {
            item.addEventListener('click', () => {
                const conversationId = parseInt(item.dataset.conversationId);
                this.loadConversation(conversationId);
            });
        });
    }

    async loadConversation(conversationId) {
        try {
            const response = await authenticatedFetch(`/api/chat/conversations/${conversationId}`);
            
            if (response && response.ok) {
                const data = await response.json();
                this.currentConversation = data.conversation;
                this.renderConversation();
                this.renderConversations(); // Re-render to update active state
            }
        } catch (error) {
            console.error('Error loading conversation:', error);
            this.showError('Không thể tải hội thoại');
        }
    }

    renderConversation() {
        if (!this.currentConversation) return;

        // Update header
        this.conversationTitle.textContent = this.currentConversation.title;
        this.editTitleBtn.style.display = 'inline-block';
        this.deleteChatBtn.style.display = 'inline-block';
        this.inputArea.style.display = 'block';

        // Render messages
        const messages = this.currentConversation.messages || [];
        
        if (messages.length === 0) {
            this.messagesContainer.innerHTML = `
                <div class="welcome-message">
                    <h2>Hội thoại trống</h2>
                    <p>Bắt đầu trò chuyện bằng cách nhập tin nhắn bên dưới.</p>
                </div>
            `;
            return;
        }

        this.messagesContainer.innerHTML = messages.map(message => `
            <div class="message ${message.is_user ? 'user' : 'ai'}">
                <div class="message-content">
                    ${this.formatMessageContent(message.content)}
                    <div class="message-time">${formatTimestamp(message.created_at)}</div>
                </div>
            </div>
        `).join('');

        this.scrollToBottom();
    }

    formatMessageContent(content) {
        // Simple markdown-like formatting
        let formatted = escapeHtml(content);
        
        // Bold text
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Italic text
        formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
        
        // Code blocks
        formatted = formatted.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');
        
        // Inline code
        formatted = formatted.replace(/`(.*?)`/g, '<code>$1</code>');
        
        // Line breaks
        formatted = formatted.replace(/\n/g, '<br>');
        
        return formatted;
    }

    scrollToBottom() {
        setTimeout(() => {
            this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
        }, 100);
    }

    startNewChat() {
        this.currentConversation = null;
        this.conversationTitle.textContent = 'Hội thoại mới';
        this.editTitleBtn.style.display = 'none';
        this.deleteChatBtn.style.display = 'none';
        this.inputArea.style.display = 'block';
        
        this.messagesContainer.innerHTML = `
            <div class="welcome-message">
                <h2>Bắt đầu hội thoại mới! 🚀</h2>
                <p>Hãy đặt câu hỏi đầu tiên của bạn cho AI chatbot.</p>
                <p>Tôi có thể giúp bạn về nhiều chủ đề khác nhau!</p>
            </div>
        `;
        
        this.messageInput.focus();
        
        // Remove active state from conversations
        this.renderConversations();
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message || this.isLoading) return;

        this.isLoading = true;
        this.updateSendButton();
        
        // Clear input
        const originalMessage = message;
        this.messageInput.value = '';
        autoResizeTextarea(this.messageInput);

        try {
            if (!this.currentConversation) {
                // Create new conversation
                await this.createNewConversation(originalMessage);
            } else {
                // Send message to existing conversation
                await this.sendMessageToConversation(originalMessage);
            }
        } catch (error) {
            console.error('Error sending message:', error);
            this.showError('Không thể gửi tin nhắn');
            // Restore message in input
            this.messageInput.value = originalMessage;
        } finally {
            this.isLoading = false;
            this.updateSendButton();
        }
    }

    async createNewConversation(message) {
        // Show user message immediately
        this.addMessageToUI(message, true);
        this.showTypingIndicator();

        const response = await authenticatedFetch('/api/chat/conversations', {
            method: 'POST',
            body: JSON.stringify({ message })
        });

        if (response && response.ok) {
            const data = await response.json();
            this.currentConversation = data.conversation;
            
            // Update UI
            this.renderConversation();
            await this.loadConversations();
        } else {
            this.hideTypingIndicator();
            throw new Error('Failed to create conversation');
        }
    }

    async sendMessageToConversation(message) {
        // Show user message immediately
        this.addMessageToUI(message, true);
        this.showTypingIndicator();

        const response = await authenticatedFetch(`/api/chat/conversations/${this.currentConversation.id}/messages`, {
            method: 'POST',
            body: JSON.stringify({ message })
        });

        if (response && response.ok) {
            const data = await response.json();
            
            // Remove typing indicator and add AI message
            this.hideTypingIndicator();
            this.addMessageToUI(data.ai_message.content, false, data.ai_message.created_at);
            
            // Update conversations list
            await this.loadConversations();
        } else {
            this.hideTypingIndicator();
            throw new Error('Failed to send message');
        }
    }

    addMessageToUI(content, isUser, timestamp = null) {
        const messageElement = document.createElement('div');
        messageElement.className = `message ${isUser ? 'user' : 'ai'}`;
        
        const timeStr = timestamp ? formatTimestamp(timestamp) : 'Vừa xong';
        
        messageElement.innerHTML = `
            <div class="message-content">
                ${this.formatMessageContent(content)}
                <div class="message-time">${timeStr}</div>
            </div>
        `;

        // Remove welcome message if exists
        const welcomeMessage = this.messagesContainer.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }

        this.messagesContainer.appendChild(messageElement);
        this.scrollToBottom();
    }

    showTypingIndicator() {
        const typingElement = document.createElement('div');
        typingElement.className = 'message ai typing-message';
        typingElement.innerHTML = `
            <div class="message-content">
                <div class="typing-indicator">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            </div>
        `;
        
        this.messagesContainer.appendChild(typingElement);
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        const typingMessage = this.messagesContainer.querySelector('.typing-message');
        if (typingMessage) {
            typingMessage.remove();
        }
    }

    showEditTitleModal() {
        if (!this.currentConversation) return;
        
        this.newTitleInput.value = this.currentConversation.title;
        this.editTitleModal.style.display = 'flex';
        this.newTitleInput.focus();
        this.newTitleInput.select();
    }

    hideEditTitleModal() {
        this.editTitleModal.style.display = 'none';
    }

    async saveTitle() {
        const newTitle = this.newTitleInput.value.trim();
        
        if (!newTitle) {
            alert('Tiêu đề không được để trống');
            return;
        }

        if (newTitle.length > 200) {
            alert('Tiêu đề không được quá 200 ký tự');
            return;
        }

        try {
            const response = await authenticatedFetch(`/api/chat/conversations/${this.currentConversation.id}/title`, {
                method: 'PUT',
                body: JSON.stringify({ title: newTitle })
            });

            if (response && response.ok) {
                const data = await response.json();
                this.currentConversation.title = newTitle;
                this.conversationTitle.textContent = newTitle;
                this.hideEditTitleModal();
                await this.loadConversations();
            } else {
                throw new Error('Failed to update title');
            }
        } catch (error) {
            console.error('Error updating title:', error);
            this.showError('Không thể cập nhật tiêu đề');
        }
    }

    async deleteConversation() {
        if (!this.currentConversation) return;

        if (!confirm(`Bạn có chắc chắn muốn xóa hội thoại "${this.currentConversation.title}"?`)) {
            return;
        }

        try {
            const response = await authenticatedFetch(`/api/chat/conversations/${this.currentConversation.id}`, {
                method: 'DELETE'
            });

            if (response && response.ok) {
                // Reset UI
                this.currentConversation = null;
                this.conversationTitle.textContent = 'Chọn một cuộc hội thoại để bắt đầu';
                this.editTitleBtn.style.display = 'none';
                this.deleteChatBtn.style.display = 'none';
                this.inputArea.style.display = 'none';
                
                this.messagesContainer.innerHTML = `
                    <div class="welcome-message">
                        <h2>Chào mừng đến với AI Chatbot! 🤖</h2>
                        <p>Bắt đầu một cuộc hội thoại mới hoặc tiếp tục với các cuộc trò chuyện trước đó.</p>
                        <p>AI được hỗ trợ bởi Google Gemini sẽ giúp bạn trả lời mọi câu hỏi.</p>
                    </div>
                `;
                
                // Reload conversations
                await this.loadConversations();
            } else {
                throw new Error('Failed to delete conversation');
            }
        } catch (error) {
            console.error('Error deleting conversation:', error);
            this.showError('Không thể xóa hội thoại');
        }
    }

    showError(message) {
        // Create temporary error message
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.textContent = message;
        errorDiv.style.position = 'fixed';
        errorDiv.style.top = '20px';
        errorDiv.style.right = '20px';
        errorDiv.style.zIndex = '9999';
        errorDiv.style.maxWidth = '300px';
        
        document.body.appendChild(errorDiv);
        
        setTimeout(() => {
            if (errorDiv.parentNode) {
                errorDiv.parentNode.removeChild(errorDiv);
            }
        }, 5000);
    }
}

// Initialize chat app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});
