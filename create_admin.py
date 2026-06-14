import sys
sys.path.append(".")

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User, UserRole

db = SessionLocal()

admin = User(
    nom="Liebert",
    prenom="Johann",
    email="johann@gmail.com",
    hashed_password=hash_password("123456789"),
    role=UserRole.admin,
    is_active=True
)
db.add(admin)
db.commit()
db.refresh(admin)
print("✓ Admin créé avec succès !")
print(f"  ID    : {admin.id}")
print(f"  Email : {admin.email}")
print(f"  Role  : {admin.role}")
db.close()