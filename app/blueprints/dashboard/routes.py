"""
NextTrust - Rotas de Dashboard
"""
from flask import render_template, jsonify
from flask_login import login_required, current_user
from app.blueprints.dashboard import bp
from app.models import (
    Ticket, TicketStatus, TicketPriority, Company, Rating, WorkOrder,
    CompanyRequest, CompanyRequestStatus
)
from app.services.helpers import admin_required, calculate_nps_score, calculate_csat_score
from app.extensions import db
from sqlalchemy import func
from datetime import datetime, timedelta


@bp.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    """Dashboard global do administrador"""
    
    # Métricas gerais
    total_companies = Company.query.filter_by(approved=True).count()
    pending_requests = CompanyRequest.query.filter_by(status=CompanyRequestStatus.PENDENTE).count()
    total_tickets = Ticket.query.count()
    open_tickets = Ticket.query.filter(Ticket.status.in_([
        TicketStatus.ABERTO, TicketStatus.EM_ATENDIMENTO, TicketStatus.PENDENTE
    ])).count()
    
    # Tickets por prioridade
    tickets_por_prioridade = db.session.query(
        Ticket.priority, func.count(Ticket.id)
    ).group_by(Ticket.priority).all()
    
    # Tickets por status
    tickets_por_status = db.session.query(
        Ticket.status, func.count(Ticket.id)
    ).group_by(Ticket.status).all()
    
    # SLA - tickets dentro e fora do prazo
    now = datetime.utcnow()
    tickets_open = Ticket.query.filter(
        Ticket.status.in_([TicketStatus.ABERTO, TicketStatus.EM_ATENDIMENTO, TicketStatus.PENDENTE])
    ).all()
    
    sla_ok = sum(1 for t in tickets_open if t.sla_resolution_at and now <= t.sla_resolution_at)
    sla_breached = len(tickets_open) - sla_ok
    
    # Avaliações
    ratings = Rating.query.all()
    nps = calculate_nps_score(ratings)
    csat = calculate_csat_score(ratings)
    
    # Distribuição de estrelas
    ratings_distribution = db.session.query(
        Rating.stars, func.count(Rating.id)
    ).group_by(Rating.stars).all()
    
    # Ranking de empresas (mais chamados)
    top_companies = db.session.query(
        Company.name, func.count(Ticket.id).label('ticket_count')
    ).join(Ticket).group_by(Company.id).order_by(func.count(Ticket.id).desc()).limit(5).all()
    
    # Tickets nos últimos 30 dias
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    tickets_recentes = Ticket.query.filter(Ticket.created_at >= thirty_days_ago).all()
    
    return render_template('dashboard/admin.html',
                         total_companies=total_companies,
                         pending_requests=pending_requests,
                         total_tickets=total_tickets,
                         open_tickets=open_tickets,
                         tickets_por_prioridade=tickets_por_prioridade,
                         tickets_por_status=tickets_por_status,
                         sla_ok=sla_ok,
                         sla_breached=sla_breached,
                         nps=nps,
                         csat=csat,
                         ratings_distribution=ratings_distribution,
                         top_companies=top_companies,
                         tickets_recentes=tickets_recentes)


@bp.route('/empresa')
@login_required
def empresa_dashboard():
    """Dashboard da empresa (gestor)"""
    
    if current_user.is_admin():
        return redirect(url_for('dashboard.admin_dashboard'))
    
    company = current_user.company
    
    # Tickets da empresa
    total_tickets = Ticket.query.filter_by(company_id=company.id).count()
    open_tickets = Ticket.query.filter_by(company_id=company.id).filter(
        Ticket.status.in_([TicketStatus.ABERTO, TicketStatus.EM_ATENDIMENTO, TicketStatus.PENDENTE])
    ).count()
    
    # Tickets por status
    tickets_por_status = db.session.query(
        Ticket.status, func.count(Ticket.id)
    ).filter_by(company_id=company.id).group_by(Ticket.status).all()
    
    # Tickets por prioridade
    tickets_por_prioridade = db.session.query(
        Ticket.priority, func.count(Ticket.id)
    ).filter_by(company_id=company.id).group_by(Ticket.priority).all()
    
    # Avaliações da empresa
    ratings = db.session.query(Rating).join(Ticket).filter(
        Ticket.company_id == company.id
    ).all()
    
    csat = calculate_csat_score(ratings)
    
    # Tempo médio de resolução
    resolved_tickets = Ticket.query.filter_by(
        company_id=company.id
    ).filter(
        Ticket.resolved_at.isnot(None)
    ).all()
    
    if resolved_tickets:
        total_time = sum((t.resolved_at - t.created_at).total_seconds() for t in resolved_tickets)
        avg_resolution_hours = (total_time / len(resolved_tickets)) / 3600
    else:
        avg_resolution_hours = 0
    
    # Tickets recentes
    tickets_recentes = Ticket.query.filter_by(
        company_id=company.id
    ).order_by(Ticket.created_at.desc()).limit(10).all()
    
    return render_template('dashboard/empresa.html',
                         company=company,
                         total_tickets=total_tickets,
                         open_tickets=open_tickets,
                         tickets_por_status=tickets_por_status,
                         tickets_por_prioridade=tickets_por_prioridade,
                         csat=csat,
                         avg_resolution_hours=round(avg_resolution_hours, 2),
                         tickets_recentes=tickets_recentes,
                         ratings_count=len(ratings))
