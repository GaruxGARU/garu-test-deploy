from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    project_code: str = "SAFWA"
    app_env: str = "local"
    release_version: str = "0.1.0"
    database_url: str = "sqlite:///./fieldops.db"
    app_secret: str = ""
    cors_origins: str = "http://127.0.0.1:5173,http://localhost:5173"
    aws_region: str = "ap-southeast-1"
    s3_bucket: str = ""
    ses_from_email: str = ""
    ses_alert_to_email: str = ""
    training_readiness_fail: bool = False
    training_delay_ms: int = 0

    @classmethod
    def from_env(cls):
        return cls(
            project_code=os.getenv("PROJECT_CODE", "SAFWA"),
            app_env=os.getenv("APP_ENV", "local"),
            release_version=os.getenv("RELEASE_VERSION", "0.1.0"),
            database_url=os.getenv("DATABASE_URL", "sqlite:///./fieldops.db"),
            app_secret=os.getenv("APP_SECRET", ""),
            cors_origins=os.getenv("CORS_ORIGINS", "http://127.0.0.1:5173,http://localhost:5173"),
            aws_region=os.getenv("AWS_REGION", "ap-southeast-1"),
            s3_bucket=os.getenv("S3_EVIDENCE_BUCKET", ""),
            ses_from_email=os.getenv("SES_FROM_EMAIL", ""),
            ses_alert_to_email=os.getenv("SES_ALERT_TO_EMAIL", ""),
            training_readiness_fail=os.getenv("TRAINING_READINESS_FAIL", "false").lower() == "true",
            training_delay_ms=int(os.getenv("TRAINING_DELAY_MS", "0")),
        )

    def validate(self):
        if len(self.app_secret) < 32:
            raise ValueError("APP_SECRET must contain at least 32 characters")
        if self.project_code not in {"SAFWA", "DLKS"}:
            raise ValueError("PROJECT_CODE must be SAFWA or DLKS")
        if self.app_env not in {"local", "staging", "production"}:
            raise ValueError("APP_ENV must be local, staging or production")
        if self.app_env == "production" and (self.training_readiness_fail or self.training_delay_ms):
            raise ValueError("Training fault settings are forbidden in production")
        if not 0 <= self.training_delay_ms <= 5000:
            raise ValueError("TRAINING_DELAY_MS must be between 0 and 5000")
        if self.app_env != "local" and self.database_url.startswith("sqlite"):
            raise ValueError("Use a provisioned PostgreSQL database in staging/production")
