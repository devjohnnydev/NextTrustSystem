"""
NextTrust - Modelos de Chamado
"""
from app.extensions import db
from datetime import datetime
import enum
import json


class TicketPriority(enum.Enum):
    """Prioridade do chamado"""
    URGENTE = 'URGENTE'
    MEDIA = 'MEDIA'
    BAIXA = 'BAIXA'


class TicketStatus(enum.Enum):
    """Status do chamado"""
    ABERTO = 'ABERTO'
    EM_ATENDIMENTO = 'EM_ATENDIMENTO'
    PENDENTE = 'PENDENTE'
    RESOLVIDO = 'RESOLVIDO'
    ENCERRADO = 'ENCERRADO'


class AttendanceMode(enum.Enum):
    """Modo de atendimento"""
    REMOTO = 'REMOTO'
    PRESENCIAL = 'PRESENCIAL'


class Ticket(db.Model):
    """Modelo de chamado/ticket"""
    __tablename__ = 'tickets'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False, index=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    priority = db.Column(db.Enum(TicketPriority), nullable=False, default=TicketPriority.MEDIA, index=True)
    priority_color = db.Column(db.String(20), nullable=False, default='#FFA500')
    status = db.Column(db.Enum(TicketStatus), nullable=False, default=TicketStatus.ABERTO, index=True)
    location = db.Column(db.String(200), nullable=True)
    contact_phone = db.Column(db.String(20), nullable=True)
    
    # SLA timestamps
    sla_response_at = db.Column(db.DateTime, nullable=True)
    sla_resolution_at = db.Column(db.DateTime, nullable=True)
    first_response_at = db.Column(db.DateTime, nullable=True)
    resolved_at = db.Column(db.DateTime, nullable=True)
    closed_at = db.Column(db.DateTime, nullable=True)
    
    # Attachments (JSON array)
    attachments_json = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    company = db.relationship('Company', back_populates='tickets')
    creator = db.relationship('User', back_populates='created_tickets', foreign_keys=[created_by])
    category = db.relationship('Category', back_populates='tickets')
    updates = db.relationship('TicketUpdate', back_populates='ticket', lazy='dynamic', order_by='TicketUpdate.created_at')
    workorder = db.relationship('WorkOrder', back_populates='ticket', uselist=False)
    rating = db.relationship('Rating', back_populates='ticket', uselist=False)
    
    # Índice composto para performance
    __table_args__ = (
        db.Index('idx_company_status', 'company_id', 'status'),
    )
    
    @property
    def attachments(self):
        """Retorna attachments como lista"""
        if self.attachments_json:
            return json.loads(self.attachments_json)
        return []
    
    @attachments.setter
    def attachments(self, value):
        """Define attachments como JSON"""
        self.attachments_json = json.dumps(value) if value else None
    
    def get_priority_color(self):
        """Retorna cor baseada na prioridade"""
        colors = {
            TicketPriority.URGENTE: '#DC2626',  # Vermelho
            TicketPriority.MEDIA: '#F59E0B',    # Laranja
            TicketPriority.BAIXA: '#10B981'     # Verde
        }
        return colors.get(self.priority, '#6B7280')
    
    def is_sla_breached(self):
        """Verifica se SLA foi estourado"""
        if self.status in [TicketStatus.RESOLVIDO, TicketStatus.ENCERRADO]:
            return False
        now = datetime.utcnow()
        if self.sla_resolution_at and now > self.sla_resolution_at:
            return True
        return False
    
    def __repr__(self):
        return f'<Ticket #{self.id} - {self.title}>'


class TicketUpdate(db.Model):
    """Modelo de atualização/comentário em chamado"""
    __tablename__ = 'ticket_updates'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('tickets.id'), nullable=False, index=True)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    new_status = db.Column(db.Enum(TicketStatus), nullable=True)
    new_priority = db.Column(db.Enum(TicketPriority), nullable=True)
    mode = db.Column(db.Enum(AttendanceMode), nullable=True)
    scheduled_at = db.Column(db.DateTime, nullable=True)
    attachments_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    ticket = db.relationship('Ticket', back_populates='updates')
    author = db.relationship('User', back_populates='ticket_updates')
    
    @property
    def attachments(self):
        """Retorna attachments como lista"""
        if self.attachments_json:
            return json.loads(self.attachments_json)
        return []
    
    @attachments.setter
    def attachments(self, value):
        """Define attachments como JSON"""
        self.attachments_json = json.dumps(value) if value else None
    
    def __repr__(self):
        return f'<TicketUpdate #{self.id} for Ticket #{self.ticket_id}>'
