"""Training-only FieldOps API. No real customer records; provision AWS separately."""
import json
import logging
import time
import uuid
from datetime import datetime
from typing import Literal

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.orm import Session, sessionmaker

from .config import Settings
from .models import AuditEvent, Incident, User, WorkOrder
from .security import issue_token, verify_password, verify_token

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("fieldops")
auth_scheme = HTTPBearer(auto_error=False)


class LoginInput(BaseModel):
    username: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=1, max_length=200)


class WorkOrderInput(BaseModel):
    title: str = Field(min_length=4, max_length=180)
    site: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=3000)
    priority: Literal["Low", "Medium", "High"] = "Medium"
    assigned_to: int | None = None


class WorkOrderPatch(BaseModel):
    status: Literal["Open", "In Progress", "Resolved"] | None = None
    priority: Literal["Low", "Medium", "High"] | None = None
    assigned_to: int | None = None


class IncidentInput(BaseModel):
    severity: Literal["Low", "Medium", "High"]
    message: str = Field(min_length=8, max_length=2000)


class UserOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    full_name: str
    role: str


class OrderOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    site: str
    description: str
    status: str
    priority: str
    assigned_to: int | None
    created_at: datetime
    updated_at: datetime


class IncidentOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    work_order_id: int
    created_by: int
    severity: str
    message: str
    created_at: datetime


def get_session(request: Request):
    db = request.app.state.session_factory()
    try:
        yield db
    finally:
        db.close()


def get_user(request: Request, credentials: HTTPAuthorizationCredentials | None = Depends(auth_scheme), db: Session = Depends(get_session)):
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Authentication required")
    user_id = verify_token(credentials.credentials, request.app.state.settings.app_secret)
    user = db.get(User, user_id) if user_id is not None else None
    if not user or not user.active:
        raise HTTPException(401, "Invalid or expired session")
    return user


def dispatcher_only(user: User = Depends(get_user)):
    if user.role != "dispatcher":
        raise HTTPException(403, "Dispatcher access required")
    return user


def can_access(order: WorkOrder, user: User):
    if user.role != "dispatcher" and order.assigned_to != user.id:
        raise HTTPException(403, "Work order is not assigned to this user")


def record_audit(db: Session, actor: str, entity: str, entity_id: int, action: str, details: dict | None = None):
    db.add(AuditEvent(actor=actor, entity=entity, entity_id=entity_id, action=action, details=json.dumps(details or {})))


def send_incident_alert(settings: Settings, order: WorkOrder, incident: Incident):
    if not (settings.ses_from_email and settings.ses_alert_to_email):
        return "not_configured"
    try:
        boto3.client("ses", region_name=settings.aws_region).send_email(
            Source=settings.ses_from_email,
            Destination={"ToAddresses": [settings.ses_alert_to_email]},
            Message={"Subject": {"Data": f"[Training {settings.project_code}] Incident #{incident.id}"},
                     "Body": {"Text": {"Data": f"Work order #{order.id}: {order.title}\nSeverity: {incident.severity}\n{incident.message}"}}},
        )
        return "sent"
    except (BotoCoreError, ClientError, Exception) as exc:
        logger.warning("ses_alert_failed type=%s", type(exc).__name__)
        return "failed"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    settings.validate()
    engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {})
    session_factory = sessionmaker(engine, expire_on_commit=False)
    app = FastAPI(title="NetGeo FieldOps Training API", version=settings.release_version,
                  description="Synthetic work orders and incidents for operational handover exercises.")
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    origins = [x.strip() for x in settings.cors_origins.split(",") if x.strip()]
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                       allow_methods=["GET", "POST", "PATCH"], allow_headers=["Authorization", "Content-Type"])

    @app.middleware("http")
    async def request_log(request: Request, call_next):
        start = time.perf_counter()
        request_id = str(uuid.uuid4())[:12]
        if request.url.path.startswith("/api/") and settings.training_delay_ms:
            import asyncio
            await asyncio.sleep(settings.training_delay_ms / 1000)
        result = await call_next(request)
        result.headers["X-Request-ID"] = request_id
        logger.info("request_id=%s method=%s path=%s status=%s duration_ms=%s project=%s",
                    request_id, request.method, request.url.path, result.status_code,
                    round((time.perf_counter() - start) * 1000), settings.project_code)
        return result

    @app.get("/health/live", tags=["health"])
    def live():
        return {"status": "alive", "service": "fieldops-api"}

    @app.get("/health/ready", tags=["health"])
    def ready(db: Session = Depends(get_session)):
        if settings.training_readiness_fail:
            raise HTTPException(503, "Controlled training drill: readiness disabled")
        try:
            db.execute(text("SELECT COUNT(*) FROM users"))
        except Exception:
            raise HTTPException(503, "Database unavailable")
        return {"status": "ready", "project": settings.project_code, "release": settings.release_version, "environment": settings.app_env}

    @app.get("/api/config", tags=["information"])
    def config():
        return {"project": settings.project_code, "environment": settings.app_env, "release": settings.release_version,
                "s3_evidence_enabled": bool(settings.s3_bucket), "ses_alerts_enabled": bool(settings.ses_from_email and settings.ses_alert_to_email)}

    @app.post("/api/login", tags=["auth"])
    def login(body: LoginInput, db: Session = Depends(get_session)):
        user = db.scalar(select(User).where(User.username == body.username))
        if not user or not user.active or not verify_password(body.password, user.password_hash):
            raise HTTPException(401, "Invalid username or password")
        return {"access_token": issue_token(user.id, settings.app_secret), "token_type": "bearer", "user": UserOutput.model_validate(user)}

    @app.get("/api/me", response_model=UserOutput, tags=["auth"])
    def me(user: User = Depends(get_user)):
        return user

    @app.get("/api/users", response_model=list[UserOutput], tags=["work orders"])
    def users(db: Session = Depends(get_session), _: User = Depends(dispatcher_only)):
        return db.scalars(select(User).where(User.role == "technician", User.active.is_(True))).all()

    @app.get("/api/work-orders", response_model=list[OrderOutput], tags=["work orders"])
    def orders(status: str | None = None, q: str | None = None, mine: bool = False, db: Session = Depends(get_session), user: User = Depends(get_user)):
        stmt = select(WorkOrder)
        if user.role != "dispatcher" or mine:
            stmt = stmt.where(WorkOrder.assigned_to == user.id)
        if status:
            if status not in {"Open", "In Progress", "Resolved"}:
                raise HTTPException(422, "Invalid status filter")
            stmt = stmt.where(WorkOrder.status == status)
        if q:
            stmt = stmt.where(WorkOrder.title.ilike(f"%{q[:100]}%"))
        return db.scalars(stmt.order_by(WorkOrder.updated_at.desc(), WorkOrder.id.desc()).limit(100)).all()

    @app.get("/api/work-orders/{order_id}", response_model=OrderOutput, tags=["work orders"])
    def order_detail(order_id: int, db: Session = Depends(get_session), user: User = Depends(get_user)):
        order = db.get(WorkOrder, order_id)
        if not order:
            raise HTTPException(404, "Work order not found")
        can_access(order, user)
        return order

    @app.post("/api/work-orders", response_model=OrderOutput, status_code=201, tags=["work orders"])
    def create_order(body: WorkOrderInput, db: Session = Depends(get_session), user: User = Depends(dispatcher_only)):
        if body.assigned_to is not None:
            tech = db.get(User, body.assigned_to)
            if not tech or tech.role != "technician" or not tech.active:
                raise HTTPException(422, "Invalid technician")
        order = WorkOrder(**body.model_dump())
        db.add(order); db.flush()
        record_audit(db, user.username, "work_order", order.id, "created", body.model_dump())
        db.commit(); db.refresh(order)
        return order

    @app.patch("/api/work-orders/{order_id}", response_model=OrderOutput, tags=["work orders"])
    def update_order(order_id: int, body: WorkOrderPatch, db: Session = Depends(get_session), user: User = Depends(get_user)):
        order = db.get(WorkOrder, order_id)
        if not order:
            raise HTTPException(404, "Work order not found")
        can_access(order, user)
        fields = body.model_fields_set
        if not fields:
            raise HTTPException(422, "No fields to update")
        if user.role != "dispatcher" and fields - {"status"}:
            raise HTTPException(403, "Technicians can only update work order status")
        if "assigned_to" in fields and body.assigned_to is not None:
            tech = db.get(User, body.assigned_to)
            if not tech or tech.role != "technician" or not tech.active:
                raise HTTPException(422, "Invalid technician")
        if "status" in fields and body.status is not None and body.status != order.status:
            next_status = {"Open": "In Progress", "In Progress": "Resolved", "Resolved": None}[order.status]
            if body.status != next_status:
                raise HTTPException(409, f"Invalid transition: {order.status} to {body.status}")
        changes = body.model_dump(exclude_unset=True)
        for key, value in changes.items():
            if key == "status" and value is None:
                raise HTTPException(422, "Status may not be null")
            if key == "priority" and value is None:
                raise HTTPException(422, "Priority may not be null")
            setattr(order, key, value)
        record_audit(db, user.username, "work_order", order.id, "updated", changes)
        db.commit(); db.refresh(order)
        return order

    @app.post("/api/work-orders/{order_id}/incidents", response_model=IncidentOutput, status_code=201, tags=["incidents"])
    def create_incident(order_id: int, body: IncidentInput, db: Session = Depends(get_session), user: User = Depends(get_user)):
        order = db.get(WorkOrder, order_id)
        if not order:
            raise HTTPException(404, "Work order not found")
        can_access(order, user)
        incident = Incident(work_order_id=order.id, created_by=user.id, **body.model_dump())
        db.add(incident); db.flush()
        record_audit(db, user.username, "incident", incident.id, "reported", {"order": order.id, "severity": incident.severity})
        db.commit(); db.refresh(incident)
        # Optional AWS SES training exercise. Sending failures never roll back recorded incidents.
        result = send_incident_alert(settings, order, incident)
        if result == "failed":
            logger.warning("incident=%s saved=true notification=failed", incident.id)
        return incident

    @app.get("/api/incidents", response_model=list[IncidentOutput], tags=["incidents"])
    def incidents(db: Session = Depends(get_session), user: User = Depends(get_user)):
        stmt = select(Incident)
        if user.role != "dispatcher":
            stmt = stmt.join(WorkOrder, WorkOrder.id == Incident.work_order_id).where(WorkOrder.assigned_to == user.id)
        return db.scalars(stmt.order_by(Incident.id.desc()).limit(100)).all()

    @app.get("/api/metrics", tags=["information"])
    def metrics(db: Session = Depends(get_session), _: User = Depends(dispatcher_only)):
        status_counts = dict(db.execute(select(WorkOrder.status, func.count(WorkOrder.id)).group_by(WorkOrder.status)).all())
        return {"total": sum(status_counts.values()), "by_status": {k: status_counts.get(k, 0) for k in ["Open", "In Progress", "Resolved"]},
                "incident_count": db.scalar(select(func.count(Incident.id)))}

    @app.get("/api/audit", tags=["information"])
    def audit(db: Session = Depends(get_session), _: User = Depends(dispatcher_only)):
        rows = db.scalars(select(AuditEvent).order_by(AuditEvent.id.desc()).limit(40)).all()
        return [{"id": x.id, "actor": x.actor, "action": x.action, "entity": x.entity, "entity_id": x.entity_id, "created_at": x.created_at.isoformat()} for x in rows]

    @app.post("/api/work-orders/{order_id}/evidence", status_code=201, tags=["integrations"])
    async def upload_evidence(order_id: int, file: UploadFile = File(...), db: Session = Depends(get_session), user: User = Depends(get_user)):
        order = db.get(WorkOrder, order_id)
        if not order:
            raise HTTPException(404, "Work order not found")
        can_access(order, user)
        if not settings.s3_bucket:
            raise HTTPException(503, "S3 training bucket not configured")
        if file.content_type not in {"image/jpeg", "image/png", "application/pdf"}:
            raise HTTPException(415, "Only JPEG, PNG or PDF evidence is accepted")
        raw = await file.read(2 * 1024 * 1024 + 1)
        if len(raw) > 2 * 1024 * 1024:
            raise HTTPException(413, "Evidence exceeds 2MB limit")
        key = f"training/{settings.project_code.lower()}/orders/{order.id}/{uuid.uuid4().hex}"
        try:
            boto3.client("s3", region_name=settings.aws_region).put_object(Bucket=settings.s3_bucket,
                Key=key, Body=raw, ContentType=file.content_type, ServerSideEncryption="AES256")
        except (BotoCoreError, ClientError, Exception) as exc:
            logger.warning("evidence_upload_failed type=%s", type(exc).__name__)
            raise HTTPException(502, "Evidence storage unavailable")
        record_audit(db, user.username, "work_order", order.id, "evidence_uploaded", {"s3_key": key})
        db.commit()
        return {"status": "stored", "object_key": key}  # no public object URL

    return app


app = create_app()
