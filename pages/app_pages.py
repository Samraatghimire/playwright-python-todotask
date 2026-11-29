from playwright.sync_api import Page, expect
from conftest import BASE_URL


class LoginPage:
    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.goto(BASE_URL)

    def sign_up_and_verify(self, email: str, password: str):
        self.page.get_by_role("button", name="Create an account").click()
        self.page.get_by_label("Email").fill(email)
        self.page.get_by_label("Password").fill(password)
        self.page.get_by_role("button", name="Send verification code").click()

        otp = self.page.get_by_label("Local OTP").inner_text().strip()
        self.page.get_by_label("Verification code").fill(otp)
        self.page.get_by_role("button", name="Verify account").click()

    def login(self, email: str, password: str):
        self.page.get_by_label("Email").fill(email)
        self.page.get_by_label("Password").fill(password)
        self.page.get_by_role("button", name="Sign in").click()


class TaskBoardPage:
    def __init__(self, page: Page):
        self.page = page

    def verify_logged_in(self, email: str, role: str):
        expect(self.page.get_by_role("heading", name="Dohoro QA Team")).to_be_visible()
        expect(self.page.get_by_text(f"Signed in as {email}")).to_be_visible()
        expect(self.page.locator(".role-badge")).to_have_text(role)

    def create_task(self, title: str, description: str = "", status: str = "TODO"):
        self.page.get_by_role("button", name="New task").click()
        form = self.page.locator('section[aria-labelledby="task-form-title"]')
        form.get_by_label("Title").fill(title)
        if description:
            form.get_by_label("Description (optional)").fill(description)
        form.locator("select").select_option(status)
        form.get_by_role("button", name="Create task").click()

    def get_task_card(self, title: str):
        return self.page.locator("article.task-card").filter(has_text=title)

    def edit_task(self, old_title: str, new_title: str, new_status: str):
        self.get_task_card(old_title).get_by_role("button", name="Edit").click()
        form = self.page.locator('section[aria-labelledby="task-form-title"]')
        form.get_by_label("Title").fill(new_title)
        form.locator("select").select_option(new_status)
        form.get_by_role("button", name="Save changes").click()
        
    def delete_task(self, title: str, confirm: bool = True):
        card = self.get_task_card(title)
        card.get_by_role("button", name="Delete").click()
        if confirm:
            card.get_by_role("button", name="Confirm delete").click()
        else:
            card.get_by_role("button", name="Cancel deletion").click()
