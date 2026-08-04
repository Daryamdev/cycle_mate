import pytest
import uuid
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)




def test_register_user_success():
    
    random_email = f"user_{uuid.uuid4().hex[:6]}@example.com"

    response = client.post(
        "/register/",
        data={"email": random_email, "password": "strongpassword123"},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/login_page"


def test_login_success_and_sets_cookie():
    
    response = client.post(
        "/login",
        data={
            "email": "testuser@example.com",
            "password": "strongpassword123"
        },
        follow_redirects=False
    )
    
   
    assert response.status_code == 303
    assert response.headers["location"] == "/"
    
    
    assert "access_token" in response.cookies
    assert response.cookies["access_token"] is not None