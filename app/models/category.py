"""
NextTrust - Modelo de Categoria
"""
from app.extensions import db
from datetime import datetime


class Category(db.Model):
    """Modelo de categoria de manutenção"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    tickets = db.relationship('Ticket', back_populates='category', lazy='dynamic')
    slas = db.relationship('SLA', back_populates='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<Category {self.name}>'
