from flask import Blueprint, request

from controllers import task_controller
from middlewares.auth import require_auth

task_bp = Blueprint('tasks', __name__)


@task_bp.get('/tasks')
@require_auth()
def get_tasks():
    return task_controller.list_tasks()


@task_bp.get('/tasks/<int:task_id>')
@require_auth()
def get_task(task_id):
    return task_controller.get_task(task_id)


@task_bp.post('/tasks')
@require_auth()
def create_task():
    return task_controller.create_task(request.get_json())


@task_bp.put('/tasks/<int:task_id>')
@require_auth()
def update_task(task_id):
    return task_controller.update_task(task_id, request.get_json)


@task_bp.delete('/tasks/<int:task_id>')
@require_auth()
def delete_task(task_id):
    return task_controller.delete_task(task_id)


@task_bp.get('/tasks/search')
@require_auth()
def search_tasks():
    return task_controller.search_tasks(request.args)


@task_bp.get('/tasks/stats')
@require_auth()
def task_stats():
    return task_controller.task_stats()
