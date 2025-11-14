"""
NextTrust - Serviço de notificações por email
"""
from flask import render_template, current_app
from flask_mail import Message
from app.extensions import mail, db
from app.models import Notification, NotificationChannel, NotificationStatus
from datetime import datetime


def send_email(to, subject, template, **kwargs):
    """
    Envia email usando template
    """
    try:
        html_body = render_template(f'emails/{template}.html', **kwargs)
        
        msg = Message(
            subject=f"[{current_app.config['APP_NAME']}] {subject}",
            recipients=[to] if isinstance(to, str) else to,
            html=html_body
        )
        
        mail.send(msg)
        return True
    except Exception as e:
        current_app.logger.error(f"Erro ao enviar email: {str(e)}")
        return False


def create_notification(user_id, subject, body, channel=NotificationChannel.EMAIL, meta=None):
    """
    Cria notificação no banco de dados
    """
    notification = Notification(
        user_id=user_id,
        subject=subject,
        body=body,
        channel=channel,
        meta=meta or {}
    )
    db.session.add(notification)
    db.session.commit()
    return notification


def send_company_approved_email(company, user):
    """Email de aprovação de empresa"""
    success = send_email(
        to=user.email,
        subject='Empresa aprovada!',
        template='company_approved',
        company=company,
        user=user
    )
    
    create_notification(
        user_id=user.id,
        subject='Empresa aprovada',
        body=f'Sua empresa {company.name} foi aprovada!',
        meta={'company_id': company.id, 'status': 'SENT' if success else 'FAILED'}
    )
    
    return success


def send_ticket_created_email(ticket):
    """Email de confirmação de abertura de chamado"""
    creator = ticket.creator
    
    success = send_email(
        to=creator.email,
        subject=f'Chamado #{ticket.id} aberto',
        template='ticket_created',
        ticket=ticket,
        user=creator
    )
    
    create_notification(
        user_id=creator.id,
        subject=f'Chamado #{ticket.id} aberto',
        body=f'Seu chamado "{ticket.title}" foi registrado.',
        meta={'ticket_id': ticket.id, 'status': 'SENT' if success else 'FAILED'}
    )
    
    return success


def send_workorder_created_email(workorder):
    """Email de criação de OS"""
    ticket = workorder.ticket
    creator = ticket.creator
    technician = workorder.technician
    
    # Email para o solicitante
    success_client = send_email(
        to=creator.email,
        subject=f'OS #{workorder.number} gerada para seu chamado',
        template='workorder_created',
        workorder=workorder,
        ticket=ticket,
        user=creator
    )
    
    # Email para o técnico
    success_tech = send_email(
        to=technician.user.email,
        subject=f'Nova OS #{workorder.number} atribuída',
        template='workorder_assigned',
        workorder=workorder,
        ticket=ticket,
        user=technician.user
    )
    
    create_notification(
        user_id=creator.id,
        subject=f'OS #{workorder.number} gerada',
        body=f'Ordem de Serviço gerada para o chamado #{ticket.id}',
        meta={'workorder_id': workorder.id, 'ticket_id': ticket.id}
    )
    
    return success_client and success_tech


def send_sla_alert_email(ticket, alert_type='WARNING'):
    """Email de alerta de SLA"""
    creator = ticket.creator
    
    if alert_type == 'BREACHED':
        subject = f'SLA ESTOURADO - Chamado #{ticket.id}'
        message = 'O prazo de resolução foi ultrapassado.'
    else:
        subject = f'Alerta de SLA - Chamado #{ticket.id}'
        message = 'O prazo de resolução está próximo de estourar.'
    
    success = send_email(
        to=creator.email,
        subject=subject,
        template='sla_alert',
        ticket=ticket,
        alert_type=alert_type,
        message=message,
        user=creator
    )
    
    create_notification(
        user_id=creator.id,
        subject=subject,
        body=message,
        meta={'ticket_id': ticket.id, 'alert_type': alert_type}
    )
    
    return success


def send_rating_request_email(ticket):
    """Email solicitando avaliação após encerramento"""
    creator = ticket.creator
    
    success = send_email(
        to=creator.email,
        subject=f'Avalie o atendimento - Chamado #{ticket.id}',
        template='rating_request',
        ticket=ticket,
        user=creator
    )
    
    create_notification(
        user_id=creator.id,
        subject='Avalie nosso atendimento',
        body=f'Por favor, avalie o atendimento do chamado #{ticket.id}',
        meta={'ticket_id': ticket.id}
    )
    
    return success
