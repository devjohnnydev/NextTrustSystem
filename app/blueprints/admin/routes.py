"""
NextTrust - Rotas de Administração
"""
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required
from app.blueprints.admin import bp
from app.models import (
    CompanyRequest, CompanyRequestStatus, Company, User, UserRole,
    Technician, Category, SLA, TicketPriority
)
from app.extensions import db
from app.services.helpers import admin_required
from app.services.notification_service import send_company_approved_email
from datetime import datetime


@bp.route('/solicitacoes')
@login_required
@admin_required
def listar_solicitacoes():
    """Lista solicitações de cadastro de empresas"""
    status_filter = request.args.get('status', 'PENDENTE')
    
    query = CompanyRequest.query
    if status_filter != 'TODAS':
        query = query.filter_by(status=CompanyRequestStatus[status_filter])
    
    solicitacoes = query.order_by(CompanyRequest.created_at.desc()).all()
    
    return render_template('admin/solicitacoes.html', 
                         solicitacoes=solicitacoes,
                         status_filter=status_filter)


@bp.route('/solicitacoes/<int:id>/aprovar', methods=['POST'])
@login_required
@admin_required
def aprovar_solicitacao(id):
    """Aprova solicitação de empresa"""
    solicitacao = CompanyRequest.query.get_or_404(id)
    
    if solicitacao.status != CompanyRequestStatus.PENDENTE:
        flash('Esta solicitação já foi processada.', 'warning')
        return redirect(url_for('admin.listar_solicitacoes'))
    
    # Criar empresa
    company = Company(
        name=solicitacao.company_name,
        cnpj=solicitacao.cnpj,
        email=solicitacao.email,
        phone=solicitacao.phone,
        address=solicitacao.address,
        approved=True,
        approved_at=datetime.utcnow()
    )
    db.session.add(company)
    
    # Criar usuário gestor
    gestor = User(
        name=solicitacao.contact_name,
        email=solicitacao.email,
        role=UserRole.GESTOR,
        company_id=company.id,
        is_active=True
    )
    gestor.set_password('senha123')  # Senha temporária
    db.session.add(gestor)
    
    # Atualizar solicitação
    solicitacao.status = CompanyRequestStatus.APROVADA
    solicitacao.decided_at = datetime.utcnow()
    solicitacao.decided_by = current_user.id
    
    db.session.commit()
    
    # Enviar email
    send_company_approved_email(company, gestor)
    
    flash(f'Empresa {company.name} aprovada com sucesso! Email enviado para {gestor.email}', 'success')
    return redirect(url_for('admin.listar_solicitacoes'))


@bp.route('/solicitacoes/<int:id>/reprovar', methods=['POST'])
@login_required
@admin_required
def reprovar_solicitacao(id):
    """Reprova solicitação de empresa"""
    solicitacao = CompanyRequest.query.get_or_404(id)
    
    if solicitacao.status != CompanyRequestStatus.PENDENTE:
        flash('Esta solicitação já foi processada.', 'warning')
        return redirect(url_for('admin.listar_solicitacoes'))
    
    solicitacao.status = CompanyRequestStatus.REPROVADA
    solicitacao.decided_at = datetime.utcnow()
    solicitacao.decided_by = current_user.id
    solicitacao.notes = request.form.get('notes', '')
    
    db.session.commit()
    
    flash(f'Solicitação de {solicitacao.company_name} reprovada.', 'info')
    return redirect(url_for('admin.listar_solicitacoes'))


@bp.route('/empresas')
@login_required
@admin_required
def listar_empresas():
    """Lista empresas aprovadas"""
    empresas = Company.query.filter_by(approved=True).order_by(Company.name).all()
    return render_template('admin/empresas.html', empresas=empresas)


@bp.route('/tecnicos')
@login_required
@admin_required
def listar_tecnicos():
    """Lista técnicos cadastrados"""
    tecnicos = Technician.query.filter_by(active=True).all()
    return render_template('admin/tecnicos.html', tecnicos=tecnicos)


@bp.route('/tecnicos/novo', methods=['GET', 'POST'])
@login_required
@admin_required
def novo_tecnico():
    """Cadastra novo técnico"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        skills = request.form.get('skills', '').split(',')
        
        # Verificar se email já existe
        if User.query.filter_by(email=email).first():
            flash('Este email já está cadastrado.', 'danger')
            return redirect(url_for('admin.novo_tecnico'))
        
        # Criar usuário técnico
        user = User(
            name=name,
            email=email,
            role=UserRole.TECNICO,
            is_active=True
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
        
        # Criar perfil de técnico
        technician = Technician(
            user_id=user.id,
            skills=[s.strip() for s in skills if s.strip()],
            active=True
        )
        db.session.add(technician)
        db.session.commit()
        
        flash(f'Técnico {name} cadastrado com sucesso!', 'success')
        return redirect(url_for('admin.listar_tecnicos'))
    
    return render_template('admin/tecnico_form.html')


@bp.route('/categorias')
@login_required
@admin_required
def listar_categorias():
    """Lista categorias"""
    categorias = Category.query.filter_by(active=True).all()
    return render_template('admin/categorias.html', categorias=categorias)


@bp.route('/categorias/nova', methods=['POST'])
@login_required
@admin_required
def nova_categoria():
    """Cria nova categoria"""
    name = request.form.get('name')
    description = request.form.get('description')
    
    if Category.query.filter_by(name=name).first():
        flash('Já existe uma categoria com este nome.', 'danger')
        return redirect(url_for('admin.listar_categorias'))
    
    category = Category(name=name, description=description, active=True)
    db.session.add(category)
    db.session.commit()
    
    flash(f'Categoria {name} criada com sucesso!', 'success')
    return redirect(url_for('admin.listar_categorias'))


@bp.route('/slas')
@login_required
@admin_required
def listar_slas():
    """Lista SLAs configurados"""
    slas = SLA.query.all()
    categorias = Category.query.filter_by(active=True).all()
    return render_template('admin/slas.html', slas=slas, categorias=categorias)


@bp.route('/slas/novo', methods=['POST'])
@login_required
@admin_required
def novo_sla():
    """Cria novo SLA"""
    category_id = request.form.get('category_id')
    priority = request.form.get('priority')
    response_hours = int(request.form.get('response_hours'))
    resolution_hours = int(request.form.get('resolution_hours'))
    
    # Verificar se já existe SLA para esta combinação
    existing = SLA.query.filter_by(
        category_id=category_id if category_id else None,
        priority=priority
    ).first()
    
    if existing:
        flash('Já existe um SLA para esta combinação de categoria e prioridade.', 'danger')
        return redirect(url_for('admin.listar_slas'))
    
    sla = SLA(
        category_id=category_id if category_id else None,
        priority=priority,
        response_hours=response_hours,
        resolution_hours=resolution_hours
    )
    db.session.add(sla)
    db.session.commit()
    
    flash('SLA configurado com sucesso!', 'success')
    return redirect(url_for('admin.listar_slas'))
