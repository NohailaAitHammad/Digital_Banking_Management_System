from datetime import datetime, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# import app.models
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app
from app.modules.accounts.models import Compte, StatutCompte, TypeCompte
from app.modules.assistant.dependencies import get_assistant_service
from app.modules.assistant.schemas import AssistantResponse
from app.modules.roles.models import Role, RoleName
from app.modules.users.models import StatusUser, User

PASSWORD = "MotDePasse123!"
PASSWORD_HASH = hash_password(PASSWORD)

engine = create_engine(
	"sqlite://",
	connect_args={"check_same_thread": False},
	poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)


class FakeAssistantService:
	"""Évite tout appel réel à l'API LLM pendant les tests."""

	def ask_question_without_stream(self, question):
		return AssistantResponse(answer="Réponse bancaire de test.")

	def ask_question_with_stream(self, question):
		return AssistantResponse(answer="Réponse bancaire de test.")


@pytest.fixture(scope="module")
def seeded():
	Base.metadata.drop_all(bind=engine)
	Base.metadata.create_all(bind=engine)

	session = TestingSession()
	roles = {}
	for role_name in RoleName:
		role = Role(name=role_name)
		session.add(role)
		session.flush()
		roles[role_name] = role

	def add_user(email, role_name, status=StatusUser.ACTIF):
		user = User(
		first_name="Test",
		last_name=role_name.value,
		email=email,
		password=PASSWORD_HASH,
		status=status,
		role_id=roles[role_name].id,
		)
		session.add(user)
		session.flush()
		return user

	admin = add_user("admin@finbank.ma", RoleName.ADMIN)
	gestionnaire = add_user("gestionnaire@finbank.ma", RoleName.GESTIONNAIRE)
	client = add_user("client@finbank.ma", RoleName.CLIENT)
	client2 = add_user("client2@finbank.ma", RoleName.CLIENT)
	blocked = add_user(
		"blocked@finbank.ma", RoleName.CLIENT, status=StatusUser.BLOQUE
	)

	compte_client = Compte(
		numero_compte="COMPTE-CLIENT-1",
		solde=Decimal("1000.00"),
		type_compte=TypeCompte.COURANT,
		statut=StatutCompte.ACTIF,
		date_ouverture=datetime.now(timezone.utc),
		id_user=client.id,
	)
	compte_client2 = Compte(
		numero_compte="COMPTE-CLIENT-2",
		solde=Decimal("500.00"),
		type_compte=TypeCompte.COURANT,
		statut=StatutCompte.ACTIF,
		date_ouverture=datetime.now(timezone.utc),
		id_user=client2.id,
	)
	session.add_all([compte_client, compte_client2])
	session.commit()

	ids = {
		"admin": admin.id,
		"gestionnaire": gestionnaire.id,
		"client": client.id,
		"client2": client2.id,
		"blocked": blocked.id,
		"compte_client": compte_client.id,
		"compte_client2": compte_client2.id,
	}
	session.close()
	return ids


@pytest.fixture(scope="module")
def client(seeded):
	def override_get_db():
		session = TestingSession()
		try:
			yield session
		finally:
			session.close()

	app.dependency_overrides[get_db] = override_get_db
	app.dependency_overrides[get_assistant_service] = (
		lambda: FakeAssistantService()
	)
	with TestClient(app) as test_client:
		yield test_client
	app.dependency_overrides.clear()


def login(client, email):
	response = client.post(
		"/auth/login", json={"email": email, "password": PASSWORD}
	)
	assert response.status_code == 200, response.text
	return response.json()


def auth_header(tokens):
	return {"Authorization": f"Bearer {tokens['access_token']}"}


#  Authentification 
def test_health_is_public(client):
	assert client.get("/health").status_code == 200


def test_login_success(client):
	tokens = login(client, "client@finbank.ma")
	assert tokens["token_type"] == "bearer"
	assert tokens["access_token"]
	assert tokens["refresh_token"]


def test_login_wrong_password_returns_401(client):
	response = client.post(
		"/auth/login",
		json={"email": "client@finbank.ma", "password": "mauvais"},
	)
	assert response.status_code == 401


def test_login_blocked_user_returns_403(client):
	response = client.post(
		"/auth/login",
		json={"email": "blocked@finbank.ma", "password": PASSWORD},
		)
	assert response.status_code == 403


def test_protected_route_without_token_returns_401(client):
	assert client.get("/comptes/").status_code == 401
	assert client.get("/roles/").status_code == 401


def test_protected_route_with_invalid_token_returns_401(client):
	response = client.get(
		"/comptes/",
		headers={"Authorization": "Bearer token.invalide.xxx"},
	)
	assert response.status_code == 401


def test_refresh_token_cannot_be_used_as_access_token(client):
	tokens = login(client, "client@finbank.ma")
	response = client.get(
		"/comptes/",
		headers={"Authorization": f"Bearer {tokens['refresh_token']}"},
	)
	assert response.status_code == 401


def test_refresh_flow(client):
	tokens = login(client, "client@finbank.ma")

	response = client.post(
		"/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
	)
	assert response.status_code == 200
	new_access = response.json()["access_token"]

	response = client.get(
		"/comptes/", headers={"Authorization": f"Bearer {new_access}"}
	)
	assert response.status_code == 200


def test_refresh_with_access_token_returns_401(client):
	tokens = login(client, "client@finbank.ma")
	response = client.post(
		"/auth/refresh", json={"refresh_token": tokens["access_token"]}
	)
	assert response.status_code == 401


# --- RBAC -----------------------------------------------------------------------
def test_public_cannot_create_user(client):
	response = client.post(
		"/auth/?role_name=ADMIN",
		json={
		"first_name": "Eve",
		"last_name": "Test",
		"email": "eve@finbank.ma",
		"password": PASSWORD,
		},
	)
	assert response.status_code == 401


def test_client_cannot_create_user(client):
	tokens = login(client, "client@finbank.ma")
	response = client.post(
		"/auth/?role_name=CLIENT",
		json={
		"first_name": "Eve",
		"last_name": "Test",
		"email": "eve2@finbank.ma",
		"password": PASSWORD,
		},
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


def test_admin_can_create_client(client):
	tokens = login(client, "admin@finbank.ma")
	response = client.post(
		"/auth/?role_name=CLIENT",
		json={
		"first_name": "Sara",
		"last_name": "Test",
		"email": "sara@finbank.ma",
		"password": PASSWORD,
		},
		headers=auth_header(tokens),
	)
	assert response.status_code == 201
	assert response.json()["role"]["name"] == "CLIENT"
	assert "password" not in response.json()


def test_admin_cannot_create_admin(client):
	tokens = login(client, "admin@finbank.ma")
	response = client.post(
		"/auth/?role_name=ADMIN",
		json={
		"first_name": "Eve",
		"last_name": "Test",
		"email": "eve3@finbank.ma",
		"password": PASSWORD,
		},
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


def test_client_cannot_create_account(client, seeded):
	tokens = login(client, "client@finbank.ma")
	response = client.post(
		"/comptes/",
		json={"id_user": seeded["client"], "type_compte": "EPARGNE"},
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


def test_gestionnaire_can_create_and_block_account(client, seeded):
	tokens = login(client, "gestionnaire@finbank.ma")

	response = client.post(
		"/comptes/",
		json={"id_user": seeded["client"], "type_compte": "EPARGNE"},
		headers=auth_header(tokens),
	)
	assert response.status_code == 201
	compte_id = response.json()["id"]

	response = client.patch(
		f"/comptes/{compte_id}/block", headers=auth_header(tokens)
	)
	assert response.status_code == 200
	assert response.json()["statut"] == "BLOQUE"


def test_client_cannot_list_all_users(client):
	tokens = login(client, "client@finbank.ma")
	response = client.get("/users/", headers=auth_header(tokens))
	assert response.status_code == 403


def test_admin_can_list_users(client):
	tokens = login(client, "admin@finbank.ma")
	response = client.get("/users/", headers=auth_header(tokens))
	assert response.status_code == 200
	assert response.json()["total"] >= 5


#  IDOR 
def test_client_only_sees_own_accounts(client, seeded):
	tokens = login(client, "client@finbank.ma")
	response = client.get("/comptes/", headers=auth_header(tokens))
	assert response.status_code == 200
	owners = {item["id_user"] for item in response.json()["items"]}
	assert owners == {seeded["client"]}


def test_client_cannot_read_other_client_account(client, seeded):
	tokens = login(client, "client@finbank.ma")
	response = client.get(
		f"/comptes/{seeded['compte_client2']}",
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


def test_client_deposit_on_own_account(client, seeded):
	tokens = login(client, "client@finbank.ma")
	response = client.post(
		"/transactions/depot",
		json={"id_compte": seeded["compte_client"], "montant": "100.00"},
		headers=auth_header(tokens),
	)
	assert response.status_code == 201
	assert response.json()["type"] == "DEPOT"


def test_client_cannot_withdraw_from_other_account(client, seeded):
	tokens = login(client, "client@finbank.ma")
	response = client.post(
		"/transactions/retrait",
		json={"id_compte": seeded["compte_client2"], "montant": "100.00"},
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


def test_gestionnaire_cannot_make_deposit(client, seeded):
	tokens = login(client, "gestionnaire@finbank.ma")
	response = client.post(
		"/transactions/depot",
		json={"id_compte": seeded["compte_client"], "montant": "100.00"},
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


def test_client_cannot_read_other_history(client, seeded):
	tokens = login(client, "client@finbank.ma")
	response = client.get(
		f"/transactions/compte/{seeded['compte_client2']}/historique",
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


#  Assistant : tous les rôles 
@pytest.mark.parametrize(
	"email",
	["client@finbank.ma", "gestionnaire@finbank.ma", "admin@finbank.ma"],
)
def test_assistant_accessible_to_all_roles(client, email):
	tokens = login(client, email)
	response = client.post(
		"/assistant/ask",
		json={"question": "Comment faire un virement ?"},
		headers=auth_header(tokens),
	)
	assert response.status_code == 200
	assert response.json()["answer"]


def test_assistant_requires_authentication(client):
	response = client.post(
		"/assistant/ask", json={"question": "Comment faire un virement ?"}
	)
	assert response.status_code == 401


#  Affectations (assignments) 
def test_admin_can_create_assignment_and_client_sees_only_own(client, seeded):
	admin_tokens = login(client, "admin@finbank.ma")
	response = client.post(
		"/assignments/",
		json={
		"client_id": seeded["client"],
		"gestionnaire_id": seeded["gestionnaire"],
		},
		headers=auth_header(admin_tokens),
	)
	assert response.status_code == 201, response.text
	assignment_id = response.json()["id"]

	client_tokens = login(client, "client@finbank.ma")
	response = client.get(
		"/assignments/", headers=auth_header(client_tokens)
	)
	assert response.status_code == 200
	assert [item["id"] for item in response.json()["items"]] == [assignment_id]

	other_tokens = login(client, "client2@finbank.ma")
	response = client.get(
		f"/assignments/{assignment_id}", headers=auth_header(other_tokens)
	)
	assert response.status_code == 403


def test_client_cannot_create_assignment(client, seeded):
	tokens = login(client, "client@finbank.ma")
	response = client.post(
		"/assignments/",
		json={
		"client_id": seeded["client2"],
		"gestionnaire_id": seeded["gestionnaire"],
		},
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


#  Utilisateurs : recherche, profil, blocage 
def test_staff_can_search_users_but_client_cannot(client):
	gestionnaire_tokens = login(client, "gestionnaire@finbank.ma")
	response = client.get(
		"/users/search?query=client", headers=auth_header(gestionnaire_tokens)
	)
	assert response.status_code == 200
	assert len(response.json()) >= 2

	client_tokens = login(client, "client@finbank.ma")
	response = client.get(
		"/users/search?query=client", headers=auth_header(client_tokens)
	)
	assert response.status_code == 403


def test_client_can_update_own_profile_but_not_others(client, seeded):
	tokens = login(client, "client@finbank.ma")

	response = client.put(
		f"/users/{seeded['client']}",
		json={"first_name": "Nohaila"},
		headers=auth_header(tokens),
	)
	assert response.status_code == 200
	assert response.json()["first_name"] == "Nohaila"
	# Le statut ne peut pas être modifié via le profil.
	assert response.json()["status"] == "ACTIF"

	response = client.put(
		f"/users/{seeded['client2']}",
		json={"first_name": "Pirate"},
		headers=auth_header(tokens),
	)
	assert response.status_code == 403


def test_blocked_user_loses_access_and_cannot_refresh(client):
	admin_tokens = login(client, "admin@finbank.ma")
	response = client.post(
		"/auth/?role_name=CLIENT",
		json={
			"first_name": "Bloque",
			"last_name": "Test",
			"email": "a-bloquer@finbank.ma",
			"password": PASSWORD,
		},
		headers=auth_header(admin_tokens),
	)
	assert response.status_code == 201
	user_id = response.json()["id"]

	tokens = login(client, "a-bloquer@finbank.ma")
	assert (
		client.get("/comptes/", headers=auth_header(tokens)).status_code
		== 200
	)

	response = client.patch(
		f"/users/block/{user_id}", headers=auth_header(admin_tokens)
	)
	assert response.status_code == 200
	assert response.json()["status"] == "BLOQUE"

	# L'access token déjà émis ne fonctionne plus...
	assert (
		client.get("/comptes/", headers=auth_header(tokens)).status_code
		== 403
	)
	# ...et le refresh non plus.
	response = client.post(
		"/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
	)
	assert response.status_code == 403

	response = client.patch(
		f"/users/unblock/{user_id}", headers=auth_header(admin_tokens)
	)
	assert response.status_code == 200
	assert response.json()["status"] == "ACTIF"


#  Rôles 
def test_roles_reserved_to_admin(client):
	admin_tokens = login(client, "admin@finbank.ma")
	response = client.get("/roles/", headers=auth_header(admin_tokens))
	assert response.status_code == 200
	assert response.json()["total"] == 3

	client_tokens = login(client, "client@finbank.ma")
	response = client.get("/roles/", headers=auth_header(client_tokens))
	assert response.status_code == 403


# Historique et virement en intégration 
def test_client_can_read_own_history(client, seeded):
	tokens = login(client, "client@finbank.ma")
	response = client.get(
		f"/transactions/compte/{seeded['compte_client']}/historique",
		headers=auth_header(tokens),
	)
	assert response.status_code == 200
	assert response.json()["total"] >= 1 
