"""
NextTrust - Modelo de SLA
"""
from app.extensions import db
from datetime import datetime


class SLA(db.Model):
    """Modelo de SLA (Service Level Agreement)"""
    __tablename__ = 'slas'
    
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    priority = db.Column(db.String(20), nullable=False)  # URGENTE, MEDIA, BAIXA
    response_hours = db.Column(db.Integer, nullable=False)  # Tempo de primeira resposta
    resolution_hours = db.Column(db.Integer, nullable=False)  # Tempo de resolução
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    category = db.relationship('Category', back_populates='slas')
    
    # Índice único para evitar duplicatas
    __table_args__ = (
        db.UniqueConstraint('category_id', 'priority', name='uix_category_priority'),
    )
    
    def __repr__(self):
        return f'<SLA {self.priority} - Response: {self.response_hours}h, Resolution: {self.resolution_hours}h>'
