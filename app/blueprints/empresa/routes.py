"""
NextTrust - Rotas de Empresa
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.blueprints.empresa import bp
from app.models import CompanyRequest, CompanyRequestStatus, Company, User, UserRole
from app.extensions import db
from app.services.helpers import validate_cnpj, gestor_or_admin_required
from datetime import datetime


@bp.route('/solicitar-cadastro', methods=['GET', 'POST'])
def solicitar_cadastro():
    """Formulário público de solicitação de cadastro"""
    if request.method == 'POST':
        company_name = request.form.get('company_name')
        cnpj = request.form.get('cnpj')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        contact_name = request.form.get('contact_name')
        
        # Validar CNPJ
        if not validate_cnpj(cnpj):
            flash('CNPJ inválido.', 'danger')
            return redirect(url_for('empresa.solicitar_cadastro'))
        
        # Verificar se CNPJ já está cadastrado
        if CompanyRequest.query.filter_by(cnpj=cnpj).first():
            flash('Já existe uma solicitação com este CNPJ.', 'warning')
            return redirect(url_for('empresa.solicitar_cadastro'))
        
        if Company.query.filter_by(cnpj=cnpj).first():
            flash('Esta empresa já está cadastrada.', 'warning')
            return redirect(url_for('empresa.solicitar_cadastro'))
        
        # Criar solicitação
        solicitacao = CompanyRequest(
            company_name=company_name,
            cnpj=cnpj,
            email=email,
            phone=phone,
            address=address,
            contact_name=contact_name,
            status=CompanyRequestStatus.PENDENTE
        )
        db.session.add(solicitacao)
        db.session.commit()
        
        flash('Solicitação enviada com sucesso! Aguarde aprovação do administrador.', 'success')
        return redirect(url_for('index'))
    
    return render_template('empresa/solicitar_cadastro.html')


@bp.route('/perfil')
@login_required
@gestor_or_admin_required
def perfil():
    """Visualizar perfil da empresa"""
    if current_user.is_admin():
        flash('Admins não possuem empresa vinculada.', 'info')
        return redirect(url_for('dashboard.admin_dashboard'))
    
    company = current_user.company
    usuarios = User.query.filter_by(company_id=company.id).all()
    
    return render_template('empresa/perfil.html', company=company, usuarios=usuarios)


@bp.route('/usuarios/novo', methods=['GET', 'POST'])
@login_required
@gestor_or_admin_required
def novo_usuario():
    """Gestor cria novo usuário para sua empresa"""
    if current_user.is_admin():
        flash('Admins não podem criar usuários de empresa por esta rota.', 'warning')
        return redirect(url_for('admin.listar_empresas'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        role = request.form.get('role')
        password = request.form.get('password')
        
        # Verificar se email já existe
        if User.query.filter_by(email=email).first():
            flash('Este email já está cadastrado.', 'danger')
            return redirect(url_for('empresa.novo_usuario'))
        
        # Verificar permissões de role
        if role not in ['GESTOR', 'ATENDENTE', 'LEITOR']:
            flash('Perfil inválido.', 'danger')
            return redirect(url_for('empresa.novo_usuario'))
        
        # Criar usuário
        user = User(
            name=name,
            email=email,
            role=UserRole[role],
            company_id=current_user.company_id,
            is_active=True
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash(f'Usuário {name} criado com sucesso!', 'success')
        return redirect(url_for('empresa.perfil'))
    
    return render_template('empresa/usuario_form.html')
