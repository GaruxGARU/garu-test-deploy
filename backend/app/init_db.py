import os
from sqlalchemy import create_engine
from .config import Settings
from .bootstrap import initialize


def main():
    settings = Settings.from_env(); settings.validate()
    engine = create_engine(settings.database_url)
    initialize(engine, demo=os.getenv("SEED_DEMO", "false").lower() == "true")
    print(f"Database initialized for {settings.project_code} ({settings.app_env}); demo seed={os.getenv('SEED_DEMO', 'false')}")


if __name__ == "__main__":
    main()
