from sqlalchemy import text
from redis import Redis

from app.config import settings
from app.database import engine

def check_postgres():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print(f"PostgreSQL Connected: {result.scalar()}")

def check_redis():
    redis = Redis.from_url(settings.redis_url)
    print(f"Redis Connected: {redis.ping()}")
    redis.close()

if __name__ == "__main__":
    check_postgres()
    check_redis()