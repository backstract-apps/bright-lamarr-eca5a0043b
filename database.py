

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-24768d4db80a4ebeb19f3c7c24aac24f-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA4NDAwODAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhMjU3LTE4MDEtNzc0YS04NDA5LWVmMjJiODU5OGYxNSJdfSwicnciOnsibnMiOlsiMDE5ZWEyNTctMTgwMS03NzRhLTg0MDktZWYyMmI4NTk4ZjE1Il19fSwicmlkIjoiMTgwMDEyZjUtNzhjMy00ZjEzLWI0YzktYWViYjllMDJlN2UzIn0.kK7jUTEGmBY9dT4bpbPsMkaBXxNIReKgx2ds8Zix_QtwpqCj9KHr2OzwCVRyqip_hjDdOuBcoSFAvRC7aoIuBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

