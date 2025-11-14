# NextTrust - Sistema de Gestão de Manutenção Multi-Empresa

Sistema completo de gestão de chamados e manutenção com aprovação de empresas, priorização colorida, geração de OS, dashboards e avaliação por estrelas.

![NextTrust](attached_assets/ChatGPT%20Image%2027%20de%20set.%20de%202025%2C%2010_33_08_1763081630049.png)

## 🚀 Funcionalidades Principais

### ✅ Gestão Multi-Empresa
- Cadastro público de empresas com aprovação por administrador
- Isolamento completo de dados por empresa (multi-tenant)
- Gestão de usuários por perfil: Admin, Gestor, Atendente, Técnico, Leitor

### ✅ Chamados e Priorização
- Abertura de chamados com categorias configuráveis
- **Priorização colorida**:
  - 🔴 **URGENTE** (Vermelho): SLA resposta 1h, resolução 8h
  - 🟠 **MÉDIA** (Laranja): SLA resposta 4h, resolução 24h
  - 🟢 **BAIXA** (Verde): SLA resposta 8h, resolução 72h
- Cálculo automático de SLA baseado em prioridade e categoria
- Histórico completo de atualizações e comentários

### ✅ Ordens de Serviço (OS)
- Geração automática de OS com número sequencial
- Atribuição de técnicos
- Definição de modo: **Remoto** ou **Presencial**
- Agendamento de data/hora de atendimento
- Registro de materiais, tempo gasto e deslocamento
- Laudo de conclusão

### ✅ Dashboards e Métricas
**Dashboard Global (Admin)**:
- Total de empresas e solicitações pendentes
- Chamados por prioridade, status e período
- Cumprimento de SLA (% dentro/fora do prazo)
- NPS/CSAT calculados automaticamente
- Ranking de empresas por volume de chamados

**Dashboard por Empresa (Gestor)**:
- Chamados da empresa por status e prioridade
- Tempo médio de resolução
- Satisfação média (CSAT)
- Histórico de tickets recentes

### ✅ Avaliação e Satisfação
- Avaliação por estrelas (1-5) após encerramento
- Cálculo automático de NPS e CSAT
- Comentários opcionais do cliente

### ✅ Notificações por Email
- Aprovação de empresa
- Abertura de chamado (com SLA previsto)
- Criação de OS
- Alertas de SLA (75% e estouro)
- Solicitação de avaliação

---

## 🎨 Identidade Visual NextTrust

- **Cores**: Gradiente cyan (#00D4FF) to purple (#8B5CF6)
- **Tema**: Dark mode (#0A192F background)
- **Logo**: Cubo 3D com gradiente
- **Framework UI**: Bootstrap 5 customizado

---

## 🛠️ Stack Tecnológico

**Backend:**
- Python 3.11+
- Flask 3.0
- Flask-SQLAlchemy (ORM)
- Flask-Login (autenticação)
- Flask-Migrate (migrações)
- Flask-Mail (emails)
- PostgreSQL/SQLite

**Frontend:**
- Jinja2 (templates)
- Bootstrap 5
- HTMX (interações dinâmicas)
- Chart.js (gráficos)
- CSS customizado

---

## 📦 Instalação e Configuração

### 1. Clone o repositório

```bash
# Já está no Replit, nada a fazer!
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Configure o banco de dados

```bash
# Executar seed para criar dados iniciais
python seed.py
```

### 4. Execute o servidor

```bash
python run.py
```

O sistema estará disponível em: **http://localhost:5000**

---

## 👥 Credenciais de Acesso

Após executar o seed, use as seguintes credenciais para testar:

| Perfil | Email | Senha |
|--------|-------|-------|
| **Admin** | admin@nexttrust.com | admin123 |
| **Gestor** | gestor@demo.com | senha123 |
| **Atendente** | atendente@demo.com | senha123 |
| **Técnico** | tecnico@nexttrust.com | tecnico123 |

---

## 📋 Estrutura do Projeto

```
nexttrust/
├── app/
│   ├── __init__.py              # Factory da aplicação
│   ├── config.py                # Configurações
│   ├── extensions.py            # Extensions Flask
│   ├── models/                  # Modelos do banco
│   │   ├── user.py
│   │   ├── company.py
│   │   ├── ticket.py
│   │   ├── workorder.py
│   │   ├── rating.py
│   │   └── ...
│   ├── blueprints/              # Rotas organizadas
│   │   ├── auth/               # Autenticação
│   │   ├── admin/              # Administração
│   │   ├── empresa/            # Gestão de empresa
│   │   ├── chamados/           # Chamados
│   │   ├── tecnicos/           # Técnicos e OS
│   │   ├── dashboard/          # Dashboards
│   │   └── api/                # API REST
│   ├── services/                # Lógica de negócio
│   │   ├── sla_service.py
│   │   ├── notification_service.py
│   │   └── helpers.py
│   ├── templates/               # Templates Jinja2
│   │   ├── base.html
│   │   ├── auth/
│   │   ├── admin/
│   │   ├── chamados/
│   │   └── ...
│   └── static/                  # CSS, JS, imagens
│       ├── css/
│       ├── js/
│       └── img/
├── seed.py                      # Script de seed
├── run.py                       # Arquivo principal
└── requirements.txt             # Dependências
```

---

## 🔑 Fluxos Principais

### 1. Cadastro de Empresa
1. Empresa solicita cadastro no formulário público
2. Admin visualiza solicitação pendente
3. Admin aprova ou reprova
4. Sistema cria empresa + gestor e envia email com credenciais

### 2. Abertura de Chamado
1. Gestor/Atendente abre chamado com prioridade e categoria
2. Sistema calcula SLA automaticamente
3. Email de confirmação é enviado
4. Chamado aparece na lista com cor da prioridade

### 3. Atendimento com OS
1. Admin/Atendente cria OS vinculada ao chamado
2. Define técnico, tipo (remoto/presencial) e agenda
3. OS é enviada por email para cliente e técnico
4. Técnico registra execução (início, materiais, conclusão)
5. Chamado é resolvido

### 4. Avaliação
1. Após encerramento, cliente recebe link de avaliação
2. Avalia com 1-5 estrelas + comentário opcional
3. Avaliação alimenta métricas NPS/CSAT nos dashboards

---

## 🔒 Segurança

- Autenticação com Flask-Login
- Hashing de senhas com Werkzeug
- CSRF protection em todos os formulários
- Isolamento multi-tenant por `company_id`
- Controle de acesso por perfil (decorators)

---

## 📊 Modelos de Dados

**Principais entidades:**
- `User` - Usuários do sistema
- `Company` - Empresas aprovadas
- `CompanyRequest` - Solicitações de cadastro
- `Ticket` - Chamados
- `TicketUpdate` - Histórico de atualizações
- `WorkOrder` - Ordens de Serviço
- `Rating` - Avaliações
- `Technician` - Perfil de técnicos
- `Category` - Categorias de manutenção
- `SLA` - Configurações de SLA
- `Notification` - Notificações
- `AuditLog` - Log de auditoria

---

## 🚧 Melhorias Futuras

- [ ] Upload de anexos em chamados e OS
- [ ] Exportação CSV/Excel de relatórios
- [ ] Templates de email personalizáveis pelo admin
- [ ] Campos customizáveis por categoria
- [ ] API REST completa com autenticação JWT
- [ ] Integração com Power BI
- [ ] Modo offline para técnicos
- [ ] Assinatura digital de laudos
- [ ] Chat em tempo real (WebSocket)

---

## 📞 Suporte

Sistema desenvolvido para **NextTrust** - Gestão Inteligente de Manutenção.

**Desenvolvido com Flask, Python e ❤️**
