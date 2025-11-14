"""
NextTrust - Modelo de Avaliação
"""
from app.extensions import db
from datetime import datetime


class Rating(db.Model):
    """Modelo de avaliação (estrelas)"""
    __tablename__ = 'ratings'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('tickets.id'), nullable=False, unique=True, index=True)
    stars = db.Column(db.Integer, nullable=False)  # 1 a 5
    comment = db.Column(db.Text, nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    ticket = db.relationship('Ticket', back_populates='rating')
    creator = db.relationship('User')
    
    def get_nps_category(self):
        """Retorna categoria NPS"""
        if self.stars >= 4:
            return 'PROMOTOR'
        elif self.stars == 3:
            return 'NEUTRO'
        else:
            return 'DETRATOR'
    
    def __repr__(self):
        return f'<Rating {self.stars}★ for Ticket #{self.ticket_id}>'
