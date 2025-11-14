"""
NextTrust - Modelo de Auditoria
"""
from app.extensions import db
from datetime import datetime
import json


class AuditLog(db.Model):
    """Modelo de log de auditoria"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)  # CREATE, UPDATE, DELETE, etc
    entity = db.Column(db.String(100), nullable=False)  # Ticket, Company, etc
    entity_id = db.Column(db.Integer, nullable=True)
    before_json = db.Column(db.Text, nullable=True)
    after_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relacionamentos
    user = db.relationship('User')
    
    @property
    def before(self):
        """Retorna before como dicionário"""
        if self.before_json:
            return json.loads(self.before_json)
        return None
    
    @before.setter
    def before(self, value):
        """Define before como JSON"""
        self.before_json = json.dumps(value) if value else None
    
    @property
    def after(self):
        """Retorna after como dicionário"""
        if self.after_json:
            return json.loads(self.after_json)
        return None
    
    @after.setter
    def after(self, value):
        """Define after como JSON"""
        self.after_json = json.dumps(value) if value else None
    
    def __repr__(self):
        return f'<AuditLog {self.action} on {self.entity} #{self.entity_id}>'
