"""
NextTrust - Modelo de Notificação
"""
from app.extensions import db
from datetime import datetime
import enum
import json


class NotificationChannel(enum.Enum):
    """Canal de notificação"""
    EMAIL = 'EMAIL'
    IN_APP = 'IN_APP'


class NotificationStatus(enum.Enum):
    """Status da notificação"""
    PENDING = 'PENDING'
    SENT = 'SENT'
    FAILED = 'FAILED'


class Notification(db.Model):
    """Modelo de notificação"""
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    channel = db.Column(db.Enum(NotificationChannel), nullable=False, default=NotificationChannel.EMAIL)
    status = db.Column(db.Enum(NotificationStatus), nullable=False, default=NotificationStatus.PENDING)
    sent_at = db.Column(db.DateTime, nullable=True)
    meta_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    user = db.relationship('User', back_populates='notifications')
    
    @property
    def meta(self):
        """Retorna metadata como dicionário"""
        if self.meta_json:
            return json.loads(self.meta_json)
        return {}
    
    @meta.setter
    def meta(self, value):
        """Define metadata como JSON"""
        self.meta_json = json.dumps(value) if value else None
    
    def __repr__(self):
        return f'<Notification {self.subject} to User #{self.user_id}>'
