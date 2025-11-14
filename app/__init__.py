"""
NextTrust - Inicialização da aplicação Flask
"""
from flask import Flask
from app.config import config
from app.extensions import db, login_manager, migrate, mail, csrf
import os


def create_app(config_name=None):
    """Factory para criar a aplicação Flask"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Inicializar extensões
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    csrf.init_app(app)
    
    # Configurar login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'
    login_manager.login_message_category = 'warning'
    
    # Registrar blueprints
    from app.blueprints.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.blueprints.admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    from app.blueprints.empresa import bp as empresa_bp
    app.register_blueprint(empresa_bp, url_prefix='/empresa')
    
    from app.blueprints.chamados import bp as chamados_bp
    app.register_blueprint(chamados_bp, url_prefix='/chamados')
    
    from app.blueprints.tecnicos import bp as tecnicos_bp
    app.register_blueprint(tecnicos_bp, url_prefix='/tecnicos')
    
    from app.blueprints.dashboard import bp as dashboard_bp
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    
    from app.blueprints.api import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')
    
    # Rota principal
    from flask import render_template, redirect, url_for
    from flask_login import current_user
    
    @app.route('/')
    def index():
        """Página inicial - redireciona conforme perfil do usuário"""
        if current_user.is_authenticated:
            if current_user.role == 'ADMIN':
                return redirect(url_for('dashboard.admin_dashboard'))
            elif current_user.role == 'TECNICO':
                return redirect(url_for('tecnicos.minhas_os'))
            else:
                return redirect(url_for('chamados.listar'))
        return render_template('index.html')
    
    # Contexto global para templates
    @app.context_processor
    def inject_globals():
        return {
            'app_name': app.config.get('APP_NAME', 'NextTrust'),
        }
    
    return app
