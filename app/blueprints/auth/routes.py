"""
NextTrust - Rotas de Autenticação
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from app.blueprints.auth import bp
from app.models import User
from app.extensions import db
from urllib.parse import urlparse


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(email=email).first()
        
        if user is None or not user.check_password(password):
            flash('Email ou senha inválidos.', 'danger')
            return redirect(url_for('auth.login'))
        
        if not user.is_active:
            flash('Sua conta está inativa. Entre em contato com o suporte.', 'warning')
            return redirect(url_for('auth.login'))
        
        login_user(user, remember=remember)
        
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            if user.is_admin():
                next_page = url_for('dashboard.admin_dashboard')
            elif user.is_tecnico():
                next_page = url_for('tecnicos.minhas_os')
            else:
                next_page = url_for('chamados.listar')
        
        flash(f'Bem-vindo(a), {user.name}!', 'success')
        return redirect(next_page)
    
    return render_template('auth/login.html')


@bp.route('/logout')
def logout():
    """Logout do usuário"""
    logout_user()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('index'))


@bp.route('/register', methods=['GET', 'POST'])
def register():
    """Registro de novo usuário (desabilitado - usar solicitação de empresa)"""
    flash('Para criar uma conta, solicite o cadastro de sua empresa primeiro.', 'info')
    return redirect(url_for('empresa.solicitar_cadastro'))
