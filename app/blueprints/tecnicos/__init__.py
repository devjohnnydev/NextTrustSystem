"""
NextTrust - Blueprint de Técnicos
"""
from flask import Blueprint

bp = Blueprint('tecnicos', __name__)

from app.blueprints.tecnicos import routes
