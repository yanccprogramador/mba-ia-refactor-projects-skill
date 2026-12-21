from werkzeug.security import check_password_hash, generate_password_hash

from database import CRUDMixin, db
from models.task import Task
from utils.constants import ROLE_ADMIN, ROLE_USER, STATUS_DONE
from utils.helpers import utcnow


class User(CRUDMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)

    def check_password(self, pwd):
        return check_password_hash(self.password, pwd)

    def is_admin(self):
        return self.role == ROLE_ADMIN

    def delete(self):
        """Remove o usuário e suas tasks na mesma transação."""
        for task in Task.list_by_user(self.id):
            db.session.delete(task)
        super().delete()

    @classmethod
    def find_by_email(cls, email):
        return db.session.scalar(db.select(cls).filter_by(email=email))

    @classmethod
    def list_with_task_stats(cls):
        """Lista (usuário, total de tasks, concluídas) em uma única query."""
        query = (
            db.select(
                cls,
                db.func.count(Task.id),
                db.func.count(db.case((Task.status == STATUS_DONE, 1))),
            )
            .outerjoin(Task, Task.user_id == cls.id)
            .group_by(cls.id)
            .order_by(cls.id)
        )
        return db.session.execute(query).all()
