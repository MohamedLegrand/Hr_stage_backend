import os
import time
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from app.auth.router import router as auth_router
from app.documents.router import router as documents_router
from app.paiement.router import router as paiement_router
from app.preinscription.router import router as preinscription_router
from app.stagiaire.router import router as stagiaire_router
from app.admin.router import router as admin_router
from app.messages.router import router as messages_router

# Configuration des logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

os.makedirs("uploads/documents", exist_ok=True)

app = FastAPI(title="Hr Stage API", version="1.0.0")

# Middleware de monitoring — défini EN PREMIER pour qu'il soit enveloppé par CORS
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        if process_time > 1:
            logger.warning(f"Slow request: {request.method} {request.url.path} took {process_time:.2f}s")
        return response
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# CORS — ajouté EN DERNIER pour être le middleware le plus externe
# Ainsi ses headers sont toujours présents, même sur les réponses d'erreur
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    max_age=3600,
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth_router, prefix="/auth", tags=["Authentification"])
app.include_router(stagiaire_router, prefix="/stagiaire", tags=["Stagiaire"])
app.include_router(documents_router, prefix="/documents", tags=["Documents"])
app.include_router(paiement_router, prefix="/paiement", tags=["Paiement"])
app.include_router(preinscription_router, prefix="/preinscription", tags=["Préinscription"])
app.include_router(admin_router, prefix="/admin", tags=["Admin"])
app.include_router(messages_router, prefix="/messages", tags=["Messages"])

@app.get("/")
def root():
    return {"message": "Hr Stage API is running"}