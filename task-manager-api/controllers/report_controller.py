from datetime import timedelta

from middlewares.error_handler import ApiError
from models.category import Category
from models.task import Task
from models.user import User
from utils import constants
from utils.helpers import calculate_percentage, utcnow


def summary_report():
    now = utcnow()
    since = now - timedelta(days=constants.RECENT_ACTIVITY_DAYS)
    by_status = Task.count_grouped_by('status')
    by_priority = Task.count_grouped_by('priority')

    overdue = [
        {
            'id': task.id,
            'title': task.title,
            'due_date': str(task.due_date),
            'days_overdue': (now - task.due_date).days,
        }
        for task in Task.list_all()
        if task.is_overdue(now)
    ]

    productivity = [
        {
            'user_id': user.id,
            'user_name': user.name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': calculate_percentage(completed, total),
        }
        for user, total, completed in User.list_with_task_stats()
    ]

    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': Task.count(),
            'total_users': User.count(),
            'total_categories': Category.count(),
        },
        'tasks_by_status': {status: by_status.get(status, 0) for status in constants.VALID_STATUSES},
        'tasks_by_priority': {
            label: by_priority.get(priority, 0)
            for priority, label in constants.PRIORITY_LABELS.items()
        },
        'overdue': {'count': len(overdue), 'tasks': overdue},
        'recent_activity': {
            'tasks_created_last_7_days': Task.count_created_since(since),
            'tasks_completed_last_7_days': Task.count_completed_since(since),
        },
        'user_productivity': productivity,
    }, 200


def user_report(user_id):
    user = User.find_by_id(user_id)
    if not user:
        raise ApiError('Usuário não encontrado', 404)

    tasks = Task.list_by_user(user_id)
    now = utcnow()
    statistics = {
        status: sum(task.status == status for task in tasks)
        for status in constants.VALID_STATUSES
    }
    statistics['total_tasks'] = len(tasks)
    statistics['overdue'] = sum(task.is_overdue(now) for task in tasks)
    statistics['high_priority'] = sum(
        task.priority <= constants.HIGH_PRIORITY_THRESHOLD for task in tasks
    )
    statistics['completion_rate'] = calculate_percentage(
        statistics[constants.STATUS_DONE], len(tasks)
    )

    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': statistics,
    }, 200
