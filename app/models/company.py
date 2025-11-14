"""
NextTrust - Modelos de Empresa
"""
from app.extensions import db
from datetime import datetime
import enum


class CompanyRequestStatus(enum.Enum):
    """Status de solicitação de cadastro"""
    PENDENTE = 'PENDENTE'
    APROVADA = 'APROVADA'
    REPROVADA = 'REPROVADA'


class Company(db.Model):
    """Modelo de empresa aprovada"""
    __tablename__ = 'companies'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    cnpj = db.Column(db.String(18), unique=True, nullable=False, index=True)
    ie = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=True)
    approved = db.Column(db.Boolean, default=False, nullable=False)
    approved_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    users = db.relationship('User', back_populates='company', lazy='dynamic')
    tickets = db.relationship('Ticket', back_populates='company', lazy='dynamic')
    
    def __repr__(self):
        return f'<Company {self.name}>'


class CompanyRequest(db.Model):
    """Modelo de solicitação de cadastro de empresa"""
    __tablename__ = 'company_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(200), nullable=False)
    cnpj = db.Column(db.String(18), nullable=False, index=True)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=True)
    contact_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.Enum(CompanyRequestStatus), default=CompanyRequestStatus.PENDENTE, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    decided_at = db.Column(db.DateTime, nullable=True)
    decided_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    
    # Relacionamento
    decider = db.relationship('User', foreign_keys=[decided_by])
    
    def __repr__(self):
        return f'<CompanyRequest {self.company_name} - {self.status.value}>'
