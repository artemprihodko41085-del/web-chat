let socket = null;
let currentUser = '';
let currentRoom = '';

function joinChat() {
    const usernameInput = document.getElementById('usernameInput');
    const roomSelect = document.getElementById('roomSelect');
    
    const username = usernameInput.value.trim();
    const room = roomSelect.value;
    
    if (!username) {
        alert('Пожалуйста, введите имя');
        return;
    }
    
    currentUser = username;
    currentRoom = room;
    
    // Подключаемся к серверу
    socket = io();
    
    // Настройка обработчиков событий
    setupSocketHandlers();
    
    // Отправляем запрос на присоединение к комнате
    socket.emit('join_room', {
        username: username,
        room: room
    });
    
    // Показываем чат, скрываем экран логина
    document.getElementById('loginScreen').style.display = 'none';
    document.getElementById('chatContainer').style.display = 'flex';
    document.getElementById('currentRoom').textContent = room;
    
    // Активируем поле ввода сообщения
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    messageInput.disabled = false;
    sendButton.disabled = false;
    
    // Фокус на поле ввода
    messageInput.focus();
}

function setupSocketHandlers() {
    // Обновление статуса подключения
    socket.on('connect', () => {
        document.getElementById('status').textContent = 'Подключено';
        document.getElementById('status').style.color = '#27ae60';
    });
    
    socket.on('disconnect', () => {
        document.getElementById('status').textContent = 'Отключено';
        document.getElementById('status').style.color = '#e74c3c';
    });
    
    // Новое сообщение
    socket.on('new_message', (data) => {
        addMessageToChat(data, data.username === currentUser);
    });
    
    // Пользователь присоединился
    socket.on('user_joined', (data) => {
        addSystemMessage(data.message);
        document.getElementById('usersCount').textContent = data.users_count;
    });
    
    // Пользователь вышел
    socket.on('user_left', (data) => {
        addSystemMessage(data.message);
        document.getElementById('usersCount').textContent = data.users_count;
    });
    
    // Пользователь печатает
    socket.on('user_typing', (data) => {
        const typingIndicator = document.getElementById('typingIndicator');
        if (data.is_typing) {
            typingIndicator.textContent = `${data.username} печатает...`;
        } else {
            typingIndicator.textContent = '';
        }
    });
}

function sendMessage() {
    const messageInput = document.getElementById('messageInput');
    const message = messageInput.value.trim();
    
    if (message && socket) {
        socket.emit('send_message', {
            message: message
        });
        messageInput.value = '';
        
        // Убираем индикатор печати
        socket.emit('typing', { is_typing: false });
    }
}

function addMessageToChat(data, isOwnMessage) {
    const messagesContainer = document.getElementById('messages');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isOwnMessage ? 'own' : 'other'}`;
    
    messageDiv.innerHTML = `
        <div class="message-header">
            ${isOwnMessage ? 'Вы' : data.username} • ${data.timestamp}
        </div>
        <div class="message-content">${escapeHtml(data.message)}</div>
    `;
    
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

function addSystemMessage(message) {
    const messagesContainer = document.getElementById('messages');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message system-message';
    messageDiv.textContent = message;
    
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

function scrollToBottom() {
    const messagesContainer = document.querySelector('.messages-container');
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Обработка нажатия Enter в поле ввода
document.getElementById('messageInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

// Индикатор печати
let typingTimer;
document.getElementById('messageInput').addEventListener('input', function() {
    if (socket) {
        socket.emit('typing', { is_typing: true });
        
        clearTimeout(typingTimer);
        typingTimer = setTimeout(() => {
            socket.emit('typing', { is_typing: false });
        }, 1000);
    }
});

// Экранирование HTML для безопасности
function escapeHtml(unsafe) {
    return unsafe
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}