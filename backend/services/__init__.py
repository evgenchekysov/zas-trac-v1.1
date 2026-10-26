# ===============================
# Composition Root (WTS)
# ===============================

# -------- imports --------

from db.session_repo import SessionRepo
from db.ticket_repo import TicketRepo
from db.participant_repo import ParticipantRepo

from services.session_service import SessionService
from services.ticket_service import TicketService
from services.session_workflow import Session_Workflow
from services.ticket_workflow import Ticket_Workflow
from services.audit_service import AuditService

from db.user_repo import UserRepo
from db.asset_repo import AssetRepo

# -------- repositories --------

session_repo = SessionRepo()
ticket_repo = TicketRepo()
participant_repo = ParticipantRepo()
user_repo = UserRepo()
asset_repo = AssetRepo()


audit_service = AuditService()

# -------- services --------

session_service = SessionService(
    session_repo=session_repo,
    ticket_repo=ticket_repo,
    audit_service=audit_service,
)

ticket_service = TicketService(
    ticket_repo=ticket_repo,
    session_repo=session_repo,
    participant_repo=participant_repo,
    user_repo=user_repo,
    asset_repo=asset_repo,
    audit_service=audit_service,
    session_service=session_service,
)

# -------- workflows --------

session_workflow = Session_Workflow(
    session_service=session_service,
    ticket_service=ticket_service,
)

ticket_workflow = Ticket_Workflow(
    ticket_service=ticket_service,
)
