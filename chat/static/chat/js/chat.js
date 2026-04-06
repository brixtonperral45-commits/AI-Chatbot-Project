const form = document.getElementById('chat-form');
const input = document.getElementById('chat-input');
const messages = document.getElementById('messages');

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

const appendMessage = (text, role = 'user', messageId = null) => {
  const el = document.createElement('div');
  el.className = `message message--${role}`;
  el.textContent = text;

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

  messages.appendChild(el);
  messages.scrollTop = messages.scrollHeight;
};

const sendMessage = () => {
  const value = input.value.trim();
  const selectedModel = document.getElementById('model-select').value;
  if (!value) return;

  appendMessage(value, 'user');
  input.value = '';

  fetch('/chat/send/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken'),
    },
    body: JSON.stringify({ message: value, model: selectedModel }),
  })
    .then((res) => res.json())
    .then((data) => {
      appendMessage(data.response || 'Sorry, something went wrong.', 'assistant', data.message_id);
    })
    .catch(() => {
      appendMessage('Sorry, something went wrong. Please try again.', 'assistant');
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
