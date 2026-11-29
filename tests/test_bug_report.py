import uuid
import pytest
import requests
from playwright.sync_api import Page, expect
from conftest import API_URL, PASSWORD
from pages.app_pages import LoginPage, TaskBoardPage


@pytest.mark.seeded_defect
def test_api_cannot_delete_done_task(test_accounts):
    headers = {"Authorization": f"Bearer {test_accounts['admin']['token']}"}
    task = requests.post(f"{API_URL}/tasks", json={"title": "DoneBug", "status": "DONE"}, headers=headers).json()

    # Contract says any status can be deleted (204), but backend returns 409
    res = requests.delete(f"{API_URL}/tasks/{task['id']}", headers=headers)
    assert res.status_code == 204, f"Expected 204, got {res.status_code}: {res.text}"


@pytest.mark.seeded_defect
def test_ui_cannot_delete_done_task(page: Page, test_accounts):
    admin_email = test_accounts["admin"]["user"]["email"]
    LoginPage(page).open()
    LoginPage(page).login(admin_email, PASSWORD)

    board = TaskBoardPage(page)
    title = f"DoneUI_{uuid.uuid4().hex[:5]}"
    board.create_task(title, status="DONE")
    board.delete_task(title, confirm=True)

    # Contract expects task to be deleted, but UI shows error and keeps task
    expect(board.get_task_card(title)).to_have_count(0)
