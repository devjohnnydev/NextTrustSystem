"""
NextTrust - Serviço de cálculo de SLA
"""
from datetime import datetime, timedelta
from app.models import SLA, Ticket, TicketPriority
from app.extensions import db
import pytz


def get_timezone():
    """Retorna timezone configurado"""
    return pytz.timezone('America/Sao_Paulo')


def calculate_sla_deadlines(ticket):
    """
    Calcula deadlines de SLA para um ticket
    Retorna (sla_response_at, sla_resolution_at)
    """
    # Buscar SLA baseado na categoria e prioridade
    sla = SLA.query.filter_by(
        category_id=ticket.category_id,
        priority=ticket.priority.value
    ).first()
    
    # Se não encontrar SLA específico, usar padrão baseado apenas na prioridade
    if not sla:
        sla = SLA.query.filter_by(
            category_id=None,
            priority=ticket.priority.value
        ).first()
    
    # Se ainda não encontrar, usar valores padrão hardcoded
    if not sla:
        default_slas = {
            TicketPriority.URGENTE.value: (1, 8),
            TicketPriority.MEDIA.value: (4, 24),
            TicketPriority.BAIXA.value: (8, 72)
        }
        response_hours, resolution_hours = default_slas.get(ticket.priority.value, (4, 24))
    else:
        response_hours = sla.response_hours
        resolution_hours = sla.resolution_hours
    
    # Calcular deadlines
    created_at = ticket.created_at
    sla_response_at = created_at + timedelta(hours=response_hours)
    sla_resolution_at = created_at + timedelta(hours=resolution_hours)
    
    return sla_response_at, sla_resolution_at


def update_ticket_sla(ticket):
    """Atualiza SLA do ticket"""
    sla_response_at, sla_resolution_at = calculate_sla_deadlines(ticket)
    ticket.sla_response_at = sla_response_at
    ticket.sla_resolution_at = sla_resolution_at
    ticket.priority_color = ticket.get_priority_color()
    db.session.commit()


def check_sla_alerts():
    """
    Verifica tickets com SLA próximo de estourar ou já estourado
    Retorna lista de tickets que precisam de alerta
    """
    from app.models import TicketStatus
    
    now = datetime.utcnow()
    
    # Buscar tickets em aberto
    active_tickets = Ticket.query.filter(
        Ticket.status.in_([
            TicketStatus.ABERTO,
            TicketStatus.EM_ATENDIMENTO,
            TicketStatus.PENDENTE
        ])
    ).all()
    
    alerts = []
    
    for ticket in active_tickets:
        if not ticket.sla_resolution_at:
            continue
        
        time_remaining = (ticket.sla_resolution_at - now).total_seconds()
        total_sla_time = (ticket.sla_resolution_at - ticket.created_at).total_seconds()
        
        # SLA estourado
        if time_remaining < 0:
            alerts.append({
                'ticket': ticket,
                'type': 'BREACHED',
                'message': 'SLA estourado'
            })
        # 75% do tempo decorrido (alerta preventivo)
        elif time_remaining < (total_sla_time * 0.25):
            alerts.append({
                'ticket': ticket,
                'type': 'WARNING',
                'message': 'SLA próximo de estourar (25% restante)'
            })
    
    return alerts
