
from fastapi import FastAPI
from .db import Base, engine, SessionLocal
from .models.entities import User
from .auth import hash_password
from .api.routes import router

Base.metadata.create_all(bind=engine)
app=FastAPI(title="TE AI Customer Support API", version="1.0.0")
app.include_router(router)

@app.on_event("startup")
def seed_admin():
    db=SessionLocal()
    if not db.query(User).filter(User.username=="admin").first():
        db.add(User(username="admin",password_hash=hash_password("Admin123!"),role="admin"))
        db.commit()
    db.close()
