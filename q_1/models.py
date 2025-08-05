from sqlalchemy import Column, Integer, String, Float, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
import redis

Base = declarative_base()

class Restaurant(Base):
    __tablename__ = 'restaurants'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    cuisine = Column(String)
    rating = Column(Float)
    location = Column(String)

    def __repr__(self):
        return f"<Restaurant(name={self.name}, cuisine={self.cuisine}, rating={self.rating}, location={self.location})>"

# Database setup
DATABASE_URL = "sqlite:///./test.db"  # Change to your database URL
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create the database tables
def init_db():
    Base.metadata.create_all(bind=engine)

# Redis setup
def init_redis():
    redis_client = redis.Redis(host='localhost', port=6379, db=0)
    FastAPICache.init(RedisBackend(redis_client), prefix="fastapi-cache")

# Initialize database and Redis
if __name__ == "__main__":
    init_db()
    init_redis()