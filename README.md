# Dohoro Task Desk — QA Automation

Simple Python + Playwright + Pytest automation suite for **Dohoro Task Desk**, kept strictly inside `qa/automation/`.

## Project Structure

```text
qa/automation/
├── requirements.txt
├── .env.example
├── pytest.ini
├── conftest.py              # Session fixture creating 1 ADMIN and 1 VIEWER user
├── pages/
│   └── app_pages.py         # LoginPage & TaskBoardPage
├── tests/
│   ├── test_functional.py   # Signup + OTP, Login, Task Create/Edit/Filter/Delete
│   ├── test_negative.py     # Invalid login, bad inputs, length limits, 500 error & mobile view
│   ├── test_sessions.py     # ADMIN vs VIEWER permissions & 2-tab session switching
│   └── test_bug_report.py   # Reproduces the DONE-task deletion 409 bug
├── DEFECT_REPORT.md
└── README.md
```

## Prerequisites

- Python 3.10+
- Backend running on `http://127.0.0.1:3001` (`qa/backend`, with `MAILPIT_SETUP=false` for local OTP or Mailpit running on `http://127.0.0.1:8025`)
- Frontend running on `http://127.0.0.1:5173` (`qa/frontend`)
- Fresh backend database before running (`npm run db:reset && npm run db:setup` in `qa/backend`) so the first test user gets the `ADMIN` role

## Setup

```bash
cd qa/automation
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
copy .env.example .env          # macOS/Linux: cp .env.example .env
```

### Environment Variables (`.env`)

| Variable | Default | Purpose |
|---|---|---|
| `BASE_URL` | `http://127.0.0.1:5173` | Frontend URL |
| `API_URL` | `http://127.0.0.1:3001/api` | Backend REST API URL |
| `MAILPIT_URL` | `http://127.0.0.1:8025/api/v1` | Mailpit HTTP API (used when `MAILPIT_SETUP=true`) |

## Running Tests

```bash
# Run all tests (the 2 seeded_defect tests are expected to fail)
pytest

# Run only passing regression tests
pytest -m "not seeded_defect"

# Run only the DONE-task deletion bug reproduction
pytest -m seeded_defect

# Run a single file or test
pytest tests/test_functional.py
pytest tests/test_negative.py::test_invalid_login_shows_error
```

## Debugging & Reports

```bash
# Run with visible browser
pytest --headed

# Run with Playwright Inspector
set PWDEBUG=1 && pytest tests/test_functional.py      # PowerShell: $env:PWDEBUG=1

# Open failure trace
playwright show-trace test-results/<test-folder>/trace.zip
```

- **HTML Report:** `reports/report.html` (generated automatically on every run)
- **Failure Screenshots & Traces:** saved under `test-results/` automatically via `pytest.ini`

## Coverage & Notes

- **Functional:** UI signup + OTP verification (local OTP), login, task create, edit, status filter, cancel delete, confirm delete.
- **Negative:** Invalid login alert, short password (`400`), duplicate email (`409`), invalid OTP (`400`), blank/oversized title & description (`400`), missing task (`404`), mocked `500` server error, narrow mobile viewport (`375x812`).
- **Multi-user & Sessions:** Separate `ADMIN` and `VIEWER` browser contexts, read-only `VIEWER` UI and `403` API write block, shared task visibility after refresh, same-browser 2-tab session switching via **Add account** / **Active browser session**, per-session sign-out, invalid token (`401`).
- **Seeded Defect:** `tests/test_bug_report.py` reproduces BUG-001 (`409 TASK_DELETE_CONFLICT` when deleting `DONE` tasks); see [DEFECT_REPORT.md](DEFECT_REPORT.md).
- **Limitations:** Requires a fresh DB per run so the first user is `ADMIN`; UI signup helper reads the local OTP panel (`MAILPIT_SETUP=false`), while `conftest.py` supports both local OTP and Mailpit.
