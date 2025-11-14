"""
NextTrust - Script de seed (dados iniciais)
Uso: python seed.py
"""
from app import create_app
from app.extensions import db
from app.models import (
    User, UserRole, Company, Category, SLA, TicketPriority,
    Technician, Ticket, TicketStatus, CompanyRequest, CompanyRequestStatus
)
from datetime import datetime, timedelta
import random

app = create_app()

with app.app_context():
    print("🌱 Iniciando seed do banco de dados...")
    
    # Limpar dados existentes (cuidado em produção!)
    db.drop_all()
    db.create_all()
    print("✓ Banco de dados criado")
    
    # 1. Criar Admin
    admin = User(
        name="Administrador",
        email="admin@nexttrust.com",
        role=UserRole.ADMIN,
        is_active=True
    )
    admin.set_password("admin123")
    db.session.add(admin)
    print("✓ Admin criado: admin@nexttrust.com / admin123")
    
    # 2. Criar Categorias
    categorias = [
        Category(name="Rede", description="Problemas de rede e conectividade", active=True),
        Category(name="Servidor", description="Manutenção em servidores", active=True),
        Category(name="Hardware", description="Equipamentos físicos", active=True),
        Category(name="Software", description="Aplicações e sistemas", active=True),
        Category(name="Outros", description="Demais solicitações", active=True)
    ]
    for cat in categorias:
        db.session.add(cat)
    print(f"✓ {len(categorias)} categorias criadas")
    
    # 3. Criar SLAs padrão
    slas = [
        # URGENTE
        SLA(category_id=None, priority="URGENTE", response_hours=1, resolution_hours=8),
        # MEDIA
        SLA(category_id=None, priority="MEDIA", response_hours=4, resolution_hours=24),
        # BAIXA
        SLA(category_id=None, priority="BAIXA", response_hours=8, resolution_hours=72)
    ]
    for sla in slas:
        db.session.add(sla)
    print(f"✓ {len(slas)} SLAs configurados")
    
    # 4. Criar Empresa Demo (aprovada)
    empresa_demo = Company(
        name="Empresa Demo LTDA",
        cnpj="12.345.678/0001-90",
        email="contato@demo.com",
        phone="(11) 98765-4321",
        address="Rua Demo, 123 - São Paulo/SP",
        approved=True,
        approved_at=datetime.utcnow()
    )
    db.session.add(empresa_demo)
    db.session.flush()
    
    # 5. Criar Gestor da empresa demo
    gestor = User(
        name="Gestor Demo",
        email="gestor@demo.com",
        role=UserRole.GESTOR,
        company_id=empresa_demo.id,
        is_active=True
    )
    gestor.set_password("senha123")
    db.session.add(gestor)
    print("✓ Empresa demo criada: gestor@demo.com / senha123")
    
    # 6. Criar Atendente da empresa demo
    atendente = User(
        name="Atendente Demo",
        email="atendente@demo.com",
        role=UserRole.ATENDENTE,
        company_id=empresa_demo.id,
        is_active=True
    )
    atendente.set_password("senha123")
    db.session.add(atendente)
    
    # 7. Criar Técnico
    user_tecnico = User(
        name="João Técnico",
        email="tecnico@nexttrust.com",
        role=UserRole.TECNICO,
        is_active=True
    )
    user_tecnico.set_password("tecnico123")
    db.session.add(user_tecnico)
    db.session.flush()
    
    tecnico = Technician(
        user_id=user_tecnico.id,
        skills=["Redes", "Hardware", "Servidores"],
        active=True
    )
    db.session.add(tecnico)
    print("✓ Técnico criado: tecnico@nexttrust.com / tecnico123")
    
    # 8. Criar alguns tickets fictícios
    db.session.flush()
    
    prioridades = [TicketPriority.URGENTE, TicketPriority.MEDIA, TicketPriority.BAIXA]
    status_list = [TicketStatus.ABERTO, TicketStatus.EM_ATENDIMENTO, TicketStatus.RESOLVIDO]
    
    tickets_data = [
        ("Switch principal não responde", "O switch do datacenter parou de responder", categorias[0]),
        ("Servidor web lento", "O servidor web está com alto tempo de resposta", categorias[1]),
        ("Impressora não funciona", "Impressora do 2º andar não imprime", categorias[2]),
        ("Email retornando erro", "Não consigo enviar emails pelo Outlook", categorias[3]),
        ("Solicitação de novo mouse", "Preciso de um novo mouse para workstation", categorias[4])
    ]
    
    priority_colors = {
        TicketPriority.URGENTE: '#DC2626',
        TicketPriority.MEDIA: '#F59E0B',
        TicketPriority.BAIXA: '#10B981'
    }
    
    for i, (title, desc, cat) in enumerate(tickets_data):
        priority = random.choice(prioridades)
        status = random.choice(status_list)
        created_at = datetime.utcnow() - timedelta(days=random.randint(1, 30))
        
        ticket = Ticket(
            company_id=empresa_demo.id,
            created_by=gestor.id,
            title=title,
            description=desc,
            category_id=cat.id,
            priority=priority,
            priority_color=priority_colors[priority],
            status=status,
            created_at=created_at,
            sla_response_at=created_at + timedelta(hours=4),
            sla_resolution_at=created_at + timedelta(hours=24)
        )
        
        if status in [TicketStatus.EM_ATENDIMENTO, TicketStatus.RESOLVIDO]:
            ticket.first_response_at = created_at + timedelta(hours=2)
        
        if status == TicketStatus.RESOLVIDO:
            ticket.resolved_at = created_at + timedelta(hours=20)
        
        db.session.add(ticket)
    
    print(f"✓ {len(tickets_data)} tickets fictícios criados")
    
    # 9. Criar uma solicitação de empresa pendente
    solicitacao = CompanyRequest(
        company_name="Nova Empresa LTDA",
        cnpj="98.765.432/0001-10",
        email="contato@novaempresa.com",
        phone="(21) 91234-5678",
        address="Av. Principal, 456 - Rio de Janeiro/RJ",
        contact_name="Pedro Silva",
        status=CompanyRequestStatus.PENDENTE
    )
    db.session.add(solicitacao)
    print("✓ Solicitação de empresa pendente criada")
    
    # Commit final
    db.session.commit()
    
    print("\n✅ Seed concluído com sucesso!")
    print("\n📋 Credenciais criadas:")
    print("   Admin: admin@nexttrust.com / admin123")
    print("   Gestor: gestor@demo.com / senha123")
    print("   Atendente: atendente@demo.com / senha123")
    print("   Técnico: tecnico@nexttrust.com / tecnico123")
    print("\n🚀 Execute 'python run.py' para iniciar o sistema!")
