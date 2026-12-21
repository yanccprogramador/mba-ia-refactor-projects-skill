import logging

from middlewares.error_handler import ApiError
from models.task import Task
from models.user import User
from services.token_service import issue_token
from utils import constants, validators

logger = logging.getLogger(__name__)

_TASK_SUMMARY_FIELDS = ('id', 'title', 'description', 'status', 'priority', 'created_at', 'due_date')


def _find_user(user_id):
    user = User.find_by_id(user_id)
    if not user:
        raise ApiError('Usuário não encontrado', 404)
    return user


def _ensure_email_available(email, user_id=None):
    existing = User.find_by_email(email)
    if existing and existing.id != user_id:
        raise ApiError('Email já cadastrado', 409)


def _validate_password(password, message):
    if not isinstance(password, str) or len(password) < constants.MIN_PASSWORD_LENGTH:
        raise ApiError(message)
    return password


def _validate_role(role):
    if role not in constants.VALID_ROLES:
        raise ApiError('Role inválido')
    return role


def list_users():
    return [
        {**user.to_dict(), 'task_count': total}
        for user, total, _ in User.list_with_task_stats()
    ], 200


def get_user(user_id):
    data = _find_user(user_id).to_dict()
    data['tasks'] = [task.to_dict() for task in Task.list_by_user(user_id)]
    return data, 200


def create_user(body, can_manage_roles):
    data = validators.require_body(body)
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', constants.ROLE_USER)

    if not name:
        raise ApiError('Nome é obrigatório')
    if not email:
        raise ApiError('Email é obrigatório')
    if not password:
        raise ApiError('Senha é obrigatória')

    validators.require_string(name, 'Nome inválido')
    validators.validate_email(email)
    _validate_password(password, f'Senha deve ter no mínimo {constants.MIN_PASSWORD_LENGTH} caracteres')
    _ensure_email_available(email)
    _validate_role(role)
    if role != constants.ROLE_USER and not can_manage_roles:
        raise ApiError('Acesso negado', 403)

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    user.save()
    logger.info('Usuário criado: %s', user.id)
    return user.to_dict(), 201


def update_user(user_id, load_body, can_manage_roles):
    user = _find_user(user_id)
    data = validators.require_body(load_body())

    changes = {}
    password = None
    if 'name' in data:
        changes['name'] = validators.require_string(data['name'], 'Nome inválido')
    if 'email' in data:
        changes['email'] = validators.validate_email(data['email'])
        _ensure_email_available(changes['email'], user_id)
    if 'password' in data:
        password = _validate_password(data['password'], 'Senha muito curta')
    if 'role' in data:
        changes['role'] = _validate_role(data['role'])
    if 'active' in data:
        if not isinstance(data['active'], bool):
            raise ApiError('Campo active inválido')
        changes['active'] = data['active']

    changes_privileges = any(
        field in changes and changes[field] != getattr(user, field) for field in ('role', 'active')
    )
    if changes_privileges and not can_manage_roles:
        raise ApiError('Acesso negado', 403)

    for field, value in changes.items():
        setattr(user, field, value)
    if password:
        user.set_password(password)
    user.save()
    return user.to_dict(), 200


def delete_user(user_id):
    _find_user(user_id).delete()
    logger.info('Usuário deletado: %s', user_id)
    return {'message': 'Usuário deletado com sucesso'}, 200


def get_user_tasks(user_id):
    _find_user(user_id)
    result = []
    for task in Task.list_by_user(user_id):
        data = task.to_dict()
        summary = {field: data[field] for field in _TASK_SUMMARY_FIELDS}
        summary['overdue'] = task.is_overdue()
        result.append(summary)
    return result, 200


def login(body):
    data = validators.require_body(body)
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        raise ApiError('Email e senha são obrigatórios')

    user = None
    if isinstance(email, str) and isinstance(password, str):
        user = User.find_by_email(email)
    if not user or not user.check_password(password):
        raise ApiError('Credenciais inválidas', 401)
    if not user.active:
        raise ApiError('Usuário inativo', 403)

    return {
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': issue_token(user.id),
    }, 200
