import re
from datetime import datetime

from middlewares.error_handler import ApiError
from utils.constants import DATE_FORMAT, MAX_PRIORITY, MIN_PRIORITY, VALID_STATUSES

EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')
COLOR_PATTERN = re.compile(r'^#[0-9a-fA-F]{6}$')


def require_body(data):
    if not data or not isinstance(data, dict):
        raise ApiError('Dados inválidos')
    return data


def require_string(value, message):
    if not isinstance(value, str) or not value.strip():
        raise ApiError(message)
    return value


def optional_string(value, message):
    if value is not None and not isinstance(value, str):
        raise ApiError(message)
    return value


def validate_email(value):
    if not isinstance(value, str) or not EMAIL_PATTERN.match(value):
        raise ApiError('Email inválido')
    return value


def validate_color(value):
    if not isinstance(value, str) or not COLOR_PATTERN.match(value):
        raise ApiError('Cor inválida. Use #RRGGBB')
    return value


def validate_status(value):
    if value not in VALID_STATUSES:
        raise ApiError('Status inválido')
    return value


def validate_priority(value):
    if type(value) is not int:
        raise ApiError('Prioridade inválida')
    if not MIN_PRIORITY <= value <= MAX_PRIORITY:
        raise ApiError(f'Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}')
    return value


def parse_id(value, message):
    """Aceita inteiro ou string numérica; valores vazios viram None."""
    if not value:
        return None
    if type(value) is int:
        return value
    if isinstance(value, str) and value.isdecimal():
        return int(value)
    raise ApiError(message)


def parse_int_param(value, message):
    try:
        return int(value)
    except ValueError:
        raise ApiError(message)


def parse_due_date(value, message):
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (TypeError, ValueError):
        raise ApiError(message)


def parse_tags(value):
    if not value:
        return None
    if isinstance(value, str):
        return value
    if isinstance(value, list) and all(isinstance(tag, str) for tag in value):
        return ','.join(value)
    raise ApiError('Tags inválidas')
