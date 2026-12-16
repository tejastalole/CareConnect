def register(client,email="patient@test.com"):
    return client.post("/api/v1/auth/register",json={"full_name":"Test Patient","email":email,"phone":"9999999999","password":"StrongPass123"})

def test_health(client):
    assert client.get("/").status_code==200
    assert client.get("/health").json()=={"status":"ok"}

def test_register_and_duplicate(client):
    assert register(client).status_code==201
    assert register(client).status_code==409

def test_login_and_profile(client):
    register(client)
    r=client.post("/api/v1/auth/login",data={"username":"patient@test.com","password":"StrongPass123"})
    assert r.status_code==200
    token=r.json()["access_token"]
    me=client.get("/api/v1/users/me",headers={"Authorization":f"Bearer {token}"})
    assert me.status_code==200 and me.json()["email"]=="patient@test.com"

def test_invalid_login(client):
    register(client)
    r=client.post("/api/v1/auth/login",data={"username":"patient@test.com","password":"wrong-password"})
    assert r.status_code==401

def test_requires_auth(client):
    assert client.get("/api/v1/users/me").status_code==401

def test_patient_cannot_write_medical_record(client):
    register(client)
    login=client.post("/api/v1/auth/login",data={"username":"patient@test.com","password":"StrongPass123"}).json()
    h={"Authorization":f"Bearer {login['access_token']}"}
    r=client.post("/api/v1/medical-records",headers=h,json={"patient_id":1,"diagnosis":"Synthetic test diagnosis"})
    assert r.status_code==403
