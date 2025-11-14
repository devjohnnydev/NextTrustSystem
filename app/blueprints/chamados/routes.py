"""
NextTrust - Rotas de Chamados
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.blueprints.chamados import bp
from app.models import Ticket, TicketStatus, TicketPriority, TicketUpdate, Category, Rating
from app.extensions import db
from app.services.sla_service import update_ticket_sla
from app.services.notification_service import send_ticket_created_email, send_rating_request_email
from datetime import datetime


@bp.route('/')
@login_required
def listar():
    """Lista chamados (filtrados por empresa se não for admin)"""
    status_filter = request.args.get('status')
    priority_filter = request.args.get('priority')
    
    query = Ticket.query
    
    # Multi-tenant: filtrar por empresa (exceto admin)
    if not current_user.is_admin():
        query = query.filter_by(company_id=current_user.company_id)
    
    # Filtros
    if status_filter:
        query = query.filter_by(status=TicketStatus[status_filter])
    if priority_filter:
        query = query.filter_by(priority=TicketPriority[priority_filter])
    
    tickets = query.order_by(Ticket.created_at.desc()).all()
    
    return render_template('chamados/listar.html', 
                         tickets=tickets,
                         status_filter=status_filter,
                         priority_filter=priority_filter)


@bp.route('/novo', methods=['GET', 'POST'])
@login_required
def novo():
    """Abre novo chamado"""
    if not current_user.can_open_ticket():
        flash('Você não tem permissão para abrir chamados.', 'danger')
        return redirect(url_for('chamados.listar'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category_id = request.form.get('category_id')
        priority = request.form.get('priority')
        location = request.form.get('location')
        contact_phone = request.form.get('contact_phone')
        
        # Criar ticket
        ticket = Ticket(
            company_id=current_user.company_id,
            created_by=current_user.id,
            title=title,
            description=description,
            category_id=category_id,
            priority=TicketPriority[priority],
            location=location,
            contact_phone=contact_phone,
            status=TicketStatus.ABERTO
        )
        
        db.session.add(ticket)
        db.session.flush()
        
        # Calcular e atribuir SLA
        update_ticket_sla(ticket)
        
        db.session.commit()
        
        # Enviar email
        send_ticket_created_email(ticket)
        
        flash(f'Chamado #{ticket.id} criado com sucesso!', 'success')
        return redirect(url_for('chamados.visualizar', id=ticket.id))
    
    categorias = Category.query.filter_by(active=True).all()
    return render_template('chamados/form.html', categorias=categorias)


@bp.route('/<int:id>')
@login_required
def visualizar(id):
    """Visualiza detalhes do chamado"""
    ticket = Ticket.query.get_or_404(id)
    
    # Multi-tenant: verificar acesso
    if not current_user.is_admin() and ticket.company_id != current_user.company_id:
        flash('Você não tem permissão para visualizar este chamado.', 'danger')
        return redirect(url_for('chamados.listar'))
    
    updates = ticket.updates.all()
    
    return render_template('chamados/visualizar.html', 
                         ticket=ticket, 
                         updates=updates)


@bp.route('/<int:id>/atualizar', methods=['POST'])
@login_required
def atualizar(id):
    """Adiciona atualização/comentário ao chamado"""
    ticket = Ticket.query.get_or_404(id)
    
    # Multi-tenant: verificar acesso
    if not current_user.is_admin() and ticket.company_id != current_user.company_id:
        flash('Você não tem permissão para atualizar este chamado.', 'danger')
        return redirect(url_for('chamados.listar'))
    
    message = request.form.get('message')
    new_status = request.form.get('new_status')
    
    # Criar update
    update = TicketUpdate(
        ticket_id=ticket.id,
        author_id=current_user.id,
        message=message,
        new_status=TicketStatus[new_status] if new_status else None
    )
    
    db.session.add(update)
    
    # Atualizar status do ticket se mudou
    if new_status:
        ticket.status = TicketStatus[new_status]
        ticket.updated_at = datetime.utcnow()
        
        # Registrar primeira resposta
        if ticket.first_response_at is None and new_status != 'ABERTO':
            ticket.first_response_at = datetime.utcnow()
        
        # Registrar resolução
        if new_status in ['RESOLVIDO', 'ENCERRADO'] and ticket.resolved_at is None:
            ticket.resolved_at = datetime.utcnow()
        
        # Se encerrado, solicitar avaliação
        if new_status == 'ENCERRADO' and ticket.closed_at is None:
            ticket.closed_at = datetime.utcnow()
            if not ticket.rating:
                send_rating_request_email(ticket)
    
    db.session.commit()
    
    flash('Chamado atualizado com sucesso!', 'success')
    return redirect(url_for('chamados.visualizar', id=id))


@bp.route('/<int:id>/avaliar', methods=['GET', 'POST'])
@login_required
def avaliar(id):
    """Avalia chamado encerrado"""
    ticket = Ticket.query.get_or_404(id)
    
    # Verificar acesso
    if not current_user.is_admin() and ticket.company_id != current_user.company_id:
        flash('Você não tem permissão para avaliar este chamado.', 'danger')
        return redirect(url_for('chamados.listar'))
    
    # Verificar se já foi avaliado
    if ticket.rating:
        flash('Este chamado já foi avaliado.', 'info')
        return redirect(url_for('chamados.visualizar', id=id))
    
    # Verificar se está encerrado
    if ticket.status != TicketStatus.ENCERRADO:
        flash('Só é possível avaliar chamados encerrados.', 'warning')
        return redirect(url_for('chamados.visualizar', id=id))
    
    if request.method == 'POST':
        stars = int(request.form.get('stars'))
        comment = request.form.get('comment', '')
        
        rating = Rating(
            ticket_id=ticket.id,
            stars=stars,
            comment=comment,
            created_by=current_user.id
        )
        db.session.add(rating)
        db.session.commit()
        
        flash('Avaliação registrada com sucesso! Obrigado pelo feedback.', 'success')
        return redirect(url_for('chamados.visualizar', id=id))
    
    return render_template('chamados/avaliar.html', ticket=ticket)
