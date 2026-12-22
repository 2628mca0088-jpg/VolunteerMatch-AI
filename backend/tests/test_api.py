import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.session import Base, get_db
from app.models import models  # noqa

# Test DB
engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

client = TestClient(app)


def register_volunteer(email="v@test.com", name="Vol User"):
    r = client.post("/api/auth/register", json={"email":email,"password":"Pass@123","full_name":name,"role":"volunteer","city":"Mumbai"})
    assert r.status_code == 200, r.text
    return r.json()

def register_ngo(email="ngo@test.com", name="NGO User", org="Test NGO"):
    r = client.post("/api/auth/register", json={"email":email,"password":"Pass@123","full_name":name,"role":"ngo","city":"Delhi","organization_name":org,"organization_type":"Education","organization_description":"desc","website":"https://x.org"})
    assert r.status_code == 200, r.text
    return r.json()

def login(email, password="Pass@123"):
    r = client.post("/api/auth/login", json={"email":email,"password":password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]

def auth(email, password="Pass@123"):
    return {"Authorization": f"Bearer {login(email,password)}"}


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_register_and_login():
    register_volunteer()
    token = login("v@test.com")
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["role"] == "volunteer"


def test_duplicate_email():
    register_volunteer()
    r = client.post("/api/auth/register", json={"email":"v@test.com","password":"Pass@123","full_name":"X","role":"volunteer"})
    assert r.status_code == 400


def test_volunteer_profile_update_and_completion():
    register_volunteer()
    h = auth("v@test.com")
    r = client.put("/api/volunteers/me/profile", json={"full_name":"Vol User","city":"Mumbai","bio":"I love helping","experience_level":"Beginner","preferred_work_mode":"onsite","skills":["Teaching","Communication"],"interests":["Education"],"availability":[{"day_of_week":"Saturday","start_time":"09:00:00","end_time":"12:00:00"}]}, headers=h)
    assert r.status_code == 200
    data = r.json()
    assert "Teaching" in data["skills"]
    assert data["profile_completion"] > 50


def test_ngo_create_opportunity_and_list():
    register_ngo()
    h = auth("ngo@test.com")
    r = client.post("/api/opportunities", json={"title":"Teach Kids","description":"Help kids learn","cause_category":"Education","required_skills":["Teaching"],"preferred_skills":["Communication"],"volunteers_required":5,"city":"Delhi","work_mode":"onsite","experience_required":"Beginner","is_published":True}, headers=h)
    assert r.status_code == 200, r.text
    opp_id = r.json()["id"]
    r2 = client.get("/api/opportunities", headers=h)
    assert r2.status_code == 200
    assert any(o["id"] == opp_id for o in r2.json())


def test_apply_and_duplicate_prevention():
    register_ngo()
    ngo_h = auth("ngo@test.com")
    opp = client.post("/api/opportunities", json={"title":"Cleanup","description":"Clean park","cause_category":"Environment","required_skills":["Environmental Awareness"],"preferred_skills":[],"volunteers_required":5,"city":"Delhi","work_mode":"onsite","experience_required":"Beginner","is_published":True}, headers=ngo_h).json()
    register_volunteer()
    vh = auth("v@test.com")
    client.put("/api/volunteers/me/profile", json={"skills":["Environmental Awareness"],"interests":["Environment"],"city":"Delhi","experience_level":"Beginner","preferred_work_mode":"onsite","availability":[{"day_of_week":"Saturday","start_time":"09:00:00","end_time":"12:00:00"}]}, headers=vh)
    r = client.post(f"/api/opportunities/{opp['id']}/apply", json={"message":"I want to help"}, headers=vh)
    assert r.status_code == 200
    assert r.json()["match_score"] is not None
    r2 = client.post(f"/api/opportunities/{opp['id']}/apply", json={"message":"again"}, headers=vh)
    assert r2.status_code == 400


def test_matching_recommendations():
    register_ngo()
    ngo_h = auth("ngo@test.com")
    client.post("/api/opportunities", json={"title":"Teach Math","description":"Teach kids math","cause_category":"Education","required_skills":["Teaching","Communication"],"preferred_skills":[],"volunteers_required":2,"city":"Mumbai","work_mode":"onsite","experience_required":"Beginner","is_published":True}, headers=ngo_h)
    register_volunteer()
    vh = auth("v@test.com")
    client.put("/api/volunteers/me/profile", json={"skills":["Teaching","Communication"],"interests":["Education"],"city":"Mumbai","experience_level":"Beginner","preferred_work_mode":"onsite","availability":[{"day_of_week":"Saturday","start_time":"09:00:00","end_time":"12:00:00"}]}, headers=vh)
    r = client.get("/api/matching/recommendations", headers=vh)
    assert r.status_code == 200
    recs = r.json()
    assert len(recs) >= 1
    assert recs[0]["match_score"] >= 50
    assert "breakdown" in recs[0]


def test_ngo_application_ranking_and_status():
    register_ngo()
    ngo_h = auth("ngo@test.com")
    opp = client.post("/api/opportunities", json={"title":"Teach","description":"Teach","cause_category":"Education","required_skills":["Teaching"],"preferred_skills":[],"volunteers_required":2,"city":"Delhi","work_mode":"onsite","experience_required":"Beginner","is_published":True}, headers=ngo_h).json()
    # volunteer 1 good match
    register_volunteer("v1@test.com","Good Match")
    v1 = auth("v1@test.com")
    client.put("/api/volunteers/me/profile", json={"skills":["Teaching"],"interests":["Education"],"city":"Delhi","experience_level":"Beginner","preferred_work_mode":"onsite","availability":[{"day_of_week":"Monday","start_time":"09:00:00","end_time":"12:00:00"}]}, headers=v1)
    client.post(f"/api/opportunities/{opp['id']}/apply", json={"message":"hi"}, headers=v1)
    # volunteer 2 weaker
    register_volunteer("v2@test.com","Weak Match")
    v2 = auth("v2@test.com")
    client.put("/api/volunteers/me/profile", json={"skills":["Cooking"],"interests":["Environment"],"city":"Chennai","experience_level":"Beginner","preferred_work_mode":"remote","availability":[{"day_of_week":"Sunday","start_time":"09:00:00","end_time":"12:00:00"}]}, headers=v2)
    client.post(f"/api/opportunities/{opp['id']}/apply", json={"message":"hi"}, headers=v2)

    r = client.get("/api/ngos/applications", headers=ngo_h)
    assert r.status_code == 200
    apps = r.json()
    assert len(apps) == 2
    assert apps[0]["match_score"] >= apps[1]["match_score"]
    # accept top
    r2 = client.post(f"/api/ngos/applications/{apps[0]['id']}/status", json={"status":"accepted"}, headers=ngo_h)
    assert r2.status_code == 200


def test_task_flow():
    register_ngo()
    ngo_h = auth("ngo@test.com")
    register_volunteer()
    vh = auth("v@test.com")
    # get volunteer profile id via me
    # create task assigned to volunteer (id 1 in this fresh db)
    r = client.post("/api/tasks", json={"title":"Do thing","description":"desc","priority":"high","volunteer_id":1}, headers=ngo_h)
    assert r.status_code == 200
    task_id = r.json()["id"]
    r2 = client.get("/api/tasks", headers=vh)
    assert any(t["id"]==task_id for t in r2.json())
    r3 = client.put(f"/api/tasks/{task_id}", json={"status":"completed","completion_notes":"Done"}, headers=vh)
    assert r3.status_code == 200
    assert r3.json()["status"] == "completed"


def test_admin_overview_requires_admin():
    register_volunteer()
    vh = auth("v@test.com")
    r = client.get("/api/admin/overview", headers=vh)
    assert r.status_code == 403
