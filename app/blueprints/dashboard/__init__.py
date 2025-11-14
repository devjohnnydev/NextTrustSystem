"""
NextTrust - Blueprint de Dashboards
"""
from flask import Blueprint

bp = Blueprint('dashboard', __name__)

from app.blueprints.dashboard import routes
