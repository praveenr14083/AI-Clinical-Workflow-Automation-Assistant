from fastapi import FastAPI
from core.database import Base, engine

from modules.auth.routes import router as auth_router
from modules.users.routes import router as users_router
from modules.patients.routes import router as patients_router
from modules.discharge.routes import router as discharge_router
from modules.chat.routes import router as chat_router

Base.metadata.create_all(engine)

app = FastAPI()

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(patients_router)
app.include_router(discharge_router)
app.include_router(chat_router)
