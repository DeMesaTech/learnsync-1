# Acceptance status

### 2026-12-05 (Matching teacher table dimensions)
- Matched the teacher-account table width behavior to the student roster table: full available width with an 880px minimum, scrolling within its table region when needed. Both tables use 44px body rows and matching cell padding. Removed inherited vertical margins that had expanded faculty rows to 67px; sortable header buttons now fill their cells and highlight the full cell on hover.
- Frontend production build/type-check and `git diff --check` passed.

### 2026-12-05 (Faculty table sorting and selection)
- Added accessible server-side sorting for Teacher, Email, and College/program, plus row and select-all checkboxes. Selection resets when the faculty search or college filter changes.
- Added confirmed bulk invitation/password-reset link sends and activate/deactivate actions. Inactive accounts are excluded from link sends; status changes preserve account history and report individual failures.
- Faculty sort and college-filter API tests: `2 passed`. Backend Ruff, frontend production build/type-check, targeted ESLint, E2E script syntax check, and `git diff --check` passed.
- A broader targeted run also exercised an existing bulk-link test, which failed on reauthentication after logout (`401 session_expired`); it did not fail on the table-sort assertions. The data-creating admin-lists browser E2E was not run because a disposable database was not confirmed. The build retains the existing Vite large-chunk advisory.

### 2026-12-05 (Admin roster table consistency and sorting)
- Standardized compact cell spacing, typography, action-icon sizing, and 44px body-row heights across the student roster and teacher-account tables while preserving horizontal table scrolling.
- Added accessible ascending/descending header controls for student number, name, and email. Sorting is server-side and remains correct across roster pages; name remains the default order.
- Backend roster sorting and existing paging/search/filter regressions: `2 passed`. Backend Ruff, focused frontend ESLint, frontend build/type-check, E2E script syntax, and `git diff --check` passed.
- The admin-lists browser E2E was not run because it creates records and requires explicit confirmation of a disposable database (`ADMIN_LISTS_E2E_DISPOSABLE=1`). The build retains the existing Vite large-chunk advisory.

### 2026-12-05 (School-year prospectus versions)
- The Prospectus page can switch between the current catalog and draft school-year versions; Settings links directly to each editable draft. Unedited drafts continue to inherit master-catalog changes. The first draft-specific edit or upload snapshots the current catalog, after which that version is isolated and locked once either semester leaves draft status.
- Subject reads, edits, imports, offering creation, and copied offerings now resolve against the selected school-year version. Existing offerings retain their original subject references. Catalog cleanup skips year-specific snapshots.
- Added Alembic revision `5b7f0a2e9c41`. Backend tests exercise migration upgrade, inheritance/fork behavior, version isolation, term locking, import scope, offering resolution/copying, and snapshot cleanup preservation.
- Backend academic/import/cleanup tests: `92 passed, 3 deselected`; the three deselected tests fail independently of this change in the unfiltered run (two expect superseded title-case display names; one calls `make_account` with unsupported `student_number`). The unfiltered run reported 91 passed and those same 3 failures.
- Backend Ruff, targeted frontend ESLint, frontend production build/type-check, and `git diff --check` passed. The existing Vite large-chunk advisory remains. Browser E2E was not run.

### 2026-12-05 (Original font scale and manual semester activation)
- Removed the root-level `zoom: .9` so the app returns to its original 16px body font size.
- School-year creation continues to produce a draft year with two draft semesters. Administrators can now edit the year label/date range and both semester names/date ranges atomically while both semesters are draft.
- Added an audited manual activation action for draft/scheduled semesters. Activation is allowed before the start date but not after the end date, requires no other active semester, and is no longer triggered by date reconciliation. Active semesters still auto-close after their end date; unactivated drafts remain draft.
- `backend/tests/test_academics.py tests/test_main.py`: 56 passed. Backend Ruff passed.
- Frontend production build/type-check and targeted ESLint passed; `git diff --check` passed. The existing Vite large-chunk advisory remains.

### 2026-12-02 (Student and teacher full-name duplicate checks)
- Manual Add Student and Add Teacher requests now reject same-role accounts with matching full name components, case-insensitively and after whitespace normalization. Existing email/student-number checks remain, and the duplicate response includes the submitted full name in both the error message and dialog heading.
- Added backend tests for duplicate names, middle-name distinctions, role scoping, and ensuring a rejected student is not created. Extended the disposable E2E assertions for both dialog headings.
- Frontend production build/type-check and ESLint passed; the E2E script syntax check and `git diff --check` passed. Both focused backend full-name duplicate tests passed.
- The full account and academic test files reported 67 passed and 2 unrelated failures: one invitation test returned `email_unavailable` because SMTP delivery is unavailable in this environment; the bulk-send test's faculty sign-in returned `session_expired` after logout, also reproduced when run alone.
- The self-provisioning admin-lists E2E was not run because it creates records and no disposable database was confirmed. A mocked Playwright response confirmed the Add Teacher dialog heading includes the submitted name on `name_exists`.

### 2026-12-02 (Admin imports and prospectus presentation)
- Add Student now associates duplicate email and student-number conflicts with the corresponding fields; Add Teacher does the same for duplicate email. Server-side uniqueness checks remain authoritative. Teacher-import actions count only new rows and are disabled when none are importable.
- Increased student-management typography while constraining the panel and keeping wide roster columns in their own horizontal scroll region. Renamed the admin navigation entry to Prospectus, updated prospectus operation labels, removed the verbose bulk-assignment total, and redesigned the successful-upload dialog to match the supplied summary layout with a compact Close action and hidden scrollbar that preserves scrolling.
- Extended the disposable admin-lists E2E for duplicate student/teacher identifiers, the reduced assignment summary, and teacher-import count/zero-new states.
- Frontend production build/type-check, ESLint, `node --check frontend/e2e/admin-lists.mjs`, and `git diff --check` passed. The existing Vite large-chunk advisory remains.
- Browser E2E was not run because the admin-lists script requires `ADMIN_LISTS_E2E_DISPOSABLE=1` and creates records. On follow-up, Playwright inspected the authenticated local result dialog and confirmed the Close button is compact (65 x 39.6 rendered pixels at the current browser zoom; 44px CSS minimum height). Full UI visual verification remains incomplete.
- Playwright confirmed the dialog scrollbar is hidden (`scrollbar-width: none`, WebKit scrollbar `display: none`) while overflow remains scrollable; the current dialog has 372px scroll height and 368px client height. `git diff --check` passed.

### 2026-12-02 (Local assessment attachment migration recovery)
- Playwright and backend logs showed faculty dashboard, gradebook, and assessment requests failing because `assessment_revision.attachment_file_id` was missing. The local `learnsync_v2` database was at `f33d4a1c8b92`; `a4b8c2d913e7` was the pending head.
- Backup preflight found one missing referenced upload. Restored it from an existing backup only after its size and SHA-256 matched the database record, then created and verified a database/uploads backup (7,003 rows, 54 referenced files; native `pg_dump` was used because Docker CLI was unavailable).
- Applied the pending migration and verified `a4b8c2d913e7` is current and the column exists. Restarted the local API; health returned 200. Playwright confirmed faculty dashboard, gradebook, and assessment API requests return 200 and the gradebook page loads.

### 2026-12-02 (Locked section year level)
- The Manage Sections dialog now disables the Year Level selector and keeps it bound to the currently selected year-level tab.
- Added an E2E assertion for the disabled selector and its selected value. Frontend build/type-check, ESLint, `node --check frontend/e2e/admin-lists.mjs`, and `git diff --check` passed.
- The full admin-lists E2E was not run because it creates records and is restricted to a confirmed disposable database.

### 2026-12-02 (Date-only semester activation)
- Draft semesters now activate automatically when today's school-local date enters their configured date range; no “Schedule semester” click is required. Drafts that have already passed their end date close without late activation.
- Removed the Settings page's manual scheduling action and updated the calendar lifecycle documentation.
- `backend/tests/test_main.py backend/tests/test_academics.py`: 53 passed, including draft activation on the opening date, future-date boundary, expired draft closure, and starting the calendar worker when the API uses a non-test database. Backend Ruff passed.
- Frontend production build/type-check and ESLint passed. `git diff --check` passed. The build retains the existing large-chunk warning.
- Browser smoke confirmed the scheduling button is absent and the new date-based guidance is visible. The already-running API on port 8001 was started without auto-reload and still returned an in-range draft; it must be restarted to load the updated calendar worker. The shared process was not restarted.
- Browser E2E was not run.

### 2026-12-02 (Assessment editor file attachments)
- Added one optional supported file attachment to each assessment revision. Upload/remove commands are faculty-only, compare-and-swap against the draft counter, and audited; attachment changes invalidate AI review.
- Attachments persist through published history and are copied into a new revision, but not a duplicate assessment. Student downloads require a published, unarchived assessment assigned to the student's enrolled section and past its opening time.
- Added focused coverage for upload, stale-counter conflict, publication, section-scoped download authorization, draft carry-forward, removal, and preserving the old published attachment until an updated revision is published.
- `pytest tests/test_assessments.py tests/test_activities.py -q`: 45 passed. Backend Ruff, frontend build/type-check, frontend ESLint, `alembic show a4b8c2d913e7`, and `git diff --check` passed. The build retains the existing large-chunk warning.
- Full offline migration SQL generation is blocked by pre-existing migration `a62b1d7f90ce`, which calls `.first()` on the offline connection result; `alembic show` confirms the new revision is the active head.
- Browser smoke could not reach the local API (the page showed the server-unavailable state); no authenticated UI interaction was possible.

### 2026-12-02 (FL ENT 213 recoverable setup reset)
- Verified the local offering had no published syllabus, no published learning items or assessments, and no assessment attempts. Its saved syllabus draft contained metadata for a different subject.
- Archived all 19 learning items and 36 assessments through the authenticated local API; no records or uploaded files were hard-deleted. Reset the syllabus draft to a blank outline with the correct FL ENT 213 course metadata, leaving it unpublished.
- Preserved the previous syllabus draft in the browser's recovery storage. Verified the new draft, zero active items/assessments, and that all archived records remain available.
- The VPS was not accessed or changed; a guarded SQL script is to be provided for the user to run after a verified backup and stopping the production API.

### 2026-12-02 (Subject setup-only copying)
- Copying a previous subject now copies only the syllabus outline and grading policy as a draft, plus class meeting days. Lessons, files, links, and assessments (including quiz questions) are not copied.
- Clarified the setup-copy description and the syllabus publish warning for learning materials still linked to removed topics.
- `backend/tests/test_planning.py`: 6 passed. Backend Ruff, frontend ESLint, frontend build/type-check, and `git diff --check` passed. The production build retains the existing large-chunk warning.
- Browser E2E was not run.

### 2026-12-02 (Student import scoping and semester controls)
- Student import dialogs no longer show manual-invitation helper copy. The primary preview table shows new rows only, existing rows are collapsed, error rows have a separate table, and the commit action counts new students only.
- Section-launched imports send the opened section ID; the server filters out rows for other sections and assigns rows without a section to the opened section before staging/commit.
- Removed manual semester activation and reopening. Scheduling at the current date activates through the system reconciler; scheduled terms activate at their start date and ended terms close before a following scheduled semester activates. Manual deactivation is limited to the active Settings card action and requires the signed-in administrator's password; the server verifies and audits it.
- Focused backend import/calendar/workflow tests: 182 passed; 3 previously documented unrelated import-test failures deselected. The targeted closed-term study regression passed (1 passed).
- Frontend production build/type-check, ESLint, backend Ruff, and `git diff --check` passed. The build retains the existing large-chunk warning.
- Browser smoke and browser E2E were not run: the local page opened at `/login`, and no development admin session/credentials were available.

### 2026-12-02 (Student dashboard heading)
- Removed the student dashboard `<h1>` while preserving the student dashboard eyebrow, helper text, date chip and dashboard content.
- Frontend production build/type-check passed.
- Frontend ESLint passed.
- `git diff --check` passed.

### 2026-12-01 (Shared limits and final verification)
- Addressed confirmed technical finding LS-006: rate limiting now uses a Postgres-backed `rate_limit_entry` table and transaction advisory locks instead of process-local in-memory deques.
- Updated login, reset, account-link, anonymous-session, and AI chat callers to pass the active database session into the shared limiter.
- Added migration `f33d4a1c8b92`, applied it explicitly to `learnsync-v2_test`, and verified the test database is at head.
- Passed three limiter regressions covering shared database sessions, issue-report throttling, and AI chat throttling.
- Backend Ruff passed for the changed LS-006 implementation and tests.
- Backup/restore unit tests: 6 passed.
- Frontend production build and ESLint passed; the build retains the existing large-chunk warning.
- Corrected the shared E2E login helper to target `#auth-password` instead of the ambiguous `getByLabel("Password")`.
- E2E sweep and keyboard reruns remain NOT TESTED successfully: browser navigation did not leave `/login` after credential submission. Docker is unavailable, so fresh rehearsal, Docker Postgres/Mailpit, full browser sweeps, restore scripts, and live AI-provider checks remain NOT TESTED.
- The migration was also applied to the currently configured development database when the first Alembic command inherited `DATABASE_URL`; no data was deleted or modified.

### 2026-12-01 (App-wide helper-text density)
- Reduced font size, line height, and spacing for `p.muted` across the app; shortened visible helper copy and put the original longer wording in hover tooltips on existing elements. No info buttons or new tooltip copy remain. Errors, warnings, empty states, privacy notices, and save/recovery statuses stay visible.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing large-chunk warning.
- Checked the live Grading step: the info button is gone and the original attendance-points text is on the legend's hover tooltip. No fields were changed. Skipped browser E2E because the shared setup page contains a saved draft.

### 2026-12-01 (Attendance grading-category mapping)
- Added a Grading-step dropdown that defaults legacy policies to the `attendance` category when present and otherwise stays unset. Attendance and assessment points are pooled in the selected category; its weight applies once. Selecting another category requires removing or rebalancing a positive-weight `attendance` category. The read-only syllabus summary now shows the assignment.
- Added API validation and regression coverage for pooling/weighting, backward compatibility, invalid category keys, old Attendance weight rebalancing, and export of mixed attendance/assessment categories.
- Passed six focused grading, syllabus, assessment, snapshot and export checks; Ruff; frontend build/type-check; ESLint; setup E2E syntax check; and `git diff --check`. The build retains the existing large-chunk warning.
- A broader grading/teaching run found one unrelated failure in `test_inactive_term_blocks_every_teaching_write_but_not_reads` (term reopen returned 200 where the test expects 409); it was left unchanged. The setup E2E was not run because it provisions academic records and requires `SETUP_E2E_DISPOSABLE=1` against a verified disposable database.

### 2026-12-01 (Grading-category allowlist defaults)
- The suggested grading setup now leaves online-quiz and activity category allowlists empty by default. Existing stored selections remain unchanged, and category labels continue to reflect live name/weight edits.
- Planned drafts without a selected category now display a warning to assign one in the assessment editor before grading.
- Added setup E2E assertions for unchecked allowlists, live category-label updates, and drafts created without a quiz/activity category.
- Passed frontend build/type-check, ESLint, E2E script syntax check, and `git diff --check`. The build retains the existing large-chunk warning.
- Did not run the setup E2E because it provisions academic records and requires `SETUP_E2E_DISPOSABLE=1` against a verified disposable database.

### 2026-12-01 (Resilience and API consistency)
- Addressed confirmed technical finding LS-003: grade calculation now loads published assessment revisions and assessment-section targets in bulk instead of issuing one query per assessment for revisions and section mappings.
- Addressed confirmed technical finding LS-004: AI prompt source formatting now tolerates sparse retrieval/test rows without requiring `title` or `locator`.
- Addressed confirmed API consistency finding LS-005: student syllabus projections now include the published syllabus revision `id`, matching the identity exposed by the faculty projection.
- Added a grade-context query-count regression covering five manually-created assessments; it verifies the context stays at a fixed bounded query count.
- Passed three targeted tests for the bulk grade context, sparse study-source rows, and published syllabus replacement projection.
- The earlier Batch 3 focused gradebook suite passed 17 tests. Backend Ruff and `git diff --check` passed.
- No UI, routing, database schema, or architectural structure changed.

### 2026-12-01 (Online quiz no-show scoring)
- Fixed confirmed finding LS-002 in the shared `apply_score` command: online quizzes now allow an explicit score only when no attempt exists, block open attempts, and route submitted attempts to answer correction.
- Updated the gradebook regression test to cover a no-show explicit zero and reject overtyping a submitted attempt in both batch and single-score paths.
- Made the shared backend test fixture use a current-date-containing academic term instead of fixed 2026 term dates, preventing calendar rollover from blocking test setup.
- Passed two targeted assessment tests and one targeted gradebook-edit test covering no-shows, open attempts, submitted attempts, batch saves, and single-score saves.
- Passed Ruff for the implementation and changed tests, plus `git diff --check`.
- Remaining risk: the full backend suite was not rerun in this batch. Existing test-fixture migration and date issues may require further verification before the full suite can serve as a clean baseline.

### 2026-12-01 (XLSX category-header formula protection)
- Fixed confirmed finding LS-001: XLSX grade-export category-group headers now pass through the existing formula-neutralization helper before workbook creation.
- No UI, navigation, API, database, or grading behavior changed; only formula-like header text is prefixed with an apostrophe in generated XLSX files.
- Passed the targeted `test_headers_and_labels_are_formula_protected_too` pytest, Ruff for the modified renderer, and `git diff --check`.
- The Git diff contains only `backend/app/features/exports/render.py`.

### 2026-11-27 (Manual invitations after student and teacher imports)
- Student and teacher import commits now create invited accounts without issuing invitation tokens, queuing background email tasks, or sending mail. The existing per-account invitation actions remain available for administrators to send links manually.
- Import dialogs now state that email is not sent automatically and direct admins to send links from Student Management or Faculty Management.
- Verified student and faculty imports create invited accounts without email or invitation tokens; their manual invitation actions still issue a token and send email. Ran `pytest tests/test_imports.py -q` with three unrelated existing failures deselected: 31 passed, 3 deselected. The full module also has known pre-existing failures for two legacy student display-name expectations and one unsupported `make_account(student_number=...)` argument.
- Frontend build/type-check, ESLint, backend Ruff, and `git diff --check` passed. The build retains its existing Vite large-chunk warning.

### 2026-11-26 (Immediate scheduled-semester activation)
- Clicking a scheduled semester card now activates it immediately through the existing audited server transition; an explicit Activate semester action is also shown, while Edit semester details remains available. Unscheduled drafts retain the edit-card behavior and schedule action; automatic start-date activation remains unchanged.
- Browser verified the card activation control issued `POST /api/terms/{id}/activate` and showed the success message with the activation response stubbed, so no database state was changed. The API tests passed for immediate scheduled-term activation and single-active/previous-term closure safeguards.
- Passed the focused academic activation tests (2 passed), frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.

### 2026-11-26 (Student learning sequence route)
- Fixed both Next-item and earlier-incomplete links on student lesson/file/link detail pages. They now use `/student/offerings/:offeringId/lessons/:itemId`, matching the registered React route instead of the `/classwork/:itemId` not-found route.
- Browser verified the corrected Next link resolves to `/lessons/106f9955-bcb3-423d-8f95-0b51cd8a50c9`; directly opening that route loaded “lesson 5” without the Page not found view. No completion or academic-record action was performed.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.

### 2026-11-26 (Student management confirmation dialogs)
- Section-wide invitation and individual invitation/password-reset sends now ask for confirmation before contacting the existing send handlers. Selected-student bulk sends retain their existing confirmation. Section deletion failures display the server message in a modal instead of inline.
- Browser verified the section-wide prompt showed the pending-invitation count and the individual prompt named the recipient; canceled both without sending. Attempted deletion of BSE 1A with 48 students; the API correctly returned 409 and the refusal reason appeared in the modal. No invitations were sent and no academic records were changed.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.

### 2026-11-25 (Editable subject placement in Edit dialog)
- Enabled year level, semester, and college selectors when editing an existing subject; saving now sends their selected values through the existing subject PATCH endpoint. Existing semester values outside the Add flow's 1/2 options remain selectable. New-subject placement remains locked to its catalog context.
- Browser verified all three selectors are enabled in an existing subject's Edit dialog, changed their selections, then canceled without saving. A fresh page load retained the editable state. Also opened Add subject and verified all three placement selectors remained disabled. No academic records were changed.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning. The existing PATCH schema and command already support these fields, so no backend changes or backend test run were needed.

### 2026-11-25 (Prospectus import back link)
- Restyled back links as outlined secondary pill controls with a 44px CSS minimum target, clear hover feedback, and a visible keyboard focus ring. The prospectus import link now reads “Back to Prospectus.”
- Browser verified the control on `/admin/subjects/import`: pill shape, no underline, hover background/border change, and visible focus outline.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.

### 2026-11-25 (Stream/Classwork icon and status columns)
- Added a dedicated left icon column to Stream and Classwork list tiles. Student Classwork's Up next badge now occupies the right column; titles, metadata, dates, details, and other status/actions remain vertically stacked in the content column.
- Browser verified the announcement icon is left of vertically stacked student Stream content, and at a 390px CSS viewport the Classwork icon, content/statuses, and Up next badge occupy separate left, center, and right columns without page overflow.
- Passed frontend build/type-check, ESLint, and `git diff --check`. Faculty-specific browser verification remains unavailable in the shared student session; the faculty list tiles use the same scoped grid styles. The build retains the existing Vite large-chunk warning.

### 2026-11-25 (Vertical Stream and Classwork tiles)
- Stacked announcement and material tile content vertically across faculty/student Stream and Classwork: icon, title, type/section metadata, date, detail/body, status, and actions. Split timestamps from metadata and stack statuses/actions on separate lines.
- Browser verified Student Stream order and non-overlapping line positions; Student Classwork rows and status chips also stack vertically within each link at a 390px CSS viewport, with no page overflow.
- Faculty-specific browser verification was unavailable in the shared student session; faculty Stream cards and both Classwork roles use the updated scoped styles. Frontend build/type-check, ESLint, and `git diff --check` passed. The build retains the existing Vite large-chunk warning.

### 2026-11-25 (Student pages, report form, and mobile classwork)
- Moved the issue-report form from a dialog into the main report page. Removed the student dashboard next-step hero and the Study buddy link from subject-list cards.
- Student Stream's updates feed now contains announcements only; its separate weekly activity panel remains. Student Classwork removes the description and chapter search, and its category filter uses tabs while preserving `?type=` routes.
- Reworked student classwork item links so each link wraps only its own row; on narrow screens, status chips wrap beneath the item title.
- Browser verified five category tabs, active Quizzes route/filter behavior, no chapter-search control or description, announcements-only feed with the weekly activity panel retained, inline report form with no dialog, no dashboard hero, and no Study buddy subject-card link. At a 390px CSS viewport, document width was 371px and each classwork link stayed within its row.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning. No report was submitted and no academic records were changed.

### 2026-11-25 (Faculty stream, classwork tabs, and attendance layout)
- Faculty Stream now contains announcements only; the published-materials feed and category filter are removed from that route. Faculty Classwork's Material category selector is now a set of tabs.
- Removed numeric attendance entry controls and their validation/state handlers from Grid and One day views. Status marking remains unchanged; existing numeric records stay visible for history and grading. Reduced vertical padding, margins, and action spacing across the attendance workspace.
- Updated the disposable attendance E2E to assert status-only entry controls.
- Browser verified Faculty Stream has the Announcements heading and no published-materials heading; Faculty Classwork has five category tabs, no category select, and the active tab changes on click. Attendance exposes no numeric mode/input; panel padding is 14px top and section gap is 10px.
- Passed frontend build/type-check, ESLint, `node --check frontend/e2e/attendance-grid.mjs`, and `git diff --check`. The build retains the existing Vite large-chunk warning.

### 2026-11-25 (Auto-dismiss college selection tooltip)
- The Add subject college-selection tooltip automatically dismisses after seven seconds; retriggering it resets the timer, and unmounting or changing the college/year clears it.
- Browser verified the tooltip was visible immediately after clicking and absent after waiting 7.2 seconds.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.

### 2026-11-25 (Add-subject college selection prompt)
- Kept Add subject clickable when no active college is selected; clicking it shows an accessible tooltip directing the admin to the College filter above. Selecting an active college clears the tooltip and opens the dialog normally.
- Browser verified the tooltip with “All colleges” selected, then selected an active college and confirmed the Add subject dialog showed the clicked section's year/semester and selected college with all three fields disabled. Canceled without saving.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.

### 2026-11-25 (Contextual subject placement and upload confirmation)
- Locked new-subject year, semester, and college to the active college filter and the selected year/semester section. Clicking Add subject without an active college shows a tooltip directing the admin to the College filter above; the dialog opens only when the college is selected.
- Replaced the separate prospectus upload success view with a catalog-page dialog showing created/skipped counts and warnings. Updated the implementation, architecture, and design-system notes.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.
- Browser verification was blocked because the shared browser redirected `/admin/subjects` to login; no upload or catalog records were changed.

### 2026-11-25 (Gradebook assessment header tooltip)
- Added published assessment deadlines to faculty Gradebook columns. The maximum-points tooltip and accessible column name include the assessment title, due date (or “Not set”), and total points.
- Passed `pytest tests/test_gradebook_edit.py -q` (15 passed), Ruff for changed backend files, frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.
- Pytest initially could not access the shared Windows temp directory; the focused suite passed with an isolated repository-local `--basetemp`. Browser tooltip verification was not completed because the shared page navigated away from Gradebook.

### 2026-11-25 (Gradebook heading and actions row)
- Moved the “Scores and grades” heading into the same row as the Gradebook actions, with buttons aligned to the far right and wrapping at narrow widths.
- Browser verified the heading and toolbar share one row; the toolbar's right edge aligns with the panel's content edge.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.

### 2026-11-25 (Faculty score-entry controls and layout)
- Added a table-level Edit/Save button: score and feedback fields are read-only until Edit is selected, and Save commits changed rows with per-row errors on failure. The section filter is locked while editing; a mobile control remains available when the table header is hidden.
- Aligned the section filter with assessment actions and placed the ungraded filter beside its count/instruction in responsive rows.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The build retains the existing Vite large-chunk warning.
- Browser verification was not completed: a separate tab redirected to login, and the shared page had moved to Gradebook before the edit-mode check. No score data was changed.

### 2026-11-25 (Single-student section enrollment)
- Added an Add student dialog to the selected section controls. It creates an invitation-pending account and active section membership atomically, is available only in an active term, rejects duplicate email/student numbers, and queues invitation delivery after commit.
- Added backend coverage for successful enrollment with optional fields blank, admin-only access, active-term enforcement, and duplicate student numbers. Updated the disposable admin-lists E2E to submit one student and verify enrollment.
- Passed `pytest tests/test_academics.py -q` (46 passed), Ruff for changed backend files, frontend build/type-check, ESLint, `node --check frontend/e2e/admin-lists.mjs`, and `git diff --check`. The build retains the existing Vite large-chunk warning.
- Did not run the admin-lists browser E2E because it creates academic records and requires `ADMIN_LISTS_E2E_DISPOSABLE=1` against a verified disposable database.

### 2026-11-25 (Development database schema sync)
- Diagnosed the Gradebook 500: the configured database was at `ea917a6bd204`, before the attendance-points column required by the app.
- Created a pre-migration database/uploads backup using native PostgreSQL tools; `pg_restore` listing and the app's manifest verification passed. The Docker-based backup script could not run because Docker is unavailable on this machine.
- Updated the backup URL parser to accept both `postgresql://` and `postgresql+psycopg://`, matching supported database URL forms.
- Applied migration `8a6e4c1d9f23` and verified Alembic head. Restarted the API (health endpoint returned 200) and reloaded the existing Gradebook page successfully.
- Port 5173 was already serving the frontend, so it was left running rather than launching a duplicate.

### 2026-11-25 (Syllabus completion dialog)
- After a successful “Publish and finish,” show the completion message and next-step actions in a native modal dialog instead of replacing the setup page with a panel. Closing the dialog returns to syllabus setup.
- Passed frontend build/type-check, ESLint, and `git diff --check`. The Vite build retains its existing large-chunk warning.
- Did not click Publish and finish in the shared browser session because it would publish the current subject's syllabus; the modal interaction was not exercised end-to-end.

### 2026-11-25 (Configurable attendance scoring)
- Added policy-configured attendance maximum, Late and Excused points, numeric marks, gradebook/standing/export support, and validation highlights in grading setup. Legacy policies retain their existing scoring behavior; numeric marks are bounded by the published maximum.
- Fixed student standing and PDF generation to omit attendance columns from assessment lookup; attendance remains available in the separate attendance summary and now reports numeric points.
- Passed the focused backend gate across exports, grading, and attendance: 60 passed, 1 deselected. The deselected `test_headers_and_labels_are_formula_protected_too` fails in an unfiltered run on a formula-protection assertion in the workbook export.
- Passed the four targeted numeric-attendance and standing tests, backend Ruff, frontend build/type-check, ESLint, attendance E2E syntax check, Alembic head check, and `git diff --check`. The Vite build retains the existing large-chunk warning.
- The browser attendance E2E was not run; it requires `ATTENDANCE_E2E_DISPOSABLE=1` and a verified disposable database. A separate teaching test, `test_upload_replaces_published_syllabus_only_after_review_and_keeps_policy`, previously failed with `KeyError: 'id'` in the student syllabus response and was not part of this attendance gate.

### 2026-11-24 (Teacher import completion and Manage Sections dialog)
- Teacher imports now schedule invitations after the account transaction commits, and repeated commits replay the recorded result without duplicating accounts or invitations. The UI shows an explicit in-progress status, recovers a successful commit after a lost response, and replaces the upload form with the result.
- Redesigned Manage Sections with the selected course/year, generated next-section name, pending-section controls, and visible API errors.
- Updated the disposable admin-lists E2E to assert the Manage Sections layout and section-list behavior, while retaining the last-pending-section name restoration check.
- Passed 7 focused student/faculty import tests, backend Ruff, frontend build/type-check, ESLint, `node --check frontend/e2e/admin-lists.mjs`, and `git diff --check`. The build retains the existing Vite large-chunk warning.
- The admin-lists E2E was not run because it creates academic records and requires a disposable database. The integrated browser opened at the login page, so the authenticated dialog and live teacher import could not be visually exercised; the API was not restarted for live verification.

### 2026-11-25 (Session-only section list)
- Manage Sections now lists only names staged while the dialog is open; persisted sections still inform the next generated name but are not shown in this list. Only the last staged section has a remove control.
- Updated the disposable admin-lists E2E to verify existing sections are omitted, newly added sections are listed, and only the last added row can be removed.
- Passed frontend build/type-check, ESLint, `node --check frontend/e2e/admin-lists.mjs`, and `git diff --check`. Browser verified the empty list, generated name, and last-row remove control after staging two names; canceled without saving.
- Reduced the Manage Sections dialog max width from 768px to 560px. Browser screenshot verified the narrower layout; frontend build/type-check and `git diff --check` passed.

### 2026-11-24 (Read-only standalone student management)
- Standalone Student Management now explains that section/student actions require an active semester and links administrators to Settings to manage semester status.
- Frontend build/type-check, ESLint, and `git diff --check` passed.

### 2026-11-24 (Student import completion)
- Student import now returns as soon as the account and enrollment transaction commits; invitation emails are sent by a post-response background task instead of keeping the import button busy while SMTP processes each student.
- Invitation-send failures are logged in aggregate without student email addresses; invited accounts remain recoverable through the existing resend action. The completion screen explains that email delivery is separate from the import.
- Passed the focused deferred-delivery and all-invalid-row tests (2 passed), Ruff, frontend build/type-check, ESLint, and `git diff --check`. Two broader selected import tests also verified the new response but then failed on their pre-existing assertions for the old student display-name format (`Ana Reyes` / `Fine Student` instead of the current normalized `REYES, ANA` / `STUDENT, FINE`).
- Added coverage that the commit returns before invitation delivery and that the background task sends the invitations.
- On the import dialog, the file-upload panel disappears when a preview or result is shown; the commit action uses the shared sticky-dialog footer. The commit button now shows an in-progress label, and a lost response is recovered by checking the persisted import status and replaying its recorded result rather than re-importing students.
- Added idempotent commit-result replay and passed the deferred-delivery, replay, and all-invalid-row tests (3 passed). Browser verified the upload form is absent in preview, the import action is sticky, and a previously completed 195-row import recovers to a success panel; its selected section refreshed to 39 students without duplicate accounts or invitation sends. Frontend build/type-check, ESLint, backend Ruff, and `git diff --check` passed.

### 2026-11-24 (Section list remove control)
- Added a minus control to the last pending section only. Removing it immediately restores that section name as the next generated name.
- Extended the admin-list browser test to cover the last-item control and immediate input update.
- Frontend build/type-check, ESLint, `node --check frontend/e2e/admin-lists.mjs`, and `git diff --check` passed. The browser test was not run because it creates academic records in a disposable database.

### 2026-11-24 (Teacher import and split account names)
- Updated teacher CSV/XLSX imports to accept `first_name`, `middle_name`, `last_name`, and `suffix`; legacy `display_name` inputs remain supported.
- Teacher import previews now edit the account name components and persist them directly on invited accounts.
- Once a preview loads, the upload form is hidden so the preview replaces it.
- The preview replacement change passed frontend build/type-check, ESLint, and `git diff --check`.
- Added API coverage for split-name parsing, normalization, preview, and account persistence.
- Passed 4 focused faculty-import tests, backend Ruff, frontend build/type-check and ESLint, and `git diff --check`. The full `tests/test_imports.py` module had 25 passed and 3 unrelated failures: two student-import assertions expect the old display-name format, and one faculty-import test calls the shared `make_account` helper with an unsupported keyword.
- The integrated browser initially showed the old `display_name` column error because its API process had not reloaded the changes. Restarted the API and frontend services; verified the frontend proxy reaches the API (protected route returns 401) and the refreshed import dialog no longer shows the obsolete error.

### 2026-11-24 (Semester date gaps)
- Removed the school-year creation rule that treated semester boundaries as required to be adjacent.
- Semester ranges may now have enrollment-preparation gaps, while remaining contained within the school year and disallowing overlapping ranges.
- Added a focused backend test for a December end date followed by a January start date.
- Passed 3 focused academic tests, frontend build/type-check, ESLint, and `git diff --check`.

### 2026-11-24 (Setup heading and chapter pagination)
- Removed the redundant subject title heading from the setup wizard because the offering layout already displays it.
- Added standard Previous/Next pagination to the Course coverage chapter editor, showing five chapters per page.
- Passed frontend build/type-check, ESLint, and `git diff --check`.

### 2026-11-24 (AI quiz dialog width)
- Added a dedicated 640px desktop width to the “Draft a quiz with AI” dialog, retaining the existing 24px viewport gutter on narrow screens.
- Passed frontend build/type-check, ESLint, and `git diff --check`.

### 2026-11-24 (Gradebook controls row)
- Combined student search, Section and Period filters, column visibility toggles, and the student count into one compact desktop row, with responsive wrapping for narrower viewports. Section and Student number are unchecked by default.
- Browser verified at the active Gradebook viewport: all controls fit on one row without horizontal overflow; after a fresh load, both visibility toggles are unchecked and both columns are hidden. Frontend build/type-check, ESLint, and `git diff --check` passed.

### 2026-11-23 (Gradebook return action and attendance columns)
- Added an icon-only return action to assessment headers when scores or feedback are unreleased. The existing confirmation remains the gate before students see results; the action is disabled for closed terms and refreshes the Gradebook after release.
- Projected recorded attendance sessions into read-only Gradebook date columns grouped by date and period. Headers use `MM/DD/YY`; each date shows the raw category points (Present 1, Absent 0, Late the configured fraction) with a one-point maximum. The category weight is applied once by the period calculation, not divided across dates. Sections without a session show "n/a"; unmarked and excused entries show no points.
- Added backend coverage for category point mapping, status updates, clearing marks, deleting section sessions, and removing the final attendance column. Extended the disposable Gradebook E2E for header return confirmation, points display, read-only attendance, and opening Setup at Grading.
- Passed: `backend\.venv\Scripts\python.exe -m pytest --basetemp=..\var\pytest-attendance-category-points-20261124 tests\test_gradebook_edit.py tests\test_attendance_grid.py -q` (22 passed), Ruff for changed backend files, frontend build/type-check, ESLint, `node --check frontend\e2e\grades-edit.mjs`, and `git diff --check`.
- The full Gradebook E2E was not run because it creates academic records and requires an explicitly disposable database. Frontend build passed; Vite printed a large-chunk warning.
- Browser computed-style check: the return button and adjacent maximum-score text both measure 42px by 12.8px.
- Browser scroll check confirmed all three header rows stick at 0px, 36px, and 72px within the Gradebook scroller.
- The running API was stale; with approval, restarted it and reloaded the live Gradebook. The saved Nov 25 attendance column and present marks then appeared.
- The previous projection incorrectly displayed a weighted share (for example, `1.43` for a 10% category over seven dates). It now matches the existing attendance-category calculation; backend coverage verifies that adding another date does not change a Present point from 1.
- The Gradebook edit action now opens `/setup?step=grading`, reusing an existing draft or opening a new recoverable draft in the setup wizard. The legacy `?edit=grading` route redirects there, and the obsolete Classwork type tabs are removed from the syllabus page.
- Browser verification after the latest API restart: a Present cell shows `1.00` with the tooltip “Present · 1.00 points.” The Gradebook action opened Setup at Grading with the existing draft and 10% Attendance weight; the legacy URL redirected there and no Classwork type tabs appeared. No category inputs or draft values were changed.

### 2026-11-23 (Gradebook manual columns)
- Added an Add manual grade column control beside Edit scores. Its accessible popover collects title, total score, grading category, and period; successful creation selects that period and refreshes the gradebook.
- Added a faculty-only, atomic endpoint that publishes a manual assessment against the current grading policy. It reuses existing score storage/calculation and flags affected published grades for review; no schema migration is needed.
- Added API coverage for invalid/blank titles, missing required fields, total-score boundaries and precision, missing policy, invalid category/period, role/ownership, and closed terms. Negative and over-maximum scores are rejected; an over-maximum manual score rejects the whole batch, while the exact maximum succeeds.
- Matched the manual-column popover typography to the gradebook table's `.88rem` size.
- Passed: `backend\.venv\Scripts\python.exe -m pytest --basetemp=..\var\pytest-manual-column-error-20261123 tests\test_gradebook_edit.py -q` (13 passed), Ruff for changed backend files, frontend build/type-check, ESLint, `node --check frontend/e2e/grades-edit.mjs`, `git diff --check`, and browser computed-style verification (popover, heading, input, and table all 14.08px).
- E2E now covers recoverable invalid-title and over-limit-score errors plus a maximum-valid score, but was not run because it requires explicit confirmation of a disposable database. No column was created in the shared browser offering.

### 2026-11-23 (Gradebook export popover)
- Moved the Gradebook export form into a popover beside Ready to publish and added PDF/Excel icons to the download buttons. Period, section, publication-basis, preview-warning, and download behavior remain intact.
- Added focused E2E assertions for the trigger, icons, scope controls, and Escape dismissal.
- Passed frontend production build/type-check, ESLint, `node --check frontend/e2e/grades-edit.mjs`, and `git diff --check`.
- Browser verified side-by-side triggers, popover contents and icons, Escape dismissal, switching between export/publish popovers, and outside-click dismissal. The full E2E scenario was not run because it requires explicit confirmation of a disposable database.

### 2026-11-23 (Gradebook exports and compact pager)
- Added the existing audited PDF/XLSX grade export controls to the Gradebook page, retained period/section/publication-basis selection, and included category weights from the current or published policy snapshot in the file metadata.
- Replaced the Gradebook pager's visible Previous/Next text with `<<` and `>>`, keeping accessible Previous/Next page names; other shared pager users retain their existing labels.
- Passed frontend production build/type-check, ESLint, `node --check frontend/e2e/grades-edit.mjs`, backend `tests/test_exports.py` (23 passed), backend Ruff for the export implementation/tests, and `git diff --check`.
- Browser verified the live Gradebook page shows the export controls and compact pager for 206 students. Did not initiate a download on the live offering; actual PDF/XLSX generation and category-weight metadata passed the backend export tests.

### 2026-11-23 (Gradebook category borders)
- Carried the thick accent borders from each weighted category header through assessment headers and every student row; empty-category placeholders receive both edges.
- Added an E2E assertion that the category border remains weighted through all student rows. Passed frontend build/type-check, ESLint, `node --check frontend/e2e/grades-edit.mjs`, and `git diff --check`.
- Browser verified the accent border through the bottom of the visible gradebook table. The full E2E scenario was not run because it requires explicit confirmation of a disposable database.

### 2026-11-23 (Gradebook merged edit-action header)
- In edit mode, the Save/Cancel action bar and its status are placed in one merged sticky header cell above Section, Student number, and Student; the cell span follows the visible detail columns. Read-mode Edit scores placement and tooltip are unchanged.
- Passed frontend production build/type-check, ESLint, `node --check frontend/e2e/grades-edit.mjs`, and `git diff --check`.
- Added E2E assertions for merged-cell placement, header order, dynamic span, and hiding the edit header when edit mode ends. The full scenario was not run because it requires explicit confirmation of a disposable database.
- Not browser-verified: the integrated app opened at the login page, and no authenticated session was available.

### 2026-11-23 (Faculty gradebook compact columns)
- Moved Edit scores into the sticky Section header, with a Student-header fallback when Section is hidden; moved the typing instruction into its tooltip. Assessment names are now tooltip/accessibility labels, maximum points remain visible, and the per-assessment score links were removed.
- Gradebook headers now include every configured policy category in each period; categories without assessments retain blank header/body columns.
- Passed frontend build/type-check, ESLint, `node --check frontend/e2e/grades-edit.mjs`, and `git diff --check`.
- Browser verified the edit-button placement and fallback, its tooltip, hidden assessment titles with accessible names, removed score links, and empty category columns (10 blank headers and 250 blank cells on the current page).
- Added focused assertions to `frontend/e2e/grades-edit.mjs`; the full scenario was not run because it requires explicit confirmation of a disposable database.

### 2026-11-23 (Student lesson detail navigation)
- Removed the duplicate Classwork type navigation from student lesson/file/link detail pages; the subject tabs and Back to Classwork link remain available.
- Passed frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified the shared lesson-detail URL no longer renders the Classwork type navigation while retaining subject tabs, the back link, and lesson content.

### 2026-11-23 (Subject links open Stream by default)
- Updated faculty and student subject-list cards, student dashboard cards, and both roles' sidebar subject shortcuts to open the subject Stream by default; faculty dashboard cards already used Stream. Explicit links to Classwork, grades/results, progress, and Study buddy remain unchanged.
- Passed frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified student dashboard and My Classes subject cards link to Stream, and sidebar subject shortcuts open Stream. Withdrawn-subject cards retain their Results destination.

### 2026-11-23 (Student Classwork selector and mixed Stream)
- Replaced the student Classwork type pills with the same Material category label and options as Faculty Classwork, without counts. All materials is the default when no `type` is selected; category routes, completion filter, chapter search, results, and next-step actions remain available.
- Combined student announcements, published materials, released results, and grades into one newest-first Course updates feed. Announcement bodies and timestamps remain visible, linked materials/results remain actionable, and Learning activity this week stays separate.
- Updated the design system to reflect the shared selector pattern and mixed student Stream.
- Passed frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified the All materials category and All completion defaults, the exact category options, and that selecting Activities retains the `?type=activity` route. The Stream rendered one combined panel, three announcement rows with bodies, 16 chronological entries, no separate Announcements panel, and the weekly activity section.

### 2026-11-23 (Student dashboard tiles and chapter view)
- Made student subject cards full-area links to Classwork or Results and removed the redundant Open link; Progress, Grades & results, and Study buddy links remain independently usable.
- Styled student dashboard to-do, feedback, retry, and course-update rows as full-tile links.
- Removed the student Classwork all-chapters display toggle and kept one selected chapter visible, using the same chapter-detail panel styling as Faculty Classwork.
- Passed frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified subject cards open Classwork from the tile surface, dashboard to-do tiles open their work, footer Progress links remain usable, and selecting Chapter 2 shows only its two materials with no all-chapters toggle.

### 2026-11-23 (Assessment score student-number cleanup)
- Removed the duplicated student-number line from no-attempt and activity/score table rows on the assessment scores page.
- Student names remain unchanged; Section, submission, score and feedback columns retain their existing behavior.

### 2026-11-23 (Wider answer-review dialog)
- Increased the quiz answer-review dialog width from the 560px default to 760px, with the existing responsive viewport inset.
- Browser verified the live Review answers dialog is 684px wide in the current viewport and 619.8px for the dialog heading content area.

### 2026-11-23 (Gradebook spreadsheet layout and column toggles)
- Added Section and Student number checkboxes above the Gradebook table for independent show/hide control.
- Student name remains fixed as the final identity column, with sticky offsets recalculated when Section or Student number is hidden.
- Restructured period headers into a spreadsheet-style three-tier layout: period, grading-category group, and assessment/grade columns.
- Category headers retain the policy weight and visually group all assessments under the same category.
- Passed frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified the Gradebook has three header tiers and category weight labels.
- Browser verified hiding Section and Student number removes their table columns while preserving the Student name column.
- Added explicit category-group borders, with 2px category outlines and 1px assessment/grade column borders.

### 2026-11-23 (Shared hovers and gradebook period modal)
- Added shared hover states for enabled buttons, button-style links, summaries and selects, including border, shadow and surface feedback.
- Excluded link-style gradebook student names and other `.linklike` table buttons from the shared hover treatment.
- Changed the Gradebook Ready to publish panel from a modal dialog to a popover anchored beside the trigger. The All periods rows and review notes now remain in that popover; period publishing still opens the dedicated confirmation dialog.
- Browser verified Ready to publish opens a positioned popover with no open dialog, and hovering a gradebook student link keeps it without shadow/filter/background hover changes.
- Added a dropdown chevron to the Ready to publish trigger, rotating to indicate when the popover is open.
- Reduced the Gradebook heading's bottom margin from 24px to 8px.
- Increased the Stream “Published materials and assessments” heading from 1.05rem to 1.25rem.
- Replaced the “All periods” details disclosure in Ready to publish with a separate “View all periods” dialog and an All periods modal.
- Passed frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified the Gradebook heading margin at 8px and approximately 7.2px visual gap to the publish control.
- Browser verified “View all periods” opens the All periods dialog without a disclosure, and live hover changes the Classwork section select and Add-material summary border/shadow.
- Browser verified the Stream heading is 20px.

### 2026-11-23 (Live dashboard date and time)
- Updated the dashboard date chip to show the local date together with the current time.
- The dashboard clock refreshes every 30 seconds and uses a semantic `<time>` element.
- Passed frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified the live faculty dashboard chip displays `Monday, November 23 at 12:50 AM` in a semantic `<time>` element.

### 2026-11-23 (Subject cards and AI draft deletion)
- Removed the faculty subject-card “Open →” link and made the entire faculty subject card open Classwork.
- Added subject-card hover, focus, and elevation styling. Existing bottom Classwork and Gradebook links remain usable above the card link.
- Removed the “All subjects” shortcut from the faculty dashboard heading.
- Fixed draft deletion for AI-generated quizzes by clearing the nullable `ai_generation.assessment_id` audit link before deleting a draft-only assessment. Published, superseded, scored, or attempted assessments remain protected.
- Passed: the focused AI draft deletion test (1 passed), frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified: the My Classes page has no subject-card “Open →” link and each card is a full-area Classwork link; the faculty dashboard has no “All subjects” link.
- Live API/browser verified after restarting API port 8001: the reported `Practice quiz` draft (ID `8ae05ab8-c031-4956-b940-b29db2f69315`) deleted successfully and a follow-up assessment GET returned 404.

### 2026-11-23 (Setup blocking and setup-plan controls)
- Tightened attendance spacing by giving the attendance calendar heading an 8px bottom margin; the browser measured a 7.1875px visual gap from the heading box to the filter tools.
- Added a Clear counts action to the Subject Setup assessment planner. Browser verified all six numeric fields reset from their defaults to zero and that the draft-create control becomes unavailable.
- Removed the Create more drafts follow-up behavior; after drafts are created in the setup flow, the repeated-create control is hidden rather than allowing duplicate planning.
- Made active subjects without a published syllabus open a blocking setup dialog instead of a dismissible setup notice. The dialog offers setup or a return to My Classes, and native modal behavior makes the underlying subject controls unavailable. The gradebook and class-standing grading-policy links now redirect to guided setup instead of the published syllabus route.
- Passed: frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified: the 73533459 subject setup page loaded, the blocking dialog appeared for the unconfigured subject, and the Assessment step showed Clear counts with all six values resetting to zero. The FNCC 113 attendance view measured an 8px CSS margin and approximately 7.2px gap to filter tools.

### 2026-11-23 (Syllabus assessment category allowlists)
- Added syllabus grading-policy allowlists for online quizzes and activities. Faculty can enable one or more weighted categories per type; the assessment editor limits category choices accordingly. Assessment publishing and skeleton planning enforce the rule server-side, and syllabus publication refuses changes that would invalidate existing published graded work. Legacy policies without allowlists retain their prior unrestricted behavior.
- Passed: frontend production build/type-check, frontend ESLint, backend Ruff on changed files, and `git diff --check`.
- Passed focused backend regressions: 4 tests for per-type assessment publication, syllabus restriction changes, planning, and invalid category keys.
- Browser verified: syllabus setup's Grading step shows separate category checklists for online quizzes and activities, excluding Attendance. No checkbox was changed.
- Broader backend check: 69 passed, 4 failed in unchanged score/no-show behavior, a student syllabus projection ID expectation, and subject-copy indexing. The focused allowlist tests passed; the broader failures remain unresolved.

### 2026-11-22 (AI quiz source browsing)
- Added title search, retained-selection feedback, and a clear-selection action. Replaced chapter filter chips with checkboxes and an indeterminate All chapters control; uncheck All chapters to choose one or multiple chapters. A chapter's bulk checkbox selects all currently matching materials; individual material checkboxes remain available.
- Passed: frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified: select one and then multiple chapters, uncheck one, and confirm the All chapters checkbox becomes indeterminate. Selecting all materials in a chapter selected three; unchecking one left two, and Clear selection returned the count to zero. Closed the dialog without creating an AI quiz draft.
- Chapter material lists now render directly below their corresponding chapter checkbox. Browser verified that selecting a chapter displays its material fieldset beneath that checkbox.
- Removed the repeated chapter legend from the material fieldset, retained its accessible group name, and bolded the corresponding chapter checkbox label.

### 2026-11-22 (Chronological Classwork announcements)
- Interleaved announcements with materials in the selected faculty chapter, newest first. Published materials use their publication date; drafts use their latest update date. Added dates to material rows and retained announcement actions and pagination.
- Passed: `npm run build`, `npm run lint`, and `git diff --check`.
- Browser verification was attempted, but the available app session opened at `/login`; authenticated faculty Classwork was unavailable.

### 2026-11-22 (Sticky dialog headers and actions)
- Made the shared dialog title/close header sticky and aligned it with the dialog top, kept terminal dialog action groups fixed at the bottom while scrolling, moved item/assessment editor context labels into the sticky header, and removed the divider above the context text.
- Passed: frontend production build/type-check, frontend ESLint, and `git diff --check`.
- Browser verified: scrolling the item and assessment editors kept their title, chapter context, and action footers at the same viewport positions; a long AI quiz dialog kept its shared header and form action group at the same positions. Temporary test drafts were deleted and their APIs returned 404.

### 2026-11-22 (Classwork creation and assessment conflict clarity)
- Removed Paper quiz, Teacher-scored item, and Examination from the Classwork add-material menu. Choosing a lesson, module, link, online quiz, or activity now creates its hidden draft and opens the relevant editor directly, without the intermediate title dialog; the editor can change title and audience.
- Removed the visible Section label while retaining an accessible name and added a selector tooltip. Maximum points is required and blocks saving or publishing when empty/invalid.
- Assessment publish conflicts now explain that another tab/device changed the draft, confirm that nothing was published or overwritten, and offer a safe action to load the latest version.
- Passed: frontend production build/type-check, frontend ESLint, `git diff --check`, and the focused stale-assessment-draft API regression (1 passed).
- The first full `test_assessments.py` attempt could not create pytest's default temp directory due to Windows `PermissionError`; rerunning the focused test with a repository-local `--basetemp` passed. Browser verification was not run.

### 2026-11-21 (Stream, pagination, and gradebook refinements)
- Removed the inline New announcement row from the faculty Stream and moved Classwork announcements into the selected chapter's material list without a separate Announcements heading. Student Stream and Classwork materials now use consistent full-row links and row styling. Chapter choices have a clearer hover/focus state.
- Attendance's unmark actions now sit at the left of the top pagination navigator. Gradebook's Ready to publish panel now opens from a button in a modal.
- Passed: `npm --prefix frontend run build` (with the existing large-chunk advisory), `npm --prefix frontend run lint`, and `git diff --check`.
- Browser verified: Classwork has no inline New announcement row or Announcements heading; announcements share the material list with resources and remain in that list for an empty chapter; the chapter hover changes its background/border/shadow; Attendance actions render inside the pagination navigator; and the Ready to publish button opens its dialog. Student screens were not browser-verified because the available session is authenticated as faculty.

### 2026-11-21 (Setup-safe Classwork and Attendance refinements)
- Classwork now treats active subjects without a published syllabus as read-only: chapter creation, material editing links, reordering, unpublishing, and announcement create/edit/publish controls are unavailable until setup is complete. New announcements are created from the chapter's Add material menu, and the chapter announcement section is no longer collapsible. The Section selector now follows the KPI cards.
- Attendance section filtering now sits beside the Class days and Export controls; the Export dialog uses a compact menu-like surface. Stream material rows now match Classwork's full-row link and hover treatment.
- Passed: `npm --prefix frontend run build` (with the existing large-chunk advisory), `npm --prefix frontend run lint`, and `git diff --check`.
- Browser verification was not completed: the local app opened at `/login`, so the affected authenticated faculty screens were unavailable.

### 2026-11-21 (Faculty Classwork and Attendance UX)
- Removed the faculty dashboard Teach link and made each subject card's main link target its Stream tab. Faculty Classwork now shows one selected chapter at a time, uses a labeled category selector, places Add material beside the selector, makes material rows clickable, and keeps announcements within the chapter panel. Removed chapter-material search and the redundant Classwork description.
- Moved the setup notice into a dialog, added category filtering to the faculty Stream, and updated Attendance navigation, paging, and class-day editing to use icon controls, duplicated pagers, and a modal.
- Passed: `npm --prefix frontend run build` (TypeScript and production build; existing large-chunk advisory), `npm --prefix frontend run lint`, and `git diff --check`.
- Browser verified: Faculty Classwork has the category selector and chapter-local announcements, with no search input; the selected chapter and Add material control render, and its 7 material rows expose full-row links. Stream filtering returned 13 published rows for All, 6 for Lessons, and 7 for Quizzes. Attendance rendered two pagers, accessible previous/next icons, no selected-cell prompt, and a class-day dialog with seven checkboxes. The setup-notice dialog and setup link opened correctly. The faculty dashboard DOM showed the Stream target and no Teach link; a later direct click check was blocked when the dashboard request stayed in its loading state.

### 2026-11-19 (Faculty name correction)
- Corrected 23 real faculty accounts using deterministic normalization of stored name fields: removed leading honorifics from name parts, promoted the recovered given name, and moved three attached surname initials into middle names. Two demo faculty accounts were unchanged; no account was unresolved.
- Verified all 25 faculty accounts have first and last names, no honorific remains in the first-name field, no attached initial remains in the surname, and each display name matches its stored components. Audit event records 23 updated accounts and zero unresolved.
- Backup: `../../learnsync-backups/learnsync-20261119-190538-faculty-names`. Docker was unavailable, so local PostgreSQL 18 tools created the dump; the database/upload manifest matched and `pg_restore --list` accepted the archive (384 entries).
- Passed: 36 focused name/import tests, two faculty-profile API tests, Ruff on changed backend files, `git diff --check`, and post-restart API health (`/api/health` returned 200).
- The full `test_imports.py` run had 4 failures outside this change: two student-import assertions still expect the old non-standardized display format, one test passes an unsupported `student_number` argument to its fixture helper, and one expects a `name` CSV header to be rejected although the parser accepts it.

### 2026-11-19 (Structured account names)
- Added separate first, middle, last, and generational-suffix fields to account records. Display names use `LAST NAME, FIRST MIDDLE INITIALS, Suffix`; name entry and student profile editing now capture individual parts.
- Updated all 474 current accounts: 444 student records matched by student number and normalized full name to `Sectioning.xlsx`; the remaining 30 accounts used the approved suffix-aware, surname-particle fallback. All accounts now have first and last names, and every stored display name matches its components.
- Applied Alembic revision `ea917a6bd204` and recorded an audit event for the backfill.
- Backup: `var/backups/learnsync-20261119-174543-account-names`. The source manifest and copied uploads verified, and `pg_restore --list` accepted the custom dump (369 archive entries). Docker was unavailable, so the installed PostgreSQL 18 tools were used directly.
- Passed: 14 focused account-name/import/profile tests, Ruff on changed backend files, frontend ESLint and production build, and `git diff --check`.
- Broader `test_accounts.py` run had 2 unrelated failures: one invitation test returned 503 because the local email service was unavailable; another test encountered an expired session. The focused changed-behavior tests passed.

### 2026-11-19 (Admin account and assignment controls)
- Changed split-name student imports to account names in last-name-first format (`Last Name, First Name Middle Initial`) and updated account invitation labels to request this format.
- Removed the redundant student-management Add section button, locked bulk assignment subject filtering to the active/current semester, removed the Unplaced year-level choice, removed offering section chips, and changed the assignment summary to distinguish subjects from section assignments.
- Passed: focused split-name import tests, frontend ESLint and production build, and `git diff --check`.

### 2026-11-19 (Sticky gradebook headings)
- Raised both sticky gradebook header rows above scrolling score cells and kept the fixed identifying headers above the assessment headings.
- Passed: `npm --prefix frontend run build` (with the existing large-chunk advisory), `npm --prefix frontend run lint`, and `git diff --check`.
- Browser verified: after vertical (`300px`) and horizontal (`200px`) scrolling, both header rows remained at the gradebook scroll region's top (`0px` and `36px` offsets), and the fixed Section column stayed pinned.

### 2026-11-15 (Date-scoped semester reopening)
- Inactive semesters may be reopened only while the current date in `APP_TIMEZONE` is within the scheduled date range (inclusive) and no other semester is active. Reopening requires a reason, restores `active`, and records an audit event; archived terms cannot be reopened.
- The Settings page offers the action only when the server reports it is available and explains the date and active-term restrictions.
- Passed: six focused backend tests for the allowed date boundary, out-of-range refusal, active-term conflict, and academic/teaching/study behavior; `npm run build` (with the existing large-chunk advisory), `npm run lint`, and `git diff --check`.

### 2026-11-09 (Problem preset visibility, modal actions, and to-do targets)
- Styled the problem presets as full-width, prominent selectable cards with clear selected and keyboard-focus states.
- Right-aligned action groups inside all dialogs.
- Restyled student to-do entries as highlighted cards with the link covering the entire card.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory), `npm run lint`, and `git diff --check`.
- Browser verified: preset card selection is visible; dialog action buttons align to the content area's right edge; the to-do link exactly covers its card.

### 2026-11-09 (Problem-report shortcuts and assessment editor footer)
- Replaced the report examples with one-click problem presets that fill the issue category, title, and editable description.
- Split the assessment editor modal into a scrollable content area and a separate bottom action footer aligned to the right.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory), `npm run lint`, and `git diff --check`.
- Browser verified: sign-in and quiz/assignment presets fill their categories, titles, and descriptions. The assessment editor footer was not browser-verified because opening that modal requires creating a quiz in the shared database.

### 2026-11-09 (Admin sidebar links and problem-report examples)
- Restored the admin sidebar links to Reports and Audit history.
- Added common examples to the problem-report form without changing the existing issue categories or API contract.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory), `npm run lint`, and `git diff --check`.
- Browser verified: the report form displays the examples list for the signed-in faculty account.
- Not browser-verified: admin navigation could not be exercised because the shared browser is authenticated as faculty; both admin routes are registered.

### 2026-11-09 (Chapter-based AI quiz sources and menu placement)
- Moved the Faculty Classwork chapter material menu above its trigger button.
- Grouped readable published AI quiz sources by syllabus chapter, with individual material checkboxes and a chapter-level “Use all materials in this chapter” selector. Materials without a matching published chapter anchor are available under Other materials.
- Expanded generation to allow up to 50 selected materials and retain a bounded 8,000-character provider source budget; long chunks are excerpted to the per-material share so selecting an entire chapter does not silently omit sources.
- Passed: two focused AI generation tests, Ruff, frontend ESLint and production build, and `git diff --check`.
- Browser verified: the AI dialog shows 3 chapter groups with 6 individual material choices. Selecting all materials in one chapter selected all 3; deselecting one left the chapter selector unchecked and the other 2 selected. The Classwork create menu's measured bounds place the whole menu above its trigger.
- Restarted the API; `/openapi.json` returned HTTP 200 and the generation schema reports a 50-material maximum.

### 2026-11-09 (College-scoped subject catalog matching)
- Prospectus duplicate indicators and commit skips are now scoped to the selected college. Same-code subjects in other colleges remain eligible for creation and are not overwritten.
- Subject codes are now unique within a college/program, with a separate uniqueness guard for legacy subjects that have no college. Manual subject creation and college reassignment use the same scope.
- Added migration `c82e6a14d970`; before applying it, backed up to `var/backups/learnsync-20261109-155541`. Backup verification passed at prior revision `b1f4a8d20c3e`, including 26 referenced upload checksums and a readable PostgreSQL dump. Migration is applied; current revision is `c82e6a14d970`.
- Passed: focused prospectus review/commit tests (3), Ruff, Python compile, frontend ESLint and production build, and `git diff --check`.
- Passed separately: subject API regression for same-college duplicate rejection, same-code creation across colleges, and reassignment conflict handling (1 test).
- Browser/API verification: for the same 50-row draft, the selected Information System college showed 0 existing-code matches while the Entrepreneurship college showed 47; selected-college catalog filtering matched all returned `exists` flags. Cross-college import test confirmed same-code creation without skipping.

### 2026-11-09 (Populate current prospectus prerequisites)
- Saved and verified all 11 prerequisite values in the current, still-uncommitted 50-subject draft (revision 4). No subjects were committed to the catalog.
- Before migration, created `var/backups/learnsync-20261109-153342` using local PostgreSQL 18 tools. The backup manifest captured revision `41c9e0ab7d52`, 3,420 rows, and 23 referenced files; the source verification passed, all 23 copied-file checksums matched, all 50 upload files were copied, and `pg_restore --list` accepted the database dump.
- Applied migration `b1f4a8d20c3e` to head and restarted the API. `/openapi.json` returned HTTP 200 on port 8001.
- Verified the review API returns the 11 requested values at revision 4. Browser verification confirmed the displayed first-year prerequisite fields; the remaining values were verified in the review API response.
- Regression run: `pytest tests/test_imports.py -q` had 23 passed and 2 unrelated existing faculty-import failures (`make_account` argument mismatch and an unexpected 201 response).

### 2026-11-09 (Prospectus review grouping)
- Grouped review rows under year-level navigation buttons and semester headings. Unplaced rows remain available in their own group, and adding a row navigates to Unplaced.
- Added an API-level regression test confirming a labeled DOCX prerequisite is returned in review together with its detected year and semester.
- Passed: focused import/prerequisite tests (3 passed), frontend ESLint, TypeScript/Vite production build, and `git diff --check`.
- Browser verification: not run. Existing prospectus drafts created before prerequisite extraction need a fresh upload for the omitted column to be read from the source file.
- Production build emitted the existing large-JavaScript-chunk advisory.

### 2026-11-09 (College-specific prospectus import)
- Moved Import prospectus below the subject catalog filters. When a college filter is selected, the import page carries that selection forward.
- Added an active college/program selector above the file input; upload and manual-entry drafts require a valid selection and carry it into the commit confirmation.
- Passed: frontend ESLint, TypeScript/Vite production build, and `git diff --check`.
- Browser verification: not run. Production build emitted the existing large-JavaScript-chunk advisory.

### 2026-11-09 (Prospectus prerequisites)
- Prospectus DOCX review now extracts a labeled Pre-Requisite column when present; admins can edit prerequisite text in reviewed rows and the subject catalog, and saved catalog entries display it.
- The subject catalog stores prerequisite text (max 300 characters) through an additive Alembic migration. Existing subjects default to blank.
- Verified the supplied curriculum parses 50 subjects, including all 11 populated prerequisites, with no parser warnings.
- Passed: focused prerequisite/import tests (3 passed), Ruff on changed backend files, frontend ESLint, TypeScript/Vite production build, Alembic head check (`b1f4a8d20c3e`), and `git diff --check`.
- Broader `test_imports.py` run: 22 passed; 2 faculty-import tests failed in unrelated existing test helpers/expectations (`make_account` unexpected `student_number` argument; invalid faculty CSV returned 201 instead of 422).
- Browser verification: not run. Production build emitted the existing large-JavaScript-chunk advisory.

### 2026-11-08 (Sticky Add section action)
- Moved Add section to the top of the year-level section menu and made it sticky within the menu's scroll area, so it remains visible while browsing long section lists.
- Passed: frontend ESLint, TypeScript/Vite production build, and `git diff --check`.
- Browser verification: not run.
- Note: production build completed with the existing large-JavaScript-chunk advisory.

### Objective 2 presentation snippets (2026-11-05)
- Kept faculty module upload in Section 4.C and quiz/activity creation in Section 4.D; numbered the presentation sections sequentially (3–6) and changed Section 4 subsections to A–G.
- Passed: `git diff --check`; verified the section order, subsection labels, and quiz-source references. No application tests run (documentation-only change).
- Added [SO 2 presentation code snippet - beginner guide.md](./SO%202%20presentation%20code%20snippet%20-%20beginner%20guide.md) as a separate plain-language companion, preserving the original examples and source locations while explaining the terminology and data flow.
- Validation: documentation-only change; `git diff --check` passed and the companion's sections 3–6 and A–G subsections were verified.

### Teacher-configurable per-question quiz timers (2026-10-19)
- Re-enabled the existing question-clock schema with a forward Alembic migration, converting saved minute limits to seconds and persisting explicit `answered`, `skipped`, and `timed_out` states. Teacher settings accept whole seconds or minutes, bounded to 1 second–180 minutes.
- The server initializes and enforces each question deadline. Refreshes and reconnects reuse the persisted expiry; delayed clients catch up from the server deadline. Answers are accepted only for the active question. Continue locks answered questions, skip locks unanswered questions and starts the next timer, and timeout locks and automatically advances. Locked questions cannot be revisited or edited.
- Passed: isolated backend assessment + question-import run (38 passed; 2 pre-existing score-entry tests deselected because they already fail on the current baseline), final focused timer/skip/lock tests (5 passed), Ruff, frontend ESLint, frontend TypeScript/Vite build, `node --check frontend\e2e\quiz-stepper.mjs`, `git diff --check`, and Alembic head verification (`41c9e0ab7d52`). The backend test fixture also upgraded the isolated `*_test` database through head.
- Follow-up timer regression checks passed (3 passed), including a skip starting the next question's deadline immediately and deadline catch-up after a long disconnect. The updated stepper E2E script passed `node --check`; browser E2E remains unrun for the disposable-database reason below.
- Timer authoring now displays saved durations in an appropriate unit (whole-minute durations default to minutes; other durations default to seconds); changing units preserves the timer value, and a value entered as 3 minutes is stored as 180 seconds. New questions default to 300 seconds (5 minutes). Frontend lint and production build/type-check passed after this correction.
- Browser E2E was not run because `e2e:stepper` requires an explicit disposable-database confirmation; the available shared browser is connected to a non-disposable local application. Offline `alembic upgrade --sql` rendering is blocked by an existing revision that queries live database state; the isolated online test migration succeeded.
- The two deselected tests (`test_online_quiz_scores_are_only_typed_in_for_no_shows`, `test_no_shows_and_abandoned_attempts_can_be_resolved_by_faculty`) have the same pre-existing score-entry expectation failures recorded below; no unrelated scoring changes were made.

### Quiz attempt navigation controls (2026-10-19)
- Added Previous/Next buttons with directional icons alongside Submit quiz now; buttons disable at the first/last question and reuse the saved-answer navigation flow.
- Removed Classwork type tabs from the quiz/activity detail page while retaining the question-number navigator during an attempt.
- Passed: `cd frontend; npm run build` (TypeScript and Vite; existing large-chunk advisory), `cd frontend; npm run lint`, `node --check frontend\e2e\quiz-stepper.mjs`, and `git diff --check`.
- Browser E2E was not run because it requires confirmation that the target database is disposable.

### Quiz start 500 diagnosis (2026-10-19)
- The configured database is at Alembic revision `d12c8a6f4e30`; `quiz_question_clock` exists but is missing `paused_at`. The former attempt-start code inserted timer rows using that missing column, causing the SQLAlchemy 500.
- Per the latest user decision, removed per-question timer behavior instead of applying migrations. Quiz availability and deadlines remain enforced. Existing timer schema/data are retained but unused, so this fix does not require a database migration.
- The subsequently attached traceback is from the still-running API process (PID `25664`), started without Uvicorn `--reload`; it is executing the pre-fix code. The current source no longer imports or inserts `QuizQuestionClock`. Restart that API process to load the fix.
- The pending chain still includes `c91f7a2e4b60`, a forward-only migration that resets existing semester statuses to `draft`; follow the verified-backup and stopped-API procedure in `docs/OPERATIONS.md` before applying migrations for other reasons.

### Removing per-question quiz timers (2026-10-19)
- Removed authoring controls, countdown UI, server-side clock writes/reads and active-question answer restrictions. Students may navigate freely and edit any answer before submission. Assessment availability/deadlines remain enforced.
- Removed timer fields from question and attempt API projections. Retained legacy timer columns and rows to avoid destructive schema/data changes.
- Passed: focused untimed attempt/navigation and question-import tests (10 passed), Ruff on changed backend files, frontend lint, frontend production build/type-check, and `git diff --check`.
- Broader assessment/import run: 36 passed; 2 existing score-entry expectation failures (`test_online_quiz_scores_are_only_typed_in_for_no_shows`, `test_no_shows_and_abandoned_attempts_can_be_resolved_by_faculty`), unrelated to quiz timer removal.
- Quiz-stepper browser E2E was not run; it requires `STEPPER_E2E_DISPOSABLE=1` to confirm the target database is disposable. No migrations were applied.

### Sequential timed quiz submission (2026-10-19)
- Replaced the sequential Next-only interaction with a question-number navigator. Navigation pauses the current question timer and resumes the target question's timer; answers remain editable even after a question timer reaches zero, until final submission.
- Added a nullable per-question paused timestamp migration and backend coverage for free navigation, paused/resumed timers, edits after timer expiry, and submission. Updated the quiz-stepper E2E assertion.
- Passed: focused navigation/timer tests (8 passed), changed assessment and deadline tests (30 passed; 2 unrelated score-entry expectation failures), Ruff on changed backend files, frontend lint, frontend production build/type-check, migration-head check (`5d82a1f6c901`), and `git diff --check`.
- The full backend suite completed with 325 passed and 14 failed. Failures included unrelated account/session, validation, database-fixture, and existing assessment score-entry tests. The late-deadline test helper was adjusted to submit directly after the deadline (rather than triggering attempt-read finalization first); its focused rerun passed.
- Quiz-stepper browser E2E was not run because it requires explicit confirmation that its database is disposable. No migration was applied to a database, and no production data was changed.

### Admin dashboard and prospectus controls (2026-10-19)
- Removed the Admin dashboard “Needs your attention” hero, moved Academic management below the dashboard grid, and removed the Syllabus pill from Student Classwork.
- The prospectus subject editor now offers year levels through one year beyond the highest placed subject (capped at the API-supported level 6), and only the two semesters configured for each school year.
- Passed: `cd frontend; npm run build` (TypeScript and Vite; existing large-chunk advisory), `cd frontend; npm run lint`, and `git diff --check`.
- Browser-verified the Admin dashboard no longer shows the hero and Academic management appears below the dashboard grid. The subject editor showed five year options for a four-year catalog and only 1st/2nd semester. Student Classwork could not be browser-verified because the shared browser session is signed in as Admin.

### Student navigation, Classwork filters, and Stream order (2026-10-19)
- Moved Study buddy below My Classes and its subject links in the student sidebar. The Account & help group remains after the workspace/subject group.
- Added a compact All classwork type pill that includes lessons, quizzes, and activities. Renamed the segmented Everything filter to All and adjusted it to count/filter across all types when the All type pill is selected.
- Moved Learning activity this week to the bottom of Student Stream, after announcements and published updates/results.
- Passed: `cd frontend; npm run build` (TypeScript and Vite; existing large-chunk advisory), `cd frontend; npm run lint`, and `git diff --check`.
- Browser verification was not run.

### Item publishing and unpublished syllabus topics (2026-10-19)
- Faculty item editors distinguish syllabus draft nodes from nodes in the published syllabus. If an item is attached to an unpublished node, publishing is stopped in the UI with actions to open syllabus setup (which edits the existing draft) or detach the topic; the API's `anchor_not_published` guard remains unchanged.
- The Classwork Add chapter button opens a chapter editor backed by the syllabus autosave flow. It starts an unpublished syllabus revision when none exists, saves changes to the draft as the teacher types, flushes before closing, and never publishes automatically.
- Passed: `cd frontend; npm run build` (TypeScript and Vite; existing large-chunk advisory), `cd frontend; npm run lint`, and `git diff --check`. No authenticated browser interaction was run.
- Passed: `cd frontend; npm run build` (TypeScript and Vite; existing large-chunk advisory), `cd frontend; npm run lint`, `cd backend; .venv\Scripts\python.exe -m pytest tests\test_teaching.py::test_anchored_items_protect_syllabus_nodes -q` (1 passed), and `git diff --check`.

### Semester status reset migration (2026-10-18)
- Added Alembic revision `c91f7a2e4b60` to reset every existing semester status to `draft`; academic/calendar records and closure metadata are unchanged. Existing schedule/activate/close actions remain in place. This is forward-only; active-term operations require an administrator to schedule and activate a semester after migration.
- Added a migration regression test that applies the revision to representative `draft`, `scheduled`, `active`, `inactive`, and `archived` rows and verifies IDs and row data remain while all statuses become `draft`.
- No production database was modified and no deployment was performed.
- Passed: `cd backend; .venv\Scripts\python.exe -m pytest tests\test_academics.py -q` (40 passed, including migration upgrade/downgrade/upgrade verification), `ruff check` on the changed Python files, `alembic heads` (new revision is sole head), `cd frontend; npm run build` (TypeScript and Vite; existing large-chunk advisory), and `git diff --check`.

### School year settings cleanup (2026-10-18)
- Removed the redundant settings-navigation sidebar from the school-year settings page and expanded the academic calendar to the available content width. Renamed its eyebrow from “Academic calendar” to “School year”.
- Updated the design-system route map to reflect the focused Settings page.
- Passed: `cd frontend; npm run build` (TypeScript and production build; existing large-chunk advisory), `cd frontend; npm run lint`, and `git diff --check`.
- Browser verification was not run.

### Student Classwork content-manager layout (2026-10-18)
- Aligned the student Classwork hierarchy with faculty Classwork: subject classwork heading, overview cards, chapter navigation, and chapter detail panel. Kept student type/completion filters and Continue behavior, placed the type pills below chapter-material search, moved the chapter-view selector into the detail panel, and added chapter-material search scoped to the selected type/status filters.
- Updated `docs/DESIGN_SYSTEM.md` to reflect the shared layout and student-specific behavior.
- Passed: `cd frontend; npm run build` (TypeScript and production build; existing large-chunk advisory), `cd frontend; npm run lint`, and `git diff --check`.
- Browser-verified the four overview cards, chapter-scoped search, and chapter-view controls inside the detail panel. Search showed the no-match state and returned matching material; type pills now follow search and page width remained 1109px at a 1109px viewport.

### Student subject Stream activity (2026-10-18)
- Moved “Learning activity this week” off the cross-subject student dashboard and into each subject’s Stream. The per-subject activity uses the existing enrollment-scoped progress endpoint and school-time Monday–Sunday buckets; the dashboard still provides per-subject progress links.
- Separated student announcements into their own Stream panel, with published materials, released results, and grades in a separate list. Student Classwork retains its faculty-aligned chapter navigator and subject-specific tabs.
- When an already-running API has not yet been restarted for the richer week response, the Stream derives weekly daily totals from its existing 14-day activity data and labels the combined today total. The lesson/work split appears when the refreshed API is available.
- Passed: `cd frontend; npm run build` (TypeScript and production build; existing large-chunk advisory), `cd frontend; npm run lint`, `cd backend; .venv\Scripts\python.exe -m pytest tests\test_progress.py -q` (16 passed), and `git diff --check`.
- Browser-verified the subject-specific activity, announcement, and published-update panels with an authenticated offering. A running API returning only the existing `days` response displays the full seven-day activity panel and daily aggregate instead of an error; the lesson/work split requires the API process to be restarted to use the newer response.

### Collapsible announcements and fixed gradebook columns (2026-10-17)
- Made the Classwork announcements panel collapsible and changed draft Edit/Publish actions to icon buttons with accessible labels and tooltips. Pinned Section, Student number, and Student columns at the left edge of the gradebook while score columns scroll horizontally.
- Passed: frontend production build/type-check (existing large-chunk advisory), ESLint, and `git diff --check`.
- Browser-verified: the announcement panel starts expanded and collapses; both draft action icons have accessible labels; the gradebook has horizontal overflow, with the three identifying columns remaining sticky at consistent left offsets while scrolling.

### Classwork placement and faculty dashboard (2026-10-17)
- Placed the Classwork announcements panel across the chapter workspace directly above the chapter navigation aside. Removed Student progress from the faculty dashboard; subject-level progress remains reachable through class pages.
- Passed: frontend production build/type-check (existing large-chunk advisory), ESLint, and `git diff --check`.
- Not browser-verified.

### Classwork and gradebook visibility (2026-10-17)
- Moved the chapter-view selector to the top of the chapter panel and made its location clearer; increased chapter/material headings and moved each chapter's labeled Add material menu to the end of its materials. Added a direct All materials filter.
- Stream announcements remain informational; draft Edit/Publish actions now appear in the Classwork announcements manager. Widened the grade-calculation dialog and kept its footer actions visible while scrolling. Gradebook's two-row header stays sticky within the scrollable table, with the second row offset below the first.
- Passed: frontend production build/type-check (existing large-chunk advisory), ESLint, and `git diff --check`.
- Not browser-verified: no authenticated visual check was run for chapter menus, announcement actions, or gradebook scrolling/dialog layout.

### Faculty dashboard and chapter-scoped material creation (2026-10-17)
- Removed the redundant “Prepare for your class” panel; placed dashboard stats and My Classes before the side column, moved the next-task hero into the side column, and moved Student progress beneath My Classes.
- Ensured sidebar subject links are active only on their Classwork route. Moved the chapter display controls inside the chapter-detail panel and added chapter-specific Add material menus in both display modes. New items, assessments, and AI-drafted quizzes receive the chapter anchor at creation; dialogs identify the chapter hierarchy and no longer offer chapter selectors.
- Added server validation for assessment chapter anchors, including AI-generated quizzes.
- Passed: frontend production build/type-check (existing large-chunk advisory), ESLint, backend Ruff for changed files, focused assessment attachment test (1 passed), and `git diff --check`.
- Browser: verified the sidebar subject link and Classwork tab are active on the Classwork route, and All chapters renders six chapter-specific Add material controls. No content was created; browser clicks were unreliable, so dialog submission was not exercised.

### Global UI scale (2026-10-17)
- Applied a 90% visual scale to the app root so the interface's text, controls, and layout spacing scale together.
- Passed: frontend production build/type-check, ESLint, and `git diff --check`.
- Browser-verified on the shared faculty Classwork page: computed app-root zoom is `0.9`; at a 958px viewport, the page has no horizontal overflow and the Classwork layout renders.

### Classwork controls and navigation (2026-10-17)
- Grouped creation options and material filters into Lessons (lessons, modules, and links), Quizzes, Activities, and Exams. Added icon actions for announcement creation and Add material; embedded announcement rows no longer show Archive.
- Made All chapters sections collapsible and the chapter-display controls icon-only. Faculty and student subject links now open the subject's Classwork tab.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory), `npm run lint`, and `git diff --check`.
- Not browser-verified: no dedicated automated component tests cover these controls, and an authenticated interaction flow was not run.

### 2026-10-17 (Faculty Classwork and gradebook refinements)
- Replaced the Classwork chapter link with an accessible add-chapter dialog using syllabus chapter fields; saving creates/updates a compare-and-swap syllabus draft while preserving the published revision. Removed the assigned-subject selector. Stream published items now use the Classwork material-row styling, and offering headers use a more compact shared layout.
- Gradebook now pages filtered student rows (25 per page by default), uses accessible icon controls for score editing and assessment-score links, and narrows score inputs to 70px. Editing an online quiz from its scores page now requires explicit confirmation. The sticky save bar is shorter.
- Passed: frontend production build/type-check, ESLint, and `git diff --check`.
- Authenticated browser inspection confirmed the assigned-subject control is absent, the add-chapter modal presents title/time allotment/topics, and the gradebook reports `1–25 of 206` with page-size and navigation controls. The browser environment did not reliably activate the gradebook pagination/edit and quiz-confirmation buttons, so those interactions and live score-input dimensions were not browser-verified. No chapter or quiz data was saved during browser checks.

### 2026-10-17 (Setup form clarity)
- Category weights display zero as a blank input while retaining numeric zero internally for draft totals. The grading confirmation is a red-tinted callout with a 22px checkbox; it remains disabled until category weights total 100%. Category removal is icon-only with an accessible label; Add another category uses the primary action style; total messages are larger. Assessment planning and class schedule steps are labeled Optional.
- Passed: frontend production build, ESLint, and `git diff --check`. Authenticated browser measurements confirmed the blank input, checkbox visibility/color, 44px remove target, primary add-category control, enlarged total, and both Optional labels.

### 2026-10-17 (Outline-only chapters)
- Removed per-chapter intended-learning-outcome, teaching-activity, and assessment fields from setup/edit and read-only syllabus views. Removed the chapter type selector and Add examination chapter action; the starter outline now creates chapters only. Existing assessment authoring remains separate.
- Added migration `d12c8a6f4e30` to remove `ilo`, `activities`, `assessment`, and chapter `kind` keys from all stored syllabus-revision JSONB outlines. Existing exam-row titles, weeks, topics, and stable IDs are preserved as ordinary chapters. New/imported/saved outlines no longer persist those keys.
- Passed: focused syllabus import and save regressions (2 passed); backend Ruff; frontend ESLint and production build; `git diff --check`. Migration `d12c8a6f4e30` is applied to `learnsync_v2` and is at Alembic head. The live syllabus API returned a two-chapter draft with zero retired keys; this offering has no published revision. The production build retains the existing large-chunk advisory.

### 2026-10-17 (Faculty dashboard and chapter workspace)
- Reduced the faculty dashboard side column from 330px to 300px and moved the next-teaching-task hero above the dashboard grid so it spans the available content width.
- Refactored faculty Classwork into a subject content manager matching the supplied reference: subject/section selectors, chapter/resource/published/draft counts, chapter navigator, chapter-local search and type filters, and status-bearing material rows. Selectors and counts use live offering/item/assessment data; section selection filters section-targeted items. Faculty can add chapters through the syllabus editor, and Add material opens the existing creation menu with the selected chapter preattached for content items.
- Student Classwork uses the same chapter navigator/materials pane while retaining its category tabs and completion/results controls.
- Passed: frontend ESLint and production build (existing large-chunk advisory remains).
- Authenticated faculty browser check: desktop hero spans 1269px of 1341px content, side column is 300px; manager selectors, summary cards, filters and chapter panel render without document overflow. At the reference-like narrow width, both chapter and detail panes remain side by side without horizontal overflow. The Module filter toggles, section selection changes, and Add material preselects the chapter; its dialog was canceled without saving. Student interaction was not browser-verified because the available session is faculty-only.

### 2026-10-17 (Academic calendar lifecycle)
- The New school year dialog now takes a starting year and generates its consecutive label (for example, 2027 -> 2027-2028). The API validates ISO dates, label/year consistency, strictly chronological semester dates, containment, sequence order, and overlap; it inserts one school year and exactly two draft semesters atomically. Draft creation no longer copies sections or offerings.
- Added `draft`, `scheduled`, `active`, `inactive`, and `archived` semester states. Only active semesters accept normal academic writes. Scheduling, activation, and closure are audited; a semester cannot activate while another is active or before a prior semester is closed. Generic reopening was refused at this stage (superseded by the 2026-11-15 date-scoped reopening rule). PostgreSQL exclusion constraints protect overlapping school-year/semester ranges, and a partial unique index protects the single-active invariant.
- Updated shared academic and teaching guards, dashboards, frontend read-only controls, and browser E2E fixtures. Field-level API validation messages are shown in the school-year dialog.
- Passed: focused calendar tests (11 passed, plus 8 passed after strict date-boundary changes); cross-feature backend regression run (250 passed, 7 deselected); backend Ruff; frontend ESLint and production build; Node syntax checks for all seven updated browser scripts; `git diff --check`. The frontend build reports the existing large-chunk advisory.
- The unfiltered cross-feature run also exposed seven unrelated failures, which were deselected from the passing regression run: quiz timer timezone serialization; student syllabus projection `KeyError`; two faculty-import failures (unsupported test-helper keyword and permissive header); empty recent admin activity; an AI generation review assertion; and withdrawn-study authorization. These were not changed.
- Not run: interactive browser E2E. The new migration was applied by the isolated test fixture; the shared development database was not migrated. Run `alembic upgrade head` before using the updated API against that database.

### 2026-10-17 (Faculty Management teacher actions)
- The Teachers table now displays college/program as text and supports an inline edit/save/cancel row for teacher name, email, and college/program. Email changes revoke existing sessions and require invitation verification. The row also supports removing a college/program association, account activation/deactivation, and invitation/reset links.
- Added a confirmed Take over action for subject assignments. It changes the current offering's teacher in place so enrollments and academic records remain linked; the operation is audited and refuses duplicate target assignments. Assignment archival is labeled separately and continues to preserve history.
- Passed: frontend `npm run build`, `npm run lint`, backend Ruff on changed files, four focused account/assignment tests, and `git diff --check`. The production build emitted the existing large-chunk advisory.
- Interactive browser verification was not completed: the local app redirected to login, and no test credentials were provided. Email delivery was not exercised; focused backend tests stub the mail sender.

### 2026-10-17 (Bulk subject and section availability)
- Bulk assignment now disables a subject when every eligible section in the selected program is already assigned. Assigned sections are disabled and identify the existing teacher; new subject cards preselect only unassigned sections. The API validates section availability as well, including archived links, and returns a conflict naming the section and teacher rather than a generic database error.
- Added E2E assertions for partially and fully assigned subjects and a backend regression for conflicting teacher assignments.
- Passed: frontend production build, ESLint, backend Ruff on changed files, four focused backend tests, E2E syntax check, and `git diff --check`.
- Not run: browser E2E requires the disposable database and confirmation flag.

### 2026-10-16 (Existing section college column during migration)
- A shared-database `alembic upgrade head` attempt reported `DuplicateColumn` for `section.college_id` at revision `d3b8f91a2c64`. The database schema is ahead of its Alembic revision for this field.
- Updated the section-college migration to add `college_id`, its single-column index, and its college foreign key only when the equivalent schema object is missing. The existing data backfill still runs.
- Passed Ruff and six focused college-filter/schema regressions; the backend test fixture also upgraded its isolated database through the clean migration chain. The broader selected test run had 38 passes and two failures unrelated to schema migration (invitation returned 503; a later login reported an expired session).
- Not verified: a duplicate-column migration rehearsal against the isolated database timed out connecting, and the shared database has not yet been retried with the updated migration. The reported failed command did not reach the account-college migration.

### 2026-10-16 (Faculty tabs and account college assignment)
- Split Faculty Management into **Teachers** and **Subject assignments** tabs. Both tabs filter by the selected teacher account's `college_id`; the assignment tab's teacher selector is narrowed to accounts in the selected college/program instead of inferring college from assigned sections.
- Added nullable `account.college_id` with a foreign key and index, account query filtering, and college selection when inviting or importing new teachers. The Teachers tab can update or clear a teacher's college assignment. The confirmed migration backfill assigns existing faculty to college `d81b2a06-85a9-44d0-9f50-41d7fbc76f7f`; deleting a college assigned to teachers is prevented.
- Added regressions for account college filters/reassignment, teacher-account college deletion protection, and imported teacher college persistence.
- Passed: frontend production build and ESLint, backend Ruff, 30 backend tests across academics plus focused account/import regressions, E2E syntax check, and `git diff --check`. The test fixture advances its isolated `*_test` database through the new migration, seeding the selected college first. Vite retains its existing large-chunk advisory; backend tests report existing dependency deprecation warnings.
- Browser smoke confirmed the two tabs and the college-constrained teacher selector are present. The shared local API/database is still on the prior schema (teacher rows show no college assignment), so live database-filter behavior was not verified; the migration was intentionally not applied to the shared development database.

### 2026-10-27 (Admin search, imports, and assignment management)
- Student management now searches the selected section roster by name, email, or student number using the existing server-side search API. The student import action opens a term-aware modal instead of routing back to the same page; the legacy term-specific import route remains functional.
- Faculty Management now has debounced name/email search, a college/program filter, individual teacher invitations, and per-teacher invitation/reset-link sending with confirmation and explicit errors. Teacher import opens in a modal with editable preview fields; edits are persisted and revalidated by the server before commit.
- Assignment editing can add another subject for the same locked faculty member. “Delete assignment” archives the assignment, preserving history and supporting restoration; the API refuses archive while enrolled students remain.
- Passed: frontend `npm run build`, `npm run lint`, E2E syntax check (`node --check e2e\admin-lists.mjs`), backend Ruff on changed files, focused backend tests for editable teacher imports and archive/restore (2 passed), and `git diff --check`. Vite emitted the existing large-chunk advisory; backend tests emitted existing dependency deprecation warnings.
- Broader `pytest tests\test_imports.py tests\test_academics.py -q`: 47 passed, 2 failed in existing unrelated cases: one test passes unsupported `student_number=` to the shared `make_account` helper, and another expects a `name` CSV header to be rejected although the existing parser accepts it. The new focused tests pass.
- Not run: interactive browser verification; the available local app redirected to login with an expired session, and no credentials were provided. No email delivery was claimed or tested.

### 2026-10-15 (Settings hub and academic calendar)
- Rebuilt `/admin/settings` as a general Settings hub in the existing navy/blue visual system. Its institution settings navigation links to real Prospectus, Student management, Faculty Management, and Account/theme pages; Academic calendar is the active section.
- Preserved school-year behavior: year and semester overview, create-year dialog with two semesters and per-semester section/optional offering copy, term links, close confirmation, and reason-required audited reopening.
- Playwright on the running local app confirmed the Settings heading, five settings links, one year/two semester cards, New school year dialog with two semester fieldsets, and the close-semester confirmation. Both dialogs were cancelled; no data was changed. The existing API remained available during this browser check.
- Passed: `cd frontend; npm run build`, `npm run lint`, and `git diff --check`. Vite emitted the existing large-chunk warning.

### 2026-10-15 (Student roster compact table)
- Reduced student roster table text from 15px to about 13px and tightened cell padding to reduce row height. Table actions are icon-only and retain accessible names/titles; their 44px targets remain accessible.
- Passed: `cd frontend; npm run build`, `npm run lint`, and `git diff --check`. Vite emitted the existing large-chunk warning.

### 2026-10-15 (Student management typography)
- Slightly reduced typography on Student management only: page title, panel heading, supporting copy, tabs, actions, and roster table. Minimum target sizes remain unchanged.
- Passed: `cd frontend; npm run build`, `npm run lint`, and `git diff --check`. Vite emitted the existing large-chunk warning.

### 2026-10-15 (Student section controls layout)
- Moved Import students into the section action row beside section invite/delete and Add section controls. Added a year-specific Add section action in each year-level dropdown. Restyled the section summary/actions into a compact aligned row that wraps on mobile.
- Passed: `cd frontend; npm run build`, `npm run lint`, and `git diff --check`. Vite emitted the existing large-chunk warning.
- Not run: browser interaction check; the shared local API is unavailable.

### 2026-10-15 (Student year-level section menus and bulk roster actions)
- Replaced the separate section selector with section menus revealed by hovering/focusing or opening a year-level tab. Clicking a section selects its roster; the menu is keyboard reachable.
- Moved Add section into the section action row alongside invite/delete actions. Added row checkboxes and page selection, with multi-select send-links (batched at the account API's 25-ID limit) and history-preserving bulk withdrawal requiring an audited reason. Individual student edit/actions remain.
- Passed: `cd frontend; npm run build`, `npm run lint`, and `git diff --check`. Vite emitted the existing large-chunk warning.
- Not run: browser/E2E interaction checks; the local API is unavailable in the shared browser session.

### 2026-10-15 (Prospectus semester columns)
- Prospectus semester panels now render in a two-column grid, sorted so 1st semester is on the left and 2nd semester is on the right. The grid stacks on narrow screens; any other semester groups remain ordered after the first two.
- Passed: `cd frontend; npm run build`, `npm run lint`, and `git diff --check`. Vite emitted the existing large-chunk warning.

### 2026-10-15 (Admin revision updates)
- Updated the admin sidebar and route structure to match the revision brief: Student and Teacher groupings are kept, User Accounts is no longer advertised, Prospectus sits in Oversight, and Settings holds the school-year setup page.
- Student management now opens from the revised student route and routes the legacy admin academic URL to the settings page; the school-year settings heading now reads “School-year settings.”
- Passed: `cd frontend && npm run build` completed successfully (exit code 0). Vite still emits the project’s existing large-chunk warning, but the build passes without TypeScript or bundling errors.

### 2026-10-15 (Section invitations and student action icons)
- Added a section-level action to resend invitation links to every invited student in that section, including students on later roster pages. The API scopes recipients to active student memberships, returns per-recipient send results, and the UI surfaces failed email addresses/messages.
- The roster includes the total pending-invitation count for the section. Student row actions and section-level manage/invite/delete actions use icon buttons with accessible names and titles.
- Student-management section filtering uses `section.college_id` directly; the Course filter shows sections belonging to the selected active college/program.
- Passed: `pytest tests\test_academics.py -q` (26 passed), targeted bulk account-link regression test (1 passed), backend Ruff, frontend ESLint and production build, E2E syntax check, editor diagnostics, and `git diff --check`. The build retains its large-chunk advisory; backend tests emitted two dependency deprecation warnings.
- The full account test file was also attempted: 10 passed, 1 failed because its existing post-logout sign-in helper received `session_expired`. The unrelated test was not changed.
- Browser inspection confirmed college filtering and accessible icon action labels. Existing local sections currently have `college_id = NULL`, so they appear under **All courses** and are hidden when a specific college is selected; no local data was changed. The already-running API process also returns the old roster shape without `invitation_count`, so the bulk button will appear after that API process is restarted; running processes were left untouched.

### 2026-10-15 (Sections are owned by colleges/programs)
- Superseded the earlier enrollment-based meaning of the Student management **Course** filter: it now filters directly by each section's college/program. The Add sections dialog selects an active college/program and generates names from its code and year level (for example, `BSE 1A`, `BSE 1B`); subject offerings remain a separate workflow.
- Added `section.college_id` with a migration that backfills sections only when all linked offerings resolve to one college. Deleting a college still assigned to a section is rejected. Tests cover code-based naming, separate offerings, college-scoped rosters, and deletion protection.
- Passed against the isolated `*_test` database: `pytest tests\test_academics.py -q` (25 passed; the test fixture applied Alembic migrations through head), backend Ruff, frontend ESLint, TypeScript and production build, E2E syntax check, editor diagnostics, and `git diff --check`. Existing dependency deprecation warnings and the frontend large-chunk advisory remain.
- The self-provisioning admin E2E was not run because `ADMIN_LISTS_E2E_DISPOSABLE=1` was not configured. The migration was not applied to the local development database.

### 2026-10-15 (Student roster Course filter uses college/program)
- Kept the visible **Course** filter label, but changed its options and behavior to select an active college/program. The year’s section filter now includes sections with active offerings in that college; the roster query includes students enrolled in any matching offering in the selected section.
- Added server-side college roster filtering and coverage for matching and non-matching program enrollments, while preserving the existing single-offering filter for its other callers.
- Passed: `pytest tests\test_academics.py -q` (25 passed), backend Ruff, frontend ESLint, TypeScript and production build, E2E syntax check, and `git diff --check`. The build reported its existing large-chunk advisory; the tests emitted two dependency deprecation warnings.
- Browser smoke confirmed that the retained **Course** label now lists colleges/programs rather than subject codes. The disposable-database E2E was syntax-checked but not run because its required disposable-database confirmation was not configured.

### 2026-10-15 (Student management filters, inline editing, and section setup)
- Added a course filter above the year tabs, moved student import below the tabs, and added a section dropdown under the selected year. The roster now uses the requested ID number, name, email, account status, and action columns.
- Added direct row editing for a student's name, email, and ID number; invitation/reset-link actions; and audited withdrawal without deleting student or academic history. Email changes revoke existing sessions and require accepting a new invitation at the changed address. Account status labels distinguish Active, Invitation pending, and Inactive.
- Reworked Add section into a modal with course, teacher, year, and incrementally added section names. Section and course-offering creation/assignment are atomic, including the first offering for a course/teacher.
- Extended backend and disposable-database E2E coverage.
- Passed: `pytest tests\test_academics.py -q` (24 passed), backend Ruff, frontend ESLint, TypeScript and production build, E2E syntax check, editor diagnostics, and `git diff --check`. The frontend build retains its large-chunk advisory; the tests emitted two dependency deprecation warnings.
- Read-only browser smoke confirmed course/year/import ordering and the Add sections modal's course, year, teacher, and section-entry controls. The current local database has no eligible faculty, so the modal correctly explains that a faculty member must be invited before submission. No database rows were changed. The self-provisioning admin E2E was not run because its disposable-database confirmation was not configured.

### 2026-10-15 (Term student management layout)
- Replaced the term workspace's Sections tab presentation with Student management: prospectus year tabs, selectable section list, optional course filter, student import and add-section actions, and a paged roster showing student number, name, email, account status, section, and a link to detailed roster management.
- Added optional `offering_id` filtering to the admin section roster query; it returns only enrolled members of that course in the selected section and rejects courses not assigned to that section. Existing add-student, withdrawal, and history workflows remain on the detailed section-student page.
- Updated the disposable-database admin E2E flow for the revised layout and section-specific course choices.
- Passed: `pytest tests\test_academics.py -q` (20 passed), Ruff on the changed backend files, frontend ESLint, TypeScript and production build, E2E script syntax check, editor diagnostics, and `git diff --check`.
- Read-only browser smoke on the existing admin term workspace confirmed the Student management heading, year tabs, actions, and no-sections empty state. The self-provisioning E2E flow was not run because its required disposable-database confirmation is not configured; no local database rows were created or changed for this UI check.

### 2026-10-15 (Prospectus college confirmation)
- Added a college confirmation dialog to the reviewed prospectus page. **Create subjects** opens the dialog; the admin must choose an active college and confirm before commit. New subjects receive that college; existing catalog subjects are left unchanged.
- The commit API requires the selected college, validates that it is active while locking its row against concurrent changes, and records the college in the audit event.
- Passed: `pytest tests\test_imports.py -q -k prospectus` (3 passed), backend Ruff, frontend ESLint, TypeScript build, production build, editor diagnostics, and `git diff --check`. Browser smoke confirmed the dialog and the empty-college guidance on the current review page; no college was added to the local database.
- The browser’s existing review draft had many rows and required dispatching the click event to activate the bottom button in the smoke check; regular pointer automation was intercepted by the tall review form.

### 2026-10-15 (Local database reset and administrator bootstrap)
- Confirmed the configured target was local `learnsync_v2` on `localhost`; created and verified a pre-reset custom-format database dump in the private session files folder.
- When the guarded reset was about to run, the database was already empty: no accounts and no rows in application tables. The guarded truncate therefore did not run. Bootstrapped the previous admin identity (`admin.bse@gmvcc.edu`) as the sole active account using the supported CLI; the database contains only the bootstrap audit event outside that account.
- Verified no rows remain in any other application table, the Alembic revision remains `b9e4bfe1a9c0`, and the restarted API returned `{"status":"ok","application":"learnsync-v2"}`.
- A one-time password was generated for the administrator; it is provided to the user in the task response and is not recorded here.

### 2026-10-15 (Fresh database schema restored)
- Applied the backend Alembic migrations against the local `learnsync_v2` database so the missing `college` table and related app schema were created before the admin subject page was reloaded.
- Revalidated the working admin subject screen at `http://127.0.0.1:5173/admin/subjects`: after refresh it loaded the page shell and stopped returning the previous 500 `relation "college" does not exist` error.
- Validation completed: `cd backend; .\.venv\Scripts\python -m alembic upgrade head` succeeded, and `cd backend; .\.venv\Scripts\python -m pytest tests/test_academics.py -q` passed (`20 passed` in 13.29s).
- Notes: database setup was restored in the local project environment; no production or non-test database content was altered beyond applying the existing migration chain for this repo.

### 2026-10-15 (College grouping and Sections tab refresh)
- Added a database `college` table, nullable `subject.college_id`, and admin CRUD routes for colleges while keeping the existing `subject` catalog intact.
- Updated the prospectus subject editor to assign subjects to a college, filter the subject list by college, and keep unassigned subjects valid.
- Refreshed the term Sections workspace with year-level tabs, a section selector, and a real roster table showing student number, name, email, and account status. Existing section creation, import, full student management, deletion, and offering flows remain in place; adding a section defaults to the selected year.
- Aligned `OfferingSection` ORM constraints and all create/update/copy write paths with the existing migration's required `subject_id`. The admin section-roster response includes account status for the roster table.
- Validation completed: `pytest tests\test_academics.py -q` passed (20); backend Ruff passed; frontend ESLint and production build/type-check passed; `node --check e2e\admin-lists.mjs` and `git diff --check` passed.
- Manual browser smoke passed against a fresh isolated database with real seeded records: admin sign-in, four year tabs, student number/name/email/account status rendering, and Add sections defaulting to the selected year. Axe reported 0 WCAG A/AA violations; the 375px viewport had no horizontal overflow. The updated automated admin-list scenario was syntax-checked but not run because Mailpit is unavailable for its invitation-email setup. The temporary UI-test database and its two local servers were removed after the check.
- The full backend suite run against the isolated test database reported 299 passed and 10 failures in other feature areas; details are captured in the run output.
- Database follow-up: authenticated to `127.0.0.1:5432` as `postgres` with the user-provided password and confirmed `learnsync_v2_test` exists. Tests used only this `_test` database; `.env` was unchanged and no non-test database was touched.


Implementation started 2026-10-06. No milestone is yet accepted.

### 2026-10-13 (Year-level sections in subject assignment)
- Bulk subject assignment now lists only sections in the prospectus year level for a year-placed subject. Matching year-level sections are selected by default when they match the term semester; off-semester placements within that same year still require a reason.
- Updated the admin E2E flow to verify that a year-1 subject lists only year-1 sections and a year-2 subject lists only year-2 sections.
- Passed: frontend ESLint, production build/type-check, and `git diff --check`.
- Not run: the focused admin E2E flow requires a disposable database and `ADMIN_LISTS_E2E_DISPOSABLE=1`; it was not run against a database in this session.

### 2026-10-13 (Prospectus data cleanup command)
- Added a read-only-by-default maintenance command that can remove uncommitted prospectus previews, delete never-used subjects, archive subjects referenced by offerings, preserve committed import records, and remove only preview upload files with no remaining references. Apply requires the exact configured database name and refuses `_test` databases; each applied cleanup is audited.
- Added a regression covering dry-run non-mutation, preview and unused-subject deletion, referenced-subject archival, committed-import preservation, and safe orphan upload removal.
- Passed: backend Ruff, CLI help/argument registration, Python compile check, and `git diff --check`.
- Blocked: database-backed cleanup regression could not run because local Postgres is unavailable (127.0.0.1:5432); Docker is not installed in this environment. Hostinger cleanup has not been run; it must be performed by the operator after deploying the command, taking a verified backup, and reviewing the dry run.

### 2026-10-13 (Prospectus table placement review)
- DOCX subject tables now require a clear year and semester heading for that table; an unheaded table does not inherit placement from the preceding table. Its subject placement remains blank, with both an overall warning and a row-level review notice. Labeled extraction remains limited to Subject Code, Descriptive Title, and Units.
- Added a parser regression for an unheaded table following a correctly headed table. The supplied EVSU curriculum was directly rechecked after the change: 47 subjects, all six expected year/semester groupings, and no warnings.
- Passed: backend Ruff, frontend ESLint, frontend production build/type-check, direct parser verification, and `git diff --check`.
- Blocked: pytest could not initialize because Postgres at `127.0.0.1:15432` timed out during fixture setup. The production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-13 (Delete unused sections)
- Added an admin-only delete action with confirmation to the open-term sections list. The API locks the section and permits hard deletion only when it has no student history, offering or enrollment links, targeted teaching content, announcements, coverage, assessments, or attendance records; a 409 explains when historical use protects it.
- Added regression coverage for successful deletion of an unused section and blocked deletion of assigned and withdrawn-history sections.
- Passed: backend Ruff, frontend ESLint, frontend production build/type-check, and `git diff --check`.
- Blocked: focused API test execution requires Postgres at `127.0.0.1:15432`, which timed out during setup. Production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-13 (Bulk alphabetical section creation)
- Reworked the Add sections modal to select a year level and quantity, preview the generated labels, and create multiple sections atomically. Names follow the BSE year/letter convention and skip letters already used in that term/year.
- Added API regression coverage for continuing the sequence across batches, independent sequences by year, and rejecting quantities above the supported maximum.
- Passed: backend Ruff, frontend ESLint, frontend production build/type-check, and `git diff --check`.
- Blocked: focused API test execution requires Postgres at `127.0.0.1:15432`, which timed out during setup. Production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-13 (Skip invalid student import rows)
- Student import now commits valid rows while skipping rows with validation errors; the preview warns about the skip and the commit result reports the skipped count. Commit revalidates the preview and refuses safely when every row has an error.
- Updated the mixed valid/error regression to verify valid students are created and invited, invalid rows are skipped, and a repeated commit is still refused. Added an all-invalid regression.
- Passed: backend Ruff, frontend ESLint, frontend production build/type-check, and `git diff --check`.
- Blocked: focused `tests/test_imports.py` could not set up its database because Postgres at `127.0.0.1:15432` timed out before tests ran. The production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-13 (Student import split names)
- Student CSV/XLSX imports accept separate `firstName`, `lastName`, and optional `MiddleInitial`/`Middle Initial` columns when no combined display-name column is supplied. Names are assembled as first + middle + last, skipping blank parts and trimming stray edge commas. Existing `display_name`/`name` formats continue to work.
- Updated the import instructions and added regression coverage for both middle-initial header spellings, optional middle values, and trailing commas.
- Passed: direct import of the supplied Sectioning workbook’s first sheet read all 48 student rows; its first student was assembled as “FRANCIS KHIAN OLIVA ABAQUITA” with student number and email intact. A direct check also verified “Juan Adan Dela Cruz” and omitted an empty middle value. Backend Ruff, frontend lint/build, and `git diff --check` passed.
- Not run: pytest requires the configured test database, which has timed out during migration setup in this session.

### 2026-10-13 (Multi-sheet student workbook import)
- Excel student import locates roster headers in the first 25 rows and reads every worksheet; preview rows include source worksheet and Excel row. CSV remains a single-table import. Split name columns assemble first + middle + last, with the middle part optional.
- Added regression coverage for two worksheets with different header offsets and source locations.
- Passed: the supplied Sectioning workbook produced 806 rows from all 20 worksheets; its first student's first, middle, and last name were assembled in order. Direct split-name cases, backend Ruff, frontend lint/build, and `git diff --check` passed.
- Not run: API pytest is blocked by the configured test Postgres timing out during migration setup.

### 2026-12-03 (compound DOCX prospectus subject codes)
- Added support for compound subject codes separated by `/`, such as `TTL 2 / EL 120`.
- Verified the exact supplied `BSED- English.docx`: 48 subject rows extracted and no unreadable-row warnings.
- Focused regression tests passed: compound-code parsing and existing year/semester heading parsing.

### 2026-10-13 (DOCX prospectus row extraction)
- Fixed DOCX parsing to preserve paragraph/table order, associate each heading with the subject table immediately following it, and extract subject code/title/units from their labeled columns. Expanded subject-code matching for multi-part codes such as `GEN ED 001` and `SPT ELEC 343`.
- Added a regression test covering headings across all six year/semester combinations.
- Passed: compared extraction against the supplied curriculum’s labeled tables: all 47 non-total subject rows parsed, no missing subjects or unit mismatches, all rows placed into the six expected numeric year/semester combinations, and no warnings. Ruff and `git diff --check` passed.
- Not run: API/pytest regression depends on the configured test Postgres, which previously timed out during migration setup.

### 2026-10-12 (Syllabus replacement upload)
- Made replacement upload explicit on the published syllabus page: DOCX/PDF imports create a reviewable replacement draft, with a clear notice that students keep the current publication until the replacement is published.
- Imported replacement drafts retain the published grading policy; the published revision remains unchanged until publish and is preserved as superseded history afterwards. Existing drafts must still be resolved before import.
- Added a backend regression test for the published → imported draft → published replacement lifecycle, including student visibility, policy retention and revision history.
- Passed: frontend production build/type-check, ESLint, editor diagnostics for the changed frontend/backend files, backend Ruff, and `git diff --check`.
- Blocked: the focused pytest cases could not initialize because Postgres at `127.0.0.1:15432` timed out. The production build retains the existing large-JavaScript-chunk warning.

### 2026-10-12 (Term teacher and semester filters)
- Added a teacher filter to a term's Offerings table when multiple teachers have offerings.
- Bulk Assign subjects now defaults to active prospectus subjects for the selected term's semester; an All semesters option preserves deliberate cross-semester assignments.
- Added disposable-workspace E2E assertions for default semester filtering, the all-semester option, and filtering assigned offerings by teacher.
- Passed: frontend production build/type-check, ESLint, editor diagnostics for `TermWorkspace.tsx`, `node --check frontend\\e2e\\admin-lists.mjs`, and `git diff --check`.
- Not run: the admin-lists browser scenario requires a disposable database, which was not confirmed. The production build retains the existing large-JavaScript-chunk warning.

### 2026-10-12 (Faculty attendance, Grades tab and assessment creation)
- Added an explicit Unmark selected attendance action to the grid and renamed the one-day per-student action to Unmark. Clearing still uses the attendance partial-save contract, so only that student's mark is removed.
- Kept the faculty Grades tab visible even when the offering has no published assessments, eliminating the load-then-hide flash.
- Changed the Classwork assessment creation flow to open the existing assessment editor as the second dialog step; direct assessment edit routes remain pages. AI-generated assessment drafts use the same modal editor.
- Added regression assertions to the attendance-grid and fresh-install flow browser scripts, and documented the Classwork interaction in `DESIGN_SYSTEM.md`.
- Passed: frontend production build/type-check, ESLint, editor diagnostics for changed TSX files, `node --check` for both modified E2E scripts, and `git diff --check`.
- Not run: browser scenarios require a disposable database, which was not confirmed. The production build retains the existing large-JavaScript-chunk warning.

### 2026-10-12 (Student progress chart labels)
- Added a visible caption to both activity charts explaining that bars count completed lessons, submitted quizzes and uploaded activities.
- Added a fresh-install E2E assertion that both charts show the explanation.
- Passed: frontend production build/type-check, ESLint and `node --check frontend\\e2e\\flow.mjs`; `git diff --check` passed before the acceptance entry was added.
- Not run: E2E requires a disposable database and was not executed. Production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-12 (English-only Study Buddy and header logo)
- Study Buddy now instructs the model to answer in English regardless of student input, source language or prior chat language. Fixed greetings, declines, unavailable-source messages and one-tap helper failures are English-only; Filipino greetings remain recognized and receive English replies. Exact evidence quotes remain verbatim in their source language for citation verification. Teacher AI quiz drafting language choices are unchanged.
- Replaced the app header's letter mark with the existing GMVCC logo asset.
- Added regression coverage for English replies to English and Filipino pleasantries and for the English-only prompt with non-English conversation history.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, backend Ruff, direct runtime checks for English greetings/fallbacks/prompt behavior, and `git diff --check`.
- Blocked: focused pytest cases could not initialize because the test Postgres database at `127.0.0.1:15432` timed out during setup. Production AI language compliance was not re-tested against Groq. The production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-12 (Quiz radio sizing)
- Scoped compact 18px radio controls to multiple-choice/true-false answer selection in the quiz editor and student quiz attempt, leaving unrelated radio controls unchanged.
- Added fresh-install flow assertions that measure the quiz-creation and quiz-taker radio widths.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, `node --check frontend\\e2e\\flow.mjs`, and `git diff --check`.
- Not run: the fresh-install E2E flow requires a disposable database and was not executed. Production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-12 (Faculty Stream classwork list)
- Removed the six-item cap from the faculty Stream and show every published, non-archived lesson, file, link and assessment, newest upload/publication timestamp first. The displayed timestamp includes date and time.
- Added disposable-workspace E2E coverage that publishes more than six lessons and checks the Stream row count against all published work and verifies newest-first timestamps.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, `node --check frontend\\e2e\\workspace.mjs`, and `git diff --check`.
- Blocked: the workspace E2E flow was not run because a disposable database was not confirmed. Production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-11 (Login tip and college links)
- Added the reference Tip panel and Facebook/Website links to the login branding section only. The links use the referenced college destinations, open in a new tab with `noopener noreferrer`, and use existing theme tokens rather than changing the established colors.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, and `git diff --check`.
- Browser-checked: tip and both link destinations render on desktop; on a narrow 488px viewport the branding and sign-in panels stack and the document has no horizontal overflow.
- Note: production build completed with the existing large-JavaScript-chunk warning. External destinations were not opened.

### 2026-10-11 (Password visibility toggle)
- Restored the eye control beside the password field. It toggles visibility without clearing the value, has Show/Hide accessible labels, and is present for sign-in and password-setting forms.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, and `git diff --check`.
- Browser-checked: toggling changes the field from password to text and back while preserving the entered value. The browser automation's coordinate-based click was intercepted by the email field, so the React click handler was validated through a DOM click instead.
- Note: the production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-11 (Login page layout)
- Repositioned the login branding panel and sign-in card into a side-by-side layout with a modest overlap on wider screens; they stack on narrow screens. Kept the existing colors unchanged. Password reset and invitation pages retain their previous arrangement.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, and `git diff --check`.
- Browser-checked: on desktop both panels have matching bounds (461px tall) and overlap as intended; at a narrow 488px CSS viewport they stack without document-level horizontal overflow.
- Note: the production build completed with the existing large-JavaScript-chunk warning. A physical mobile-device check was not run.
- Follow-up: the centered 1080px login layout had constrained the background image to its own width. The image now covers the viewport behind the centered panels on desktop and mobile; browser checks confirmed no horizontal overflow at either viewport.

### 2026-10-11 (Login button disabled while session initializes)
- The Sign in button is gated on loading the server session because login requires its CSRF token; entered fields do not bypass that prerequisite. A failed/slow API or database session check also disabled it without a retry control.
- Made the pending reason visible on the login page and added a Retry connection action when the session check fails.
- Passed: frontend production build/type-check, ESLint, and editor diagnostics.
- Note: production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-11 (Attendance grid section selector follow-up)
- Fixed the grid's save-before-switch guard to await each in-flight/pending date save through the same result path and only then switch the section; successful saves no longer leave a stale in-flight marker blocking selection.
- Added a browser regression check that changes sections during the autosave delay and verifies the mark was persisted before the empty roster is shown.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, E2E script syntax check, and `git diff --check`.
- Note: the production build completed with the existing large-JavaScript-chunk warning.
- Blocked: live attendance browser interaction was not run because no disposable database was confirmed.

### 2026-10-11 (Section selection and attendance navigation follow-up)
- Kept zero-enrollment sections in the Attendance, Scores, and Gradebook selectors and showed their enrollment counts; Gradebook options now come from all sections assigned to the offering rather than only sections present in grade rows.
- Added section names to faculty progress rows and made progress filtering/counts accept either the section ID or its name, avoiding empty results when the identifiers are absent or inconsistent.
- Unified Attendance's selected date and Week/Month range across Grid and One day modes. Section/date/range/mode navigation now waits for pending saves and stays put after save failure; switching sections starts with clean grid edit state.
- Added regression assertions for section identity in faculty progress and for selecting empty sections, carrying calendar range across Attendance modes, and blocking section changes after a failed save.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, backend Ruff, E2E script syntax check, and `git diff --check`.
- Blocked: focused `test_progress.py` setup could not connect to Postgres at `127.0.0.1:15432`; assertions did not run. The attendance browser flow was not run because no disposable database was confirmed.
- Note: the production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-11 (Faculty roster section filter follow-up)
- Fixed empty roster results when the API response has the section name but omits the newer section ID: filtering now matches the section ID when present and falls back to the section name otherwise.
- Section options now show the number of students in the currently loaded roster, and have an explicit accessible filter label.
- Added a regression assertion that roster responses include the section ID.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, backend Ruff, and `git diff --check`.
- Blocked: the focused roster API regression test could not initialize because the isolated Postgres test database at `127.0.0.1:15432` timed out during fixture setup.

### 2026-10-11 (Attendance and progress section filters)
- Made Attendance and Learning progress section selections specific to the current offering, so navigating between subjects cannot leave a stale section ID selected or produce an empty/mismatched list.
- Added accessible labels to both filters and student counts to their section options.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, and `git diff --check`.
- Note: the production build reports the existing large-JavaScript-chunk warning; build completed successfully.
- Blocked: no authenticated browser workflow was run to verify filter interaction against live offering data.

### 2026-10-11 (Faculty/student sidebar links and section filters)
- Removed the Teachers entry from admin sidebar navigation while leaving its existing admin-only routes intact.
- Added direct offering links under My Classes for faculty and students.
- Added section filtering to the roster, faculty progress, activity review, assessment scores, and quiz-attempt lists. Existing gradebook, class-standing, and attendance filters remain available.
- Passed: frontend production build/type-check, ESLint, editor diagnostics, backend Ruff, and `git diff --check`.
- Blocked: focused backend pytest suites could not connect to the isolated Postgres test database at `127.0.0.1:15432`; every selected test failed during fixture setup with a connection timeout, so route assertions did not run.

### 2026-10-10 (Student and faculty import entry points; teacher management)
- Moved the student import entry into the term's Sections panel, added a teacher import entry in Offerings, and added admin-only teacher account management and CSV/XLSX preview/review/commit pages. Faculty imports create invited faculty accounts only; existing faculty are skipped, row errors block the whole commit, and invitation mail failures are reported for retry.
- Added the `/admin/teachers` and `/admin/teachers/import` routes to the design-system route map.
- Passed: backend Ruff and Python compile checks; faculty CSV parser smoke checks for aliases, empty files, and invalid UTF-8; Alembic upgrade/current confirmed revision `6e2b5ab0973a` is the configured database head; frontend ESLint and production build.
- Blocked: `pytest tests\test_imports.py -q` could not initialize because the isolated Postgres test database at `127.0.0.1:15432` timed out. No live browser workflow was run.
- Note: production build completed with the existing large-JavaScript-chunk warning.

### 2026-10-10 (Student file preview and faculty content editor)
- Enlarged student file previews, including a responsive full-width PDF frame and image preview.
- Changed faculty item creation so a successful create opens the item editor as a second step in a wide modal; closing flushes autosaved edits first. Existing direct editor routes remain available.
- Added browser-flow assertions for the second-step modal and preview dimensions.
- Passed: frontend ESLint, production build, and Node syntax checks for the updated browser tests.
- Blocked: live browser flows were not run because the affected scripts create/publish test data and no disposable database was confirmed for this pass.

### 2026-10-10 (Admin account action icons)
- Replaced the question-mark placeholders in the account actions column with inline mail, activate/deactivate, and ownership-transfer icons; accessible button names remain in place.
- Passed: frontend ESLint (`npm run lint`) and production build (`npm run build`).
- Blocked: no live admin-account browser check was run in this pass.

### 2026-10-10 (Login background blur)
- Added a subtle blur to the login background image on its own layer, keeping the login card and logo sharp.
- Passed: frontend production build (`npm run build`); browser check at `/login` confirmed the background is blurred and form content remains crisp.

### 2026-10-10 (Browser tab logo)
- Added the college seal as the frontend PNG favicon.
- Passed: frontend production build (`npm run build`).

### 2026-10-09 (Admin account table and bulk links)
- Replaced account cards with a responsive table, row selection, page-level select-all, and sending invitation/reset links to selected accounts.
- Kept role-based authorization and the existing create/read/update controls; accounts are deactivated rather than deleted to preserve history.
- Bulk endpoint validates all selected IDs and account states before sending, applies the existing per-account send limit, and reports partial mail failures explicitly.
- Passed: frontend ESLint and production build; backend Ruff, Python compile check, and valid bulk-request schema smoke check.
- Browser: table rendered; selecting one account enabled bulk sending, clearing selection reset the selection; at 375px the table scrolls inside its wrapper without widening the page.
- Blocked: `pytest tests\test_accounts.py` could not set up because the isolated Postgres test database at `127.0.0.1:15432` timed out. The already-running API process returned 404 for the new endpoint because it had not been restarted, so no bulk email was sent and the API flow still needs verification after restart.

### 2026-10-10 (Admin term offerings by teacher and section)
- Updated the Offerings table to group rows by teacher and show one row per assigned subject/section, with a per-row roster and edit action.
- Added per-section enrolled counts to the shared offering summary, counting active enrollments rather than section membership. The overall offering count remains available for other views.
- Merged each subject cell across its section rows and reduced table padding/action spacing to make the rows more compact.
- Passed: frontend production build (`npm run build`) and backend Ruff checks for the changed query and test.
- Blocked: the focused regression test could not initialize because the isolated Postgres test database at `127.0.0.1:15432` timed out. Re-run it when the test database is available.

| Milestone | Status | Evidence |
|---|---|---|
| 0 Skeleton | Passed (2026-10-06) | See evidence below |
| 1 Identity | Passed (2026-10-06) | See evidence below |
| 2 Academics | Passed (2026-10-06), with listed non-blocking gaps | See M2 entries below |
| 3 Teaching | Passed (2026-10-06), with listed non-blocking gaps | See M3 entries below |
| 4 Assessment/grading | Passed (2026-10-06), with listed non-blocking gaps | See M4 entries below |
| 5 AI/progress | Passed technically against the REAL Groq provider (live checks, grounding verification, limits measured); language-quality acceptance (a Filipino-proficient review of Filipino/Taglish answers and drafted questions) still pending | See the M5 live entry near the end |
| 6 Pilot verification | Built and rehearsed (exports, issue reports, backup/restore, fresh install + 27-check browser flow, accessibility sweep); NOT accepted while M5's real-Groq checks are blocked | See M6 entry below |

Acceptance gates are defined in IMPLEMENTATION_PLAN.md section 9. Never equate seeded examples or mocked AI with live acceptance.

## Evidence log

### 2026-10-06 (Claude takeover)
- `ruff check app tests`: pass. `pytest -q`: 7 passed (test DB migrated to head).
- Frontend: `npm run lint` clean, `npm run build` (tsc -b + vite) OK.
- Dev DB reset (downgrade base / upgrade head / seed-demo) to replace unusable `@example.test` seed accounts with `@example.com`.
- `GET /api/health` via API (8001) and via Vite proxy (5173): `{"status":"ok"}`.
- Browser: login page renders, no console errors; demo admin sign-in lands on `/admin`.
- Live flow against running stack (admin invites faculty -> Mailpit email with `#token=` fragment link -> accept -> replay rejected 422 -> faculty login 200 -> faculty `GET /accounts` 403 -> admin deactivates -> faculty session invalid -> login 401): all as expected.
- Pytest already covers reset (revokes sessions), handover (retains previous actor), last-admin guard, role denial, expired session.
- Browser: signed-in admin visiting `/faculty` and `/student` sees "Access unavailable"; signed-out visit to `/admin/accounts` redirects to `/login`; admin account list renders; faculty and student logins succeed (200).
- Email-before-commit: accepted. Send failure -> 503 and nothing created; commit failure after send leaves a dead (harmless) link, fixed by resend.
- Deferred to M6: Playwright suite, theme-before-paint check, full a11y/mobile pass.

### 2026-10-06 (Milestone 2, academic administration)
Backend (`app/features/academics`, `app/features/files`; migrations 23bd97b89037, 48885aaab658):
- 26 pytest tests pass (`test_academics.py` 10, `test_imports.py` 9, accounts 7); `ruff` clean.
- Covered: admin-only enforcement (401/403), subject code normalisation/uniqueness, assigned faculty sees offering and
  roster, enrolled student sees subject, unlinked student and other faculty see nothing (404 / empty), placement mismatch
  rejected, one active section per term (partial unique index), withdrawals kept as history and re-admission, include/exclude
  enrollment exceptions, closed term blocks writes (409 `term_closed`) and reopen needs a reason, new-year copy of
  sections+offerings without students while the closed term's history is untouched, duplicate offering / non-faculty teacher.
- Imports: student CSV/XLSX preview creates nothing; commit with any error row creates nothing (409); commit re-validates;
  invitations sent after commit; wrong extension / fake zip / empty / missing columns / non-UTF-8 rejected; uploads stored
  under generated keys outside the web root and never served statically. Prospectus: DOCX text extracted to a reviewable
  draft, edits use a revision check (stale save 409), invalid draft cannot commit and creates nothing, existing catalog
  codes are never overwritten, unreadable file falls back to manual entry.
- Bug found by tests and fixed: stored files have no extension, so parsers now read from in-memory streams; corrupt but
  zip-valid spreadsheets return 422 instead of 500.

Browser (real running stack, desktop + 375px mobile emulation):
- Created a school year through the dialog; committed an extracted prospectus draft through the review page into the
  catalog; imported students through the import page (preview showed the invalid-email row, "Import" button disabled while
  an error exists; corrected file imported 3 invited students and placed them in the section); term workspace showed the
  section (3 students) and the offering (ENT 101, Demo faculty 1, 3 enrolled).

### 2026-10-18 (School-year permission request)
- Removed the unconditional `GET /api/school-years` query from the shared shell. Its result was not used to render navigation;
  the Admin settings and student/term management pages retain their Admin-only calendar queries. No read-only endpoint is
  needed for Teacher or Student pages.
- Extended the school-year authorization test: Admin receives 200, Teacher and Student receive 403 `role_forbidden`, and
  unauthenticated requests receive 401. Passed focused test:
  `cd backend; .venv\Scripts\python.exe -m pytest tests\test_academics.py::test_only_admin_can_administer -q`.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory).
- Full backend suite: 322 passed, 14 failed. Failures are outside the school-year change, including invitation-mail
  configuration (503), session expiry, timezone-sensitive assessment assertions, and AI-generation/study behavior.
  Full-suite gate remains blocked pending those existing test/environment failures.
- React Query's shared client already sets `retry: false`; 401/403 failures are not retried.
- Faculty1 sees exactly the assigned subject and a read-only roster; faculty2 gets 404 on that offering and roster and an
  empty "My Classes"; an unrelated student gets 403 on the roster and an empty "My Classes"; student gets 403 on admin APIs.
- Mobile 375px: found and fixed page-wide horizontal overflow (absolutely positioned `.sr-only` header cell escaping the
  table wrapper); admin pages now have scrollWidth == viewport width.

### 2026-10-06 (Milestone 2 review round: bugs found and click-through)
Independent review flagged four risks; all checked:
- FIXED (real bug): committing a student import for students already in the target section returned 409
  `already_in_section` although the preview said OK. Same-section placement is now a no-op; regression test
  `test_reimporting_the_same_file_is_a_no_op` (nobody is re-invited, no duplicate placement). 27 tests pass.
- FIXED (real bug): after a failed prospectus commit the page kept stale rows, so "Fix the highlighted subjects" showed
  nothing highlighted. Verified in browser on the manual-entry path: invalid units now show "Units must be a number from
  0 to 99", nothing is created; correcting the value and committing creates the subject.
- HARDENED: Edit-offering teacher select is now controlled. Browser check: select shows the current teacher; saving
  without changes leaves the teacher unchanged.
- Student with data: added Demo student 1 to BSE 1-A in the Manage-students dialog; signing in as that student shows
  ENT 101 in My Classes. Other students/faculty see nothing (earlier entry).

Browser click-through completed on the real stack: new school year dialog; close term (confirm prompt) -> workspace read-only
(Add section / Assign / Edit disabled, banner shown, student list still viewable); reopen with reason; add section; manage
section students (search, add); assign subject; edit offering; enrollment exceptions include (shows "irregular" + reason),
remove (history kept as Withdrawn) and exclude (regular student shown Withdrawn with reason); subject add (code uppercased),
edit/archive (hidden from active list); prospectus extraction -> review -> commit; manual prospectus entry with invalid
then valid rows; student import preview with error row (Import disabled) then corrected import.

Remaining gaps (non-blocking for M3, tracked for M6):
- Prospectus extraction on a real PDF/DOCX prospectus (no sample template available; synthetic DOCX/CSV only). Manual entry works.
- The OS file picker was not used (file set programmatically on the real input; same upload code path).
- Light theme and keyboard/contrast audit of the new pages; Playwright suite; theme-before-paint check.
- The dev database now contains test data (school year 2026-2027, subjects, 6 demo + 3 invited students, one offering).

### 2026-10-06 (Milestone 2 follow-up after Codex review)
- Three policy changes implemented with tests (30 pytest tests pass, ruff clean, frontend lint/build clean): audited placement
  override, opt-in copying of offerings, faculty roster active-by-default with a history filter. API restarted on the new code.
- UI for these three changes builds and type-checks but was not click-tested in a browser (override reason field only appears after a
  `placement_mismatch` error; verified by API tests).

### 2026-10-06 (Milestone 3, teaching content and recoverable drafts)
Backend (`app/features/teaching`, files router; migration f8b2e20a48f0): 50 pytest tests pass (20 new in `test_teaching.py`),
ruff clean. Covered: assigned-faculty-only teach API (other faculty 404, student/admin 403, anonymous 401, faculty cannot
use the learn API); syllabus draft -> publish -> new draft -> publish with versions and superseded history; students never see
drafts; published stays visible while a new draft is edited; two-tab conflict returns 409 and does not overwrite; discard
draft keeps published; invalid grading policy blocks publish; duplicate outline ids rejected; syllabus import reads a DOCX
(course info, chapters/topics/weeks/activities/assessments/exam rows) and falls back to manual editing for unreadable
files (draft_exists guard); lesson HTML sanitised (script, onclick, javascript: links stripped); section targeting and
archiving; never-published items deletable, published items archive-only; file download authorisation (owner faculty before
publish, students only after publish and only if enrolled/targeted/not archived, other faculty/admin/anonymous refused,
attachment disposition, upload type and magic-byte checks); anchors protect syllabus nodes (publish blocked until items are
re-attached/archived; item publish needs the topic in the published syllabus); coverage per section, invisible to other
sections; announcements are targeted, published announcements remain editable and auditable, and archived announcements
are locked until restored; closed terms block every faculty write but not reads and are
re-enabled by reopening; withdrawn students get 404 on all course content but keep the subject entry.
A mutation check confirmed the download test fails when the "published revision only" rule is removed.

Browser (real stack): the institution's real DOCX syllabus (EPA 2, from the old project) was imported through the real
page into an editable draft (course info, 4 outcomes, 9 chapters/exam rows with weeks, activities, assessments); autosave
showed "Unsaved changes..." then "Saved" and the edit was on the server after reload; with the network blocked the page
showed "Offline" with a retry control and kept an account-scoped browser copy; after a reload the recovery banner offered
"Restore my changes", which saved to the server and cleared the copy; a change made from "another tab" produced the
"Conflict" state with an explicit choice (server was not overwritten) and "Load the newer version" adopted it; publishing
through the Review step; a lesson created through the dialog, written in the Tiptap editor (typing, Bold, bullet list; a
pasted script/onclick/img was stripped), published; a PDF material uploaded through the real file input and published;
student sees the published syllabus (with the teacher's "Covered in class" badge), the lesson and the file, and the
download returns an attachment; announcement created, published, visible to the student; phone width (375px): student
syllabus/lessons/lesson, faculty syllabus editor (all 5 steps), content list, lesson editor, announcements all have no
horizontal overflow and editor toolbar buttons are 44px.
Bug found by browser testing and fixed: the file-upload handler read the form after an `await` (React clears
`currentTarget`), so uploads silently did nothing.

Known gaps (non-blocking, tracked):
- Imported syllabi keep the document's hard line breaks: long chapter titles and some topics arrive split across lines
  (faculty must review; the import warning says so). Only DOCX was tuned on a real template; PDF import is minimal (chapter
  headings only).
- No UI for syllabus *subsections* (the data model supports them).
- A published syllabus's grading policy is stored and shown but not yet used (Milestone 4).
- Orphaned uploaded files (replaced drafts, deleted items) are not cleaned up yet (planned maintenance command, M6).
- Light theme and keyboard/contrast audit of the new pages; Playwright suite (M6).
- Dev DB now also holds: a published syllabus v2 (imported EPA 2), a published lesson with an open draft, a PDF material, an
  announcement, one coverage mark.

### 2026-10-06 (Milestone 3 review round: blocking defects found and fixed)
An independent read of the code paths my first checks did not reach found four defects; all reproduced, fixed and re-verified.
- FIXED - student downloads 404 after a draft/republish: `may_download` picked an arbitrary revision sharing the file, so a
  published file became undownloadable as soon as the teacher opened the editor (draft shares the file) or republished.
  Reproduced by `test_download_survives_new_drafts_and_republishing` (failed 404 before the fix); now judged across all
  revisions that reference the file, and a draft-only file stays private.
- FIXED - "Restore my changes" could silently overwrite newer server work: restore ignored the base counter stored with the
  recovery copy. Browser reproduction: copy made at revision 1, server moved to revision 2 from another tab, reload, Restore.
  Now restore uses the stored base counter: the page shows the Conflict panel and the server stayed untouched.
- FIXED - `flush()` returned false while a save was in flight (false "resolve the save problem" on Publish, false leave
  prompts, stale-counter 409s on Discard). It now joins the running save. Browser check with a 3 s delayed save: status
  "Saving...", moving to Review waited for the save, no prompt or alert, server had the text, Publish succeeded (version 2).
- FIXED - autosave rejected half-finished input as "Save failed": a half-typed reference URL or an emptied grading label now
  saves as a draft and is only refused at publish (`test_reference_drafts_save_freely...`,
  `test_incomplete_grading_policy_saves_as_draft...`).
- NEW - warning before sign-out when browser-only unsaved copies exist (previously the shell deleted them silently).
Navigation cases exercised in the browser: leaving right after typing (flushes first, server has the text, no prompt);
leaving while offline (prompt appears; Cancel stays with text intact; OK leaves and the recovery banner is offered on
return); sign-out with unsaved work (prompt; "no" keeps the session and the copy; "yes" signs out and clears it).
Also added: textless/scanned PDF syllabus import falls back to manual editing (test). 53 pytest tests pass; ruff, eslint and
the typed build are clean.

### 2026-10-06 (Milestone 4, assessments and grading)
Backend (`app/features/assessments`, migration 559daccd3b81, 14 tables): 101 pytest tests pass in total (48 new across
`test_assessments.py`, `test_activities.py`, `test_grading.py`); ruff, eslint and the typed build are clean.
Covered by tests:
- Definitions: faculty-only access; quiz validation lists every problem; graded work refuses to publish without a confirmed
  policy; drafts invisible to students; two-tab draft conflict; student payloads (list, attempt, reload, submit result,
  results) contain no answer keys, explanations or accepted answers.
- Attempts: start/resume (reload returns the same attempt), answers persisted server-side, scoring of multiple choice,
  true/false and normalised short answers, totals released immediately, idempotent submit, attempt limits, highest/latest
  score rule, availability window and late policy, expired attempts finalised with saved answers, unknown questions rejected.
  REAL concurrency: 8 parallel starts -> exactly one attempt; 8 parallel submits -> scored and released once; after
  submitting, 8 parallel starts -> exactly one new attempt (mutation check: with the per-student lock disabled this test fails).
- Locking: after attempts begin, answer keys, points, attempt limit and score rule cannot change (409); wording and
  deadlines can; question identities (keys) persist across revisions.
- Corrections: audited manual correction changes the working score and flags grades, but the student keeps the released
  score until faculty release again; releases are immutable snapshots with history.
- Scores: pending (no value) vs explicit zero; score limits; revision conflicts (incl. first save at revision 0); only
  currently enrolled, targeted students; online-quiz scores can be typed in only for no-shows.
- Activities: PDF only; every version kept; free replacement before the deadline; after it only the late policy (first
  submission) or a faculty permission (reason, expiry, single use, personal); downloads limited to the owner and assigned
  teacher; a new version never changes a released result and shows "new version since grading".
- Attendance, calculation and publication: hand-computed scenario (midterm 81.00, finals 93.00, course 87.00); missing
  = pending, zero counts, zero-weight categories never block, unmarked/all-excused attendance is not a grade, transmutation,
  course grade from ROUNDED period grades (38.34 vs 38.33), publication of ready students only with reasons for the rest,
  review flags on score/attendance/assessment-setting/policy changes with the last published grade preserved, republication
  appends a new release, results and grades are released independently, students receive only grade+remark, closed terms
  block every write, simultaneous grade publications do not collide.
Review findings fixed before building the UI (each had a failing test first):
- Attempt endpoints now verify the attempt belongs to the offering in the URL (a student could previously use an open
  subject to submit into a closed term or a subject they had left).
- No-shows/abandoned attempts could never be resolved: added audited "close open attempts" (after the deadline) and score
  entry for students who never attempted; gradebook cells show not attempted / in progress / submitted.
- A grading-policy change could silently drop graded work from the calculation: syllabus publish now refuses, naming the
  assessments; "attendance" cannot be an assessment category.
- Also: per-offering lock for grade publication; scores refused for students outside the assessment audience.
Browser (real stack): policy published; a quiz built in the real builder (category, period, one question of each type,
choices, accepted answers, autosaved total 5) and published; a student opened it, answered, RELOADED mid-attempt (same
attempt, answers restored), submitted: 4.00/5.00 with " SOLE   proprietorship " accepted, total released, nothing secret in
the page; activity PDF uploaded through the real form; teacher saw the version, the download is an attachment, and the
"new version since you graded" notice; Ana (no-show) recorded as an explicit zero through the page. Gradebook: the hand
scenario shows 81.00 / 93.00 / 87.00, Ana and Cara pending with "Not attempted", "Unreleased change" labels; publishing the
midterm showed "1 published, 2 not ready" with reasons; editing the exam 40->44 through the cell dialog showed working grade
85.00 with "Published 81.00 (v1) Needs review" and the banner while the student still saw 81.00 and only the auto-released
quiz result; releasing results and republishing gave 85.00 (v2), cleared the flag, and the student then saw 85.00 and the
three released results. Phone width (375px): all new teacher and student pages have no page-wide overflow; the gradebook
scrolls inside its own labelled region.
Bug found by browser testing and fixed: the first score save for a student with no score row always reported a conflict
(new rows started at revision 1 while pages send 0). Regression test added.

Known gaps (not accepted, tracked):
- Not click-tested in a browser: the locked-after-attempts editor state, the answer-review/correction dialog, the "allow
  resubmission" dialog, the attendance page save, the "close open attempts" button, late/closed student messages, the
  withdrawn student results-only layout. Their endpoints are covered by pytest.
- No PDF/Excel grade export yet (Milestone 6); no light-theme, keyboard or contrast audit of the new pages; no Playwright suite.
- Short answers are exact-after-normalisation by design; faculty correct individual answers.
- Faculty-entered scores for an online quiz are replaced by a real attempt if the student later submits one.
- Dev DB now also holds: a published syllabus v3 with a grading policy, one quiz with an attempt, five scored assessments,
  attendance days, a published midterm grade (v2), an activity submission.

### 2026-10-06 (Milestone 4 review round 2: flagging, snapshot provenance, remaining click-through)
A second independent review read paths my first checks did not reach. Each defect below had a failing test first; 109 pytest
tests now pass (8 new), ruff/eslint/typed build clean.
- FIXED - grade review flags missed several kinds of working-data change: a second/expired/closed quiz attempt (finalize
  never flagged), and graded work published AFTER grades were out. Over-flagging fixed too: practice work (not counted toward
  the grade) no longer flags anything, and every flag is limited to the affected work's period (a midterm change no longer
  flags finals). Tests: second attempt flags the midterm only; new graded work flags only its period; practice scores flag nothing.
- FIXED - grade snapshots now carry their sources (plan section 4): per category the assessments with revision version,
  score, maximum, selected quiz attempt / activity submission id, and the attendance days with their statuses. Test publishes,
  changes a score, republishes and reads both immutable snapshots.
- FIXED - a quiz submitted after a strict deadline silently dropped the answers sent with it; the response now says so
  (`answers_ignored`) and the page explains that only previously saved answers were scored.
- FIXED - the student quiz autosave could stall in "Saving soon..." when the student typed during a save; it now saves again
  when the running save finishes.
- FIXED - duplicate category/period keys in a grading policy are refused at syllabus publish.
- FIXED - attendance marks can be returned to "not marked" (null), which makes the grade pending again.
- ADDED - test for the institution's actual shape: flat custom categories participation 15 / quizzes 10 / projects 25 /
  examination 50 with teacher-evaluated items (83.50 by hand).
- FIXED (found in the browser) - the "Attendance saved" confirmation never appeared (the register remounts after saving).
Browser click-through of the flows previously not exercised, all on the real stack: the answer-review dialog (shows the
student answer, the faculty-only accepted answers and automatic score; Save disabled until a change and a reason) and a
correction (attempt 4 -> 5, working score updated, the student kept seeing 4, the published midterm was flagged "needs review"
with the reason); "Close open attempts" (an abandoned attempt was scored from its saved answer, 2/2, with confirmation);
the locked-after-attempts editor (banner shown; add/remove controls absent; points, type, correct-answer radios and the
attempt limit disabled; wording editable) and a wording-only republish to version 2 with the SAME question keys; the withdrawn
student's results-only layout (notice, single Results tab, "View my results" entry); the "allow resubmission" dialog (reason,
default one-week expiry, "a resubmission permission is open" shown); attendance clear/restore through the page (a cleared mark
made the midterm pending with "1 attendance day(s) not marked"; restoring brought the grade back).
Remaining gaps (not accepted, tracked): late/closed student messages were not clicked through (covered by tests); no
light-theme, keyboard or contrast audit and no Playwright suite for the new pages (Milestone 6); no grade export yet (M6).
Grading defaults are NOT institution-confirmed: raw (untransmuted) scores, 50/50 period shares, passing grade 75 and late
attendance counting 0.5 are configurable defaults the faculty must confirm in the syllabus policy.

### 2026-10-06 (Milestone 5, study help, AI quiz drafts and progress)
STATUS: **built and tested against a fake provider and a development simulator; the real-Groq acceptance items are NOT done.**
There is no `GROQ_API_KEY` in this environment, so nothing here proves behaviour on a real model.

Checks run: 170 pytest tests pass (61 new for M5: chunking/extraction, retrieval allow-list with mutation checks, citations,
study chat, reference workflow, quiz generation + review gate, progress); `ruff check .`, ESLint, the typed build and the production
build are clean. Migrations `e9266f8088cb` and `d577a614444a` upgraded, downgraded and upgraded again cleanly. `ai-check` was run and fails with the safe "not set up" message.

Plan acceptance, item by item:
- Real Groq checks pass - **NOT DONE (blocked: no API key; `.env` is on `AI_PROVIDER_MODE=fake`, which must be switched to `groq` first).** `provider.complete` is unit-tested against fakes only (errors map to fixed
  safe messages, no key or body leakage). Needed from the owner: put `GROQ_API_KEY` in `.env`, set `AI_PROVIDER_MODE=groq`, run `python -m app.cli ai-check` (it sends
  English/Filipino/Taglish chat and JSON-mode requests, and refuses to pass on the simulator), then ask one question and draft one quiz.
  Also unverified: whether `openai/gpt-oss-20b` counts hidden reasoning tokens against `max_tokens` (caps are 1500 for chat and
  1500 + 300 per question for drafts, max 12000). Requests send `max_completion_tokens` and, for gpt-oss only, `reasoning_effort=low`; a reply cut off
  (`finish_reason=length`) is rejected as an unusable response and nothing is saved. Groq's page for this model did not settle the parameter
  details, so these request fields are unverified until a real `ai-check`.
- Chosen-model record - **PARTLY.** `.env` names `openai/gpt-oss-20b` for chat and quiz. `ai-check` tests exactly the CONFIGURED models and only suggests
  Llama 3.3 70B (set it in `.env`, then re-run); it has not been run against a real key, so the model choice is unverified.
- Published-source citations are usable - tested (citation validation, internal links built from retrieved rows) and clicked through in the
  browser with the simulator: the answer showed "Sources: Lesson 1 ..." linking to the lesson.
- Private/assessment content excluded from retrieval - tested, including a mutation check that fails if a draft, archived item, other offering,
  other section or assessment text could be retrieved, and that quiz questions/answers never appear in a prompt.
- Invalid AI generation stays draft - tested: ten kinds of malformed output are rejected whole and nothing is saved; provider errors save nothing;
  a term closed or a source archived DURING the provider call stops the save.
- Faculty review required after latest edits - tested and clicked through: publish disabled, review unlocks it, editing the title cancelled
  the review and disabled publish again, server refuses with 409 `review_required`, stale review is a 409 conflict.
- Progress idempotent and timezone-correct - tested: retries, expiry and faculty closing do not count, every activity version is an event but one
  step, withdrawn/closed-term refused, Manila day/week boundaries (a 23:30 UTC event lands on the next Manila day; weeks start Monday).
- English and Filipino/Taglish behaviour demonstrated - **NOT DONE (needs a real model).** Prompts ask for it and the not-covered reply is bilingual;
  the simulator only echoes source text.
- Limitations against cheating documented - `docs/AI.md`.

Browser run on the real stack with the DEVELOPMENT SIMULATOR (clearly labelled in the UI). The browser pane could not draw (screenshots timed out), so this was
driven and read through the DOM (clicks, typed values, page text, layout measurements); nobody has LOOKED at the rendered chat, bar chart or banners yet: faculty drafted a quiz from a lesson
(AI banner, per-question source line, "needs review" badge on the list), review gate behaviour above, reference text (typed, approved, a real HTTPS
fetch of a public article, publish -> 5 searchable passages), student marked a lesson complete, asked study help (cited source shown), took and
submitted the AI quiz (no sources/answer data in the attempt view), "My progress" went 1/6 -> 2/6 steps, faculty progress page showed the class
with no chat content, no horizontal overflow at 375 px on the new student and faculty pages and the generate dialog.

Defects found while building/verifying and fixed: `safe_index` raised after a failed flush (now a SAVEPOINT, regression test); the CLI did not load every
model so `reindex-chunks` crashed (it now loads them); the simulator quoted the rules instead of the lesson and failed on sources with a locator (tests added);
the generate dialog offered a corrupt PDF as a source (now only items with searchable text).

Remaining gaps (tracked, not accepted): real Groq (above); no embeddings (plain full-text, so paraphrased questions can miss a lesson; Filipino
questions over English lessons rely on shared words); scanned PDFs/images have no text (no OCR, faculty see "0 passages"); no keyboard/contrast audit
or Playwright suite for the new pages (M6); editing a published AI quiz needs a fresh review by design; chat has no streaming; no pagination of long
conversations; faculty cannot see which sources students ask about (privacy by design).
Dev DB additionally holds: a published AI-drafted practice quiz, a published reference item with approved text, one student's lesson completion,
chat messages and a submitted attempt. `.env` now sets `AI_PROVIDER_MODE=fake` (development only; `.env.example` ships `groq`).

### 2026-10-06 (Milestone 6, exports, support, pilot verification)
STATUS: **built and rehearsed; the pilot is NOT fully accepted** because Milestone 5's real-Groq checks are still blocked by the missing API key (`.env` is on the development simulator).

Checks run: 203 pytest tests pass (33 new in M6: exports 21, issue reports 6, backup/verify 6); `ruff check .`, `npm run lint`, the typed build and the production build are clean; migration `c1cc39ea1b74` (issue reports) upgraded, downgraded and upgraded again.

Plan acceptance, item by item:
- Exports match the selected offering/section/period and publication status - tested (published vs working, section filter, period, course columns, release metadata from the snapshot, mixed policy versions) and the real PDFs were opened and READ in headless Edge (published and preview, three students).
- Draft exports are visibly marked as previews - tested: a banner in the first sheet row and on every PDF page (a 150-row document was generated and every page checked), and "-PREVIEW" in the file name; the UI warns before downloading.
- Admin cannot export teaching grades - tested (403 for administrators, students, other teachers get 404, anonymous 401) and checked again in the browser flow.
- Restore preserves files and publication history - FIRST rehearsal (superseded, see the second addendum): it verified far less than stated, because the manifest covered only 4 tables. REDONE with the corrected tooling on the real dev data (518 rows in 46 tables, 44 content fingerprints, 7 files): backup refused while any v2 writer ran, then succeeded; the restored copy matched the manifest (row counts for every table, SHA-256 of every file, and a content hash of every table including grade snapshots and the audit trail); 173 sessions and 3 emailed links were revoked in the copy; a second API on the copy accepted sign-in, rejected a pre-backup session cookie, served 3 published items, downloaded the PDF at its original 125 bytes, showed the grade release and produced both exports; altering one grade snapshot in the copy made verification fail. The rehearsal database and folders were removed afterwards.
- Complete browser flow passes - `scripts/rehearse-fresh.ps1`: empty database, migrations to head, bootstrap administrator, then 27 checks in headless Edge: invitations delivered by email and accepted, structure built, a lesson written in the editor and published, a quiz authored and published, the student read the lesson, took the quiz (no answers revealed), progress 2 of 2, the teacher published the midterm grade (the student saw 100), XLSX and PDF exports downloaded and opened, the preview named as a preview, students cannot reach or export the gradebook, administrators cannot export or read it, the teacher cannot read a student's study conversations, an issue report went from student to administrator and back with a reply, and the finished pages had no axe violations or overflow. The live data was proven unchanged afterwards.
- Outstanding risks/blockers explicitly listed - below.
- No simulated feature represented as working integration - the simulator is labelled in the UI and in the status endpoint, `ai-check` refuses to pass on it, and Milestone 5 remains "live acceptance blocked".

Accessibility, theme and mobile pass (automated, Microsoft Edge): axe-core WCAG 2 A/AA on 152 page states (admin, faculty, student main pages; light and dark; 1280 px and 375 px) plus whole-page overflow and 44 px target checks, and 8 keyboard/theme checks (skip link, dialog focus trap and focus restoration, visible focus, "System" theme following the operating system live, an explicit choice overriding it). The first sweep found and I fixed: the theme selector lost its label below 640 px (critical, 38 pages), muted text on tinted badges at 4.45:1, a scrollable table region without keyboard access, and 76 undersized back/brand/download links. The final sweep: 0 violations, 0 layout problems. Visual review of screenshots (student study, progress in light and dark, phone layout, faculty gradebook with the export panel, administrator reports, the two PDFs) found no layout defects; the same review exposed that the running API had not been restarted with the new routes, which automated checks had not caught.

Remaining risks (not accepted, tracked):
- Real Groq verification and English/Filipino/Taglish behaviour (Milestone 5) - needs `GROQ_API_KEY`, `AI_PROVIDER_MODE=groq`, then `python -m app.cli ai-check`.
- The institution's official grade-export form, retention and backup schedule are unknown; exports are clearly labelled "not an official institutional form"; no off-site or scheduled backup exists (one manual command by design).
- The backup and restore scripts are PowerShell + Docker (Windows host); they were rehearsed only against the Docker Postgres used here, not a managed database or a Linux host. Restore into place (replacing the live installation) is documented but was deliberately not performed.
- The browser flow builds the school year, subject, section, offering and syllabus through the same API calls the setup pages make rather than clicking through those pages (those pages were exercised in earlier milestones); email is Mailpit only, not a real SMTP service.
- Browser coverage is Microsoft Edge (Chromium) through emulated viewports; no Firefox/Safari, no physical phone, no screen reader or user testing; axe-core catches only part of WCAG.
- Not load-tested: a real class's size, concurrent publication and large PDF exports; passwords policy, session lifetime and rate limits are the defaults chosen in Milestone 1.
- Grading defaults remain unconfirmed by the institution (raw scores, 50/50 period shares, passing 75, late attendance 0.5).
- Dev database/state: contains test data from all milestones; `.env` is on the simulator; a backup of it is in `var/backups/`.

#### Milestone 6 addendum: independent review round (same day)
An independent review of the finished milestone asked for stronger evidence and found defects my checks had not reached. All of the following were done after the entries above:
- FIXED - the restore upload-folder guard compared paths case-sensitively (Windows paths are not), so `VAR\UPLOADS\x` slipped past the "inside the live upload root" check. My first attempt to patch it silently failed and my own test then ran a real restore into a subfolder of the live upload root (plus a stray database). Both artefacts were removed, the live files and databases were re-checked (the six live upload folders unchanged; the only difference from the earlier manifest was ten new audit-log rows from later sign-ins and exports), and the guard was corrected and re-tested with mixed case, a parent folder, a deep child and `..` segments: all five refused with no side effects. The backup's "API is running" check now takes `-ApiPort` instead of assuming 8001.
- FIXED - PDF layout with many categories: names broke inside words and the table needed 6 pages. Widths are now allocated by weight (tested for 8 to 16 columns) and the stress file (7 categories, 55 rows, mixed policy versions, course period) is 3 readable pages with the preview banner on each. Known limit: a very long category heading can still wrap inside a word when there are 7 or more categories; more than about 16 columns is not supported.
- ADDED - a real clean install: the tree was copied without `.venv`, `node_modules`, `.env`, `dist` or `var`; a brand-new Python 3.12 venv installed from `requirements.txt` and `requirements-dev.txt`; `import app.main` worked; all 200 backend tests passed from that venv; `npm ci`, `npm run lint` and `npm run build` passed in the copy. A diff of the settings against `.env.example` found no required setting missing (two optional ones, `AI_MESSAGES_PER_MINUTE` and `UPLOAD_ROOT`, were undocumented and are now listed). The earlier "fresh installation" rehearsal reuses the existing venv, node_modules, `.env` and Docker volume, so it proves a fresh DATABASE and upload folder, not a fresh machine.
- ADDED - accessibility states the main sweep missed: `npm run e2e:states` audits the signed-out screens (login, forgot/reset password, accept invitation, not-found), every dialog opened from a New/Invite/Add/Draft/Create button on the admin and faculty pages (invite user, new school year, add subject, new item, draft a quiz with AI, new assessment, new announcement), and an in-progress quiz attempt, in light and dark at 1280 and 375 px: 52 checks, 0 axe violations. It found two undersized sign-in links, now fixed. Precise coverage of all browser checks: axe-core WCAG 2 A/AA, whole-page overflow and 44 px targets over 152 signed-in page states plus those 52 states; keyboard behaviour on the admin accounts page only (skip link, dialog focus trap and restoration, visible focus, live theme switching); a visual read of selected screenshots, not every page.
- DOCUMENTED - actual route map in `docs/DESIGN_SYSTEM.md` and actual dependency versions in `docs/ARCHITECTURE.md`.

Gaps found by that review and NOT closed:
- The plan's comprehensive development seed (two terms with one closed, attendance in every status, late and unsubmitted activities, released and unreleased scores, review-flagged grades, progress events, issue reports) is not built: `seed-demo` creates six accounts only, and the development database holds data created by hand and by test calls. The flow script's setup calls would be the basis of a fuller seed.
- The multi-role flow and the sweeps were not run on a clean machine; they ran against the dev machine's stack.

Repository/configuration changes made in Milestone 6 (so nothing is a surprise): ruff ignores import ordering in generated migrations; Vite reads `VITE_PORT` and `VITE_API` (defaults unchanged); ESLint has a block giving `frontend/e2e` Node and browser globals; `npm run test:e2e` now runs the keyboard and sweep checks (the earlier placeholder expected `@playwright/test`, which was removed); `bootstrap-admin` accepts `--password-env NAME` for scripted setup; new `backup-manifest`, `verify-restore` and `revoke-restored` commands; `.env.example` gained `AI_PROVIDER_MODE` and two optional settings; `.env` is on the development AI simulator. No git commits exist. `var/backups/` holds a dump of the development database including password hashes (gitignored; keep private or delete).

#### Milestone 6 second addendum: final Codex review (channel #10) and two incidents of my own
Codex reviewed the finished milestone. Its findings and what was done:
- Course export semantics: AGREED. A published Course export reproduces its own release, so its Midterm/Finals columns are labelled "(used for this Course release)" and show the values stored with that release, not newer period releases. Tested: after a midterm republication the Course row still shows the original midterm value, and the Course review flag survives until the Course grade itself is republished.
- Backup consistency: the backup now refuses while ANY v2 writer runs (an API on any port, or a maintenance command), not just port 8001 (conservative: any Python running `uvicorn app.main` or `-m app.cli`; `-AllowLive` overrides). The manifest now fingerprints the COMPLETE content of every table except sessions and one-time tokens (44 tables), so a changed snapshot, revision body, score, feedback or audit entry is detected; tested by altering each.
- Restore alias safety: the guard now resolves 8.3 short names and rejects junctions/symlinks in the target path, compares real long paths case-insensitively in both directions, and re-checks right before writing. Tested with a junction to the live root, mixed case, `..` segments and a short name.
- Keyboard: AGREED a targeted keyboard-only pass was needed. `frontend/e2e/keyboard-flows.mjs` completes, with Tab/Space/Enter/Escape and typing only: a student quiz with all three question types and submission; a faculty dialog with a validation refusal, the lesson editor, an autosave edit-conflict resolution and publish; a gradebook score editor (opens, holds focus, Escape returns focus) and reaching the publish and export controls; phone navigation; and a dialog showing a server error. 17 checks. It found one real defect, fixed: Escape did not close the open phone menu or return focus to its button. Every keyboard stop had a visible focus indicator.
- Seed: AGREED non-blocking; `seed-demo` is account-only and the comprehensive seed stays an open gap. The reproducible construction of a teaching context is `scripts/rehearse-fresh.ps1`.
- Issue reports: no privacy concern; rate-limit records are database rows keyed to the reporter and not exposed.

Two defects of my own tooling found while doing that, both disclosed here:
- The backup manifest covered only 4 tables. The command-line process only loaded some model modules, so the table counts and fingerprints silently skipped everything else, while pytest (which loads every model) could not see it. Consequently the first restore rehearsal's "counts and history match" was much weaker than I reported; the database dump and the file checksums were complete, the table-level verification was not. Fixed (all models are registered; a test runs the real command-line path in a separate process and compares with every table in the database) and the backup/restore rehearsal was repeated in full (see the corrected bullet above).
- While testing the restore guard I ran a case using an 8.3 short name (`LEARNS~1`), which Windows resolves to the OLD LearnSync v1 folder (`C:\Dev\others\learnsync`, a read-only reference). The guard behaved as designed for what it checked, but nothing forbade writing there, so a real restore copied the upload files into `learnsync\var\uploads\viashort` (and created a stray database). I removed exactly what was created (the folder after confirming it held only the six upload shards copied from this project, and its two empty parent folders `var\uploads` and `var`) and dropped the database; the old project's top level is unchanged. The scripts now have a protected-folders guard (`Assert-NotProtected`: the sibling `learnsync` folder plus anything in `PROTECTED_PATHS` in `.env`) used by restore, backup and the rehearsal, and the same case is now refused. An earlier, similar slip (a guard patch that silently did not apply, so a test restore ran into a subfolder of the live upload root) was cleaned up the same way and is described in the first addendum.

Final verification on the final code: 203 backend tests pass; `ruff`, `npm run lint`, the typed build and the production build are clean; the accessibility sweeps (152 signed-in states, 52 states of dialogs, signed-out screens and a quiz attempt) report 0 violations and 0 layout problems; keyboard checks 8/8 and 17/17; the fresh-installation rehearsal passes 27/27 and proves the live data unchanged. Pilot acceptance still waits on Milestone 5's real Groq checks.

#### Design gap found by the user after Milestone 6 (not previously recorded)
The plan (section 5) names the prototype's Variant A as the layout baseline, with Google Classroom and Brilliant as inspiration. I applied its palette, tokens, theming and general restraint, but I did NOT build its layout: the prototype has a dark navy sidebar, a student dashboard (daily progress strip, "pick up where you left off", course updates, next milestone, study-assistant card) and a to-do page. The built home pages (`/admin`, `/faculty`, `/student`) are bare placeholders with one button, "My Classes" is a plain card list, and there is no cross-subject to-do or progress dashboard. I never compared the finished screens with the prototype before reporting the milestones, so earlier "design system" statements overstated the match. Open work: role dashboards, a student to-do, the "next step" prompt, and styling the subject cards like the prototype.

#### Design-completion gate (Milestone 6), run after the user's question and Codex's ruling (channel #11)
Codex ruled that following Variant A is a REQUIRED completion of the agreed design, with a gate: compare the three dashboards and representative pages with the prototype in light, dark, system, desktop and phone; exercise links, back/cancel and empty/loading/error states; accessibility and keyboard checks on changed screens; verify counts against real authorised records; no demo-only claims in screenshots. This is what was built and checked.

Built:
- Navy sidebar in the prototype's treatment (grouped navigation with icon plus visible text, current-location marker, its own focus colour so keyboard focus stays visible on navy), logo mark, institution tag, name and role with an initials avatar. In dark mode the sidebar is a darker navy; on phones it is the existing hamburger menu (Escape closes it).
- Role dashboards at `/student`, `/faculty`, `/admin`, backed by `GET /api/dashboard/{student,faculty,admin}`:
  - Student: greeting, "Learning activity this week" (Monday to Sunday from VALID events only, no streak or study-time language), counters for today, a "Your next step" card (the first incomplete applicable published lesson, otherwise the nearest to-do), subject cards with progress bars, To do, "Awaiting feedback", "Another attempt available", Course updates (published announcements, newly published materials, the student's own released results and published grades from the last 30 days) and a Study help card.
  - Faculty: "Your next teaching task" (submissions to grade, else grades needing review, else drafts), a counts strip, subject cards with workflow links, upcoming deadlines, per-subject progress summary (class average, quiet students; labelled "not a grade").
  - Admin: academic-management shortcuts, "needs your attention" (open reports, then invitations not accepted, then unconfirmed imports), counts, open terms, recent account changes (sign-ins excluded), reports shortcut.
- Subject cards in the prototype's style on both "My Classes" pages (code, term badge, progress bar, quick links, Open).
- Rules enforced server-side and tested (11 tests): per-offering authorisation (section targeting, enrolment, published only), nothing from withdrawn enrolments or closed terms, a submitted quiz with attempts left is "Another attempt available" rather than unfinished, submitted work with no released result is "Awaiting feedback", opening a lesson changes nothing, drafts/unreleased scores/other sections/other students never appear, the faculty dashboard counts only the teacher's own offerings and never includes study conversations, the admin dashboard contains no grade/score/submission/draft/conversation data.
- Defects found while checking and fixed: the header theme selector did not save to the account, so a saved preference silently undid it on the next load (found by reading the code against Codex's review target; now covered by a check); greeting used the last word of the name ("Good evening, 1."); admin activity was dominated by sign-ins; phone header wrapping and week-tile overflow; the dashboard grid overflowed the page on phones (its columns grew to fit a table); undersized links on the new cards.

Compared with Variant A, deliberately NOT copied: the demo role/variant switcher; "18 min study time"; pre-filled ticks for past days (ours show only real events); a separate To-do page and separate Daily/Weekly/Assessment-results sidebar entries (Codex: optional; the dashboard To-do list and the per-subject Progress and Results tabs cover them); the horizontal phone nav strip (we keep the accessible hamburger); the prototype's sample names and figures. Wording differs in places ("Your next step" rather than "Pick up where you left off", because we cannot claim a reading position).

Checks (final code): 214 backend tests pass; ruff, ESLint, typed build clean; axe-core sweep of 152 signed-in page states (including the three new dashboards, light/dark, 1280 and 375 px) 0 violations and 0 layout problems; 52 states (signed-out screens, dialogs, quiz attempt) 0 problems; keyboard checks 11/11 (theme persistence after reload and sign-out/Back included) and keyboard-only workflows 20/20 (dashboards included); screenshots of the three dashboards, the subject lists, dark mode and the phone layout were read and compared with the prototype's student, faculty and admin screens. Codex's other review targets: modal-versus-page rules (short forms use dialogs; syllabus, content, quiz editor, gradebook and imports use pages) and the table scroll regions were consistent with what I could see; logout clears the query cache and the hard navigation leaves nothing for Back. I did not do a line-by-line audit of every page against section 5.

Not done / open: the comparison is by eye against screenshots, not pixel-measured; real classroom-sized data was not used (the dev database holds a handful of students); the dashboards were not exercised on a physical phone; Real Groq verification (Milestone 5) is still the pilot blocker.

Final fresh-installation rehearsal on this code: 27/27 checks, live data proven unchanged. The "Design gap" entry above is resolved by this gate, apart from the open items listed here.

#### Design gate: Codex post-build review (channel #12) and closure
Codex found no missing required element and no design blocker, with two changes, both applied:
- Faculty progress wording: "N students quiet this week" became "N enrolled students with no recorded learning activity in the last 7 days", with the explanation that it counts lesson completions and submissions only (not attendance, effort or risk, and not a grade); the page intro no longer says who "may need a nudge". The "average" is now labelled "Average completion" and defined as the mean of each student's completed steps out of the steps that apply to them (students with no applicable steps are left out).
- Student fallback: when all lessons are done the card says "Your next task" and shows the nearest to-do; when nothing remains it says "You're up to date" with links to the subjects and Study help.
Codex's confirmations to keep true: following a link re-checks authorisation on the server (the dashboard only lists links; the pages enforce access, and the query cache is cleared on sign-out); updates are titles only for the student's own records; admin activity shows actor label, action and time with no emails or tokens; short forms are native dialogs, long editors and the gradebook are pages with back links, draft/published state is explicit ("Published v1 · editing draft"), and wide tables scroll inside their own region (all already covered by the checks above).
Re-run after these changes: both accessibility sweeps (0 violations, 0 layout problems), keyboard checks 11/11 and 20/20, and the fresh-installation rehearsal 27/27 with the live data unchanged. The design-completion gate is closed. Pilot acceptance still waits on Milestone 5's real Groq checks.

#### Milestone 5 live Groq verification (the user added `GROQ_API_KEY`; `.env` now has `AI_PROVIDER_MODE=groq`)
STATUS: the real provider path now WORKS and was exercised end to end through the app; acceptance is still NOT complete (limits below). Model in use: `openai/gpt-oss-20b` for chat and quiz drafting (chosen model recorded; Llama 3.3 70B was not tried).

Executed against the real provider:
- `python -m app.cli ai-check`: 11 models listed; English, Filipino and Taglish chat replies and a JSON-mode request all succeeded with the app's own request code (`max_completion_tokens`, `reasoning_effort=low` accepted).
- Study questions through the real endpoints as a student (English, Filipino, mixed Filipino/English), an off-topic question, a prompt-injection attempt, a request for quiz answers, and a question the materials barely cover.
- Quiz drafting through the real endpoint as faculty from a lesson and a fetched web article; the draft saved unpublished, `ai_generated`, review required before publishing (409 `review_required` confirmed).
- Provider headers read: this key's limit for the model is 8,000 tokens per minute and 1,000 requests per day.

What the real model did that the simulator and fakes never could, and what was done (all with tests):
1. NOT GROUNDED. It explained topics from general knowledge that the materials do not contain, wrote tags as "[ S1 ]" or omitted them (so every "cited" flag was false), and once attached a FALSE [S1] to an outside-knowledge explanation. Fixes: a strict prompt; tolerant tag reading; replies must be JSON with a verbatim quote for every cited source and each quote is checked to literally appear in that source (an invented quote or tag makes the reply untrusted); a second small, temperature-0 call checks that the cited passages state everything the answer says (false or unparseable = not shown); an unverifiable reply gets one repair attempt and otherwise the student sees the honest bilingual "not found in your published materials". Students see "Where this came from" with the verified quotes. After the change the real model answered the on-topic questions with short, quoted, cited answers and refused the off-topic, injection, quiz-answer and barely-covered questions; one borderline case (break-even analysis, which the article mentions only in passing) was answered in one run and refused in another. This is a strong mitigation, not a guarantee: the assistant's wording around a verified quote can still be wrong.
2. PROVIDER LIMIT. 8,000 tokens a minute means only two or three study questions a minute fit school-wide, and quiz drafting and chat collided (the app showed the safe "busy" message). Token use was cut (5 chunks / 8,000 characters of sources, 4 history messages, smaller output caps). A class cannot be served by this tier; see the risks below.
3. WRONG LANGUAGE. One quiz draft came back in French from English sources. Faculty now choose the quiz language (Same as the materials, English, Filipino, Taglish) and the prompt states it; 0 of 3 later drafts were non-English (one observation before, three after: not proof).
4. Groq returns HTTP 400 `json_validate_failed` when its JSON mode produces malformed JSON; it was mislabelled "model unavailable". It is now a bad reply that gets the repair attempt.
5. Study help stayed paused forever because of an unfinished attempt on an ARCHIVED quiz. An attempt now pauses study help only while the quiz is published, not archived and not past a strict deadline.

NOT DONE / unverified: judgement of the Filipino and Taglish answers and drafted questions by a fluent reader (I can only judge English); a load test; behaviour on Llama 3.3 70B; a paid tier; more than a handful of questions per scenario (these are samples, not a measured accuracy); one `quiz_in_progress` refusal during a live run that I could not explain or reproduce.

Codex review of these findings (channel #14), and what was done:
- The grounding design ((b) quotes + (c) support check) is acceptable for the pilot on conditions, all applied: the support check now says explicitly that a source which merely mentions a term does not support a definition, formula, steps or example (and `ai-check` runs that exact trap against the real model: it passed); the docs state the residual risks (docs/AI.md: a quote proves a passage exists, not that it supports every claim; the same-model verifier can be wrong; retrieval can miss material; language needs human review; assessment isolation cannot stop outside tools). Codex's blocker, which still applies: an answer that materially exceeds its evidence presented as verified.
- Distinct friendly messages: missing evidence ("I couldn't find enough information in your published materials"), a request for assessment answers (a friendly decline that offers a separate practice example), and an unverifiable or malformed reply ("I couldn't produce a reliably supported answer"); prompt injection gets the ordinary subject-scope response.
- A shared provider cooldown: after a 429 the provider's own retry-after (bounded 1 to 60 s, default 20 s) pauses every request in the process; a rate limit is never repaired or retried as bad content; the student's question is kept (tested). Limits are documented as observed for this account and model; a paid tier is not a mandatory pilot feature and whether it would give whole-class capacity is unknown.
- Quiz language: the selection is saved with the draft (new column `ai_language`, migration e67a8c8e4e4a upgraded, downgraded and upgraded) and with the generation record; the review screen shows it and reminds faculty to check the language; wrong-language drafts stay unpublished and can be discarded and regenerated.
- Closing checks Codex listed: `ai-check` now exercises the final pipeline (7 probes, all passed against the real model with the reduced budgets, including the verifier on its own and quiz validation); `json_validate_failed` is a bad reply (repair, nothing saved); a lesson archived while the provider is thinking is never cited (tested); the study pause at the archive and deadline boundaries (archived, strict deadline passed, late work still accepted) is tested; truncated replies are rejected for chat and quiz (tested at the provider level and for drafting); the Filipino-proficient review of a small English/Filipino/Taglish sample is STILL PENDING and is the remaining condition for claiming language-quality acceptance. Technical integration can be reported as verified while that review is pending.
- Open (Codex, unknown): the verifier's false-acceptance rate and multi-call capacity were not measured.
Pilot acceptance now waits on that language review (and the institution's confirmations listed earlier), not on provider access.

#### Flow versus the mockup (the user asked; Codex reviewed, channel #13)
Codex compared the prototype's page-by-page journeys for all three roles with the built routes. Verdict: the built flow follows the intended journeys; keeping teaching work inside each subject (tabs and card shortcuts) instead of one sidebar entry per subject screen is permitted by plan section 5 and was judged an acceptable consolidation; the dashboard's direct links keep the prototype's shortest daily paths. Separate sidebar entries for To-do, My grades, Study assistant, Daily/Weekly progress, Assessment results, Teacher assignments, Students, Examination records, Student progress, Grading, Assessments and a Help page are OPTIONAL (not twelve extra destinations merely to mirror the prototype). DO NOT BUILD: fake study time, pre-completed days, canned chat, role switchers, historical mapping, report attachments, section-code approval flows.
Three REQUIRED changes, all done:
1. Back/Cancel return to where the user came from (the dashboard, a term workspace, the assessments list), with a parent fallback for direct links; never an unconditional history jump. A reload keeps its place. Implemented for lessons, work items and attempts, the grading page and rosters, and the dashboard and subject cards pass their origin along.
2. The student syllabus links each chapter/topic to its published lessons and materials.
3. "Results" is now "Grades & results" with the headings "Published grades" and "Released assessment results".
OPTIONAL items left for later: next-lesson and My-work links after completing a lesson, a "Create assessment" shortcut from content, an assessment-type filter, and the labels "Chapters & topics" (for "Coverage") and "Assign teacher & sections".
Checks: 14 flow checks on the dev stack (dashboard to lesson/work and back, faculty dashboard to grading and back, term workspace to roster and back, direct-link fallbacks, phone width 44px, Enter on Back) and the fresh-installation flow extended to 29 checks (the dashboard next step and a syllabus topic linking to its lesson, each with its Back). Two script mistakes of mine were found while writing them: a reload deliberately keeps its history state, and the sign-in limiter allows only five attempts a minute.
Also noticed while verifying: someone else was using the dev application during one of my rehearsals (live audit rows by "Demo faculty 1" fetching an electric-current article that no script of mine touches), which made the "live data unchanged" proof fail once; the fresh stack left no accounts or events in the live database, and a re-run in a quiet moment passed (29/29, live data unchanged).

#### Learning flow, dialogs, paging and study-chat deletion (user request; Codex rulings #15 and #16)
The user found the student Lessons and My work pages overwhelming (flat cards, no sequence, no done status, "which quiz now?") and asked about modals, paging and deleting AI chats. Codex ruled the fix is STRUCTURE, not a view switcher (not built), and required the items below as an extension of the design gate, not a new milestone.

Built and checked:
1. Lessons & materials (student): grouped under the published syllabus chapter/topic in syllabus order, then the faculty-set order inside the topic, unattached items under "Other materials"; each lesson shows "Completed" or "Not marked complete" (files and links are resources and get no completion chip); an "Up next" marker, a "Continue" button, "N of M lessons marked complete", "Next lesson: …" after marking complete and "All published lessons completed" with a link to My work at the end. One ordering function (`ordered_published`) feeds the list, the dashboard "next step" (via progress steps) and the Next link, so they cannot disagree.
2. Faculty Content: the same grouping, Up/Down buttons per item (announced in a live region, disabled in a closed term), states "Draft", "Published vN", "Published vN with newer draft", "Archived", and a title search. Order is stored per item (`learning_item.position`, migration `cb4f92b46a0b`, existing items numbered by creation time per subject); reorder is `PUT /api/teach/offerings/{id}/items-order` for one group and refuses a stale list (409).
3. My work (student): server-computed `bucket` per item (To do, Another attempt available, Upcoming, Submitted·awaiting feedback, Completed, Closed), sorted earliest deadline first with no-deadline last (Upcoming by opening time), an "Up next" marker on the nearest to-do, "Late submission allowed" only when late answers still count, attempts used/left shown, a submitted activity keeps "Submitted" until feedback is released (never a zero). The dashboard To do / Awaiting / Another attempt lists now read the same bucket.
4. Faculty Assessments: a searchable list with a type and status filter showing type, syllabus placement, audience, grading category, availability and deadline and publication state. Individual publish per assessment is kept (Codex: sufficient; no bulk/scheduled publish, no "Coming soon", no prerequisites or locking).
5. Report a problem is a dialog; the dialog component now asks before Escape or × throws away typed text; the dialog stays open with the typed text after a server error; focus returns to the opener.
6. Admin reports: server-side paging (default 25, max 100) with status, type and text filters and a total, replacing the silent 200 cap. Study conversations and messages page newest-first ("Load more chats", "Load earlier messages"); announcements ("Load more announcements"). Gradebook: find-a-student, section and period filters, sticky header and contained scrolling (filters only change the view, Publish still acts on every ready student). Subject catalog and faculty content/assessments: client-side search (these are bounded lists; Codex accepted client filtering for bounded lists, I did not build server search for the catalog).
7. Study chats: a student can delete a whole conversation (own only; messages and saved sources are hard-deleted; the audit keeps the count, never the text). Withdrawn students and closed terms can still read and delete their own history but cannot ask; the withdrawn tab bar now shows "Study help history". The page explains how chats are handled (private within LearnSync, text sent to the provider, answers can be wrong, no effect on progress or grades, backups may keep copies until they expire).

Checks actually run: backend 235 tests pass (new: ordering/reorder/completion/next-lesson, paging and filters of reports, conversation deletion and withdrawn access, conversation/message paging); ruff clean; tsc, eslint (0 warnings) and production build clean; accessibility sweep 152 pages 0 violations and 0 layout problems (it first found 21px link targets in the new lists, fixed); state sweep 52 pages 0 problems; keyboard 11/11; keyboard-flows 21/21 (the Escape test was rewritten for the discard prompt); flows-back 12/12; the fresh-installation rehearsal 37/37 (new: second lesson, grouping and chips, Up next, reorder by button, student sees the new order, Next lesson, My work Completed, deleting a chat) and the live installation proven untouched afterwards.

Not done / known limits: no drag-and-drop (Up/Down buttons only; Codex: optional); Order is by item, not by revision, so a reorder takes effect for students immediately (Codex preferred revision-level storage so draft ordering cannot change the published sequence; I judged a reorder to be a teaching-order decision, not content, and it is audited; say if you want it per revision); the standalone file-replace form stays inline in the editor (it is part of the editor); my own list of reports is not paged (limited to 10 new reports an hour); server-side catalog search was not built; no automatic expiry of study chats (no retention policy was confirmed); deactivating an account does not delete its chats. A Codex post-build review of this work is recorded in DECISIONS.md.

Codex post-build review of the above (channel #17) found six real defects; all fixed and re-tested:
1. Reorder only compared the SET of items, so a second tab with an old order could overwrite a newer one. The request now carries the order the editor was looking at (`expected_ids`), the group is locked while it is compared, and any difference returns 409 (tested: stale order, non-permutation, foreign list).
2. Faculty grouping used `published ?? draft` anchors per field, so an item published as unattached but with a draft topic was grouped differently from the server. Both now take the anchor of the revision students see, else the draft (tested).
3. The last lesson said "All published lessons completed" even if earlier lessons were not done. The API now returns `all_completed` and `first_incomplete`; the page says "End of the lesson sequence" and offers the first unfinished lesson (tested).
4. Announcement "Load more" grew a `limit` past the API cap of 200. Announcements, and the reporter's own reports, now use bounded pages (`limit` max 100, `offset`, `has_more`); tested with more rows than a page.
5. Chat paging used a bare timestamp and skipped rows that tie. Conversations and messages now use an opaque `timestamp~[role~]id` cursor matching the full sort order; tested with every row at the same instant.
6. My own reports are paged.
Wording: the Content page now says reordering takes effect for students immediately and edits stay drafts; the disabled reorder in "Other materials" is explained with a link to the item; Publish grades states that it covers all ready students across all sections regardless of table filters.
Codex accepted: item-level order (a live, audited teaching-order action), client-side catalog/content/assessment search for pilot sizes (it is NOT bounded by design: larger histories need server paging), no drag-and-drop, the inline file replace, and no chat expiry.
Re-checks: backend 237 pass; fresh rehearsal 41/41, including 42 lessons (student list answered in about 0.4 s), no sideways scroll and 44px targets at 375px for the student and faculty lists, and the content search; I also looked at the phone screenshots. Observation: with 42 lessons the phone page is very long (about 7,000 px); groups are not collapsible, which I left alone.

#### Per-student standing page for faculty (user request; Codex #18)
Students often ask a teacher where they stand. Faculty can open one student's standing in one subject from the roster, the progress table or the gradebook ("Open full standing"): `/faculty/offerings/{id}/students/{studentId}`, API `GET /api/teach/offerings/{id}/students/{studentId}/standing` (assigned faculty only; the student must have an enrolment record in that subject, else 404). Read-only and assembled from the authoritative calculations (the gradebook row, attendance marks, progress steps), so it cannot disagree with them. Codex agreed with the scope and required the working/released separation below.
Shows: header (name, number, section, enrolment status, withdrawn and closed-term notices); per period "Current calculation" (may include unreleased scores) apart from "Visible to student" (last published grade and release number, needs-review flag) with a per-category breakdown; every applicable assessment with due date, hand-in status, working score, released score and a "differs" flag, practice work marked "Not counted toward grade"; historical work (archived or no longer shown) with a retained score or release; attendance totals per period and a day-by-day list; learning progress (steps, last valid activity). Not shown: any study-chat content or counts, projections, "points needed to pass", other subjects. A withdrawn student shows only the published grades, released results and marked attendance days, with a note that no working grade is calculated.
Checks run: backend 238 tests pass (new: standing equals the gradebook row; working vs released; submitted status; another faculty, administrator, student and an unrelated student are refused; another offering is 404; a withdrawn student keeps a readable record with no invented working grade); axe 0 violations and no overflow or small targets at 1280 and 375 px in light and dark (looked at the screenshot); the fresh rehearsal (45 checks) opens the page from the roster, checks the headings, that Back returns to the roster, and that a student and an administrator are refused.
Not done / limits: no printable or PDF export of one student (Codex: optional; class exports exist); read access is not audited (Codex agreed for the pilot, consistent with the gradebook); the whole class is computed to show one student (fine for a class, not for thousands); a keyboard-only walkthrough of this page was not run separately.

#### Class standing tab, ranking and the moved export (user request; Codex #19); Study help chat redesign
1. **Class standing** is a new faculty tab. It lists the ENROLLED students of the subject with Rank, Student, Section, the per-criterion values, Grade, Remark and Status for one chosen period, ranked within all sections of the subject or within one section. The basis is Published grades (default, what students can see) or a Working preview (marked as unpublished). One basis is ranked at a time, never mixed. Ranking is standard competition ranking on the two-decimal grade (1, 2, 2, 4); a student with no published or complete grade is listed UNRANKED ("N ranked · M awaiting publication"), which is different from a grade of zero (a zero is ranked). Search filters the displayed rows only and never changes a rank. Remarks come from the release (published) or the current confirmed policy (working); releases made under different policy versions are ranked as recorded, with a note. Optional summary: average, highest, lowest and passed, each over the ranked students. Ranks are faculty-only (the endpoint refuses students and administrators) and appear nowhere else: not in student APIs, the student dashboard or the AI.
2. **Export grades moved** from the Gradebook to Class standing and uses the page's own period, section and basis ("what you see is what you download"), the whole selected scope whatever the search box shows, and a Rank column. The PDF keeps the red preview banner on every page and the Excel sheet its banner. The export file records how the rank was made ("Rank within [scope], based on [period] [basis]. N students ranked; M unranked. Ties use competition ranking"). The rank is computed by one function (`exports/tables.add_rank`) used by both the page and the files, so they cannot disagree. The older un-ranked export (no `rank` flag) is unchanged for API callers.
3. **Study help** now looks like a chat: a conversation list beside the chat, your messages as bubbles on the right, a header with the conversation title and a clearly visible red "Delete conversation" button (with the same confirmation dialog), a message area that scrolls and keeps the newest message in view, a composer under it (Enter sends, Shift+Enter adds a line, a counter and a "Focus on" lesson picker), starter questions on an empty chat, an animated thinking indicator that respects reduced motion, and a one-line privacy note that expands. On phones the list stacks above the chat.
Checks: new backend tests for ranks with ties, unranked versus zero, section scope, the export agreeing with the page, and refusal of students, administrators and other teachers; browser checks at 1280 and 375 px in light and dark showed 0 accessibility violations and no small targets on Class standing and Study help; the fresh rehearsal and sweeps are recorded below in the final gate line.
Not done: the Rank column is not offered on the old Gradebook export link; rank both within section and class at once is not shown (Codex: optional); no percentile, curve, honours or student leaderboard (Codex: do not build).

#### Friendly study help (user request; Codex #20)
Greetings, thanks and "what can you do" get a warm reply with no provider call and lesson buttons; non-answers keep their honest meaning but are friendlier and end with related or next lessons, labelled differently ("Related lessons you could explore" versus "Your next published lessons"). New backend tests: English and Filipino greetings, thanks and help produce a reply with no provider or support-check call; "Hi, give me the quiz answers" is not small talk; a retried greeting produces one reply; an unanswerable question still returns the honest non-answer with suggestions that exclude drafts and archived lessons. Migration `dd341f0c7da5` adds `study_message.suggestions` (existing rows default to none). Browser-checked on dev data (greeting and an off-topic question): 0 accessibility violations, no small targets. Not changed: grounded answers, the verification pipeline, the assessment-answer refusal. Not built (Codex: optional): a general intent classifier for off-topic chit-chat; unusual greetings or longer small talk go through normal retrieval and get the friendly non-answer with suggestions. Filipino wording of the new messages has not been reviewed by a fluent reader (same pending review as the rest of the Filipino output).

#### Lesson helpers: simplify, summarize, example, analogy (user request; Codex #21)
The starter chips ("Explain the first lesson in simple words") failed because their text was searched as keywords. They are now four action buttons (Explain simply, Summarize, Give an example, Everyday analogy) on one lesson: the one chosen under "Focus on", else the student's next lesson. The API takes an allow-listed `action` plus `selected_item_id`; the server validates the lesson (published, targeted, not archived, this subject), builds the message from its title, retrieves only that lesson's passages and sends no history. Grounding, the support check, rate limits, the active-quiz pause, withdrawn and closed-term blocks and retry idempotency are unchanged. The analogy is stored apart from sources (`study_message.analogy`, migration `0ddf61490d8e`), shown in a separate box labelled "Everyday analogy: illustrative, not from the lesson", and only when the explanation passed grounding and the same verification call judged it faithful; otherwise it is omitted with a plain note. Checks run: backend tests for the actions (the message built from the title, only the chosen lesson's text in the prompt, no history, a missing lesson or a draft, archived or unknown item rejected, no invented example, retry identity, an analogy accepted only when both checks pass, rejected for digits, tags, links or a negative verdict, never shown when grounding fails) plus the whole study suite; live checks on the real model; axe 0 violations. Honest limits: the analogy check is the same model; a model may call a restatement an "example"; samples are small; Filipino and Taglish output is still pending fluent review.

#### Dashboard UX pass (user request: more features / better flow; shortlist items 1-3)
Done 2026-10-07 (Claude; NOT yet reviewed by Codex).
- Student dashboard: "Your next step" now precedes the weekly strip; the strip had no CSS and rendered as a numbered list on phones, now a 7-day grid.
- Faculty dashboard: "Submissions to grade" / "Grades to review" tiles link to the list; new "Needs grading" card (top 5 activities by waiting submissions, deep-linked to scores); the next-task icon is no longer a check mark for drafts/grading (`icon` in the task payload).
- Admin dashboard: "Get started" checklist derived from existing records (term, subjects, sections, offerings, students, non-admin accounts); empty once all steps are done.
- Checks run: `pytest` 245 passed (new assertions for queue/review_link/icon and a unit test of `setup_steps`); `tsc`, eslint clean; `npm run test:e2e`: keyboard 21/21, states 52 checked/0 problems, sweep 156 pages 0 layout problems. The sweep first found one contrast failure caused by my `opacity` on future days; fixed and re-run clean.
- Seen in screenshots: student phone and faculty desktop (light). The admin checklist was viewed ONLY with a mocked API response (the seeded admin has every step done), and the "Needs grading" card was not seen rendered (seed has nothing waiting); both rest on tests.
- Not done: shortlist items 4-8, empty-install and invitation-acceptance walkthroughs, real-user walkthrough.

#### Empty-install walkthrough (same pass; throwaway database `learnsync_walk`, API 8004, web 5175, since dropped)
- Fresh database + bootstrap admin only. Viewed at 1280 and 375: dashboard, school years, subject catalog, prospectus import, accounts. Empty states are clear and each names its next action; the "Get started" checklist renders from real data.
- Defect found in my own checklist and fixed: it ordered "assign teachers" before "invite faculty", but creating an offering requires an existing faculty account (`commands.py` `account_with_role`). New order: term, subjects, sections, faculty, offerings, students (student import sends the invitations). Unit test and dashboard tests updated; 12 dashboard tests pass. Full suite and sweep were NOT re-run after this reorder.
- Friction seen, not changed: the "New school year" dialog has 7 empty date fields (year + two semesters, no defaults) and offers "Copy sections from" even when no earlier year exists.
- Not walked: invitation acceptance by a new user (needs Mailpit link), term workspace, student import.

#### Dashboard UX pass, part 2: school-year dialog, invitation flow, first-run walkthrough (2026-10-07, Claude)
- School-year dialog: entering the year's start/end prefills any EMPTY semester dates (split at the midpoint; edits are never overwritten) and "Copy sections from" is hidden when no earlier term exists. Checked in the browser against the live app without submitting.
- Invitation flow walked on a throwaway database (invite by admin, Mailpit email, accept page, sign in as the new faculty; database dropped afterwards). Defects fixed: the accept/reset page showed no password rule (only a browser tooltip) and, after saving, stayed on the same form with the button live. Now: "At least 12 characters." is shown, and success goes to the sign-in page with "Your account is ready." Verified end to end for three invitees. Checklist order corrected earlier (faculty before offerings).
- Checks after all changes: pytest 245 passed; tsc and eslint clean; keyboard 11/11 and 21/21; states 0 problems; accessibility sweep 156 pages, 0 violations, 0 layout problems.
- Seen but NOT changed: invitation email subject is the raw "LearnSync: invite"; creating a school year opens BOTH semesters as "open" at once; on an empty term the primary button is "Assign a subject" although sections come first; password-reset page (the other user of the same form) was not exercised in a browser.
- Not done: Codex review of this pass; walk of student import; walk with real users; shortlist items 4-8.

#### Dashboard UX pass: Codex review (channel #22) and follow-up (2026-10-07, Claude)
- Codex found no permission/privacy problem in the admin or faculty dashboards and agreed with the checklist order and the redirect after accept/reset. It judged several labels and the checklist's "done" logic to overstate. Applied:
  - Faculty labels: "Assigned subjects in open terms", "Subject enrollments" (the number sums per-subject enrollments, not distinct people), "Students with grades to review" (it counts students), "Activity submissions to grade", card "Activity submissions needing grading / Top 5 by number awaiting grading", and the next-task headline wording.
  - Checklist: faculty step counts active or invited faculty only; subjects step counts active subjects only; sections/offerings/students are judged in ONE term (the first open term), matching the link they open; last step reads "Enroll students". A unit test pins the single-term rule.
  - School years page now says an "open" term is editable and its dates show the academic period (Codex: not a defect that both semesters open; no lifecycle change needed).
- Reset-password in a browser on a throwaway database (since dropped): emailed link -> new password -> sign in with the new password OK; old password rejected; replaying the link rejected ("invalid or expired"); a session opened before the reset was revoked. NOT checked: opening a link while another account is signed in; reopening a second token link inside the same page instance.
- After these changes: pytest 245 passed; tsc and eslint clean; keyboard 11/11 and 21/21; states 0 problems; sweep 0 violations, 0 layout problems.
- Open for a human decision: Codex says the year-copy option that copies teacher assignments ("review the teachers afterwards") may conflict with a fresh-association rollover rule. DECISIONS.md (M2 defaults) records "New-year setup copies sections and offerings only"; I found no later decision overruling it, so I did not change it.
- Codex's ordering for the unbuilt items: walk student import and a faculty grading queue with real pending submissions first; accounts filters only for a demonstrated task; cross-subject To-do optional; unread dot deferred (it introduces read-state semantics); remove only confusing admin duplicates.

#### Walk of the faculty grading queue and student import (2026-10-07, Claude; throwaway database, since dropped)
- Setup through the API and UI: demo accounts, a term, section, offering, published syllabus and grading policy, one published Activity; two students uploaded a PDF each.
- Faculty dashboard with REAL pending work: hero "2 activity submissions ready to grade", tile "Activity submissions to grade" = 2 (linked), card "Activity submissions needing grading" lists "Business idea pitch, 2 submissions waiting"; its link opens the scoring page and "Back to Dashboard" returns to the dashboard. Scoring one submission made the dashboard drop to 1 and the card to "1 submission waiting". Seen at 1280 (and 375 captured, not reviewed).
- Student import: preview flags a row with an unknown section ("Section 9Z does not exist in this term"), blocks the import and disables the button; after fixing the file, 2 students were imported and invited and the page offers "Back to the term". Clear on desktop; phone width not reviewed.
- Friction seen, NOT changed: scoring is one row at a time, each with its own Save and a status line at the top (about 1.2 s per save); no "save all", no "next ungraded", no filter for ungraded rows. For a class of 40 this is the heaviest repeated task in the product. The disabled "Import 3 students" button keeps a count that includes the bad row.
- Not exercised: quiz-needing-review items, grade publication from this data, the invited students accepting, phone-width scoring page.

#### Faster grading on the scores page (2026-10-07, Claude; frontend only, ScoresPage.tsx)
- Added: "Show ungraded only" filter with a live "N of M still ungraded" line; Enter in a score box saves that row and moves focus to the next student's score box (a failed save does not advance); a "Saved" mark on each saved row. Rows remount after a save (key includes the score revision), so the saved marks and the pending focus live in the table. No "save all" (it would complicate the per-row revision conflict check).
- Verified on a throwaway database (since dropped) with three real activity submissions, keyboard only: type 18, Enter, focus on student 2; type 15, Enter, focus on student 3; two Saved marks; summary "1 of 3 still ungraded"; with the filter on, only Demo student 3 remains. Screenshot read: marks and focus ring are visible.
- Checks: tsc and eslint clean; keyboard 11/11 and 21/21; states 0 problems; sweep 0 violations, 0 layout problems. The sweep does NOT visit the scores page (it needs graded data), so the new checkbox and status line have no axe result; no automated test was added for the Enter flow (manual verification only). Backend unchanged since the last full run (245 passed).
- Not verified: online-quiz variant of the table (same component), a score conflict (stale revision) while advancing, phone width, screen-reader announcement of "Saved".

#### Grading change: Codex review (channel #23) and fixes (2026-10-07, Claude)
- Codex required: guard an in-flight row save, advance only after the refreshed rows are committed, keep input and do not advance on a conflict, define a last-row focus fallback, scope the Saved state, no role=status on every badge, no manual score entry while quiz attempts are loading, rename the quiz table "Students with no attempts", ignore Enter during IME composition, leave Enter in feedback as a newline, and add one focused browser test.
- Applied all of those. Notable choices: inputs are `readOnly` (not `disabled`) while saving so focus is not dropped; the fallback focus target is the "Show ungraded only" checkbox; Saved marks reset per assessment and hide when a newer submission arrives; the summary line is plain text and only the page message is a live region; row errors are linked to the score box with `aria-describedby`.
- New test `frontend/e2e/grading.mjs` (`npm run e2e:grading`, disposable database only): 8/8 checks passed on a throwaway database (since dropped). Mutation check: with the in-flight guard removed, check B failed (two saves sent), so it detects that bug. With the refetch ordering reverted, check A still PASSED: A does not distinguish the two orderings (the next row keeps its key, so focus survives either way); the ordering fix rests on Codex's reasoning, not on a failing test.
- Other checks after the change: tsc and eslint clean; keyboard 11/11 and 21/21; states 0 problems; sweep 0 violations, 0 layout problems; backend untouched (245 passed earlier). axe ran on the populated scores page inside grading.mjs: no violations.
- Not verified: real screen-reader announcements; the online-quiz variant of the table in a browser; phone width; "Saved" announcement wording (Codex suggested one combined message such as "Saved X. Two of three still need grading"; not done, the page message says "Saved X." and the visible count line is not announced).

#### Rollover question closed (2026-10-07, Claude)
- Codex #22 asked whether copying teacher assignments on new-year setup conflicts with an accepted rule. The records show it does not: IMPLEMENTATION_PLAN.md ("Term and rollover lifecycle") creates new sections/offerings per term, and DECISIONS.md (Codex's own M2 review, 2026-10-06) says copying sections is the default while copying offerings with their teachers is opt-in per term (`copy_offerings`, unchecked by default) with a "review the teachers afterwards" notice. No code change. If the user wants offerings never copied, that is a new decision to record.

#### Deferred items and friction fixes (2026-10-07, Claude; the user asked for all of them)
Built:
- Student To-do page `/student/todo` (full lists: Due soon, Another attempt available, Not open yet, Awaiting feedback) with a nav item; backend `GET /api/dashboard/student/todo` shares the dashboard's work buckets, students only (faculty and admin get 403). The dashboard's "and N more" now links to it.
- Unread dot: per-browser (localStorage), NOT stored on the server. A dot beside Dashboard while the newest course update is later than what this browser last showed on the dashboard; "New" tags on updates for that visit. It does not follow the student to another device. Codex advised deferring read-state semantics; this is the minimal per-browser form.
- Accounts: role and status filters, `GET /api/accounts/count` and "Page X of Y - N accounts" (the old Next button depended on exactly 25 rows); the admin "invitations not accepted yet" action opens the list already filtered to invited.
- Admin dashboard: removed the duplicate "User actions" card and "User accounts" button; "Open academic setup" is now "School years and terms" (matches the nav).
- Small friction: phone header fits on one row (theme selector hidden under 640px, still in Account & theme); emailed links have clear subjects (invite, reset, ownership transfer); empty term highlights "Add section", then "Assign a subject", then "Import students"; the blocked import button reads "Fix N rows to import" and the problems are also listed above the table (on a phone the Result column was off-screen); the scores table stacks into cards under 640px (Feedback and Save were off-screen); "Saved X. N of M still need grading." is the one announced status.
- `docs/USABILITY_SCRIPT.md`: task script for real participants.
Checks: pytest 248 passed (3 new: To-do page vs dashboard and role guard, accounts filters and count, email subjects); tsc and eslint clean; keyboard 11/11 and 21/21; states 0 problems; sweep now 160 pages (added /student/todo) 0 violations 0 layout problems (it first found my new link at 21px, fixed with the existing touch class); grading regression 8/8 on a throwaway database (since dropped). Seen in screenshots: To-do page, admin dashboard, phone header, import preview and scores cards at 375. Dot and "New" tags, filters and counts exercised by script against the dev data.
Not done / not verified: the usability sessions themselves (need real people); screen-reader behaviour of the stacked table (display:block rows may lose table semantics in some readers); the dot across browsers or devices; the unread dot's colour contrast on the navy sidebar was not measured (axe does not check it).
Note: another process (started from Codex's Python runtime) was already serving the dev API on 8001 and Vite on 5173 with OLD code; my verification used my own stack on 8011 and 5176 against the same dev database. Restart those to see these changes on the usual ports.

#### Codex review of the deferred-items batch (channel #24) and fixes (2026-10-07, Claude)
- Codex found no permission or privacy problem (To-do endpoint is the student's own aggregation; the count endpoint is admin-only and exposes nothing the list does not) and accepted keeping the seen timestamp after sign-out (a timestamp, not content). Applied its changes:
  - Seen marker only moves forward, ignores invalid timestamps, listens to the `storage` event; described as "new since you last viewed the dashboard on this browser".
  - To-do page: "Due soon" is now "Available now"; past-deadline work that late submission still allows says "late submission allowed, was due ..." (also on the dashboard, and for extra attempts); upcoming work sorts by opening time and shows "opens ..."; the dashboard's next-step fallback never picks work that is not open yet. All in the shared aggregation, so dashboard and page agree. New test pins the order and the next-step rule.
  - Scores page: the "Saved X. N of M still need grading." count is taken from the refreshed rows (a feedback-only save with a blank score still counts as ungraded); `e2e/grading.mjs` gained check F for this (9/9 passed on a throwaway database since dropped). Stacked table now carries explicit table, rowgroup, row, columnheader and cell roles.
  - Accounts: the requested page is clamped when results shrink; test now also denies `/api/accounts/count` to faculty and students and unauthenticated callers.
- After these: pytest 249 passed; tsc and eslint clean; keyboard 11/11 and 21/21; states 0 problems; sweep 160 pages 0 violations 0 layout problems.
- Verified for accounts paging on a throwaway database with 33 accounts: "Page 1 of 2 - 33 accounts", page 2 shows 8 rows, a narrowing search returns to page 1. The new clamp effect itself (shrinkage without a filter change) was NOT exercised.
- Still unverified: a real screen reader on the stacked scores table (Codex lists this as UNKNOWN; axe cannot establish it); the unread dot in more than one browser or device; contrast of the dot on the navy sidebar; the usability sessions (script written in docs/USABILITY_SCRIPT.md, not run).

#### Study buddy: floating chat, owl and conversations page (2026-10-07, Claude; no Codex review, at the user's request)
- Built: a floating Study buddy (bottom-right owl button) for students only, mounted in the app shell. It follows the subject being viewed (switcher when there are several), reopens the subject's LAST conversation and starts a new one only on "New chat", keeps the panel, subject and a half-typed question while moving between pages, closes on Escape and returns focus to the button, and is hidden on the Study buddy page, on a quiz attempt, on every faculty/admin page and before sign-in. New page `/student/study-buddy` lists every conversation across subjects (filter by subject, load more, new conversation in a chosen subject, delete, read-only marking for closed or withdrawn subjects). The old per-subject Study help tab is gone: its address redirects to the page and every link was updated. The chat itself is the existing component, extracted as `StudyChat` with the subject passed in, so grounding, retry identity, rate limits, the quiz pause and deletion are unchanged.
- Backend: `GET /api/learn/study/conversations` (student only; own chats across subjects; cursor paging; optional `offering_id`; says whether the student can still ask). Test covers isolation between students, 403 for faculty and admin, 401 anonymous, paging, the subject filter and `can_ask` turning false after the term closes.
- The owl is an inline SVG with four states that only mirror the chat (idle, thinking, pleased on an answer, asleep while the chat is paused for a quiz); motion stops under prefers-reduced-motion; no streaks, levels, rewards or study-time (kept off by the earlier rulings).
- After the user's feedback: the panel keeps its messages area large (composer pinned, lesson helpers folded into one "Lesson helpers" line, delete as a small icon in the composer row), and opening the buddy resumes the last conversation instead of a blank one.
- Checks: pytest 250 passed; tsc and eslint clean; keyboard 11/11 and 21/21; states 0 problems; sweep 164 pages 0 violations 0 layout problems (it also found a 40px stats link, fixed); full fresh-install rehearsal PASSED 54/54 (adds checks for the redirect, the button on student pages only, and reopening the last conversation) and the live installation was proven untouched. Screenshots read: bubble, hover label, open panel in light, dark and phone widths, the conversations page.
- Not verified: a real screen reader on the panel (it is a non-modal dialog region); the pet's look to the user's taste (owl was my pick); behaviour with several subjects in the switcher (the dev student has one); a long conversation in the narrow panel.

#### Study buddy: the owl dances now and then (2026-10-07, Claude)
- A short dance (about 2.8 s: hop, sway, wings flapping, happy eyes) every 30 to 70 seconds, only while the chat is idle and the panel is closed, never in a hidden tab and never for people who prefer reduced motion (no timer is even started). It stops the moment the chat is busy.
- Verified with a fake clock in a browser: dance class appears within 72 s and is gone 3 s later; no dance with the panel open (200 s); no dance with reduced motion (300 s). The pose was read from a zoomed screenshot. tsc and eslint clean; accessibility sweep 164 pages 0 violations.
- Not verified: how often it feels right to a real student (the 30 to 70 s range is my guess), and the dance on a phone.

#### "Loading your workspace..." that never ends (2026-10-07, Claude)
- Cause of the report: the user's page was on Vite 5173, and I had just stopped the Docker database and the API; the page then waited on /api/auth/session. A failed request already showed "Cannot reach the server", but a request that never answers (API up, database down) left the page on Loading forever.
- Fix: the session request now has a 10-second limit (`AbortSignal.timeout`), so it ends in the "Cannot reach the server" message. Verified in a browser against the dev server: healthy page loads; with the session request deliberately never answered it shows Loading at 2 s and the error message at 12.5 s. tsc and eslint clean. Only the session request has the limit; other requests are unchanged.
- Services restored: Docker Postgres and Mailpit started, API started on 8001 (mine). The Vite on 5173 is not mine and was left running.

#### UX rework Phase 1: guided subject setup, skeleton drafts, copy from a previous subject (2026-10-08, Claude; no Codex review)
- Built (docs/UX_REWORK_PLAN.md, Phase 1): a setup wizard at `/faculty/offerings/:id/setup` (start from copy, file import or scratch; outline with a starter option; grading with a SUGGESTED usual setup that only counts after an explicit confirmation checkbox; assessment plan by count per period; class meeting days; review and publish), a banner on unset subjects that links to it (tabs are hidden during setup), and three backend commands: bulk plan of hidden drafts, per-subject meeting days (migration), and copy-from into an empty subject. Everything created is a draft; students see nothing until publish.
- Tests: 5 new backend tests (plan creates hidden drafts and a repeat creates nothing more; policy, limit and role checks; meeting days per subject and owner only; copy fills an empty subject with drafts only including a duplicated file; copy refused for a non-empty, same or someone else's subject). pytest 255 passed.
- Browser scenario `npm run e2e:setup` on a throwaway database: 14/14 checks, including: an empty subject reaches a complete-looking state after 14 inputs (plan target was 25 or fewer; 14 counts every click, check and choice, and the template, plan counts and class days were left at their defaults), Next is blocked until the weights are confirmed, 8 hidden drafts with category and period, meeting days 21 (Mon, Wed, Fri), students see none of it, the copy path brings over the outline, policy and 8 drafts, and a second copy is refused. axe is clean on the review step.
- Other checks: tsc and eslint clean; keyboard 11/11 and 21/21; states 0 problems; sweep 164 pages 0 violations 0 layout problems.
- Bug found by the scenario and fixed: publishing removed the draft, so the parent swapped the wizard for the start page and the done screen was lost; the finished state now lives in the parent.
- Not done in Phase 1 (by design, later phases): the attendance grid that uses meeting days (Phase 4); hiding Gradebook and Class standing until there is graded work (Phase 5). Not verified: a real teacher timing the wizard; the 14-input figure assumes defaults are accepted; copy of a large subject; the wizard on a phone (layout reviewed only by the sweep).

#### UX rework Phase 2: steppers, pasted questions, duplicate (2026-10-08, Claude; no Codex review)
- Built: the assessment editor is now a three-step stepper for online quizzes (Basics with only the essentials and the rest under "More options", Questions with a "Paste many questions at once" panel, Review and assign) and a single short screen for activities, exams, paper quizzes and teacher-scored items. The final button says Assign, Add to gradebook or Update for students depending on kind and state. Save and exit keeps the autosaved draft. A "Duplicate" action makes a hidden draft copy. Backend: a paste parser with a preview endpoint and a duplicate endpoint (see ARCHITECTURE.md). Not included from the plan: the AI quiz drafting dialog was NOT moved into the stepper; it remains on the assessments list as before.
- Tests: 7 new backend tests (the three question types with points and explanations; Windows line endings, numbering and multi-line prompts; eight kinds of problem reported by exact line while the good question still comes through; empty input and the 100-question limit; parsed questions saving into a draft with the right total; the endpoint is the teacher's own subject only; duplicate makes a hidden dateless draft, other teachers 404, students 403). pytest 262 passed.
- Browser scenario `npm run e2e:stepper` on a throwaway database: 18/18. A planned quiz was finished and assigned in 8 inputs (plan target 10 or fewer for this step), including a paste of 3 good questions and 1 bad block whose problem is shown as "Line 15"; axe is clean on the Questions, Review and activity screens; the student then sees the quiz and not the unfinished activity; the duplicate has no dates and is hidden; the activity is one short screen with no stepper.
- Existing scripts updated for the new buttons and the stepper (`flow.mjs`, `grading.mjs`). All re-run green: fresh-install rehearsal 54/54 and the live installation proven untouched; grading scenario 9/9; setup wizard 14/14; keyboard 11/11 and 21/21; states 0 problems; sweep 164 pages 0 violations 0 layout problems; tsc and eslint clean.
- Not verified: a real teacher entering a quiz (the 8-input figure counts clicks and fills, not typing time); pasting from Word or a PDF (only plain text is parsed); the stepper on a phone beyond the sweep; screen-reader announcement of the preview result.

#### UX rework Phase 3: grades and publication (2026-10-08, Claude; no Codex review)
- Built: the gradebook is read-first with an "Edit scores" mode and ONE Save (all or nothing); a "Ready to publish" strip names the next period and what is ready (other periods under "All periods", Course disabled until Midterm and Finals are each published); publishing is a review dialog (what will be published, unchanged, not ready) followed by the publish and its result; the Scores page says "Return N graded results" and counts what the student does not yet see; the 16 native `confirm()` calls are gone: a shared confirmation (Cancel first and focused) for what cannot be undone or students see at once, and Undo (10 seconds) for removing a question, a chapter or the grading policy. Backend: batch score save with per-cell conflicts, `fail(fields=...)`, and `to_return` on the scores rows.
- Tests: 5 new backend tests (a batch saves every cell in one request; one stale revision rejects the whole batch and names the cell, and the valid cell is NOT saved; invalid, duplicate and unknown cells are named and save nothing; an online quiz with a submitted attempt cannot be overwritten by hand; teacher-only, 500-cell limit, closed term). pytest 267 passed.
- Browser scenario `npm run e2e:grades` (throwaway database): 20/20. Read-first has no inputs; Edit scores makes the 6 scoreable cells inputs and one Save stores all 6; a conflicting edit marks the one cell, keeps the typed values, saves nothing else and leaves the other teacher's value; the strip, the review dialog (publishes nothing until confirmed), the student sees the Midterm grade, Course stays locked until Finals is out; "Return 3 graded results" then "All graded results returned" and the student sees the result; axe clean in read and edit modes. `quiz-stepper` grew to 22 checks (Undo puts a removed question back; the delete confirmation focuses Cancel and declining keeps the assessment).
- Existing scripts updated for the new interactions (`flow.mjs`, `keyboard-flows.mjs` now 24 checks, `keyboard.mjs`) and re-run green: fresh-install rehearsal 54/54 with the live installation proven untouched; grading 9/9; setup wizard 14/14; keyboard 11/11; states 0 problems; sweep 164 pages 0 violations 0 layout problems; tsc and eslint clean.
- Control count (page body, same dev data as the audit): gradebook 67 -> 37 (28 without the 9 subject tabs) and 15 on a typical 3-student, 2-assessment test subject. The plan's target was 25 or fewer; on the busy dev data (6 students, 14 assessment columns) it is NOT met: 14 column-header links and 6 student buttons remain, and the tabs shrink only in Phase 5. Assessments list unchanged at 58 until Phase 5.
- Not verified: a real teacher editing scores; keyboard-only batch editing beyond reaching, typing and cancelling; screen-reader announcement of the per-cell rejection messages and the Undo toast; the undo toast on a phone.

#### UX rework Phase 4: attendance grid (2026-10-08, Claude; no Codex review)
- Built: Attendance opens as a grid on desktop (students down, dates across, week or month) with the class days from the subject as columns, one-click cycling or keyboard marking (focus a cell, type P, L, A or E, Delete clears, arrows move, one cell in the tab order), "Mark rest present" and the grading period in each date's header (locked once recorded), a collapsed "Dates and class days" panel to add a date and set the class days, and per-change saving with Retry. The original single-day register stays as the "One day" view and is the phone default.
- Tests: 3 new backend tests pinning the partial-save contract the grid relies on (only named students change; each date is its own session and its period cannot change once recorded; section, owner and closed-term rules). pytest 270 passed.
- Browser scenario `npm run e2e:attendance` on a throwaway database: 19/19, including: the Mon, Wed, Fri class days are the columns; one click saves with no Save button; the keyboard result matches the server exactly; Mark rest present; a new date takes the period chosen in its header; a forced server failure shows the reason, outlines the cell, keeps the mark and Retry saves it; adding a class day adds its column and is stored; One day and back; a phone opens in One day; axe clean on the grid.
- Fixed on the way: `sweep-states.mjs` tried to click the new "Add date" button inside a collapsed section; it now skips hidden buttons. My first arrow-key check had `|| true` and could not fail; replaced with the real focus position.
- All re-run green: fresh-install rehearsal 54/54 (live installation untouched); keyboard 11/11 and 24/24; sweep 164 pages 0 violations 0 layout problems; states 52 checked 0 problems; quiz stepper 22/22; grades 20/20; grading 9/9; setup wizard 14/14; tsc and eslint clean.
- Known limits: no holiday calendar (a class day that is skipped is simply left unmarked or never added); no per-cell version check (two tabs editing one cell are last-write-wins); attendance weights and the gradebook calculation are unchanged. Not verified: a real teacher taking attendance with the grid; the grid on a tablet width; screen-reader behaviour of the cell buttons and the "saved" status; a 40-student, month-long grid for speed.

### Attendance export (added during Phase 5, 2026-10-08)
- `GET /api/teach/offerings/{id}/exports/attendance?format=xlsx|pdf&section_id=&start=&end=`: teacher of the offering only (others 404, students and admins 403); works on a closed term; audited as `attendance.exported` without student names. One row per student, one column per RECORDED date, then Present/Late/Absent/Excused/Not marked; a student not marked on a recorded date is blank, never absent. Student names starting with `= + - @` are neutralised in Excel; the PDF splits long ranges into tables of 18 dates.
- Executed: `pytest tests/test_attendance_grid.py` 8/8 (3 save-contract + 5 export tests); `npm run e2e:attendance` on a fresh throwaway database 23/23, including Excel and PDF downloads from the page (Export panel on both the grid and the One day view; This week/month or all recorded dates).
- Not verified: opening the files in desktop Excel or a PDF reader beyond openpyxl/pypdf parsing.

### Phase 5: Classroom-shaped workspace (2026-10-08)
- Built: subject tabs Stream | Classwork | People | Grades (teachers) and Stream | Classwork | Grades (students); old addresses redirect (`/content`, `/assessments`, `/announcements`, `/grades`, `/lessons`, `/work`; the assessments and work addresses open the Quizzes tab). Classwork is one page per role with type pills (students: Lessons, Quizzes, Activities, Syllabus; teachers add Exams), a status filter per pill (students Everything/To do/Done; teachers Everything/Published/Drafts), and the syllabus hierarchy (chapter, then topic or section) inside each pill. Items not attached to a topic sit under "Not under a topic". Teacher reordering moved into a per-topic Reorder mode. A "To review" page lists activity submissions across subjects (`GET /api/dashboard/faculty/review`). Attendance is exportable (`GET .../exports/attendance`, see the entry above this one).
- New this phase: `POST /api/teach/offerings/{id}/assessments/{aid}/unpublish` pulls a published quiz, activity, exam or teacher-scored item back to a draft, only while there is no attempt, upload, recorded score, released result or granted exception (otherwise 409 `has_history`, archive instead). A newer draft the teacher was editing is kept; the published revision becomes superseded; audited as `assessment.unpublished`.
- Executed on 2026-10-08 (final run, after the last code change unless noted):
  - Backend: full `pytest` 279 passed (includes 3 unpublish tests and the 5 attendance export tests); ruff clean. Frontend: `tsc` and `eslint --max-warnings 0` clean.
  - Fresh-install rehearsal (`scripts/rehearse-fresh.ps1`, `flow.mjs`): 54/54, live installation proven untouched. It found two real problems that are now fixed: after assigning a quiz the editor returned to the Lessons pill so the quiz was not listed (editors and the scores page now return to the pill of their kind), and Back from a Classwork item said "Back to previous page" (now "Back to Classwork").
  - Scenario scripts on freshly rebuilt throwaway databases: grading 9/9, grades-edit 20/20, quiz-stepper 22/22, setup-wizard 14/14, attendance-grid 25/25, workspace 28/28 (new `npm run e2e:workspace`: every old teacher and student address lands on the right page under the right tab, four and three subject tabs, pills on lesson and editor pages, Back returns to the same pill, per-pill filters, Reorder moves a lesson and the server keeps the order, Drafts filter, To review loads). `flows-back` 12/12.
  - Dev stack: page sweep 204 pages, 0 axe violations, 0 layout problems (44px targets at 375px); keyboard 11/11; keyboard flows 24/24; state sweep 76 checked, 0 problems.
  - Scripts that needed updating because the page changed, not because behaviour broke: Create menu instead of New item and New assessment; Reorder mode; the Quizzes pill instead of My work; the "Quiz submitted" heading now also has a toast; strict-mode text matches that the new toasts duplicated; grading opens submissions from To review.
- Control count (`npm run e2e:controls`, development data, one small subject, 1440px wide; body = visible interactive controls inside the page content, subject tabs counted separately): teacher Classwork lessons 15, quizzes 14, activities 12; gradebook 15; Stream 8; People 7; teacher dashboard 15; student Classwork lessons 14, quizzes 10; student Stream 11; student Grades 3; student dashboard 24. Subject tabs: 4 for teachers (was 9) and 3 for students (was 7), on target. Classwork is at or under the 25 target for the assessments and content lists that were 58 and 37. These counts are NOT the same data as the 2026-10-07 audit (that subject had many more items and students), so the before and after are not like for like; the structural numbers (tabs, one list instead of two) are the reliable part. The student dashboard is 24 against a target of 10 or fewer and is NOT met; that belongs to Phase 8.
- Not verified: Unpublish when a student has an in-progress attempt in the browser (covered by backend tests only); To review with real waiting submissions in the browser (covered by a backend test; the browser test checks the page and its empty state); desktop Excel or a PDF viewer opening the attendance files; the toast and confetti with a screen reader.
- Known limits: the Drafts teacher filter lists an item with a newer draft under Drafts, not Published; teacher Reorder works inside one topic at a time.

### Admin lists and bulk assignment (2026-10-08, after the Phase 5 gate)
- Built on request: sections as a table; a Prospectus rename in the admin sidebar; a section students page with search, status and account filters, page sizes and selection that survives paging; withdrawing a student requires a reason (server-enforced and audited); assigning several subjects to one teacher in one step, each with its own sections, all or nothing.
- Executed: `tests/test_academics.py` 16 passed (3 new: bulk assignment, all-or-nothing with the failing subject named, paged roster and candidates); the other six test files that withdraw students 148 passed; `npm run e2e:admin-lists` 23/23 on a fresh throwaway database; tsc and eslint clean.
- Also executed after the change: the full backend suite 282 passed; the page sweep 204 pages, 0 axe violations, 0 layout problems.
- Not verified: a school with thousands of students (the candidates query is paged and searched on the server, but only a few dozen rows were tried); the bulk dialog on a phone.

### Study buddy pause (2026-10-08)
- Only an open quiz attempt pauses asking (server: `quiz_in_progress`; the chat shows the pause up front through `study/status`, the owl sleeps, the composer and helper chips are disabled, and it resumes by itself after the quiz is submitted). Closed terms no longer pause it. Executed: `tests/test_study.py` 31 passed (closed-term expectations changed, status endpoint added); in the browser on a throwaway database: composer enabled with no quiz, disabled with the note and sleeping owl about 10 seconds after a quiz was started, enabled again after the submit, and a new chat is created in a closed term. Not verified: the floating popup version of the chat (same component, not opened), the pause with a quiz open in another subject (backend rule is per subject).

### Phase 6: files and links as lessons (2026-10-09)
- Built: lessons, files and links are one sequence. A file or link can be marked done (same idempotent endpoint as a lesson), counts as a progress step (steps carry `kind`, so lists say File or Link), and "Up next" and "Next lesson" run through all three; chat grounding and the chat's lesson suggestion are unchanged. New `GET /api/files/{id}/preview` serves PDF, PNG and JPEG inline only when the stored type is on the allow-list AND the first bytes match, with `nosniff`, a restrictive CSP and `no-store`, under the same access rule as download; downloads are now also `nosniff`. A file page shows the PDF in a frame or the picture inline plus Download; a link page is a card (site name, the teacher's note, an Open button that uses a new tab with `noopener noreferrer`). Faculty Create already covered File and Link.
- Executed: full backend `pytest` 288 passed (new tests: file and link completion is idempotent and counts once, progress totals and percent, Up next and Next lesson across kinds, same access rules as a lesson including withdrawn students and unpublished items, preview headers, the allow-list, a mislabelled file is refused, preview follows download access and archiving). Fresh-install rehearsal 54/54. New `npm run e2e:files` 20/20 on a throwaway database (sequence, link card, new tab and noopener, PDF frame and its inline nosniff response, picture loads with alt text, progress kinds, teacher progress counts, axe clean on link and PDF pages). Dev stack: sweep 204 pages 0 violations 0 layout problems; keyboard 11/11; keyboard flows 24/24; state sweep 76 checked 0 problems; flows-back 12/12. tsc and eslint clean.
- Not verified: the PDF frame actually rendering the document in a visible browser (headless Edge was used, so only the frame, its address and the response were checked); a non-previewable file (DOCX) in the browser (covered by a backend test); the page on a phone; a very large PDF.
- Control counts are unchanged by this phase.

### Prospectus-driven program duration (2026-10-09)
- Built: Admin section creation now derives its available year levels from the highest year assigned to active prospectus subjects. The section page displays the inferred program duration, prevents creating sections while subject data is unavailable or has no placed years, and directs admins to place subjects first. This uses existing reviewed prospectus year placements; it does not introduce a separately stored program-duration value.
- Regression coverage: the fresh-install browser flow creates prospectus subjects placed in years 1–4 and asserts the Add section selector offers exactly those four years.
- Executed: frontend production build passed (Vite emitted the existing large-chunk warning); ESLint passed; editor diagnostics reported no errors; `node --check frontend\\e2e\\flow.mjs` and `git diff --check` passed.
- Not verified: the fresh-install browser flow was not run, so its new UI assertion and the live interaction were not exercised. Accuracy depends on reviewing/fixing the extracted subject year placements in the prospectus before creating sections.

### Per-question quiz timers (2026-10-12)
- Built: teachers can set 1–180 minutes per question (default 5). Server-stored attempt clocks start questions sequentially, resume unchanged after reload, lock answers at expiry, reject future/late writes, and auto-submit the last saved answers after the final timer. Student attempt responses contain clock metadata but no keys or explanations. Existing question rows are backfilled to five minutes.
- Regression coverage added: backend timer expiry, locked late writes, future-question rejection, progression, reload persistence, final auto-scoring, timer immutability after attempts, default/import/duplicate durations and invalid bounds; browser E2E checks teacher defaults/custom times, total duration display, the single-current-question timer and expiry persistence on reload. Existing browser flows verify the active question autosaved and preserve the explicit early-submit option.
- Executed: targeted backend pytest was attempted but blocked before test setup: Postgres at `127.0.0.1:15432` is unreachable and Docker is unavailable. Backend Ruff passed; Python compileall passed; Alembic reports one merged head (`9f6d2a4c18b1`); frontend `npm run build` and `npm run lint` passed (existing Vite large-chunk warning); `node --check frontend\\e2e\\quiz-stepper.mjs` passed.
- Not run: migration upgrade against a live test database, browser E2E, or self-provisioning scenarios (Postgres/Docker and a disposable database are unavailable); no claim of integration test success.

### Independent admin student and course-offering pages (2026-10-15)
- Defect confirmed from the supplied browser context and source: `/admin/offerings` rendered the student panel after navigating from `/admin/students` because both routes reuse `TermWorkspace`, whose tab state only read `initialTab` on first mount. The page heading followed the new route prop while the content retained the prior tab state.
- Fixed standalone rendering to select its panel directly from the route's `initialTab`; the tab state remains in use for the term workspace only.
- Playwright attempted both URLs after starting Vite. The frontend rendered “Cannot reach the server” on each route because the API/backend is unavailable, so authenticated page content could not be verified in-browser. This is a validation blocker, not a successful UI smoke test.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; Vite emitted the existing large-chunk warning), `npm run lint`, and `git diff --check`.

### Bulk subject assignment dialog refresh (2026-10-16)
- Reworked the admin assignment dialog to show the academic term and college/program, select a faculty member, add subjects into individual cards, toggle sections as chips, and display the selected subject-section total. Existing year-level rules, semester filtering, off-semester reasons, duplicate blocking, and all-or-nothing submission remain in place.
- Updated the disposable-database admin E2E flow for the new controls.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; Vite emitted the existing large-chunk warning), `npm run lint`, and `git diff --check`.
- Not verified: authenticated browser interaction was blocked by an expired browser session. The admin E2E was not run because it provisions and mutates records and requires explicit confirmation that its database is disposable.

### Compact admin tables and assignment year filter (2026-10-16)
- Reduced table font size, cell padding, and line height; admin tables preserve readable column widths with horizontal scrolling inside the table region rather than compressing columns or causing page-wide overflow.
- Added a year-level filter to the assignment subject chooser, with all-year, specific-year, and unplaced options. Updated the admin E2E flow to check year filtering.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, `node --check frontend\\e2e\\admin-lists.mjs`, and `git diff --check`.
- Not verified: authenticated browser interaction remains blocked by expired session requests (401). The updated admin E2E was not run because it creates records and requires explicit confirmation that its database is disposable.

### Admin table horizontal scrolling (2026-10-16)
- Admin offerings, student management, and section roster tables now keep compact text and readable minimum column widths; narrow viewports scroll horizontally within the labeled, keyboard-focusable table region.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, `node --check frontend\\e2e\\admin-lists.mjs`, and `git diff --check`.
- Not verified: the shared browser still has an expired admin session, so live responsive behavior was not checked at runtime.

### Compact table rows and actions (2026-10-16)
- Reduced table row vertical padding/line height and scaled admin row-action buttons to 30px, with 15px icons in student-management rows and compact text actions in offerings and section rosters.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, and `git diff --check`.
- Not verified: visual sizing in the shared browser was not measured interactively.

### Faculty offering row actions (2026-10-16)
- Replaced the Faculty Management row labels with accessible icon buttons. Edit opens a subject-fixed dialog; roster opens the existing roster view in a modal and keeps the user on Faculty Management. Vertical mouse-wheel input over the horizontally overflowing offerings table now scrolls that table sideways.
- Updated the navigation E2E check for the modal roster behavior.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, `node --check frontend\\e2e\\flows-back.mjs`, `node --check frontend\\e2e\\admin-lists.mjs`, and `git diff --check`.
- Not verified: browser interaction was not completed because the shared page already had an open assignment dialog, which intercepted the action-button click. The E2E flows were not run.

### Faculty offering section list and add modal (2026-10-16)
- Faculty Management now renders one table row per subject assignment, with section names and enrollment counts as aligned horizontal per-section lists and one roster/edit action pair. A hover- and keyboard-revealed plus action opens a dedicated add-sections dialog. Editing keeps the faculty member and subject read-only and changes only the assigned sections.
- Extended the disposable admin E2E to cover read-only faculty, roster modal section filtering, and adding a section while preserving the current assignment.
- Verified in the shared browser: one row per subject assignment; the add-sections modal opens and lists only additional matching sections; edit shows a disabled faculty selector; the roster modal contains a section filter and leaves the URL on `/admin/offerings`.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, `node --check frontend\\e2e\\admin-lists.mjs`, and `git diff --check`.
- Not run: the disposable-database E2E, because it provisions and mutates database records.

### Horizontal offering section chips (2026-10-16)
- Changed section names and enrollment counts to compact horizontal chips with distinct theme-aware borders, keeping each pair visually aligned and reducing tall subject rows.
- Verified in the shared browser: section and enrollment chips render side by side, each section has a visible border, and the section cell height is 26px for the three-section sample (down from 84px).
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, and `git diff --check`.

### Minimized Faculty Management table width (2026-10-16)
- Previously capped the Faculty Management offerings table at 780px with a 720px minimum; superseded by content-sized layout below.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, and `git diff --check`.

### Add-section button within its row (2026-10-16)
- Positioned the hover/focus-revealed add-section button inside the section cell, reserving space so it no longer extends beyond the row boundary.
- Verified in the shared browser: the hover-revealed button bounds are contained by the section cell.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, and `git diff --check`.

### Content-sized offerings table (2026-10-16)
- Removed the fixed offerings-table cap and percentage column widths; the table now uses automatic content sizing. The add-section control follows the chips with a compact gap while remaining inside the section cell.
- Verified in the shared browser: the table shrank from filling a 994px region to 809px for the current rows, the plus button is 5px after the last chip, and there is no page-wide horizontal overflow.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk warning), `npm run lint`, and `git diff --check`.

### Faculty publishing, attendance, and assessment safeguards (2026-10-17)
- File selection now uploads as part of Save draft or Publish, including the shared modal editor. Removed redundant classwork navigation and editor pills; class links show only the class code. The faculty stream groups all published materials and assessments separately from announcements.
- Attendance grid now pages students, keeps Mark rest present scoped to the full roster, provides a confirmed Unmark all action for every student's marks on the selected date, moves section selection directly above the table, and opens export options in a modal.
- Published online quizzes require two sequential confirmations before editing. Manual online-quiz score entry is blocked in both individual and batch APIs; the UI shows no-attempt students read-only, and gradebook quiz cells are not editable. Gradebook filters are visible without a disclosure; no-attempt status has an explanatory tooltip.
- Navigation is a half-screen overlay with a backdrop at all viewport sizes. Updated the attendance E2E script for the icon action labels, clear-all confirmation, and export modal.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory), `npm run lint`, `node --check e2e\\attendance-grid.mjs`, backend `python -m pytest tests\\test_gradebook_edit.py -q` (5 passed), and `git diff --check`.
- Not browser-verified: the shared app returned 401 Unauthorized before rendering an authenticated workspace. The attendance E2E was not run because it provisions and mutates records and requires confirmation that its database is disposable.

### Faculty stream layout and desktop navigation (2026-10-17)
- Restored the desktop fixed sidebar and hid the hamburger at the 1024px desktop breakpoint; the hamburger-controlled half-screen overlay remains for smaller viewports.
- Embedded announcement articles in the published-content stream panel while retaining a distinct Announcements subsection, and removed the redundant announcements page-heading on the stream view. The separate Announcements page keeps its heading and card layout.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory), `npm run lint`, and `git diff --check`.
- Not browser-verified: the shared browser was on Classwork rather than Stream when inspected; no data-changing browser flow was run.

### Subject introduction and chapter browsing (2026-10-17)
- Added a subject-introduction chapter option to Classwork's Add chapter dialog, syllabus chapter editing, and the guided setup starter outline. The introduction is inserted first, appears before numbered chapters, and cannot be duplicated or reordered behind regular chapters; the API validates this invariant.
- Added All chapters and One chapter at a time display options to faculty and student Classwork.
- Reduced chapter-navigation width and title size; styled the chapter aside with a theme-aware border/background and sticky position on wider screens.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory), `npm run lint`, backend Ruff for `schemas.py` and `test_teaching.py`, the focused introduction regression test (1 passed), and `git diff --check`.
- Backend teaching suite: 29 passed, 1 failed. The failure is the previously documented student syllabus projection mismatch: `test_upload_replaces_published_syllabus_only_after_review_and_keeps_policy` expects `published.id`, but the student projection intentionally returns version, publication time, outline, and grading policy without an ID. This is outside the chapter change and was not modified.
- Not browser-verified: no authenticated browser flow was run for the chapter display toggle or sticky chapter navigation.

### Attendance and grading table refinements; unified Stream list (2026-10-17)
- Attendance date controls switch from “Mark rest present” to a confirmed “Unmark all” action when every student has a mark; attendance tables display student numbers in a separate column. Switching sections now restores the page scroll position after the new roster finishes loading.
- Gradebook and Class standing show section and student number in distinct columns before the student name. Class-standing table width follows its content inside the horizontally scrollable table region.
- Removed the separate Stream announcements toolbar. The announcement creation action and announcement rows now use the existing published-content list styling; edit, publish, archive, and pagination behavior remain available.
- Passed: `cd frontend; npm run build` (TypeScript and Vite production build; existing large-chunk advisory), `npm run lint`, `node --check e2e\\attendance-grid.mjs`, and `git diff --check`.
- Not browser-verified: the shared browser displayed attendance data but returned 403s for requests; an attempted section-scroll check lost its attendance route, and the gradebook route did not load its table. No data-changing browser action was performed.

### Database schema ERD text lists (2026-11-24)
- Reformatted the role-based ERDs as fenced plain-text lists, retaining the existing crow-foot cardinality notation.
- Corrected listed relationships that did not match the schema's foreign keys, including term-to-section, enrollment, assessment submission, and quiz-answer connections.
- Passed: verified 50 table sections, 414 column rows, and all 108 listed ERD connections against the documented foreign keys; checked balanced text fences and no trailing whitespace.
- No application tests run (documentation-only change).

### Automatic semester lifecycle and direct prospectus upload (2026-11-25)
- Scheduled semesters now activate automatically on their start date and close after their end date; a scheduled semester that is already past its end date is closed without late activation. Transitions are audited as system actions. The manual Activate and Close controls are removed; scheduling and the audited reopen exception remain.
- Draft and scheduled semester cards open an edit dialog for semester name and dates. Prospectus upload now begins with a choice to update an existing college or add a college, then imports directly without a review page. Add subject actions are in each semester section, and the Prospectus heading action group is removed.
- Verified in the shared browser: semester card opens its edit dialog; both upload choices render; Add subject is available per semester and preselects it. No records were saved during browser checks.
- Passed: frontend production build (existing Vite large-chunk warning), ESLint, backend Ruff, five focused lifecycle/direct-upload tests, and `git diff --check`.
- Broader backend module run was attempted: 48 passed, while 34 test setups failed because pytest could not access the default Windows temp directory (`WinError 5`). The targeted tests passed when pytest was given a dedicated basetemp directory. A prior combined run reported 78 passed and three unrelated existing failures (two student display-name expectations and one unsupported `make_account(..., student_number=...)` argument); those issues were not changed here.
- Not verified: full backend suite and a live scheduled transition while the API background worker is running.

### Semester card and upload route follow-up (2026-11-25)
- Moved each Add subject button into the same row as its semester heading. Active semester cards now open the same edit dialog as draft and scheduled cards; the server allows active-term edits only when the updated dates still include today's school-local date and pass the existing calendar checks.
- Diagnosed the upload 404: the API process running before the route was added exposed an OpenAPI schema without `/api/prospectus-uploads`. Restarted the API with `backend/.venv`; the live schema now lists the route, and an unauthenticated POST returns 401 rather than 404.
- Passed: frontend production build (existing Vite large-chunk warning), ESLint, backend Ruff, the active-term edit regression test (1 passed), `git diff --check`, and shared-browser checks confirming both semester buttons align with their headings and the active card opens its edit dialog. The dialog was canceled without saving.
- Not verified: a real prospectus file import; the route check intentionally used no credentials or upload file to avoid changing catalog data.

### Fixed subject placement fields (2026-11-25)
- Existing-subject editing now disables year level, semester, and college selectors; adding a new subject still allows all three to be selected. Saves preserve the existing values from the subject record.
- Passed: frontend production build (existing Vite large-chunk warning), ESLint, `git diff --check`, and shared-browser checks confirming all three fields are disabled for editing and enabled for creation. Both dialogs were canceled without saving.
- No backend tests run; the admin API's existing subject reassignment capability is unchanged.

### Shared form and button consistency (2026-12-01)
- Shared fields now use contextual width caps for numeric, date/time, and select controls; textareas remain full-width and vertically resizable. Inputs and grid children can shrink without causing horizontal overflow.
- Standardized button content alignment and icon spacing, added shared hover and disabled feedback while retaining existing variants and focus styles, and tightened shared page/form spacing. Two-column form grids use shrink-safe columns at the existing 640px breakpoint.
- Passed: frontend production build (existing Vite large-chunk warning), ESLint, and `git diff --check`.
- Browser-checked Faculty Subjects at 1440px and 390px; no horizontal overflow was observed, and the shared button hover visibly changes its background and border. The visible header select and button each rendered about 40px after the existing `#root` zoom scales 44px CSS controls; the zoom was preserved to avoid resizing the entire interface.
- Not verified: an assessment editor could not be opened from the selected offering because it had no existing quizzes; no draft or records were created. Data-changing E2E flows were not run.

### Faculty dashboard, announcements, and navigation (2026-12-02)
- Removed the faculty dashboard hero and redesigned the right-hand card around grading submissions and upcoming deadlines. Classwork no longer lists or creates announcements; the faculty main tab is now Students, progress explanations are in a tooltip, and the setup stepper calls its final step Summary.
- Announcement creation and editing now publish in the same API transaction when the dialog's Publish action is confirmed. Existing drafts remain editable from an icon-only Edit action; publication is audited.
- Passed: frontend production build (existing Vite large-chunk warning), ESLint, backend Ruff on changed files, two focused announcement tests, E2E script syntax check, and `git diff --check`.
- Not browser-verified: the local app redirected to sign-in and rejected the available development faculty test account. No application data was changed. The self-provisioning workspace E2E was not run because a disposable database was not confirmed.

### Faculty Classwork filters and AI source picker (2026-12-03)
- Removed the Exams category button from faculty Classwork; exam items remain available under All materials, and student category tabs are unchanged.
- Replaced the AI source picker's multi-chapter controls with a single chapter selector. Only that chapter's materials are shown at a time; selected materials persist when switching chapters. Unassigned materials remain available separately.
- Passed: frontend production build (existing Vite large-chunk warning), ESLint, E2E script syntax check, and `git diff --check`.
- Browser-verified on the shared faculty Classwork page: Exams and All chapters are absent, one chapter material fieldset is shown, switching chapters updates its materials, and a checked material remains selected after switching away and back. Reset the selection and did not generate a quiz or save data.

### Announcement edit, archive, and restore (2026-12-03)
- Published announcements can be edited in place; archived announcements can be restored with Undo. Restore is limited to archived announcements, preserves the original publication timestamp, and records the lifecycle event.
- Passed: two focused announcement backend tests (including rejecting restore on a draft), Ruff on the changed backend files, frontend production build (existing Vite large-chunk warning), ESLint, E2E script syntax check, and `git diff --check`.
- Browser-verified that Edit opens the change form and saving edits, archiving, and Undo each show confirmation. Canceled all confirmations; no announcement data was changed.
- Runtime follow-up: the shared page's old error came from an API process started before edit support was present. Restarted the API from the current worktree; the subsequent announcement update requests returned 200 and the list refreshed.

### Student attempt copy and mobile file preview (2026-12-03)
- Removed “Your answers are saved as you go.” from the quiz-attempt count text.
- Made file cards shrink safely within their parent; on mobile, the download action stacks below the preview, fills the available width, and wraps long filenames.
- Passed: frontend production build (existing Vite large-chunk warning), ESLint, and `git diff --check`.
- Browser-checked the narrow mobile layout: no document-wide horizontal overflow, and the file card and full-width download action fit. The shared browser showed a black embedded PDF preview, so PDF rendering itself was not verified. No application data was changed.
