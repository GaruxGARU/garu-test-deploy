import os
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import AuditEvent, Base, Incident, User, WorkOrder
from .security import hash_password


def initialize(engine, demo: bool = False):
    Base.metadata.create_all(engine)
    if not demo:
        return
    dispatcher_pass = os.getenv("DEMO_DISPATCHER_PASSWORD", "")
    tech_pass = os.getenv("DEMO_TECH_PASSWORD", "")
    if len(dispatcher_pass) < 12 or len(tech_pass) < 12:
        raise ValueError("Demo passwords must be set to 12+ characters before seeding")
    with Session(engine) as db:
        if db.scalar(select(User.id).limit(1)) is not None:
            return
        dispatcher = User(username="dispatcher", full_name="Training Dispatcher", role="dispatcher", password_hash=hash_password(dispatcher_pass))
        tech = User(username="tech.amin", full_name="Amin (Field Technician)", role="technician", password_hash=hash_password(tech_pass))
        db.add_all([dispatcher, tech]); db.flush()
        work = [
            WorkOrder(title="Inspect failed ALB health checks", site="Operations Centre", description="Investigate a simulated unhealthy application target.", priority="High", status="Open", assigned_to=tech.id),
            WorkOrder(title="Check mobile offline sync", site="Field Site A", description="Record offline changes and verify replay after reconnect.", priority="High", status="In Progress", assigned_to=tech.id),
            WorkOrder(title="Replace damaged equipment label", site="Field Site B", description="Verify asset label, location and service record.", priority="Low", status="Open", assigned_to=tech.id),
            WorkOrder(title="Inspect scheduled maintenance", site="Operations Centre", description="Assign to a technician and close after inspection.", priority="Medium", status="Open"),
        ]
        db.add_all(work); db.flush()
        db.add(Incident(work_order_id=work[1].id, created_by=tech.id, severity="Low", message="Intermittent connectivity at field site; queued sync requires verification."))
        db.add(AuditEvent(entity="system", entity_id=0, action="demo_seed", actor="bootstrap", details="Seeded synthetic example records"))
        db.commit()
