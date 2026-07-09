from flask import Flask
from flask_cors import CORS
from database import db
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.report_routes import report_bp
from config import Config
from middlewares.error_handler import init_error_handlers
from datetime import datetime, timezone

app = Flask(__name__)
app.config.from_object(Config)

CORS(app)
db.init_app(app)

# Inicializa o tratamento global de erros
init_error_handlers(app)

app.register_blueprint(task_bp)
app.register_blueprint(user_bp)
app.register_blueprint(report_bp)

@app.route('/health')
def health():
    return {'status': 'ok', 'timestamp': str(datetime.now(timezone.utc))}

@app.route('/')
def index():
    return {'message': 'Task Manager API', 'version': '1.0'}

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    # Inicializa o servidor usando as configurações centralizadas
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=app.config['PORT'])
