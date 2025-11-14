"""
NextTrust - Blueprint de API REST
"""
from flask import Blueprint

bp = Blueprint('api', __name__)

from app.blueprints.api import routes
