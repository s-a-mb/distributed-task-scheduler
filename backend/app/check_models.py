from sqlalchemy.orm import configure_mappers

import app.models
from app.database import Base

configure_mappers()

print("List of registered tables:")
for table_name in Base.metadata.tables:
    print(f"- {table_name}")

print("\nAll SQLAlchemy relationships have been successfully configured.")