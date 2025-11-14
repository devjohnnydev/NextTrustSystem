"""
NextTrust - Extensões Flask
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_mail import Mail
from flask_wtf.csrf import CSRFProtect

# Inicializar extensões (sem app ainda)
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
mail = Mail()
csrf = CSRFProtect()


@login_manager.user_loader
def load_user(user_id):
    """Carregar usuário pelo ID para Flask-Login"""
    from app.models.user import User
    return User.query.get(int(user_id))
