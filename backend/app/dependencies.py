from collections.abc import Generator

from sqlalchemy.orm import Session

from app.database import session_local

def get_db() -> Generator[Session, None, None]:
    with session_local() as db:
        yield db