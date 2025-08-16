from flask import Flask, render_template, request, jsonify # type: ignore
from datetime import datetime
import json
import os

app = Flask(__name__)

# Путь к файлу данных
DATA_FILE = 'tasks.json'

# Инициализация файла данных
def init_data_file():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w') as f:
            json.dump([], f)

# Загрузка задач из файла
def load_tasks():
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

# Сохранение задач в файл
def save_tasks(tasks):
    with open(DATA_FILE, 'w') as f:
        json.dump(tasks, f, indent=2)

# Главная страница
@app.route('/')
def index():
    return render_template('index.html')

# Получение всех задач
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = load_tasks()
    return jsonify(tasks)

# Добавление новой задачи
@app.route('/api/tasks', methods=['POST'])
def add_task():
    data = request.get_json()
    tasks = load_tasks()
    
    new_task = {
        'id': len(tasks) + 1,
        'text': data.get('text', ''),
        'completed': False,
        'created_at': datetime.now().isoformat()
    }
    
    tasks.append(new_task)
    save_tasks(tasks)
    
    return jsonify(new_task), 201

# Обновление задачи
@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    tasks = load_tasks()
    
    for task in tasks:
        if task['id'] == task_id:
            task.update({
                'text': data.get('text', task['text']),
                'completed': data.get('completed', task['completed'])
            })
            save_tasks(tasks)
            return jsonify(task)
    
    return jsonify({'error': 'Task not found'}), 404

# Удаление задачи
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    tasks = load_tasks()
    tasks = [task for task in tasks if task['id'] != task_id]
    
    # Переиндексация ID
    for i, task in enumerate(tasks):
        task['id'] = i + 1
    
    save_tasks(tasks)
    
    return jsonify({'message': 'Task deleted successfully'})

# Получение статистики
@app.route('/api/stats', methods=['GET'])
def get_stats():
    tasks = load_tasks()
    total = len(tasks)
    completed = len([task for task in tasks if task['completed']])
    
    return jsonify({
        'total': total,
        'completed': completed,
        'pending': total - completed
    })

if __name__ == '__main__':
    init_data_file()
    app.run(debug=True)