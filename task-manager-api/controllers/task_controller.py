import logging

from middlewares.error_handler import ApiError
from models.category import Category
from models.task import Task
from models.user import User
from utils import constants, validators
from utils.helpers import calculate_percentage, utcnow

logger = logging.getLogger(__name__)


def _find_task(task_id):
    task = Task.find_by_id(task_id)
    if not task:
        raise ApiError('Task não encontrada', 404)
    return task


def _resolve_user_id(value):
    user_id = validators.parse_id(value, 'Usuário inválido')
    if user_id and not User.find_by_id(user_id):
        raise ApiError('Usuário não encontrado', 404)
    return user_id


def _resolve_category_id(value):
    category_id = validators.parse_id(value, 'Categoria inválida')
    if category_id and not Category.find_by_id(category_id):
        raise ApiError('Categoria não encontrada', 404)
    return category_id


def _validate_title(title):
    validators.require_string(title, 'Título inválido')
    if len(title) < constants.MIN_TITLE_LENGTH:
        raise ApiError('Título muito curto')
    if len(title) > constants.MAX_TITLE_LENGTH:
        raise ApiError('Título muito longo')
    return title


def list_tasks():
    result = []
    for task in Task.list_with_relations():
        data = task.to_dict()
        data['overdue'] = task.is_overdue()
        data['user_name'] = task.user.name if task.user else None
        data['category_name'] = task.category.name if task.category else None
        result.append(data)
    return result, 200


def get_task(task_id):
    task = _find_task(task_id)
    return {**task.to_dict(), 'overdue': task.is_overdue()}, 200


def create_task(body):
    data = validators.require_body(body)
    title = data.get('title')
    if not title:
        raise ApiError('Título é obrigatório')

    due_date = data.get('due_date')
    task = Task(
        title=_validate_title(title),
        description=validators.optional_string(data.get('description', ''), 'Descrição inválida'),
        status=validators.validate_status(data.get('status', constants.STATUS_PENDING)),
        priority=validators.validate_priority(data.get('priority', constants.DEFAULT_PRIORITY)),
    )
    task.user_id = _resolve_user_id(data.get('user_id'))
    task.category_id = _resolve_category_id(data.get('category_id'))
    if due_date:
        task.due_date = validators.parse_due_date(due_date, 'Formato de data inválido. Use YYYY-MM-DD')
    task.tags = validators.parse_tags(data.get('tags'))

    task.save()
    logger.info('Task criada: %s', task.id)
    return task.to_dict(), 201


def _parse_changes(data):
    """Valida todos os campos antes de alterar a entidade."""
    changes = {}
    if 'title' in data:
        changes['title'] = _validate_title(data['title'])
    if 'description' in data:
        changes['description'] = validators.optional_string(data['description'], 'Descrição inválida')
    if 'status' in data:
        changes['status'] = validators.validate_status(data['status'])
    if 'priority' in data:
        changes['priority'] = validators.validate_priority(data['priority'])
    if 'user_id' in data:
        changes['user_id'] = _resolve_user_id(data['user_id'])
    if 'category_id' in data:
        changes['category_id'] = _resolve_category_id(data['category_id'])
    if 'due_date' in data:
        due_date = data['due_date']
        changes['due_date'] = (
            validators.parse_due_date(due_date, 'Formato de data inválido') if due_date else None
        )
    if 'tags' in data:
        changes['tags'] = validators.parse_tags(data['tags'])
    return changes


def update_task(task_id, load_body):
    task = _find_task(task_id)
    changes = _parse_changes(validators.require_body(load_body()))
    for field, value in changes.items():
        setattr(task, field, value)
    task.updated_at = utcnow()
    task.save()
    logger.info('Task atualizada: %s', task.id)
    return task.to_dict(), 200


def delete_task(task_id):
    _find_task(task_id).delete()
    logger.info('Task deletada: %s', task_id)
    return {'message': 'Task deletada com sucesso'}, 200


def search_tasks(params):
    priority = params.get('priority')
    user_id = params.get('user_id')
    tasks = Task.search(
        text=params.get('q'),
        status=params.get('status'),
        priority=validators.parse_int_param(priority, 'Prioridade inválida') if priority else None,
        user_id=validators.parse_int_param(user_id, 'Usuário inválido') if user_id else None,
    )
    return [task.to_dict() for task in tasks], 200


def task_stats():
    by_status = Task.count_grouped_by('status')
    total = sum(by_status.values())
    now = utcnow()
    stats = {status: by_status.get(status, 0) for status in constants.VALID_STATUSES}
    stats['total'] = total
    stats['overdue'] = sum(task.is_overdue(now) for task in Task.list_all())
    stats['completion_rate'] = calculate_percentage(stats[constants.STATUS_DONE], total)
    return stats, 200
