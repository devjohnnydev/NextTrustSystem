"""
NextTrust - Blueprint de Empresa
"""
from flask import Blueprint

bp = Blueprint('empresa', __name__)

from app.blueprints.empresa import routes
