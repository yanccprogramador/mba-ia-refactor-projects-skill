from flask import Blueprint, request, jsonify
from database import db
from models.task import Task
from models.user import User
from models.category import Category
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import joinedload

report_bp = Blueprint('reports', __name__)

@report_bp.route('/reports/summary', methods=['GET'])
def summary_report():
    # Consultas otimizadas com contagem no banco
    total_tasks = db.session.query(db.func.count(Task.id)).scalar() or 0
    total_users = db.session.query(db.func.count(User.id)).scalar() or 0
    total_categories = db.session.query(db.func.count(Category.id)).scalar() or 0

    pending = db.session.query(db.func.count(Task.id)).filter(Task.status == 'pending').scalar() or 0
    in_progress = db.session.query(db.func.count(Task.id)).filter(Task.status == 'in_progress').scalar() or 0
    done = db.session.query(db.func.count(Task.id)).filter(Task.status == 'done').scalar() or 0
    cancelled = db.session.query(db.func.count(Task.id)).filter(Task.status == 'cancelled').scalar() or 0

    p1 = db.session.query(db.func.count(Task.id)).filter(Task.priority == 1).scalar() or 0
    p2 = db.session.query(db.func.count(Task.id)).filter(Task.priority == 2).scalar() or 0
    p3 = db.session.query(db.func.count(Task.id)).filter(Task.priority == 3).scalar() or 0
    p4 = db.session.query(db.func.count(Task.id)).filter(Task.priority == 4).scalar() or 0
    p5 = db.session.query(db.func.count(Task.id)).filter(Task.priority == 5).scalar() or 0

    all_tasks = db.session.execute(db.select(Task)).scalars().all()
    overdue_count = 0
    overdue_list = []
    
    # Resolve comparação com fuso horário
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    for t in all_tasks:
        if t.is_overdue():
            overdue_count += 1
            overdue_list.append({
                'id': t.id,
                'title': t.title,
                'due_date': str(t.due_date),
                'days_overdue': (now_utc - t.due_date.replace(tzinfo=None)).days if t.due_date else 0
            })

    seven_days_ago = now_utc - timedelta(days=7)
    recent_tasks = db.session.query(db.func.count(Task.id)).filter(Task.created_at >= seven_days_ago).scalar() or 0
    recent_done = db.session.query(db.func.count(Task.id)).filter(
        Task.status == 'done',
        Task.updated_at >= seven_days_ago
    ).scalar() or 0

    # Evita N+1 queries trazendo usuários com suas tarefas pré-carregadas via joinedload
    users = db.session.execute(db.select(User).options(joinedload(User.tasks))).scalars().unique().all()
    user_stats = []
    for u in users:
        total = len(u.tasks)
        completed = sum(1 for t in u.tasks if t.status == 'done')
        user_stats.append({
            'user_id': u.id,
            'user_name': u.name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': round((completed / total) * 100, 2) if total > 0 else 0
        })

    report = {
        'generated_at': str(datetime.now(timezone.utc)),
        'overview': {
            'total_tasks': total_tasks,
            'total_users': total_users,
            'total_categories': total_categories,
        },
        'tasks_by_status': {
            'pending': pending,
            'in_progress': in_progress,
            'done': done,
            'cancelled': cancelled,
        },
        'tasks_by_priority': {
            'critical': p1,
            'high': p2,
            'medium': p3,
            'low': p4,
            'minimal': p5,
        },
        'overdue': {
            'count': overdue_count,
            'tasks': overdue_list,
        },
        'recent_activity': {
            'tasks_created_last_7_days': recent_tasks,
            'tasks_completed_last_7_days': recent_done,
        },
        'user_productivity': user_stats,
    }

    return jsonify(report), 200

@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
def user_report(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    tasks = db.session.execute(db.select(Task).filter(Task.user_id == user_id)).scalars().all()

    total = len(tasks)
    done = sum(1 for t in tasks if t.status == 'done')
    pending = sum(1 for t in tasks if t.status == 'pending')
    in_progress = sum(1 for t in tasks if t.status == 'in_progress')
    cancelled = sum(1 for t in tasks if t.status == 'cancelled')
    overdue = sum(1 for t in tasks if t.is_overdue())
    high_priority = sum(1 for t in tasks if t.priority <= 2)

    report = {
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
        },
        'statistics': {
            'total_tasks': total,
            'done': done,
            'pending': pending,
            'in_progress': in_progress,
            'cancelled': cancelled,
            'overdue': overdue,
            'high_priority': high_priority,
            'completion_rate': round((done / total) * 100, 2) if total > 0 else 0
        }
    }

    return jsonify(report), 200

@report_bp.route('/categories', methods=['GET'])
def get_categories():
    # Evita o problema de N+1 queries fazendo o join adiantado das tarefas
    categories = db.session.execute(db.select(Category).options(joinedload(Category.tasks))).scalars().unique().all()
    result = []
    for c in categories:
        cat_data = c.to_dict()
        cat_data['task_count'] = len(c.tasks)
        result.append(cat_data)
    return jsonify(result), 200

@report_bp.route('/categories', methods=['POST'])
def create_category():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    name = data.get('name')
    if not name:
        return jsonify({'error': 'Nome é obrigatório'}), 400

    category = Category()
    category.name = name
    category.description = data.get('description', '')
    category.color = data.get('color', '#000000')

    db.session.add(category)
    db.session.commit()
    return jsonify(category.to_dict()), 201

@report_bp.route('/categories/<int:cat_id>', methods=['PUT'])
def update_category(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        return jsonify({'error': 'Categoria não encontrada'}), 404

    data = request.get_json()
    if 'name' in data:
        cat.name = data['name']
    if 'description' in data:
        cat.description = data['description']
    if 'color' in data:
        cat.color = data['color']

    db.session.commit()
    return jsonify(cat.to_dict()), 200

@report_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
def delete_category(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        return jsonify({'error': 'Categoria não encontrada'}), 404

    db.session.delete(cat)
    db.session.commit()
    return jsonify({'message': 'Categoria deletada'}), 200
