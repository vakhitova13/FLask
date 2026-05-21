from flask import Flask, render_template, request, redirect
import json
import os
from datetime import date

app = Flask(__name__)
FILE_NAME = 'tasks.json'


def load_tasks():
    """Загрузка задач из JSON файла"""
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


def save_tasks(tasks):
    """Сохранение задач в JSON файл"""
    with open(FILE_NAME, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)


# Загружаем задачи при старте
tasks = load_tasks()


@app.route('/')
def index():
    """Главная страница - показывает все задачи"""
    return render_template('index.html', tasks=tasks)


@app.route('/active')
def active_tasks():
    """Показывает только активные (невыполненные) задачи"""
    active = [task for task in tasks if not task.get('done', False)]
    return render_template('index.html', tasks=active)


@app.route('/completed')
def completed_tasks():
    """Показывает только выполненные задачи"""
    completed = [task for task in tasks if task.get('done', False)]
    return render_template('index.html', tasks=completed)


@app.route('/by_priority')
def by_priority():
    """Сортировка задач по приоритету (от высокого к низкому)"""
    priority_order = {'высокий': 3, 'средний': 2, 'низкий': 1}
    sorted_tasks = sorted(
        tasks,
        key=lambda task: priority_order.get(task.get('priority', 'средний'), 1),
        reverse=True
    )
    return render_template('index.html', tasks=sorted_tasks)


@app.route('/by_priority_active')
def by_priority_active():
    """Показывает только активные задачи, отсортированные по приоритету"""
    priority_order = {'высокий': 3, 'средний': 2, 'низкий': 1}
    active = [task for task in tasks if not task.get('done', False)]
    sorted_tasks = sorted(
        active,
        key=lambda task: priority_order.get(task.get('priority', 'средний'), 1),
        reverse=True
    )
    return render_template('index.html', tasks=sorted_tasks)


@app.route('/add', methods=['POST'])
def add_task():
    """Добавление новой задачи"""
    new_task = request.form.get('task', '').strip()
    priority = request.form.get('priority', 'средний')
    
    if new_task:
        today = date.today().strftime('%Y-%m-%d')
        tasks.append({
            'text': new_task,
            'date': today,
            'done': False,
            'priority': priority
        })
        save_tasks(tasks)
    return redirect('/')


@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):
    """Редактирование задачи"""
    if task_id < 0 or task_id >= len(tasks):
        return "Задача не найдена", 404
    
    task = tasks[task_id]
    
    if request.method == 'POST':
        new_text = request.form.get('task', '').strip()
        new_priority = request.form.get('priority', 'средний')
        old_text = task['text']
        old_priority = task.get('priority', 'средний')
        
        if new_text == '':
            return render_template('edit.html', task=task, message="Текст не может быть пустым!")
        
        if new_text == old_text and new_priority == old_priority:
            return render_template('edit.html', task=task, message="Ничего не изменено")
        
        task['text'] = new_text
        task['priority'] = new_priority
        save_tasks(tasks)
        return redirect('/')
    
    return render_template('edit.html', task=task)


@app.route('/delete/<int:task_id>')
def delete_task(task_id):
    """Удаление задачи"""
    if 0 <= task_id < len(tasks):
        tasks.pop(task_id)
        save_tasks(tasks)
    return redirect('/')


@app.route('/delete_all')
def delete_all():
    """Очистить все задачи"""
    tasks.clear()
    save_tasks(tasks)
    return redirect('/')


@app.route('/toggle/<int:task_id>')
def toggle_task(task_id):
    """Переключение статуса выполнения задачи"""
    if 0 <= task_id < len(tasks):
        tasks[task_id]['done'] = not tasks[task_id].get('done', False)
        save_tasks(tasks)
    return redirect('/')


@app.route('/done_all')
def done_all():
    """Отметить все задачи как выполненные"""
    for task in tasks:
        task['done'] = True
    save_tasks(tasks)
    return redirect('/')


@app.route('/undone_all')
def undone_all():
    """Снять отметку выполнения со всех задач"""
    for task in tasks:
        task['done'] = False
    save_tasks(tasks)
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)