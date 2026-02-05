from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    completed = db.Column(db.Boolean, default=False)


@app.route('/')
def hello():
    return 'hello'


@app.post('/tasks')
def post_tasks():
    # title = request.form['title'] # принимает данные как HTML форму
    data = request.get_json() # для типа данных JSON клиент-->сервер
    title = data.get('title')
    if not title:
        return jsonify({'error': 'title is required'}), 400 # jsonify сервер-->клиент


    task = Task(title=title) # python обьект еще не в бд
    db.session.add(task) # говорим SQLAlchemy что этот обьект нужно сохранить
    db.session.commit() # отправляет SQL INSERT, данные попадают в таблицу task 

    return jsonify({
        'id': task.id,
        'title': task.title,
        'completed': task.completed
    }), 201

@app.get('/tasks')
def get_tasks():
    tasks = Task.query.all() # SELECT * FROM task или возьми все из таблицы task
    result = []
    for task in tasks:
        result.append({
            'id': task.id,
            'title': task.title,
            'completed': task.completed
        })

    return jsonify(result)


@app.patch('/tasks/<int:id>')
def patch_task(id):
    task = Task.query.get(id)
    if not task:
        return jsonify({'error': 'not found'}), 404
    
    data = request.json
    if 'completed' in data:
        task.completed = bool(data['completed'])

    db.session.commit()

    return jsonify({
        'id': task.id,
        'title': task.title,
        'completed': task.completed
    })


@app.delete('/tasks/<int:id>')
def delete_task(id):
    task = Task.query.get(id) # получает строку по id в таблице
    if not task:
        return jsonify({'error': 'not found'}), 404
    
    db.session.delete(task)
    db.session.commit()

    return jsonify({'message': 'task deleted'})
    


if __name__ == "__main__":
    with app.app_context(): # нужно чтобы создать базу данных и таблицы, после запуска создаст файл app.db и таблицу task
        db.create_all() # можно оставить после первого запуска проблем не будет
    app.run(debug=True)



# для себя 
# Task.query.all() - все записи
# Task.query.get(id) - по id
# Task.query.filter_by - с условиями
# Task.query.get(1) - получит запись по primary key, если нет вернет None
