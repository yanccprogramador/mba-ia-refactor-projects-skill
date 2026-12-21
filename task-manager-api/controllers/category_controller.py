from middlewares.error_handler import ApiError
from models.category import Category
from utils import validators
from utils.constants import DEFAULT_COLOR


def _find_category(category_id):
    category = Category.find_by_id(category_id)
    if not category:
        raise ApiError('Categoria não encontrada', 404)
    return category


def _parse_fields(data):
    fields = {}
    if 'name' in data:
        fields['name'] = validators.require_string(data['name'], 'Nome inválido')
    if 'description' in data:
        fields['description'] = validators.optional_string(data['description'], 'Descrição inválida')
    if 'color' in data:
        fields['color'] = validators.validate_color(data['color'])
    return fields


def list_categories():
    return [
        {**category.to_dict(), 'task_count': total}
        for category, total in Category.list_with_task_count()
    ], 200


def create_category(body):
    data = validators.require_body(body)
    if not data.get('name'):
        raise ApiError('Nome é obrigatório')
    category = Category(**{'description': '', 'color': DEFAULT_COLOR, **_parse_fields(data)})
    category.save()
    return category.to_dict(), 201


def update_category(category_id, load_body):
    category = _find_category(category_id)
    data = load_body()
    if not isinstance(data, dict):
        raise ApiError('Dados inválidos')
    for field, value in _parse_fields(data).items():
        setattr(category, field, value)
    category.save()
    return category.to_dict(), 200


def delete_category(category_id):
    _find_category(category_id).delete()
    return {'message': 'Categoria deletada'}, 200
