import uuid
import requests
from playwright.sync_api import Browser, expect
from conftest import API_URL, BASE_URL, PASSWORD
from pages.app_pages import LoginPage, TaskBoardPage


def test_admin_and_viewer_permissions(browser: Browser, test_accounts):
    admin_email = test_accounts["admin"]["user"]["email"]
    viewer_email = test_accounts["viewer"]["user"]["email"]

    # Separate browser contexts for ADMIN and VIEWER
    admin_ctx = browser.new_context()
    viewer_ctx = browser.new_context()
    admin_page = admin_ctx.new_page()
    viewer_page = viewer_ctx.new_page()

    LoginPage(admin_page).open()
    LoginPage(admin_page).login(admin_email, PASSWORD)

    LoginPage(viewer_page).open()
    LoginPage(viewer_page).login(viewer_email, PASSWORD)

    # VIEWER cannot see New task button
    expect(viewer_page.get_by_role("button", name="New task")).to_have_count(0)

    # ADMIN creates a task; VIEWER sees it after refresh
    title = f"Shared_{uuid.uuid4().hex[:5]}"
    TaskBoardPage(admin_page).create_task(title)
    viewer_page.get_by_role("button", name="Refresh shared tasks").click()
    expect(TaskBoardPage(viewer_page).get_task_card(title)).to_be_visible()

    # VIEWER cannot create/delete via API (403 Forbidden)
    v_headers = {"Authorization": f"Bearer {test_accounts['viewer']['token']}"}
    assert requests.post(f"{API_URL}/tasks", json={"title": "Blocked"}, headers=v_headers).status_code == 403

    admin_ctx.close()
    viewer_ctx.close()


def test_two_tabs_session_switch_and_logout(browser: Browser, test_accounts):
    admin_email = test_accounts["admin"]["user"]["email"]
    viewer_email = test_accounts["viewer"]["user"]["email"]

    ctx = browser.new_context()
    tab1 = ctx.new_page()
    LoginPage(tab1).open()
    LoginPage(tab1).login(admin_email, PASSWORD)

    # Add second account in same browser
    tab1.get_by_role("button", name="Add account").click()
    LoginPage(tab1).login(viewer_email, PASSWORD)
    TaskBoardPage(tab1).verify_logged_in(viewer_email, "VIEWER")

    # Open Tab 2 and switch back to ADMIN
    tab2 = ctx.new_page()
    tab2.goto(BASE_URL)
    tab2.get_by_label("Active browser session").select_option(label=f"{admin_email} — ADMIN")
    TaskBoardPage(tab2).verify_logged_in(admin_email, "ADMIN")

    # Sign out VIEWER in Tab 1 -> Tab 2 ADMIN remains active
    tab1.get_by_role("button", name="Sign out this account").click()
    TaskBoardPage(tab1).verify_logged_in(admin_email, "ADMIN")

    # Invalid token gets 401
    assert requests.get(f"{API_URL}/auth/me", headers={"Authorization": "Bearer badtoken"}).status_code == 401
    ctx.close()
