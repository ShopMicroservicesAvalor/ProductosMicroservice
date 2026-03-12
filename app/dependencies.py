from db.database import SessionLocal, SessionLocal_sync
from core.config import settings


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_sync_db():
    db = SessionLocal_sync()
    try:
        yield db
    finally:
        db.close()


# Apartado de la configuracion de rabbitmq
def get_rabbitmq_config():

    return {
        "host": settings.rabbitmq_host,
        "port": settings.rabbitmq_port,
        "user": settings.rabbitmq_user,
        "password": settings.rabbitmq_pass,
    }
