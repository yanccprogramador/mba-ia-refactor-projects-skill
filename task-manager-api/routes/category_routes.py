from flask import Blueprint, request

from controllers import category_controller
from middlewares.auth import require_auth

category_bp = Blueprint('categories', __name__)


@category_bp.get('/categories')
@require_auth()
def get_categories():
    return category_controller.list_categories()


@category_bp.post('/categories')
@require_auth(admin=True)
def create_category():
    return category_controller.create_category(request.get_json())


@category_bp.put('/categories/<int:cat_id>')
@require_auth(admin=True)
def update_category(cat_id):
    return category_controller.update_category(cat_id, request.get_json)


@category_bp.delete('/categories/<int:cat_id>')
@require_auth(admin=True)
def delete_category(cat_id):
    return category_controller.delete_category(cat_id)
