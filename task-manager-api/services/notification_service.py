import logging
import smtplib

from utils.helpers import utcnow

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, config, smtp_factory=smtplib.SMTP):
        self.notifications = []
        self.email_host = config['EMAIL_HOST']
        self.email_port = config['EMAIL_PORT']
        self.email_user = config['EMAIL_USER']
        self.email_password = config['EMAIL_PASSWORD']
        self.smtp_factory = smtp_factory

    def send_email(self, to, subject, body):
        if not (self.email_host and self.email_user and self.email_password):
            logger.warning('SMTP não configurado; e-mail não enviado')
            return False
        try:
            with self.smtp_factory(self.email_host, self.email_port) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                message = f"Subject: {subject}\n\n{body}"
                server.sendmail(self.email_user, to, message.encode('utf-8'))
            return True
        except (smtplib.SMTPException, OSError):
            logger.exception('Erro ao enviar e-mail')
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\nPrioridade: {task.priority}\nStatus: {task.status}"
        self.send_email(user.email, subject, body)
        self.notifications.append({
            'type': 'task_assigned',
            'user_id': user.id,
            'task_id': task.id,
            'timestamp': utcnow(),
        })

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        return [item for item in self.notifications if item['user_id'] == user_id]
