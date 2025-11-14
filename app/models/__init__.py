"""
NextTrust - Modelos do banco de dados
"""
from app.models.user import User, UserRole
from app.models.company import Company, CompanyRequest, CompanyRequestStatus
from app.models.ticket import Ticket, TicketStatus, TicketPriority, TicketUpdate, AttendanceMode
from app.models.workorder import WorkOrder
from app.models.rating import Rating
from app.models.technician import Technician
from app.models.category import Category
from app.models.sla import SLA
from app.models.notification import Notification, NotificationChannel, NotificationStatus
from app.models.audit import AuditLog

__all__ = [
    'User', 'UserRole',
    'Company', 'CompanyRequest', 'CompanyRequestStatus',
    'Ticket', 'TicketStatus', 'TicketPriority', 'TicketUpdate', 'AttendanceMode',
    'WorkOrder',
    'Rating',
    'Technician',
    'Category',
    'SLA',
    'Notification', 'NotificationChannel', 'NotificationStatus',
    'AuditLog'
]
