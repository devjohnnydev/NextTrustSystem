"""
NextTrust - Modelo de Ordem de Serviço (OS)
"""
from app.extensions import db
from datetime import datetime
import json


class WorkOrder(db.Model):
    """Modelo de Ordem de Serviço"""
    __tablename__ = 'workorders'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('tickets.id'), nullable=False, unique=True)
    number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    technician_id = db.Column(db.Integer, db.ForeignKey('technicians.id'), nullable=False, index=True)
    type = db.Column(db.String(20), nullable=False)  # REMOTO ou PRESENCIAL
    
    # Agendamento
    scheduled_start = db.Column(db.DateTime, nullable=True)
    scheduled_end = db.Column(db.DateTime, nullable=True)
    
    # Execução
    started_at = db.Column(db.DateTime, nullable=True)
    finished_at = db.Column(db.DateTime, nullable=True)
    
    # Detalhes do atendimento
    travel_km = db.Column(db.Float, nullable=True, default=0)
    materials_json = db.Column(db.Text, nullable=True)
    report_text = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    ticket = db.relationship('Ticket', back_populates='workorder')
    technician = db.relationship('Technician', back_populates='workorders')
    
    @property
    def materials(self):
        """Retorna materiais como lista"""
        if self.materials_json:
            return json.loads(self.materials_json)
        return []
    
    @materials.setter
    def materials(self, value):
        """Define materiais como JSON"""
        self.materials_json = json.dumps(value) if value else None
    
    def get_duration_hours(self):
        """Calcula duração em horas"""
        if self.started_at and self.finished_at:
            delta = self.finished_at - self.started_at
            return round(delta.total_seconds() / 3600, 2)
        return 0
    
    def __repr__(self):
        return f'<WorkOrder {self.number}>'
