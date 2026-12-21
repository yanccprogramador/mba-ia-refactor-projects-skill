from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class CRUDMixin:
    """Persistência comum aos models."""

    @classmethod
    def find_by_id(cls, entity_id):
        return db.session.get(cls, entity_id)

    @classmethod
    def count(cls):
        return db.session.scalar(db.select(db.func.count(cls.id)))

    def save(self):
        db.session.add(self)
        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()
