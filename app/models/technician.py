"""
NextTrust - Modelo de Técnico
"""
from app.extensions import db
from datetime import datetime
import json


class Technician(db.Model):
    """Modelo de técnico"""
    __tablename__ = 'technicians'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    skills_json = db.Column(db.Text, nullable=True)
    active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    user = db.relationship('User', backref='technician_profile')
    workorders = db.relationship('WorkOrder', back_populates='technician', lazy='dynamic')
    
    @property
    def skills(self):
        """Retorna skills como lista"""
        if self.skills_json:
            return json.loads(self.skills_json)
        return []
    
    @skills.setter
    def skills(self, value):
        """Define skills como JSON"""
        self.skills_json = json.dumps(value) if value else None
    
    def __repr__(self):
        return f'<Technician {self.user.name if self.user else "Unknown"}>'
