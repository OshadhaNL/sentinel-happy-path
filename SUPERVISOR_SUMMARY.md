# Sentinel AUSTRAC QA | Supervisor demonstration

Sentinel Automation validates onboarding, identity verification, screening, profiles, forms, transactions, and administration in the Sentinel AUSTRAC QA environment. The project uses Python 3.13.16, Playwright’s synchronous API, Page Object Model page objects, pytest, pytest-playwright, pytest-xdist, and pytest-html. The demonstration uses Chromium on Windows through the existing PyCharm virtual environment.

## Inventory and execution categories

| Category | Scope |
| --- | --- |
| Core Functional Validation | 135 representative cases, including workflows on synthetic QA records and checks against existing verified data. |
| Extended Regression | 3,061 detailed UI, negative, boundary, and additional workflow cases. |
| Real Camera Validation | 277 collected cases exercise physical capture or can reach it through setup. The camera-only supervisor runner selects the representative Individual Onboarding happy path. |
| Under Stabilization | Six individually selected cases with documented evidence, plus workflow gaps that need dedicated data or new automation. |

The pre-change inventory was 3,476 collected executions. Parametrized cases count separately. The current work added three document staging cases, bringing the collected inventory to 3,479. Inventory numbers come from collection across `tests/`, with no browser execution during the inventory check.

## Latest execution

The 135-case verification run is in progress. It uses one headless Chromium worker and exact manifest entries.

The first complete run returned exit code 1 with 133 passed, one Sidebar expansion failure, one XPASS, and zero setup errors, skips or deselections in 13m 48s. The expansion test now waits for the rendered sidebar to shrink before measuring its collapsed width. The focused collapse and expansion check passed both cases in 7.13s. The XPASS records that the original theme was restored under its existing expected-failure marker. [First complete HTML report](reports/supervisor_demo_first_complete.html)

The initial live baseline ended after 88 of 126 selected cases with 82 passed, 5 failed, 1 skipped and 38 unrun in 8m 05s. A reporting-hook error interrupted pytest when the My Files ownership case skipped. The archived baseline HTML has 87 case results because the error occurred while writing the skip. The two legacy internal onboarding tests expected a consent dialog that the current direct-creation workflow did not show. The other three failures used a general Individual seed for document-specific assertions. [Baseline HTML report](reports/supervisor_demo_baseline.html)

The focused QA check passed all nine cases in 59.60s. It verified document staging for three identity-document types, Reset, rejection without a live photo, both saved licence previews, Cabinets, and My Files ownership. The Documents tests resumed using their document-specific fixture and the ownership check obtained the expected name from the authenticated header.

## Scope and release risks

- The core manifest represents Login, Home, Dashboard, Sidebar, Header, Main Onboarding, Individual and Entity onboarding steps, Profiles, Forms, Transactions, Standalone Screening, and Settings.
- Pre-verified profiles supply downstream document, image, KYC, and risk checks. Physical capture, live matching, and controlled matched or unmatched face cases retain a separate execution category.
- Dashboard View All is deliberately excluded because it is reported as nonfunctional. Client-ID navigation from the Documents table remains in scope.
- Document staging does not prove upload persistence. Viewing a saved approval, completed form or saved data does not prove submission or editing. The coverage matrix records each such gap separately.
- Dedicated QA data is required for persistent transaction writes, user edits, KYC writes and any destructive document operation. Shared configuration writes require an isolated QA setting. Known gaps and recorded failures are tracked in `UNDER_STABILIZATION.md`.
- The executed creation paths use unique synthetic QA names and addresses. The existing onboarding and Forms workflows can leave pending records and saved drafts for inspection. The standalone Daily Screening fixtures clean up their generated enrollments.

## Full regression status

No full regression was launched for this demonstration. Historical results supplied for the full regression were 2,694 passed, 157 failed, 414 errors, 165 skipped, 21 xfailed and 2 xpassed in approximately seven hours. The previous critical suite recorded 99 passed and 3 failed; those three subsequently passed in isolation. The failed-test rerun recorded 213 passed, 97 failed, 241 errors and 3 skipped. Its log included 186 instances of the webcam-denied message. Shared setup dependencies can multiply one environmental issue into many unsuccessful tests. The supervisor run has its own results and scope.
