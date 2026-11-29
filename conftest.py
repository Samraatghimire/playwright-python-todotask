import os
import uuid
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:5173")
API_URL = os.getenv("API_URL", "http://127.0.0.1:3001/api")
MAILPIT_URL = os.getenv("MAILPIT_URL", "http://127.0.0.1:8025/api/v1")
PASSWORD = "TestUser@123"


def random_email(prefix="qa"):
    return f"{prefix}_{uuid.uuid4().hex[:6]}@example.test"


def create_user(email, password):
    # 1. Request signup OTP
    res = requests.post(f"{API_URL}/auth/signup/request", json={"email": email, "password": password})
    assert res.status_code == 202, f"Signup request failed: {res.text}"
    data = res.json()

    # 2. Get OTP from local response or Mailpit
    if data["delivery"]["channel"] == "local":
        otp = data["delivery"]["code"]
    else:
        msgs = requests.get(f"{MAILPIT_URL}/messages").json()["messages"]
        msg_id = next(m["ID"] for m in msgs if email in str(m["To"]))
        body = requests.get(f"{MAILPIT_URL}/message/{msg_id}").json()["Text"]
        otp = "".join(ch for ch in body if ch.isdigit())[:6]

    # 3. Verify OTP
    verify = requests.post(f"{API_URL}/auth/signup/verify", json={"challengeId": data["challengeId"], "code": otp})
    assert verify.status_code == 201, f"OTP verify failed: {verify.text}"

    # 4. Sign in to get bearer token
    login = requests.post(f"{API_URL}/auth/signin", json={"email": email, "password": password})
    assert login.status_code == 200
    return login.json()


@pytest.fixture(scope="session")
def test_accounts():
    # First account on a fresh DB becomes ADMIN; second becomes VIEWER
    admin = create_user(random_email("admin"), PASSWORD)
    assert admin["user"]["role"] == "ADMIN", "Reset backend DB first (npm run db:reset && npm run db:setup)"

    viewer = create_user(random_email("viewer"), PASSWORD)
    assert viewer["user"]["role"] == "VIEWER"

    return {"admin": admin, "viewer": viewer, "password": PASSWORD}




@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {
        **browser_type_launch_args,
        "args": ["--start-maximized"],
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "no_viewport": True,
    }