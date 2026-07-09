from database import db
from datetime import datetime, timezone

class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default='pending')
    priority = db.Column(db.Integer, default=3)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    
    # Use timezone-aware lambda defaults
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'tags': self.tags.split(',') if self.tags else []
        }

    def validate_status(self, new_status):
        valid = ['pending', 'in_progress', 'done', 'cancelled']
        return new_status in valid

    def validate_priority(self, p):
        return 1 <= p <= 5

    def is_overdue(self):
        if self.due_date:
            # Compara a data limite (due_date) com a data atual ciente de fuso horário
            # Nota: O banco armazena datas ingênuas, então removemos fuso horário ou mantemos ambos sem fuso para comparação direta.
            # Como due_date é armazenada ingênua (sem timezone), comparamos com datetime.now() que também é ingênua,
            # ou datetime.now(timezone.utc) e removemos tzinfo. Para evitar problemas de fuso, comparamos em utc:
            now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
            due_naive = self.due_date.replace(tzinfo=None)
            if due_naive < now_utc:
                return self.status not in ['done', 'cancelled']
        return False
