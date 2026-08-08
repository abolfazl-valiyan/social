const chatSocket = new WebSocket(
    (window.location.protocol === 'https:' ? 'wss://' : 'ws://')
    + window.location.host + '/ws/chat/' + ROOM_ID + '/'
);

const chattingArea = document.getElementById('chatting-area');
const chatForm = document.getElementById('chat-form');
const chatInput = document.getElementById('chat-input');

chatSocket.onopen = function (e) {
    console.log('✅ اتصال WebSocket برقرار شد');
    chatForm.style.opacity = '1';
    chatInput.disabled = false;
};

chatSocket.onmessage = function (e) {
    try {
        const data = JSON.parse(e.data);
        const isMe = data.sender_username === CURRENT_USERNAME;

        const li = document.createElement('li');
        li.className = isMe ? 'me' : 'you';
        li.innerHTML = `
            <figure><img src="${data.sender_avatar || '/static/images/images.png'}" alt=""></figure>
            <p></p>
        `;
        li.querySelector('p').textContent = data.message;
        chattingArea.appendChild(li);
        chattingArea.scrollTop = chattingArea.scrollHeight;
        console.log('📨 پیام دریافت شد:', data.message);
    } catch (error) {
        console.error('❌ خطا در پردازش پیام:', error);
    }
};

chatSocket.onclose = function (e) {
    console.error('❌ اتصال چت بسته شد');
    chatForm.style.opacity = '0.5';
    chatInput.disabled = true;
};

chatSocket.onerror = function (e) {
    console.error('❌ خطا در اتصال WebSocket:', e);
};

chatForm.addEventListener('submit', function (e) {
    e.preventDefault();
    
    const message = chatInput.value.trim();
    if (!message) {
        console.warn('⚠️ پیام خالی است');
        return;
    }

    if (chatSocket.readyState === WebSocket.OPEN) {
        const payload = JSON.stringify({ 'message': message });
        console.log('📤 ارسال پیام:', message);
        chatSocket.send(payload);
        chatInput.value = '';
        chatInput.focus();
    } else {
        console.error('❌ WebSocket آماده نیست. وضعیت:', chatSocket.readyState);
        alert('لطفاً صبر کنید، اتصال برقرار می‌شود...');
    }
});