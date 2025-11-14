"""
NextTrust - Rotas da API REST
"""
from flask import jsonify, request
from flask_login import login_required, current_user
from app.blueprints.api import bp
from app.models import Ticket, Company, Rating
from app.extensions import db, csrf
from datetime import datetime


# Desabilitar CSRF para rotas de API (em produção, usar JWT)
csrf.exempt(bp)


@bp.route('/tickets', methods=['GET'])
@login_required
def list_tickets():
    """Lista tickets via API"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Ticket.query
    
    # Multi-tenant
    if not current_user.is_admin():
        query = query.filter_by(company_id=current_user.company_id)
    
    pagination = query.order_by(Ticket.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    tickets_data = [{
        'id': t.id,
        'title': t.title,
        'status': t.status.value,
        'priority': t.priority.value,
        'created_at': t.created_at.isoformat(),
        'company_id': t.company_id
    } for t in pagination.items]
    
    return jsonify({
        'tickets': tickets_data,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@bp.route('/tickets/<int:id>', methods=['GET'])
@login_required
def get_ticket(id):
    """Retorna detalhes de um ticket"""
    ticket = Ticket.query.get_or_404(id)
    
    # Multi-tenant
    if not current_user.is_admin() and ticket.company_id != current_user.company_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    return jsonify({
        'id': ticket.id,
        'title': ticket.title,
        'description': ticket.description,
        'status': ticket.status.value,
        'priority': ticket.priority.value,
        'created_at': ticket.created_at.isoformat(),
        'company_id': ticket.company_id,
        'category': ticket.category.name if ticket.category else None
    })


@bp.route('/dashboard/stats', methods=['GET'])
@login_required
def dashboard_stats():
    """Retorna estatísticas para dashboard"""
    scope = request.args.get('scope', 'company')
    
    if scope == 'global' and not current_user.is_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    query = Ticket.query
    if scope == 'company':
        query = query.filter_by(company_id=current_user.company_id)
    
    total = query.count()
    abertos = query.filter_by(status='ABERTO').count()
    
    return jsonify({
        'total_tickets': total,
        'open_tickets': abertos,
        'scope': scope
    })


@bp.route('/exports/tickets.csv', methods=['GET'])
@login_required
def export_tickets_csv():
    """Exporta tickets em CSV"""
    # TODO: Implementar exportação CSV completa
    return jsonify({'message': 'Export feature coming soon'}), 501


@bp.route('/health', methods=['GET'])
def health():
    """Health check da API"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat()
    })
