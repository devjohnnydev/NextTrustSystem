"""
NextTrust - Blueprint de Chamados
"""
from flask import Blueprint

bp = Blueprint('chamados', __name__)

from app.blueprints.chamados import routes
