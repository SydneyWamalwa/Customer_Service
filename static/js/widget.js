/**
 * AI Customer Service Widget
 * This script handles the chat widget functionality for customer websites
 */

(function() {
    // DOM Elements
    const widgetButton = document.getElementById('cs-widget-button');
    const chatWindow = document.getElementById('cs-chat-window');
    const closeButton = document.getElementById('cs-close-btn');
    const messagesContainer = document.getElementById('cs-chat-messages');
    const messageInput = document.getElementById('cs-message-input');
    const sendButton = document.getElementById('cs-send-button');
    
    // Widget state
    let isOpen = false;
    let isWaitingForResponse = false;
    let sessionId = generateSessionId();
    let messageHistory = [];
    
    // Apply custom styling from config
    if (config.primaryColor) {
        document.documentElement.style.setProperty('--primary-color', config.primaryColor);
    }
    
    // Event Listeners
    widgetButton.addEventListener('click', toggleChatWindow);
    closeButton.addEventListener('click', toggleChatWindow);
    sendButton.addEventListener('click', sendMessage);
    messageInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    
    // Initialize widget
    function init() {
        // Set initial message if provided in config
        if (config.initialMessage) {
            const initialMessageElement = messagesContainer.querySelector('.cs-message-agent .cs-message-content');
            if (initialMessageElement) {
                initialMessageElement.textContent = config.initialMessage;
            }
        }
    }
    
    // Toggle chat window visibility
    function toggleChatWindow() {
        isOpen = !isOpen;
        chatWindow.classList.toggle('active', isOpen);
        
        if (isOpen) {
            messageInput.focus();
        }
    }
    
    // Send message to AI agent
    function sendMessage() {
        const message = messageInput.value.trim();
        if (message === '' || isWaitingForResponse) return;
        
        // Add user message to chat
        addMessageToChat(message, 'user');
        
        // Clear input
        messageInput.value = '';
        
        // Show typing indicator
        showTypingIndicator();
        
        // Set waiting state
        isWaitingForResponse = true;
        sendButton.disabled = true;
        
        // Add to message history
        messageHistory.push({ role: 'user', content: message });
        
        // Send to API
        fetchResponse(message);
    }
    
    // Add message to chat UI
    function addMessageToChat(message, sender) {
        const messageElement = document.createElement('div');
        messageElement.classList.add('cs-message', `cs-message-${sender}`);
        
        const contentElement = document.createElement('div');
        contentElement.classList.add('cs-message-content');
        contentElement.textContent = message;
        
        const timestampElement = document.createElement('div');
        timestampElement.classList.add('cs-message-timestamp');
        timestampElement.textContent = 'Just now';
        
        messageElement.appendChild(contentElement);
        messageElement.appendChild(timestampElement);
        
        messagesContainer.appendChild(messageElement);
        
        // Scroll to bottom
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    // Show typing indicator
    function showTypingIndicator() {
        const typingIndicator = document.createElement('div');
        typingIndicator.classList.add('cs-typing-indicator');
        typingIndicator.id = 'cs-typing-indicator';
        
        for (let i = 0; i < 3; i++) {
            const dot = document.createElement('span');
            typingIndicator.appendChild(dot);
        }
        
        messagesContainer.appendChild(typingIndicator);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    // Remove typing indicator
    function removeTypingIndicator() {
        const typingIndicator = document.getElementById('cs-typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    // Fetch response from AI agent API
    function fetchResponse(query) {
        fetch(config.apiEndpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                agent_id: config.agentId,
                query: query,
                session_id: sessionId,
                message_history: messageHistory
            })
        })
        .then(response => response.json())
        .then(data => {
            // Remove typing indicator
            removeTypingIndicator();
            
            // Add agent response to chat
            addMessageToChat(data.response, 'agent');
            
            // Add to message history
            messageHistory.push({ role: 'assistant', content: data.response });
            
            // Reset waiting state
            isWaitingForResponse = false;
            sendButton.disabled = false;
            
            // Focus input for next message
            messageInput.focus();
        })
        .catch(error => {
            console.error('Error:', error);
            
            // Remove typing indicator
            removeTypingIndicator();
            
            // Add error message
            addMessageToChat('Sorry, I encountered an error. Please try again later.', 'agent');
            
            // Reset waiting state
            isWaitingForResponse = false;
            sendButton.disabled = false;
        });
    }
    
    // Generate a unique session ID
    function generateSessionId() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
            const r = Math.random() * 16 | 0;
            const v = c === 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }
    
    // Initialize the widget
    init();
    
    // Expose public methods for external use
    window.AICustomerServiceWidget = {
        open: function() {
            if (!isOpen) {
                toggleChatWindow();
            }
        },
        close: function() {
            if (isOpen) {
                toggleChatWindow();
            }
        },
        sendMessage: function(message) {
            if (!isOpen) {
                toggleChatWindow();
            }
            messageInput.value = message;
            sendMessage();
        }
    };
})();

// Widget embed code for customers
// This part is for documentation purposes only and will be removed in the actual widget.js file
/*
<script>
(function(w, d, s, o) {
    var js, fjs = d.getElementsByTagName(s)[0];
    if (d.getElementById(o)) return;
    js = d.createElement(s); js.id = o;
    js.src = "https://your-domain.com/widget/js?agent_id=YOUR_AGENT_ID";
    js.async = 1;
    fjs.parentNode.insertBefore(js, fjs);
}(window, document, 'script', 'ai-cs-widget'));
</script>
*/