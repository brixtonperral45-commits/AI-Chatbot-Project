const form = document.getElementById('chat-form');
const input = document.getElementById('chat-input');
const messages = document.getElementById('chat-messages') || document.getElementById('messages');

// Configure marked options
if (typeof marked !== 'undefined') {
  marked.setOptions({
    breaks: true,
    gfm: true,
  });
}

// Global error handler for debugging
window.onerror = function(msg, url, lineNo, columnNo, error) {
  console.error('GLOBAL ERROR:', msg, 'at', url, 'line', lineNo, 'col', columnNo, error);
  return false;
};

const getCookie = (name) => {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i += 1) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === `${name}=`) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
};

// Convert markdown to HTML
const markdownToHtml = (text) => {
  if (typeof marked !== 'undefined') {
    return marked.parse(text);
  }
  return text; // Fallback if marked is not loaded
};

const appendMessage = (text, role = 'user', messageId = null, useTypingAnimation = false) => {
  const el = document.createElement('div');
  el.className = `message message--${role}`;
  
  // Use plain text to preserve newlines and prevent HTML injection
  el.textContent = text;

  // Always append the element to DOM first
  messages.appendChild(el);
  messages.scrollTop = messages.scrollHeight;

  if (role === 'assistant' && messageId) {
    const feedback = document.createElement('div');
    feedback.className = 'message-feedback';

    const helpful = document.createElement('button');
    helpful.type = 'button';
    helpful.textContent = '👍 Helpful';
    helpful.addEventListener('click', () => sendFeedback(messageId, true, feedback));

    const notHelpful = document.createElement('button');
    notHelpful.type = 'button';
    notHelpful.textContent = '👎 Not helpful';
    notHelpful.addEventListener('click', () => sendFeedback(messageId, false, feedback));

    feedback.appendChild(helpful);
    feedback.appendChild(notHelpful);
    el.appendChild(feedback);
  }
};

// Typing animation function
const typeText = (element, text, callback = null) => {
  let index = 0;
  element.textContent = '';
  element.classList.add('typing');

  const typeInterval = setInterval(() => {
    if (index < text.length) {
      element.textContent += text.charAt(index);
      index++;
      messages.scrollTop = messages.scrollHeight; // Auto-scroll during typing
    } else {
      clearInterval(typeInterval);
      element.classList.remove('typing');
      if (callback) callback();
    }
  }, 0); // Instant typing animation
};

const sendMessage = () => {
  console.log('sendMessage started');
  const value = input.value.trim();
  if (!value) return;

  // Clear and disable input immediately
  input.value = '';
  input.style.height = 'auto';
  input.disabled = true;

  const sendBtn = form.querySelector('button[type="submit"]');
  if (sendBtn) sendBtn.disabled = true;
  
  try {
    appendMessage(value, 'user');
  } catch (err) {
    console.error('Error appending user message:', err);
  }

  // Show thinking/loading indicator
  const loadingId = 'loading-' + Date.now();
  const loadingEl = document.createElement('div');
  loadingEl.id = loadingId;
  loadingEl.className = 'message message--assistant loading-message';
  loadingEl.innerHTML = '<div class="typing-indicator"><span></span><span></span><span></span></div><small>AI is thinking...</small>';
  messages.appendChild(loadingEl);
  messages.scrollTop = messages.scrollHeight;

  const messageBody = { message: value };
  
  // Include selected model
  const modelSelect = document.getElementById('model-select');
  if (modelSelect) {
    messageBody.model = modelSelect.value;
  }

  // Include session_id if available
  if (typeof window.currentSessionId !== 'undefined' && window.currentSessionId) {
    messageBody.session_id = window.currentSessionId;
  }

  console.log('Sending fetch request to /chat/api/send-message/', messageBody);

  // Use AbortController for timeout
  const controller = new AbortController();
  const timeoutId = setTimeout(() => {
    console.log('Fetch request timed out after 120s');
    controller.abort();
  }, 120000); // 120s timeout

  fetch('/chat/api/send-message/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken'),
    },
    body: JSON.stringify(messageBody),
    signal: controller.signal
  })
    .then((res) => {
      clearTimeout(timeoutId);
      console.log('Fetch response received status:', res.status);
      
      // Re-enable input and button
      input.disabled = false;
      if (sendBtn) sendBtn.disabled = false;
      input.focus();

      // Remove loading indicator
      const loadingEl = document.getElementById(loadingId);
      if (loadingEl) {
        console.log('Removing loading indicator');
        loadingEl.remove();
      }

      if (!res.ok) {
        console.error('Response error:', res.status, res.statusText);
        return res.text().then(text => {
          console.error('Response body:', text);
          // Check if it's a Django error page
          if (text.includes('<!DOCTYPE html>')) {
             throw new Error(`Server Error (Status ${res.status}). Check terminal logs.`);
          }
          throw new Error(`HTTP ${res.status}: ${text.substring(0, 100)}`);
        });
      }
      return res.json();
    })
    .then((data) => {
      console.log('Received JSON data:', data);
      
      // Update session title if it was generated/changed
      if (data.session_title && data.session_title !== 'New Chat' && data.session_title !== 'Generating...') {
        console.log('Updating session title to:', data.session_title);
        const titleEl = document.getElementById('current-chat-title');
        if (titleEl) {
          titleEl.textContent = data.session_title;
        }
        
        // Also update the active session in the sidebar if it exists
        const activeSession = document.querySelector('.chat-history .list-group-item.active .fw-bold');
        if (activeSession && (activeSession.textContent === 'New Chat' || activeSession.textContent === '')) {
          activeSession.textContent = data.session_title;
        }
      }

      if (data.response) {
        console.log('Appending assistant message');
        appendMessage(data.response, 'assistant', data.message_id, false);
      } else if (data.success && !data.response && data.error) {
        console.warn('Payload success:true but empty response:', data.error);
        appendMessage(`Notice: ${data.error}`, 'assistant', data.message_id, false);
      } else if (data.error) {
        console.error('Payload returned error:', data.error);
        appendMessage(`Error: ${data.error}`, 'assistant', null, false);
      } else {
        console.error('Payload missing response and error');
        appendMessage('Sorry, something went wrong. Please try again.', 'assistant', null, false);
      }
    })
    .catch((error) => {
      clearTimeout(timeoutId);
      console.error('Fetch caught error:', error);
      
      // Re-enable input and button
      input.disabled = false;
      if (sendBtn) sendBtn.disabled = false;
      input.focus();

      // Remove loading indicator on error
      const loadingEl = document.getElementById(loadingId);
      if (loadingEl) {
        console.log('Removing loading indicator on error');
        loadingEl.remove();
      }

      if (error.name === 'AbortError') {
        appendMessage('The request timed out because the AI is taking too long. Please refresh the page to see if the response has appeared.', 'assistant', null, false);
      } else {
        appendMessage(`Sorry, error: ${error.message}`, 'assistant', null, false);
      }
    });
};

const sendFeedback = (messageId, isHelpful, container) => {
  fetch('/chat/feedback/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken'),
    },
    body: JSON.stringify({ message_id: messageId, is_helpful: isHelpful }),
  })
    .then(() => {
      container.textContent = 'Thanks for your feedback!';
    })
    .catch(() => {
      container.textContent = 'Could not send feedback.';
    });
};

form.addEventListener('submit', (event) => {
  event.preventDefault();
  sendMessage();
});
