from flask import Flask, render_template, request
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

# ЗАМЕНИТЕ последние строки в app.py на:
if __name__ == '__main__':
    import os
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host='0.0.0.0', port=port)