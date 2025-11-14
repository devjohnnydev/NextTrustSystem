# Overview

NextTrust is a multi-tenant maintenance management system built with Flask that enables companies to register, open support tickets, generate work orders, and track service quality through ratings and dashboards. The system features a role-based access control system with admin approval workflows, SLA tracking with color-coded priorities, and comprehensive email notifications.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Structure

**Framework & Patterns**
- Flask-based MVC architecture using Blueprints for modular organization
- Factory pattern for app initialization (`create_app()`)
- Blueprints: auth, admin, empresa, chamados, tecnicos, dashboard, api
- Jinja2 templates with Bootstrap 5 for frontend
- SQLAlchemy ORM for database operations

### Multi-Tenant Design

**Isolation Strategy**
- Company-based data isolation using `company_id` foreign keys
- All ticket and user data filtered by company context
- Admin users can view all companies; regular users see only their company's data
- Approval workflow: companies request registration → admin approves → company gains access

### Authentication & Authorization

**User Management**
- Flask-Login for session management
- Werkzeug password hashing
- Five user roles with distinct permissions:
  - ADMIN: System-wide management, approve companies, manage technicians
  - GESTOR: Company-level management, open tickets, view dashboards
  - ATENDENTE: Open and update tickets
  - TECNICO: View and execute assigned work orders
  - LEITOR: Read-only access to tickets

**Permission Decorators**
- `@admin_required`: Restricts routes to admin users
- `@tecnico_required`: Restricts routes to technician users
- Multi-tenant filtering applied automatically based on user role

### Ticket Management System

**Priority System with Color Coding**
- URGENTE (Red #DC2626): 1h response SLA, 8h resolution SLA
- MEDIA (Orange #F59E0B): 4h response SLA, 24h resolution SLA
- BAIXA (Green #10B981): 8h response SLA, 72h resolution SLA

**SLA Calculation**
- Automatic deadline calculation based on category and priority
- Falls back to priority-only defaults if category-specific SLA not found
- Tracks `sla_response_at` and `sla_resolution_at` timestamps
- Dashboard metrics for SLA compliance (within/breached)

**Ticket Lifecycle**
- Status flow: ABERTO → EM_ATENDIMENTO → PENDENTE → RESOLVIDO → ENCERRADO
- TicketUpdate model for comment/history tracking
- AttendanceMode: REMOTO or PRESENCIAL

### Work Order System

**OS Generation**
- Unique sequential work order numbers
- Linked 1:1 with tickets
- Technician assignment
- Scheduling support (scheduled_start, scheduled_end)
- Execution tracking (started_at, finished_at)
- Materials tracking (JSON field)
- Travel distance recording (travel_km)
- Report/laudo text field

### Rating & Satisfaction

**Metrics Calculation**
- 1-5 star rating system post-closure
- NPS categories: Promoter (4-5★), Neutral (3★), Detractor (1-2★)
- CSAT (Customer Satisfaction) averaging
- Optional comment field
- One rating per ticket (unique constraint)

### Dashboard Analytics

**Admin Dashboard**
- Total companies and pending requests
- Ticket counts by priority, status, and period
- SLA compliance percentages
- Global NPS/CSAT scores
- Company ranking by ticket volume

**Company Dashboard**
- Company-specific ticket metrics
- Average resolution time
- Company CSAT score
- Recent ticket history

### Database Schema

**Core Models**
- User: Authentication, role, company association
- Company: Approved companies
- CompanyRequest: Pending registration requests with approval workflow
- Ticket: Support tickets with SLA fields
- WorkOrder: Service orders linked to tickets
- Rating: Post-closure satisfaction ratings
- Technician: Extended profile for technical users
- Category: Ticket categorization
- SLA: Configurable service level agreements
- Notification: Email notification queue
- AuditLog: System audit trail

**Relationships**
- Company → Users (one-to-many)
- Company → Tickets (one-to-many)
- Ticket → WorkOrder (one-to-one)
- Ticket → Rating (one-to-one)
- Ticket → Category (many-to-one)
- WorkOrder → Technician (many-to-one)
- Technician → User (one-to-one)

### Configuration Management

**Environment-based Config**
- Development and Production configurations
- SQLite default (DATABASE_URL for production PostgreSQL)
- SMTP configuration for Flask-Mail
- Timezone: America/Sao_Paulo
- File upload limits and allowed extensions
- Auto-close tickets after 7 days (configurable)

## External Dependencies

**Python Packages**
- Flask 3.0.0: Web framework
- Flask-SQLAlchemy 3.1.1: ORM
- Flask-Login 0.6.3: Authentication
- Flask-Migrate 4.0.5: Database migrations
- Flask-WTF 1.2.1: Form handling with CSRF protection
- Flask-Mail 0.9.1: Email notifications
- WTForms 3.1.1 & email-validator 2.1.0: Form validation
- APScheduler 3.10.4: Background job scheduling
- pytz 2023.3: Timezone handling

**Frontend Libraries**
- Bootstrap 5: UI framework
- Bootstrap Icons: Icon set
- Chart.js: Dashboard visualizations (referenced but not in requirements.txt)
- HTMX: Quick interactions (referenced but not in requirements.txt)

**Email Service**
- SMTP configuration (defaults to Gmail)
- Template-based HTML emails in `templates/emails/`
- Notification types: company approval, ticket creation, work order assignment, rating requests, SLA alerts

**Database**
- SQLite (development): File-based database `app.db`
- PostgreSQL-ready: Can switch via DATABASE_URL environment variable
- Flask-Migrate for schema versioning

**Static Assets**
- Custom CSS with gradient theme (cyan to purple)
- Dark mode color scheme
- Logo support with fallback

**Logging & Audit**
- Python logging to file
- AuditLog model for database-level tracking
- Tracks CREATE, UPDATE, DELETE actions with before/after JSON snapshots