import uuid
from playwright.sync_api import Page, expect
from conftest import PASSWORD, random_email
from pages.app_pages import LoginPage, TaskBoardPage


def test_signup_otp_and_login(page: Page, test_accounts):
    email = random_email("new")
    login_page = LoginPage(page)
    board = TaskBoardPage(page)

    login_page.open()
    login_page.sign_up_and_verify(email, PASSWORD)
    expect(page.get_by_role("status")).to_contain_text("Account verified")

    login_page.login(email, PASSWORD)
    board.verify_logged_in(email, "VIEWER")


def test_admin_create_edit_filter_and_delete_task(page: Page, test_accounts):
    admin_email = test_accounts["admin"]["user"]["email"]
    login_page = LoginPage(page)
    board = TaskBoardPage(page)

    login_page.open()
    login_page.login(admin_email, PASSWORD)
    board.verify_logged_in(admin_email, "ADMIN")

    title = f"Task_{uuid.uuid4().hex[:5]}"
    updated_title = f"{title}_Updated"

    # 1. Create
    board.create_task(title, description="Test description", status="TODO")
    expect(board.get_task_card(title)).to_be_visible()

    # 2. Edit to IN_PROGRESS
    board.edit_task(title, updated_title, "IN_PROGRESS")
    expect(board.get_task_card(updated_title)).to_be_visible()
    expect(board.get_task_card(updated_title).locator(".badge")).to_have_text("In progress")

    # 3. Filter
    page.get_by_label("Filter by status").select_option("IN_PROGRESS")
    expect(board.get_task_card(updated_title)).to_be_visible()
    page.get_by_label("Filter by status").select_option("all")

    # 4. Cancel delete, then Confirm delete
    board.delete_task(updated_title, confirm=False)
    expect(board.get_task_card(updated_title)).to_be_visible()

    board.delete_task(updated_title, confirm=True)
    expect(board.get_task_card(updated_title)).to_have_count(0)
