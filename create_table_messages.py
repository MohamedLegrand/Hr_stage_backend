"""
Script one-shot : crée la table 'messages' en base.
Lancer une seule fois : python create_table_messages.py
"""
import sys
sys.path.append(".")

from app.core.database import engine, Base
# Tous les modèles doivent être importés pour résoudre les FK
from app.models.user import User  # noqa: F401
from app.models.stagiaire import Stagiaire  # noqa: F401
from app.models.document import Document  # noqa: F401
from app.models.paiement import Paiement  # noqa: F401
from app.models.preinscription import Preinscription  # noqa: F401
from app.models.message import Message  # noqa: F401

Base.metadata.create_all(bind=engine, tables=[Base.metadata.tables["messages"]], checkfirst=True)
print("OK - Table 'messages' creee avec succes.")
