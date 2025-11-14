"""
NextTrust - Sistema de Gestão de Manutenção Multi-Empresa
Arquivo principal de execução
"""
from app import create_app
from app.extensions import db
from app.models import User, Company, CompanyRequest, Ticket, WorkOrder, Rating

app = create_app()

@app.shell_context_processor
def make_shell_context():
    """Contexto para flask shell"""
    return {
        'db': db,
        'User': User,
        'Company': Company,
        'CompanyRequest': CompanyRequest,
        'Ticket': Ticket,
        'WorkOrder': WorkOrder,
        'Rating': Rating
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
