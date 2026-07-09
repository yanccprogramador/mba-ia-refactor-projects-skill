from flask import Blueprint, request, jsonify
from database import db
from models.task import Task
from models.user import User
from models.category import Category
from datetime import datetime, timezone
from sqlalchemy.orm import joinedload

task_bp = Blueprint('tasks', __name__)

@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    # Consulta única com joinedload para evitar o problema N+1 queries
    stmt = db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
    tasks = db.session.execute(stmt).scalars().all()
    
    result = []
    for t in tasks:
        task_data = t.to_dict()
        task_data['overdue'] = t.is_overdue()
        task_data['user_name'] = t.user.name if t.user else None
        task_data['category_name'] = t.category.name if t.category else None
        result.append(task_data)
        
    return jsonify(result), 200

@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    # Uso de db.session.get em conformidade com SQLAlchemy 2.0
    task = db.session.get(Task, task_id)
    if task:
        data = task.to_dict()
        data['overdue'] = task.is_overdue()
        return jsonify(data), 200
    else:
        return jsonify({'error': 'Task não encontrada'}), 404

@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    title = data.get('title')
    if not title:
        return jsonify({'error': 'Título é obrigatório'}), 400
    if len(title) < 3:
        return jsonify({'error': 'Título muito curto'}), 400
    if len(title) > 200:
        return jsonify({'error': 'Título muito longo'}), 400

    description = data.get('description', '')
    status = data.get('status', 'pending')
    priority = data.get('priority', 3)
    user_id = data.get('user_id')
    category_id = data.get('category_id')
    due_date = data.get('due_date')
    tags = data.get('tags')

    if status not in ['pending', 'in_progress', 'done', 'cancelled']:
        return jsonify({'error': 'Status inválido'}), 400
    if priority < 1 or priority > 5:
        return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400

    if user_id:
        user = db.session.get(User, user_id)
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404

    if category_id:
        cat = db.session.get(Category, category_id)
        if not cat:
            return jsonify({'error': 'Categoria não encontrada'}), 404

    task = Task()
    task.title = title
    task.description = description
    task.status = status
    task.priority = priority
    task.user_id = user_id
    task.category_id = category_id

    if due_date:
        try:
            task.due_date = datetime.strptime(due_date, '%Y-%m-%d')
        except:
            return jsonify({'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400

    if tags:
        if isinstance(tags, list):
            task.tags = ','.join(tags)
        else:
            task.tags = str(tags)

    db.session.add(task)
    db.session.commit()
    print(f"Task criada: {task.id} - {task.title}")
    return jsonify(task.to_dict()), 201

@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    if 'title' in data:
        title = data['title']
        if len(title) < 3:
            return jsonify({'error': 'Título muito curto'}), 400
        if len(title) > 200:
            return jsonify({'error': 'Título muito longo'}), 400
        task.title = title

    if 'description' in data:
        task.description = data['description']

    if 'status' in data:
        status = data['status']
        if status not in ['pending', 'in_progress', 'done', 'cancelled']:
            return jsonify({'error': 'Status inválido'}), 400
        task.status = status

    if 'priority' in data:
        priority = data['priority']
        if priority < 1 or priority > 5:
            return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400
        task.priority = priority

    if 'user_id' in data:
        uid = data['user_id']
        if uid:
            user = db.session.get(User, uid)
            if not user:
                return jsonify({'error': 'Usuário não encontrado'}), 404
        task.user_id = uid

    if 'category_id' in data:
        cat_id = data['category_id']
        if cat_id:
            cat = db.session.get(Category, cat_id)
            if not cat:
                return jsonify({'error': 'Categoria não encontrada'}), 404
        task.category_id = cat_id

    if 'due_date' in data:
        due = data['due_date']
        if due:
            try:
                task.due_date = datetime.strptime(due, '%Y-%m-%d')
            except:
                return jsonify({'error': 'Formato de data inválido'}), 400
        else:
            task.due_date = None

    if 'tags' in data:
        tags = data['tags']
        if isinstance(tags, list):
            task.tags = ','.join(tags)
        else:
            task.tags = str(tags)

    # Use timezone-aware para datas obsoletas
    task.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    db.session.commit()
    print(f"Task atualizada: {task.id}")
    return jsonify(task.to_dict()), 200

@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404

    db.session.delete(task)
    db.session.commit()
    print(f"Task deletada: {task_id}")
    return jsonify({'message': 'Task deletada com sucesso'}), 200

@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    query = request.args.get('q', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    user_id = request.args.get('user_id', '')

    tasks_query = db.select(Task)

    if query:
        tasks_query = tasks_query.filter(
            db.or_(
                Task.title.like(f'%{query}%'),
                Task.description.like(f'%{query}%')
            )
        )
    if status:
        tasks_query = tasks_query.filter(Task.status == status)
    if priority:
        tasks_query = tasks_query.filter(Task.priority == int(priority))
    if user_id:
        tasks_query = tasks_query.filter(Task.user_id == int(user_id))

    results = db.session.execute(tasks_query).scalars().all()
    return jsonify([t.to_dict() for t in results]), 200

@task_bp.route('/tasks/stats', methods=['GET'])
def task_stats():
    total = db.session.query(db.func.count(Task.id)).scalar() or 0
    pending = db.session.query(db.func.count(Task.id)).filter(Task.status == 'pending').scalar() or 0
    in_progress = db.session.query(db.func.count(Task.id)).filter(Task.status == 'in_progress').scalar() or 0
    done = db.session.query(db.func.count(Task.id)).filter(Task.status == 'done').scalar() or 0
    cancelled = db.session.query(db.func.count(Task.id)).filter(Task.status == 'cancelled').scalar() or 0

    all_tasks = db.session.execute(db.select(Task)).scalars().all()
    # Reutiliza o método do modelo para contar atrasados
    overdue_count = sum(1 for t in all_tasks if t.is_overdue())

    stats = {
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'done': done,
        'cancelled': cancelled,
        'overdue': overdue_count,
        'completion_rate': round((done / total) * 100, 2) if total > 0 else 0
    }

    return jsonify(stats), 200
