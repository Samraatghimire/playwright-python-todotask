import requests
from playwright.sync_api import Page, expect
from conftest import API_URL, PASSWORD, random_email
from pages.app_pages import LoginPage, TaskBoardPage


def test_invalid_login_shows_error(page: Page, test_accounts):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(test_accounts["admin"]["user"]["email"], "WrongPassword123")
    expect(page.get_by_role("alert")).to_contain_text("Email or password is incorrect.")


def test_signup_and_otp_negative_cases(test_accounts):
    # Password < 8 characters -> 400
    r1 = requests.post(f"{API_URL}/auth/signup/request", json={"email": random_email(), "password": "123"})
    assert r1.status_code == 400

    # Duplicate email -> 409
    r2 = requests.post(f"{API_URL}/auth/signup/request", json={"email": test_accounts["admin"]["user"]["email"], "password": PASSWORD})
    assert r2.status_code == 409

    # Invalid OTP -> 400
    req = requests.post(f"{API_URL}/auth/signup/request", json={"email": random_email(), "password": PASSWORD}).json()
    r3 = requests.post(f"{API_URL}/auth/signup/verify", json={"challengeId": req["challengeId"], "code": "000000"})
    assert r3.status_code == 400


def test_task_validation_boundaries(test_accounts):
    headers = {"Authorization": f"Bearer {test_accounts['admin']['token']}"}

    # Empty title -> 400
    assert requests.post(f"{API_URL}/tasks", json={"title": "   "}, headers=headers).status_code == 400

    # Title > 100 chars -> 400
    assert requests.post(f"{API_URL}/tasks", json={"title": "a" * 101}, headers=headers).status_code == 400

    # Description > 500 chars -> 400
    assert requests.post(f"{API_URL}/tasks", json={"title": "Ok", "description": "b" * 501}, headers=headers).status_code == 400

    # Non-existent task -> 404
    assert requests.get(f"{API_URL}/tasks/invalid-id", headers=headers).status_code == 404


def test_server_error_and_mobile_view(page: Page, test_accounts):
    login_page = LoginPage(page)
    board = TaskBoardPage(page)
    login_page.open()
    login_page.login(test_accounts["admin"]["user"]["email"], PASSWORD)
    board.verify_logged_in(test_accounts["admin"]["user"]["email"], "ADMIN")

    # Mobile screen size
    page.set_viewport_size({"width": 375, "height": 812})
    expect(page.get_by_role("heading", name="Dohoro QA Team")).to_be_visible()

    # Mock 500 error on refresh
    page.route("**/api/tasks", lambda route: route.fulfill(status=500, body='{"error":"Server error"}'))
    page.get_by_role("button", name="Refresh shared tasks").click()
    expect(page.get_by_role("alert")).to_contain_text("Server error")
