"""
NextTrust - Modelo de Usuário
"""
from app.extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import enum


class UserRole(enum.Enum):
    """Perfis de usuário"""
    ADMIN = 'ADMIN'
    GESTOR = 'GESTOR'
    ATENDENTE = 'ATENDENTE'
    TECNICO = 'TECNICO'
    LEITOR = 'LEITOR'


class User(UserMixin, db.Model):
    """Modelo de usuário do sistema"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.LEITOR)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    company = db.relationship('Company', back_populates='users')
    created_tickets = db.relationship('Ticket', back_populates='creator', foreign_keys='Ticket.created_by')
    ticket_updates = db.relationship('TicketUpdate', back_populates='author')
    notifications = db.relationship('Notification', back_populates='user', lazy='dynamic')
    
    def set_password(self, password):
        """Define senha com hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica senha"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """Verifica se é admin"""
        return self.role == UserRole.ADMIN
    
    def is_gestor(self):
        """Verifica se é gestor"""
        return self.role == UserRole.GESTOR
    
    def is_tecnico(self):
        """Verifica se é técnico"""
        return self.role == UserRole.TECNICO
    
    def can_manage_company(self):
        """Verifica se pode gerenciar empresa"""
        return self.role in [UserRole.ADMIN, UserRole.GESTOR]
    
    def can_open_ticket(self):
        """Verifica se pode abrir chamado"""
        return self.role in [UserRole.ADMIN, UserRole.GESTOR, UserRole.ATENDENTE]
    
    def __repr__(self):
        return f'<User {self.email}>'
