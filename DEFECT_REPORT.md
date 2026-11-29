# BUG-001: ADMIN cannot delete a task with status DONE (`409 TASK_DELETE_CONFLICT`)

| Field | Details |
|---|---|
| **Severity** | Medium — completed tasks cannot be deleted, so the shared board keeps growing (workaround exists) |
| **Area** | Backend task deletion (`DELETE /api/tasks/:id`) and dashboard delete flow |
| **Automated Repro** | `tests/test_bug_report.py` (`pytest -m seeded_defect`) |

## Environment
- Dohoro Task Desk (`qa-assessment` branch)
- Frontend: `http://127.0.0.1:5173`
- API: `http://127.0.0.1:3001/api`
- Browser: Chromium (Playwright)

## Preconditions
- A verified `ADMIN` account exists (first verified account on a fresh database).
- Signed in as `ADMIN`.
- At least one task exists with status `DONE`.

## Steps to Reproduce

### UI
1. Sign in as the `ADMIN` user.
2. Click **New task**, enter a title, set **Status** to **Done** (`DONE`), and click **Create task**.
3. Click **Delete** on the newly created task card.
4. Click **Confirm delete**.

### API (`curl`)
```bash
BASE=http://127.0.0.1:3001/api
TOKEN=<admin bearer token from POST /auth/signin>

# 1. Create a DONE task
curl -s -X POST "$BASE/tasks" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"title":"DoneBug","status":"DONE"}'

# 2. Attempt to delete it
curl -i -X DELETE "$BASE/tasks/<task-id>" -H "Authorization: Bearer $TOKEN"
```

## Expected Result
Per `qa/docs/api.md`, an `ADMIN` should be able to delete a task in **any** status:
- **API:** `204 No Content` and the task is removed.
- **UI:** Task disappears from the list and `"Task deleted."` is shown.

## Actual Result
- **API:** Returns `409 Conflict`:
  ```json
  { "code": "TASK_DELETE_CONFLICT", "error": "This task cannot be deleted." }
  ```
- **UI:** Shows error banner `"This task cannot be deleted."` and the task stays on the board.
- Changing the task back to `TODO` or `IN_PROGRESS` allows deletion, confirming the block is specific to `DONE`.

## Root Cause
In `qa/backend/src/services/task.service.ts` (lines 45–47):
```ts
if (task.status === TaskStatus.DONE) {
  throw new AppError(409, 'TASK_DELETE_CONFLICT', 'This task cannot be deleted.')
}
```
`taskService.delete` explicitly rejects tasks with `status === TaskStatus.DONE`, contradicting the documented contract in `qa/docs/api.md`.

## Evidence & Regression Reference
- `tests/test_bug_report.py::test_api_cannot_delete_done_task` — fails asserting `204` (receives `409`).
- `tests/test_bug_report.py::test_ui_cannot_delete_done_task` — fails asserting task card count is `0`; saves failure screenshot and Playwright trace under `test-results/`.
- Inspect trace with `playwright show-trace test-results/<test-folder>/trace.zip` and report in `reports/report.html`.
