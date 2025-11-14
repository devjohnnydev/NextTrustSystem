"""
NextTrust - Rotas de Técnicos
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.blueprints.tecnicos import bp
from app.models import WorkOrder, Ticket, TicketStatus, TicketUpdate, AttendanceMode
from app.extensions import db
from app.services.helpers import tecnico_required, generate_workorder_number
from app.services.notification_service import send_workorder_created_email
from datetime import datetime


@bp.route('/minhas-os')
@login_required
@tecnico_required
def minhas_os():
    """Lista OSs do técnico logado"""
    technician = current_user.technician_profile
    
    status_filter = request.args.get('status')
    
    query = WorkOrder.query.filter_by(technician_id=technician.id)
    
    # Filtrar por status do ticket
    if status_filter:
        query = query.join(Ticket).filter(Ticket.status == TicketStatus[status_filter])
    
    workorders = query.order_by(WorkOrder.created_at.desc()).all()
    
    return render_template('tecnicos/minhas_os.html', 
                         workorders=workorders,
                         status_filter=status_filter)


@bp.route('/os/<int:id>')
@login_required
@tecnico_required
def visualizar_os(id):
    """Visualiza detalhes da OS"""
    workorder = WorkOrder.query.get_or_404(id)
    technician = current_user.technician_profile
    
    # Verificar se a OS pertence ao técnico
    if workorder.technician_id != technician.id and not current_user.is_admin():
        flash('Você não tem permissão para visualizar esta OS.', 'danger')
        return redirect(url_for('tecnicos.minhas_os'))
    
    return render_template('tecnicos/visualizar_os.html', workorder=workorder)


@bp.route('/os/<int:id>/iniciar', methods=['POST'])
@login_required
@tecnico_required
def iniciar_os(id):
    """Inicia execução da OS"""
    workorder = WorkOrder.query.get_or_404(id)
    technician = current_user.technician_profile
    
    if workorder.technician_id != technician.id:
        flash('Esta OS não está atribuída a você.', 'danger')
        return redirect(url_for('tecnicos.minhas_os'))
    
    if workorder.started_at:
        flash('Esta OS já foi iniciada.', 'info')
        return redirect(url_for('tecnicos.visualizar_os', id=id))
    
    workorder.started_at = datetime.utcnow()
    workorder.ticket.status = TicketStatus.EM_ATENDIMENTO
    workorder.ticket.updated_at = datetime.utcnow()
    
    # Registrar primeira resposta se não existir
    if not workorder.ticket.first_response_at:
        workorder.ticket.first_response_at = datetime.utcnow()
    
    db.session.commit()
    
    flash('OS iniciada com sucesso!', 'success')
    return redirect(url_for('tecnicos.visualizar_os', id=id))


@bp.route('/os/<int:id>/finalizar', methods=['GET', 'POST'])
@login_required
@tecnico_required
def finalizar_os(id):
    """Finaliza execução da OS"""
    workorder = WorkOrder.query.get_or_404(id)
    technician = current_user.technician_profile
    
    if workorder.technician_id != technician.id:
        flash('Esta OS não está atribuída a você.', 'danger')
        return redirect(url_for('tecnicos.minhas_os'))
    
    if workorder.finished_at:
        flash('Esta OS já foi finalizada.', 'info')
        return redirect(url_for('tecnicos.visualizar_os', id=id))
    
    if request.method == 'POST':
        workorder.finished_at = datetime.utcnow()
        workorder.travel_km = float(request.form.get('travel_km', 0))
        workorder.report_text = request.form.get('report_text')
        
        # Materiais
        materials_names = request.form.getlist('material_name[]')
        materials_qtys = request.form.getlist('material_qty[]')
        materials = []
        for name, qty in zip(materials_names, materials_qtys):
            if name:
                materials.append({'name': name, 'quantity': qty})
        workorder.materials = materials
        
        # Atualizar ticket para RESOLVIDO
        workorder.ticket.status = TicketStatus.RESOLVIDO
        workorder.ticket.resolved_at = datetime.utcnow()
        workorder.ticket.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('OS finalizada com sucesso!', 'success')
        return redirect(url_for('tecnicos.visualizar_os', id=id))
    
    return render_template('tecnicos/finalizar_os.html', workorder=workorder)


@bp.route('/criar-os/<int:ticket_id>', methods=['GET', 'POST'])
@login_required
def criar_os(ticket_id):
    """Cria OS para um chamado (admin ou atendente)"""
    ticket = Ticket.query.get_or_404(ticket_id)
    
    # Verificar permissão
    if not current_user.is_admin() and ticket.company_id != current_user.company_id:
        flash('Você não tem permissão.', 'danger')
        return redirect(url_for('chamados.listar'))
    
    # Verificar se já tem OS
    if ticket.workorder:
        flash('Este chamado já possui uma OS.', 'info')
        return redirect(url_for('chamados.visualizar', id=ticket_id))
    
    if request.method == 'POST':
        technician_id = request.form.get('technician_id')
        attendance_type = request.form.get('type')
        scheduled_start = request.form.get('scheduled_start')
        scheduled_end = request.form.get('scheduled_end')
        
        # Criar OS
        workorder = WorkOrder(
            ticket_id=ticket.id,
            number=generate_workorder_number(),
            technician_id=technician_id,
            type=attendance_type,
            scheduled_start=datetime.fromisoformat(scheduled_start) if scheduled_start else None,
            scheduled_end=datetime.fromisoformat(scheduled_end) if scheduled_end else None
        )
        
        db.session.add(workorder)
        
        # Atualizar ticket com informações de agendamento
        update = TicketUpdate(
            ticket_id=ticket.id,
            author_id=current_user.id,
            message=f'OS {workorder.number} criada. Atendimento: {attendance_type}',
            mode=AttendanceMode[attendance_type],
            scheduled_at=workorder.scheduled_start
        )
        db.session.add(update)
        
        db.session.commit()
        
        # Enviar email
        send_workorder_created_email(workorder)
        
        flash(f'OS {workorder.number} criada com sucesso!', 'success')
        return redirect(url_for('chamados.visualizar', id=ticket_id))
    
    # Buscar técnicos ativos
    from app.models import Technician
    tecnicos = Technician.query.filter_by(active=True).all()
    
    return render_template('tecnicos/criar_os.html', ticket=ticket, tecnicos=tecnicos)
