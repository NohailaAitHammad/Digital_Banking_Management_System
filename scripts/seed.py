import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv  

load_dotenv()

from sqlalchemy import select

import app.models 
from app.core.database import Base, SessionLocal, engine 
from app.core.security import hash_password 
from app.modules.roles.models import Role, RoleName  
from app.modules.users.models import StatusUser, User 


def main() -> None:
    admin_email = os.getenv("ADMIN_EMAIL", "admin@finbank.ma")
    admin_password = os.getenv("ADMIN_PASSWORD")
    if not admin_password or len(admin_password) < 8:
        raise SystemExit(
            "Définis ADMIN_PASSWORD (8 caractères minimum) dans le .env "
            "ou l'environnement avant de lancer le seed."
        )

    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        roles = {}
        for role_name in RoleName:
            role = session.scalar(
                select(Role).where(Role.name == role_name)
            )
            if role is None:
                role = Role(name=role_name)
                session.add(role)
                session.flush()
                print(f"Rôle créé : {role_name.value}")
            roles[role_name] = role

        admin = session.scalar(
            select(User).where(User.email == admin_email)
        )
        if admin is None:
            admin = User(
                first_name=os.getenv("ADMIN_FIRST_NAME", "Admin"),
                last_name=os.getenv("ADMIN_LAST_NAME", "FinBank"),
                email=admin_email,
                password=hash_password(admin_password),
                status=StatusUser.ACTIF,
                role_id=roles[RoleName.ADMIN].id,
            )
            session.add(admin)
            print(f"Compte ADMIN créé : {admin_email}")
        else:
            print(f"Compte ADMIN déjà existant : {admin_email}")

        session.commit()

    print("Seed terminé. Connecte-toi via POST /auth/login.")


if __name__ == "__main__":
    main()
