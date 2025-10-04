import os
import sys

def create_chat_project():
    # Определяем папку для проекта (можно изменить)
    project_path = os.path.join(os.path.expanduser('~'), 'Desktop', 'web_chat')
    
    # Создаем папки
    folders = ['', 'static', 'templates']
    for folder in folders:
        os.makedirs(os.path.join(project_path, folder), exist_ok=True)
    
    # Создаем app.py
    app_py_content = '''from flask import Flask, render_template, request
from flask_socketio import SocketIO, join_room, leave_room, emit
import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
socketio = SocketIO(app, cors_allowed_origins="*")

# Храним подключенных пользователей
users = {}
rooms = ['Общий чат', 'Разработка', 'Оффтоп']

@app.route('/')
def index():
    return render_template('index.html', rooms=rooms)

@socketio.on('connect')
def handle_connect():
    print(f'Клиент подключился: {request.sid}')

@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in users:
        user_data = users[request.sid]
        room = user_data['room']
        username = user_data['username']
        
        leave_room(room)
        emit('user_left', {
            'username': username,
            'message': f'{username} покинул чат',
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
            'users_count': len([u for u in users.values() if u['room'] == room])
        }, room=room)
        
        del users[request.sid]
        print(f'Пользователь {username} отключился')

@socketio.on('join_room')
def handle_join_room(data):
    username = data['username']
    room = data['room']
    
    # Сохраняем информацию о пользователе
    users[request.sid] = {
        'username': username,
        'room': room
    }
    
    join_room(room)
    
    # Уведомляем комнату о новом пользователе
    emit('user_joined', {
        'username': username,
        'message': f'{username} присоединился к чату',
        'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
        'users_count': len([u for u in users.values() if u['room'] == room])
    }, room=room)
    
    print(f'Пользователь {username} присоединился к комнате {room}')

@socketio.on('send_message')
def handle_send_message(data):
    if request.sid in users:
        user_data = users[request.sid]
        username = user_data['username']
        room = user_data['room']
        
        message_data = {
            'username': username,
            'message': data['message'],
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
            'room': room
        }
        
        # Отправляем сообщение всем в комнате
        emit('new_message', message_data, room=room)
        print(f'Сообщение в {room} от {username}: {data["message"]}')

@socketio.on('typing')
def handle_typing(data):
    if request.sid in users:
        user_data = users[request.sid]
        emit('user_typing', {
            'username': user_data['username'],
            'is_typing': data['is_typing']
        }, room=user_data['room'], include_self=False)

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
'''

    # Создаем style.css
    style_css_content = '''* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
}

.container {
    width: 90%;
    max-width: 1200px;
    height: 90vh;
    background: white;
    border-radius: 15px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    overflow: hidden;
    display: flex;
    flex-direction: column;
}

header {
    background: #2c3e50;
    color: white;
    padding: 15px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.status {
    font-size: 14px;
    color: #ecf0f1;
}

.login-screen {
    display: flex;
    justify-content: center;
    align-items: center;
    flex: 1;
    padding: 20px;
}

.login-form {
    background: #f8f9fa;
    padding: 40px;
    border-radius: 10px;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
    text-align: center;
    width: 100%;
    max-width: 400px;
}

.login-form h2 {
    margin-bottom: 20px;
    color: #2c3e50;
}

.login-form input, .login-form select {
    width: 100%;
    padding: 12px;
    margin: 10px 0;
    border: 1px solid #ddd;
    border-radius: 5px;
    font-size: 16px;
}

.login-form button {
    width: 100%;
    padding: 12px;
    background: #3498db;
    color: white;
    border: none;
    border-radius: 5px;
    font-size: 16px;
    cursor: pointer;
    transition: background 0.3s;
}

.login-form button:hover {
    background: #2980b9;
}

.chat-container {
    display: flex;
    flex: 1;
    height: calc(100% - 60px);
}

.sidebar {
    width: 250px;
    background: #34495e;
    color: white;
    padding: 20px;
    display: flex;
    flex-direction: column;
}

.room-info h3 {
    margin-bottom: 10px;
    color: #ecf0f1;
}

.online-count {
    font-size: 14px;
    color: #bdc3c7;
    margin-bottom: 20px;
}

.active-users {
    flex: 1;
    overflow-y: auto;
}

.user-item {
    padding: 8px 0;
    border-bottom: 1px solid #4a6278;
    color: #ecf0f1;
}

.chat-main {
    flex: 1;
    display: flex;
    flex-direction: column;
}

.messages-container {
    flex: 1;
    padding: 20px;
    overflow-y: auto;
    background: #ecf0f1;
}

.messages {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.message {
    padding: 12px 15px;
    border-radius: 10px;
    max-width: 70%;
    word-wrap: break-word;
}

.message.own {
    align-self: flex-end;
    background: #3498db;
    color: white;
}

.message.other {
    align-self: flex-start;
    background: white;
    border: 1px solid #ddd;
}

.message-header {
    font-size: 12px;
    opacity: 0.8;
    margin-bottom: 5px;
}

.typing-indicator {
    height: 20px;
    padding: 0 20px;
    font-style: italic;
    color: #7f8c8d;
    font-size: 14px;
}

.message-input-container {
    padding: 20px;
    background: white;
    border-top: 1px solid #ddd;
    display: flex;
    gap: 10px;
}

#messageInput {
    flex: 1;
    padding: 12px;
    border: 1px solid #ddd;
    border-radius: 25px;
    font-size: 16px;
    outline: none;
}

#messageInput:focus {
    border-color: #3498db;
}

#sendButton {
    padding: 12px 25px;
    background: #27ae60;
    color: white;
    border: none;
    border-radius: 25px;
    cursor: pointer;
    font-size: 16px;
    transition: background 0.3s;
}

#sendButton:hover:not(:disabled) {
    background: #219a52;
}

#sendButton:disabled {
    background: #bdc3c7;
    cursor: not-allowed;
}

.system-message {
    align-self: center;
    background: #f39c12;
    color: white;
    font-size: 14px;
    padding: 8px 15px;
    border-radius: 15px;
}

/* Полоса прокрутки */
::-webkit-scrollbar {
    width: 6px;
}

::-webkit-scrollbar-track {
    background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
    background: #c1c1c1;
    border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
    background: #a8a8a8;
}
'''

    # Создаем script.js
    script_js_content = '''let socket = null;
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
'''

    # Создаем index.html
    index_html_content = '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WebChat - Общайтесь в реальном времени</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
    <script src="https://cdn.socket.io/4.5.0/socket.io.min.js"></script>
</head>
<body>
    <div class="container">
        <header>
            <h1>💬 WebChat</h1>
            <div class="status" id="status">Подключение...</div>
        </header>

        <div class="login-screen" id="loginScreen">
            <div class="login-form">
                <h2>Войдите в чат</h2>
                <input type="text" id="usernameInput" placeholder="Введите ваше имя" maxlength="20">
                <select id="roomSelect">
                    {% for room in rooms %}
                    <option value="{{ room }}">{{ room }}</option>
                    {% endfor %}
                </select>
                <button onclick="joinChat()">Войти в чат</button>
            </div>
        </div>

        <div class="chat-container" id="chatContainer" style="display: none;">
            <div class="sidebar">
                <div class="room-info">
                    <h3 id="currentRoom">Общий чат</h3>
                    <div class="online-count">
                        👥 <span id="usersCount">0</span> онлайн
                    </div>
                </div>
                <div class="active-users" id="activeUsers">
                    <!-- Список активных пользователей будет здесь -->
                </div>
            </div>

            <div class="chat-main">
                <div class="messages-container">
                    <div class="messages" id="messages">
                        <!-- Сообщения будут здесь -->
                    </div>
                </div>

                <div class="typing-indicator" id="typingIndicator"></div>

                <div class="message-input-container">
                    <input type="text" id="messageInput" placeholder="Введите сообщение..." disabled>
                    <button id="sendButton" onclick="sendMessage()" disabled>Отправить</button>
                </div>
            </div>
        </div>
    </div>

    <script src="{{ url_for('static', filename='script.js') }}"></script>
</body>
</html>
'''

    # Записываем файлы
    with open(os.path.join(project_path, 'app.py'), 'w', encoding='utf-8') as f:
        f.write(app_py_content)
    
    with open(os.path.join(project_path, 'static', 'style.css'), 'w', encoding='utf-8') as f:
        f.write(style_css_content)
    
    with open(os.path.join(project_path, 'static', 'script.js'), 'w', encoding='utf-8') as f:
        f.write(script_js_content)
    
    with open(os.path.join(project_path, 'templates', 'index.html'), 'w', encoding='utf-8') as f:
        f.write(index_html_content)
    
    print(f'Проект создан в папке: {project_path}')
    print('\nЧтобы запустить:')
    print(f'cd "{project_path}"')
    print('python app.py')
    print('\nЗатем откройте браузер и перейдите по адресу: http://localhost:5000')

if __name__ == '__main__':
    create_chat_project()