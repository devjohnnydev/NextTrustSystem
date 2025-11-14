"""
NextTrust - Blueprint de Autenticação
"""
from flask import Blueprint

bp = Blueprint('auth', __name__)

from app.blueprints.auth import routes
