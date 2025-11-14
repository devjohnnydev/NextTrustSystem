"""
NextTrust - Funções auxiliares
"""
import re
from functools import wraps
from flask import abort
from flask_login import current_user


def validate_cnpj(cnpj):
    """Valida CNPJ (formato brasileiro)"""
    # Remove caracteres não numéricos
    cnpj = re.sub(r'[^0-9]', '', cnpj)
    
    if len(cnpj) != 14:
        return False
    
    # Validação básica (verifica se não é sequência repetida)
    if cnpj == cnpj[0] * 14:
        return False
    
    return True


def format_cnpj(cnpj):
    """Formata CNPJ para exibição"""
    cnpj = re.sub(r'[^0-9]', '', cnpj)
    if len(cnpj) == 14:
        return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
    return cnpj


def format_phone(phone):
    """Formata telefone brasileiro"""
    phone = re.sub(r'[^0-9]', '', phone)
    if len(phone) == 11:
        return f"({phone[:2]}) {phone[2:7]}-{phone[7:]}"
    elif len(phone) == 10:
        return f"({phone[:2]}) {phone[2:6]}-{phone[6:]}"
    return phone


def admin_required(f):
    """Decorator para rotas que requerem perfil ADMIN"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def gestor_or_admin_required(f):
    """Decorator para rotas que requerem perfil GESTOR ou ADMIN"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.can_manage_company():
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def tecnico_required(f):
    """Decorator para rotas que requerem perfil TECNICO"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_tecnico():
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def generate_workorder_number():
    """Gera número sequencial de OS"""
    from app.models import WorkOrder
    from app.extensions import db
    
    # Buscar última OS
    last_wo = WorkOrder.query.order_by(WorkOrder.id.desc()).first()
    
    if last_wo:
        # Extrair número e incrementar
        last_number = int(last_wo.number.replace('OS-', ''))
        new_number = last_number + 1
    else:
        new_number = 1
    
    return f"OS-{new_number:06d}"


def calculate_nps_score(ratings):
    """
    Calcula NPS baseado em lista de avaliações
    NPS = % Promotores (4-5★) - % Detratores (1-2★)
    """
    if not ratings:
        return None
    
    total = len(ratings)
    promoters = sum(1 for r in ratings if r.stars >= 4)
    detractors = sum(1 for r in ratings if r.stars <= 2)
    
    nps = ((promoters - detractors) / total) * 100
    return round(nps, 1)


def calculate_csat_score(ratings):
    """
    Calcula CSAT (Customer Satisfaction) - média de estrelas
    """
    if not ratings:
        return None
    
    total_stars = sum(r.stars for r in ratings)
    avg = total_stars / len(ratings)
    return round(avg, 2)
