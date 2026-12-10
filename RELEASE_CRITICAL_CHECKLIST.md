# Sentinel pre-release critical test catalogue

Source: sentinel-automation(7).zip. The existing source, fixtures and test data are not changed.

126 requirement rows (some overlap by design); 113 mapped rows; 13 without selectors; 191 unique test functions. Offline pytest collection selected 286 parameterized nodes (274 without existing camera markers, 12 with them). The verification environment lacks pytest-playwright and pytest-xdist; browser parameter labels and your Windows collection may differ. No live tests were executed.

P0 = release-blocking critical behavior; P1 = important regression. A missing, skipped, xfailed or partial requirement is not evidence of a pass. Manual-only and partial coverage requires approved evidence. The catalogue retains the original 82 requirements, repairs seven stale paths, and adds 44 rows.

## Requirements and source mapping

| ID | Priority | Scenario | Coverage |
|---|---|---|---|
| CR-001 | P0 | Valid login | Mapped |
| CR-002 | P0 | Invalid credentials rejected | Mapped |
| CR-003 | P0 | Logout and session termination | Mapped |
| CR-004 | P0 | Protected routes require login | Mapped |
| CR-005 | P0 | Role-based access enforcement | Partial / review |
| CR-006 | P1 | Home and navigation | Mapped |
| CR-007 | P1 | Dashboard counts and charts | Mapped |
| CR-008 | P0 | Individual onboarding | Mapped |
| CR-009 | P0 | Entity onboarding | Partial / review |
| CR-010 | P0 | Identity documents and OCR | Partial / review |
| CR-011 | P0 | Camera identity verification | Mapped |
| CR-012 | P0 | KYC persistence | Mapped |
| CR-013 | P0 | Mandatory fields | Mapped |
| CR-014 | P0 | Resume pending onboarding | Partial / review |
| CR-015 | P0 | Low risk calculation | Mapped |
| CR-016 | P0 | Medium risk calculation | Mapped |
| CR-017 | P0 | High risk calculation | Mapped |
| CR-018 | P0 | Risk approval and signature | Partial / review |
| CR-019 | P0 | Individual invitation | Mapped |
| CR-020 | P0 | Entity invitation | Mapped |
| CR-021 | P0 | Invitation authentication | Partial / review |
| CR-022 | P0 | Successful test payment | Mapped |
| CR-023 | P0 | Declined payment | Mapped |
| CR-024 | P0 | Duplicate payment/submission prevention | Manual / not mapped |
| CR-025 | P0 | Expired invitation rejection | Mapped |
| CR-026 | P1 | Reminder emails | Mapped |
| CR-027 | P0 | Open completed profile | Mapped |
| CR-028 | P0 | Profile update persistence | Mapped |
| CR-029 | P0 | Individual screening | Mapped |
| CR-030 | P0 | Organization screening | Mapped |
| CR-031 | P0 | Screening match results | Mapped |
| CR-032 | P0 | Ongoing screening enrollment | Mapped |
| CR-033 | P0 | Transaction create and edit | Mapped |
| CR-034 | P0 | Transaction document persistence | Mapped |
| CR-035 | P0 | Financial and buyer/seller validation | Mapped |
| CR-036 | P1 | Form 6 draft | Mapped |
| CR-037 | P1 | Form 6A draft | Mapped |
| CR-038 | P0 | Form signing and PDF | Partial / review |
| CR-039 | P0 | User creation and assigned role | Partial / review |
| CR-040 | P0 | Activity audit trail | Partial / review |
| CR-041 | P1 | Negative blank email blank password | Mapped |
| CR-042 | P1 | Negative valid email blank password | Mapped |
| CR-043 | P1 | Negative unregistered email | Mapped |
| CR-044 | P1 | Negative password not in url | Mapped |
| CR-045 | P1 | Password characters masked | Mapped |
| CR-046 | P1 | Negative direct home access without login | Mapped |
| CR-047 | P1 | Positive individual gap resume exact pending client | Mapped |
| CR-048 | P1 | Negative individual gap pending client navigation isolation | Mapped |
| CR-049 | P1 | Negative individual gap process access after logout | Mapped |
| CR-050 | P1 | Positive entity gap resume exact pending client | Mapped |
| CR-051 | P1 | Negative entity gap pending navigation isolation | Mapped |
| CR-052 | P1 | Positive entity gap tab roundtrip identity | Mapped |
| CR-053 | P1 | Negative entity gap process access after logout | Mapped |
| CR-054 | P1 | Positive entity profile exact identity after reload | Mapped |
| CR-055 | P1 | Negative entity profile direct access after logout | Mapped |
| CR-056 | P1 | Positive entity documents upload reload | Mapped |
| CR-057 | P1 | Positive entity risk saved state after reload | Mapped |
| CR-058 | P1 | Negative entity risk state after client switch | Mapped |
| CR-059 | P1 | Positive entity ownership reload | Mapped |
| CR-060 | P1 | Positive entity kyc reload | Mapped |
| CR-061 | P1 | Negative entity screening client switch | Mapped |
| CR-062 | P1 | Negative entity activities nonexistent search | Mapped |
| CR-063 | P1 | Negative pending search switch no stale rows | Mapped |
| CR-064 | P1 | Negative profiles search switch no stale rows | Mapped |
| CR-065 | P1 | Negative invitation unsent draft after reload | Mapped |
| CR-066 | P1 | Positive config state after navigation | Mapped |
| CR-067 | P1 | Negative settings direct access after logout | Mapped |
| CR-068 | P1 | Negative activity client search switch | Mapped |
| CR-069 | P1 | Positive access control table schema roundtrip | Mapped |
| CR-070 | P1 | Negative create transaction with zero amounts | Mapped |
| CR-071 | P1 | Negative edit positive amounts to zero | Mapped |
| CR-072 | P1 | Negative future date disabled | Mapped |
| CR-073 | P1 | Negative access after logout | Mapped |
| CR-074 | P1 | Negative empty form is rejected | Mapped |
| CR-075 | P1 | Negative screening access after logout | Mapped |
| CR-076 | P1 | Negative browser back after screening logout | Mapped |
| CR-077 | P1 | Negative unsaved changes not persisted after reload | Mapped |
| CR-078 | P1 | Current saved selections match score and classification | Mapped |
| CR-079 | P1 | Total score is sum of five selected factors | Mapped |
| CR-080 | P1 | Negative access control after logout | Mapped |
| CR-081 | P1 | Negative edit user unsaved role not persisted | Mapped |
| CR-082 | P1 | Positive activity client id and date filters | Mapped |
| CR-083 | P1 | Main navigation, including collapsed sidebar | Mapped |
| CR-084 | P1 | Dashboard document links and expiry integrity | Mapped |
| CR-085 | P1 | Notification and theme round trip | Mapped |
| CR-086 | P0 | Invitation required data and draft isolation | Mapped |
| CR-087 | P0 | Onboarding role validation and entity pending creation | Mapped |
| CR-088 | P0 | Pending search resets pagination (known defect; retain expected behavior) | Mapped |
| CR-089 | P0 | Pending exact search, filtering and pagination integrity | Mapped |
| CR-090 | P0 | Individual verification persisted data | Mapped |
| CR-091 | P0 | Individual document upload, rejection and cancel/delete protection | Mapped |
| CR-092 | P0 | Entity documents upload validation and review | Mapped |
| CR-093 | P1 | Entity consent document download and preview | Mapped |
| CR-094 | P0 | Individual KYC save, reload and discarded changes | Mapped |
| CR-095 | P0 | Entity risk score and Low/Medium/High classification | Mapped |
| CR-096 | P0 | Individual risk persistence and recalculation | Mapped |
| CR-097 | P0 | Profiles search, pagination and Excel reconciliation | Mapped |
| CR-098 | P0 | Individual profile activities search and export; no incorrect Add Transaction | Mapped |
| CR-099 | P0 | Transaction party and field persistence | Mapped |
| CR-100 | P1 | Transaction export content | Mapped |
| CR-101 | P0 | Form 6/6A draft and PDF field accuracy | Mapped |
| CR-102 | P0 | Form signature cancellation and unapproved recipient protection | Mapped |
| CR-103 | P0 | Form signature recipient safety | Partial / review |
| CR-104 | P0 | Screening match resolution persistence | Mapped |
| CR-105 | P0 | Daily screening search by name and profile ID | Mapped |
| CR-106 | P0 | Screening mandatory name and client search | Mapped |
| CR-107 | P1 | Activity log filtering and Excel content | Mapped |
| CR-108 | P0 | User required data and cancellation protection | Mapped |
| CR-109 | P0 | Tenant config switch persistence and restoration | Mapped |
| CR-110 | P1 | Profile settings reload and protected access (no personal data changes) | Mapped |
| CR-111 | P0 | Invitation email delivery and consent cabinet | Mapped |
| CR-112 | P0 | Entity invitation sandbox payment success and recovery | Mapped |
| CR-113 | P0 | Individual invitation sandbox payment success and recovery (camera) | Mapped |
| CR-114 | P0 | Duplicate and invalid invitation validation | Mapped |
| CR-115 | P0 | Authenticated cross-tenant isolation | Manual / not mapped |
| CR-116 | P0 | OTP validity, expiry and replay | Manual / not mapped |
| CR-117 | P0 | Risk approval by authorized role | Manual / not mapped |
| CR-118 | P0 | Configuration dependent behavior including Source of Wealth | Manual / not mapped |
| CR-119 | P0 | Ongoing screening removal | Manual / not mapped |
| CR-120 | P0 | New user activation and effective permissions | Manual / not mapped |
| CR-121 | P0 | Complete entity KYC, ownership and final completion | Manual / not mapped |
| CR-122 | P0 | Full Form 6/6A signing lifecycle | Manual / not mapped |
| CR-123 | P0 | Payment idempotency and submission retry | Manual / not mapped |
| CR-124 | P0 | Audit event correlation | Manual / not mapped |
| CR-125 | P0 | Independent OCR and face verification accuracy | Manual / not mapped |
| CR-126 | P0 | Pending resume and final completion for both client types | Manual / not mapped |

## Exact source selectors and gaps

### CR-001 — Valid login (P0)

- `tests/ui/login/test_login_page.py::test_valid_email_valid_password` (function selector; runner resolves the collected class/parameter node IDs)

### CR-002 — Invalid credentials rejected (P0)

- `tests/ui/login/test_login_page.py::test_negative_correct_email_wrong_password` (function selector; runner resolves the collected class/parameter node IDs)

### CR-003 — Logout and session termination (P0)

- `tests/ui/home/test_home_page.py::test_negative_logout_prevents_home_access` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/home/test_home_page.py::test_negative_browser_back_after_logout_does_not_show_home` (function selector; runner resolves the collected class/parameter node IDs)

### CR-004 — Protected routes require login (P0)

- `tests/ui/home/test_home_page.py::test_negative_protected_routes_require_login` (function selector; runner resolves the collected class/parameter node IDs)

### CR-005 — Role-based access enforcement (P0)

- `tests/ui/settings/test_access_control_page.py::test_negative_access_control_without_login` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: Authenticated lower-privilege role enforcement needs dedicated accounts and assertions.

### CR-006 — Home and navigation (P1)

- `tests/ui/home/test_home_page.py::test_welcome_heading` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/dashboard/test_dashboard_page.py::test_dashboard_sidebar_home_and_return` (function selector; runner resolves the collected class/parameter node IDs)

### CR-007 — Dashboard counts and charts (P1)

- `tests/ui/dashboard/test_dashboard_page.py::test_dashboard_refresh_keeps_heading_and_cards` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/dashboard/test_dashboard_page.py::test_dashboard_refresh_keeps_charts` (function selector; runner resolves the collected class/parameter node IDs)

### CR-008 — Individual onboarding (P0)

- `tests/happy_path/test_hp_001_individual_onboarding.py::test_hp_001_individual_onboarding_camera` (function selector; runner resolves the collected class/parameter node IDs)

### CR-009 — Entity onboarding (P0)

- `tests/happy_path/test_hp_002_entity_onboarding.py::test_hp_002_entity_creation_and_document_staging` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: Full ownership and final approval workflow not established.

### CR-010 — Identity documents and OCR (P0)

- `tests/happy_path/test_hp_001_individual_onboarding.py::test_hp_001_individual_onboarding_camera` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: Independent OCR accuracy against known document fields not established.

### CR-011 — Camera identity verification (P0)

- `tests/happy_path/test_hp_001_individual_onboarding.py::test_hp_001_individual_onboarding_camera` (function selector; runner resolves the collected class/parameter node IDs)

### CR-012 — KYC persistence (P0)

- `tests/happy_path/test_hp_001_individual_onboarding.py::test_hp_001_individual_onboarding_camera` (function selector; runner resolves the collected class/parameter node IDs)

### CR-013 — Mandatory fields (P0)

- `tests/ui/test_individual_onboarding_page.py::test_negative_review_save_without_occupation` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/test_entity_sections_functional_page.py::test_incomplete_kyc_save_disabled` (function selector; runner resolves the collected class/parameter node IDs)

### CR-014 — Resume pending onboarding (P0)

- `tests/ui/onboarding/test_pending_onboarding_page.py::test_positive_reference_id_navigation` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: Full resume and completion of the same record not established.

### CR-015 — Low risk calculation (P0)

- `tests/ui/test_individual_onboarding_page.py::test_risk_08_low_classification` (function selector; runner resolves the collected class/parameter node IDs)

### CR-016 — Medium risk calculation (P0)

- `tests/ui/test_individual_onboarding_page.py::test_risk_09_medium_classification` (function selector; runner resolves the collected class/parameter node IDs)

### CR-017 — High risk calculation (P0)

- `tests/ui/test_individual_onboarding_page.py::test_risk_10_high_classification` (function selector; runner resolves the collected class/parameter node IDs)

### CR-018 — Risk approval and signature (P0)

- `tests/ui/profiles/individual/test_individual_risk_assessment_page.py::test_approval_record_fields_present` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_risk_assessment_page.py::test_approval_signature_image_visible` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: Actual authorized approval/signature submission and unauthorized rejection not established.

### CR-019 — Individual invitation (P0)

- `tests/happy_path/test_hp_003_individual_invitation.py::test_hp_003_individual_invitation_camera` (function selector; runner resolves the collected class/parameter node IDs)

### CR-020 — Entity invitation (P0)

- `tests/happy_path/test_hp_004_entity_invitation.py::test_hp_004_entity_invitation` (function selector; runner resolves the collected class/parameter node IDs)

### CR-021 — Invitation authentication (P0)

- `tests/happy_path/test_hp_003_individual_invitation.py::test_hp_003_individual_invitation_camera` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: Independent invalid/reused OTP rejection not established.

### CR-022 — Successful test payment (P0)

- `tests/happy_path/test_hp_003_individual_invitation.py::test_hp_003_individual_invitation_camera` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/happy_path/test_hp_004_entity_invitation.py::test_hp_004_entity_invitation` (function selector; runner resolves the collected class/parameter node IDs)

### CR-023 — Declined payment (P0)

- `tests/ui/header/test_invitation_e2e.py::test_negative_entity_declined_payment` (function selector; runner resolves the collected class/parameter node IDs)

### CR-024 — Duplicate payment/submission prevention (P0)

- Coverage gap: Dedicated idempotency test required; duplicate invitation is not equivalent.

### CR-025 — Expired invitation rejection (P0)

- `tests/happy_path/test_hp_008_invitation_config.py::test_hp_008_invitation_reminders_and_expiry` (function selector; runner resolves the collected class/parameter node IDs)

### CR-026 — Reminder emails (P1)

- `tests/happy_path/test_hp_008_invitation_config.py::test_hp_008_invitation_reminders_and_expiry` (function selector; runner resolves the collected class/parameter node IDs)

### CR-027 — Open completed profile (P0)

- `tests/ui/profiles/test_profiles_page.py::test_profile_link_navigates_to_correct_client` (function selector; runner resolves the collected class/parameter node IDs)

### CR-028 — Profile update persistence (P0)

- `tests/ui/profiles/individual/test_individual_risk_assessment_page.py::test_update_single_factor_and_verify_after_reload` (function selector; runner resolves the collected class/parameter node IDs)

### CR-029 — Individual screening (P0)

- `tests/happy_path/test_hp_006_screening.py::test_hp_006_single_screening` (function selector; runner resolves the collected class/parameter node IDs)

### CR-030 — Organization screening (P0)

- `tests/ui/screening/test_screening_daily_page.py::test_positive_organization_screening_results` (function selector; runner resolves the collected class/parameter node IDs)

### CR-031 — Screening match results (P0)

- `tests/ui/screening/test_screening_named_categories.py::test_positive_category_totals_reconcile` (function selector; runner resolves the collected class/parameter node IDs)

### CR-032 — Ongoing screening enrollment (P0)

- `tests/ui/screening/test_screening_daily_page.py::test_positive_ongoing_screening_added_to_daily` (function selector; runner resolves the collected class/parameter node IDs)

### CR-033 — Transaction create and edit (P0)

- `tests/happy_path/test_hp_005_transaction.py::test_hp_005_transaction_create_edit_search` (function selector; runner resolves the collected class/parameter node IDs)

### CR-034 — Transaction document persistence (P0)

- `tests/happy_path/test_hp_005_transaction.py::test_hp_005_transaction_create_edit_search` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/test_transaction_page.py::test_positive_document_upload_and_delete` (function selector; runner resolves the collected class/parameter node IDs)

### CR-035 — Financial and buyer/seller validation (P0)

- `tests/ui/test_transaction_page.py::test_negative_financial_submission` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/test_transaction_page.py::test_negative_same_client_both_roles` (function selector; runner resolves the collected class/parameter node IDs)

### CR-036 — Form 6 draft (P1)

- `tests/happy_path/test_hp_009_forms.py::test_hp_009_form_draft_reopen` (function selector; runner resolves the collected class/parameter node IDs)

### CR-037 — Form 6A draft (P1)

- `tests/happy_path/test_hp_009_forms.py::test_hp_009_form_draft_reopen` (function selector; runner resolves the collected class/parameter node IDs)

### CR-038 — Form signing and PDF (P0)

- `tests/ui/forms/test_forms_signature_page.py::test_positive_save_drawn_signature` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/forms/test_forms_functional_page.py::test_positive_download_valid_pdf` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: End-to-end client signing and completed status not established.

### CR-039 — User creation and assigned role (P0)

- `tests/happy_path/test_hp_007_user_management.py::test_hp_007_add_user_and_verify_record` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: New user activation and effective permissions not established.

### CR-040 — Activity audit trail (P0)

- `tests/ui/settings/test_activity_logs_page.py::test_positive_activity_search_by_client_id` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_activity_logs_page.py::test_positive_activity_modal_description_matches_row` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: Correlation to a newly executed critical action not established.

### CR-041 — Negative blank email blank password (P1)

- `tests/ui/login/test_login_page.py::test_negative_blank_email_blank_password` (function selector; runner resolves the collected class/parameter node IDs)

### CR-042 — Negative valid email blank password (P1)

- `tests/ui/login/test_login_page.py::test_negative_valid_email_blank_password` (function selector; runner resolves the collected class/parameter node IDs)

### CR-043 — Negative unregistered email (P1)

- `tests/ui/login/test_login_page.py::test_negative_unregistered_email` (function selector; runner resolves the collected class/parameter node IDs)

### CR-044 — Negative password not in url (P1)

- `tests/ui/login/test_login_page.py::test_negative_password_not_in_url` (function selector; runner resolves the collected class/parameter node IDs)

### CR-045 — Password characters masked (P1)

- `tests/ui/login/test_login_page.py::test_password_characters_masked` (function selector; runner resolves the collected class/parameter node IDs)

### CR-046 — Negative direct home access without login (P1)

- `tests/ui/login/test_login_page.py::test_negative_direct_home_access_without_login` (function selector; runner resolves the collected class/parameter node IDs)

### CR-047 — Positive individual gap resume exact pending client (P1)

- `tests/ui/test_individual_onboarding_functional_gaps.py::test_positive_individual_gap_resume_exact_pending_client` (function selector; runner resolves the collected class/parameter node IDs)

### CR-048 — Negative individual gap pending client navigation isolation (P1)

- `tests/ui/test_individual_onboarding_functional_gaps.py::test_negative_individual_gap_pending_client_navigation_isolation` (function selector; runner resolves the collected class/parameter node IDs)

### CR-049 — Negative individual gap process access after logout (P1)

- `tests/ui/test_individual_onboarding_functional_gaps.py::test_negative_individual_gap_process_access_after_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-050 — Positive entity gap resume exact pending client (P1)

- `tests/ui/test_entity_onboarding_functional_gaps.py::test_positive_entity_gap_resume_exact_pending_client` (function selector; runner resolves the collected class/parameter node IDs)

### CR-051 — Negative entity gap pending navigation isolation (P1)

- `tests/ui/test_entity_onboarding_functional_gaps.py::test_negative_entity_gap_pending_navigation_isolation` (function selector; runner resolves the collected class/parameter node IDs)

### CR-052 — Positive entity gap tab roundtrip identity (P1)

- `tests/ui/test_entity_onboarding_functional_gaps.py::test_positive_entity_gap_tab_roundtrip_identity` (function selector; runner resolves the collected class/parameter node IDs)

### CR-053 — Negative entity gap process access after logout (P1)

- `tests/ui/test_entity_onboarding_functional_gaps.py::test_negative_entity_gap_process_access_after_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-054 — Positive entity profile exact identity after reload (P1)

- `tests/ui/test_entity_profile_documents_risk_gaps.py::test_positive_entity_profile_exact_identity_after_reload` (function selector; runner resolves the collected class/parameter node IDs)

### CR-055 — Negative entity profile direct access after logout (P1)

- `tests/ui/test_entity_profile_documents_risk_gaps.py::test_negative_entity_profile_direct_access_after_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-056 — Positive entity documents upload reload (P1)

- `tests/ui/test_entity_profile_documents_risk_gaps.py::test_positive_entity_documents_upload_reload` (function selector; runner resolves the collected class/parameter node IDs)

### CR-057 — Positive entity risk saved state after reload (P1)

- `tests/ui/test_entity_profile_documents_risk_gaps.py::test_positive_entity_risk_saved_state_after_reload` (function selector; runner resolves the collected class/parameter node IDs)

### CR-058 — Negative entity risk state after client switch (P1)

- `tests/ui/test_entity_profile_documents_risk_gaps.py::test_negative_entity_risk_state_after_client_switch` (function selector; runner resolves the collected class/parameter node IDs)

### CR-059 — Positive entity ownership reload (P1)

- `tests/ui/test_entity_remaining_gaps.py::test_positive_entity_ownership_reload` (function selector; runner resolves the collected class/parameter node IDs)

### CR-060 — Positive entity kyc reload (P1)

- `tests/ui/test_entity_remaining_gaps.py::test_positive_entity_kyc_reload` (function selector; runner resolves the collected class/parameter node IDs)

### CR-061 — Negative entity screening client switch (P1)

- `tests/ui/test_entity_remaining_gaps.py::test_negative_entity_screening_client_switch` (function selector; runner resolves the collected class/parameter node IDs)

### CR-062 — Negative entity activities nonexistent search (P1)

- `tests/ui/test_entity_remaining_gaps.py::test_negative_entity_activities_nonexistent_search` (function selector; runner resolves the collected class/parameter node IDs)

### CR-063 — Negative pending search switch no stale rows (P1)

- `tests/ui/test_listing_invitation_gaps.py::test_negative_pending_search_switch_no_stale_rows` (function selector; runner resolves the collected class/parameter node IDs)

### CR-064 — Negative profiles search switch no stale rows (P1)

- `tests/ui/test_listing_invitation_gaps.py::test_negative_profiles_search_switch_no_stale_rows` (function selector; runner resolves the collected class/parameter node IDs)

### CR-065 — Negative invitation unsent draft after reload (P1)

- `tests/ui/test_listing_invitation_gaps.py::test_negative_invitation_unsent_draft_after_reload` (function selector; runner resolves the collected class/parameter node IDs)

### CR-066 — Positive config state after navigation (P1)

- `tests/ui/test_settings_functional_gaps.py::test_positive_config_state_after_navigation` (function selector; runner resolves the collected class/parameter node IDs)

### CR-067 — Negative settings direct access after logout (P1)

- `tests/ui/test_settings_functional_gaps.py::test_negative_settings_direct_access_after_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-068 — Negative activity client search switch (P1)

- `tests/ui/test_settings_functional_gaps.py::test_negative_activity_client_search_switch` (function selector; runner resolves the collected class/parameter node IDs)

### CR-069 — Positive access control table schema roundtrip (P1)

- `tests/ui/test_settings_functional_gaps.py::test_positive_access_control_table_schema_roundtrip` (function selector; runner resolves the collected class/parameter node IDs)

### CR-070 — Negative create transaction with zero amounts (P1)

- `tests/ui/test_transaction_page.py::test_negative_create_transaction_with_zero_amounts` (function selector; runner resolves the collected class/parameter node IDs)

### CR-071 — Negative edit positive amounts to zero (P1)

- `tests/ui/test_transaction_page.py::test_negative_edit_positive_amounts_to_zero` (function selector; runner resolves the collected class/parameter node IDs)

### CR-072 — Negative future date disabled (P1)

- `tests/ui/test_transaction_page.py::test_negative_future_date_disabled` (function selector; runner resolves the collected class/parameter node IDs)

### CR-073 — Negative access after logout (P1)

- `tests/ui/test_transaction_page.py::test_negative_access_after_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-074 — Negative empty form is rejected (P1)

- `tests/ui/test_transaction_page.py::test_negative_empty_form_is_rejected` (function selector; runner resolves the collected class/parameter node IDs)

### CR-075 — Negative screening access after logout (P1)

- `tests/ui/screening/test_screening_security.py::test_negative_screening_access_after_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-076 — Negative browser back after screening logout (P1)

- `tests/ui/screening/test_screening_security.py::test_negative_browser_back_after_screening_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-077 — Negative unsaved changes not persisted after reload (P1)

- `tests/ui/profiles/individual/test_individual_risk_assessment_page.py::test_negative_unsaved_changes_not_persisted_after_reload` (function selector; runner resolves the collected class/parameter node IDs)

### CR-078 — Current saved selections match score and classification (P1)

- `tests/ui/profiles/individual/test_individual_risk_assessment_page.py::test_current_saved_selections_match_score_and_classification` (function selector; runner resolves the collected class/parameter node IDs)

### CR-079 — Total score is sum of five selected factors (P1)

- `tests/ui/profiles/individual/test_individual_risk_assessment_page.py::test_total_score_is_sum_of_five_selected_factors` (function selector; runner resolves the collected class/parameter node IDs)

### CR-080 — Negative access control after logout (P1)

- `tests/ui/settings/test_access_control_page.py::test_negative_access_control_after_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-081 — Negative edit user unsaved role not persisted (P1)

- `tests/ui/settings/test_access_control_page.py::test_negative_edit_user_unsaved_role_not_persisted` (function selector; runner resolves the collected class/parameter node IDs)

### CR-082 — Positive activity client id and date filters (P1)

- `tests/ui/settings/test_activity_logs_page.py::test_positive_activity_client_id_and_date_filters` (function selector; runner resolves the collected class/parameter node IDs)

### CR-083 — Main navigation, including collapsed sidebar (P1)

- `tests/ui/sidebar/test_sidebar_page.py::test_positive_main_navigation` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/sidebar/test_sidebar_page.py::test_positive_settings_navigation` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/sidebar/test_sidebar_page.py::test_positive_collapsed_main_navigation` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/sidebar/test_sidebar_page.py::test_positive_collapsed_settings_navigation` (function selector; runner resolves the collected class/parameter node IDs)

### CR-084 — Dashboard document links and expiry integrity (P1)

- `tests/ui/dashboard/test_dashboard_page.py::test_negative_documents_client_links_match_ids` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/dashboard/test_dashboard_page.py::test_negative_documents_have_valid_uploaded_and_expiry_dates` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/dashboard/test_dashboard_page.py::test_document_client_type_links_are_valid` (function selector; runner resolves the collected class/parameter node IDs)

### CR-085 — Notification and theme round trip (P1)

- `tests/ui/header/test_header_page.py::test_positive_notification_switch_to_read` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_header_page.py::test_positive_notification_switch_to_unread` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_header_page.py::test_positive_theme_switch_back` (function selector; runner resolves the collected class/parameter node IDs)

### CR-086 — Invitation required data and draft isolation (P0)

- `tests/ui/header/test_header_page.py::test_negative_invite_empty_form_submission` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_header_page.py::test_negative_individual_cancel_discards_draft` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_header_page.py::test_negative_entity_cancel_discards_draft` (function selector; runner resolves the collected class/parameter node IDs)

### CR-087 — Onboarding role validation and entity pending creation (P0)

- `tests/ui/onboarding/test_main_onboarding_page.py::test_negative_individual_proceed_without_role` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/onboarding/test_main_onboarding_page.py::test_positive_entity_create_and_verify_pending_record` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/onboarding/test_main_onboarding_page.py::test_negative_unsubmitted_client_not_in_pending` (function selector; runner resolves the collected class/parameter node IDs)

### CR-088 — Pending search resets pagination (known defect; retain expected behavior) (P0)

- `tests/ui/onboarding/test_pending_onboarding_page.py::test_positive_search_resets_pagination` (function selector; runner resolves the collected class/parameter node IDs)

### CR-089 — Pending exact search, filtering and pagination integrity (P0)

- `tests/ui/onboarding/test_pending_onboarding_page.py::test_positive_search_by_reference_id` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/onboarding/test_pending_onboarding_page.py::test_positive_analyst_filter_records` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/onboarding/test_pending_onboarding_page.py::test_positive_combined_search_and_analyst_filter` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/onboarding/test_pending_onboarding_page.py::test_negative_duplicate_records_across_pages` (function selector; runner resolves the collected class/parameter node IDs)

### CR-090 — Individual verification persisted data (P0)

- `tests/ui/profiles/individual/test_individual_verification_page.py::test_verification_survives_reload` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_verification_page.py::test_switch_away_and_back` (function selector; runner resolves the collected class/parameter node IDs)

### CR-091 — Individual document upload, rejection and cancel/delete protection (P0)

- `tests/ui/profiles/individual/test_individual_documents_page.py::test_valid_upload_persists_and_cleanup` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_documents_page.py::test_invalid_file_does_not_persist` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_documents_page.py::test_delete_cancel_preserves_document` (function selector; runner resolves the collected class/parameter node IDs)

### CR-092 — Entity documents upload validation and review (P0)

- `tests/ui/test_entity_documents_functional_page.py::test_bulk_rejects_file_larger_than_10mb` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/test_entity_documents_functional_page.py::test_bulk_rejects_unsupported_extension` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/test_entity_documents_functional_page.py::test_upload_all_reaches_review_without_paying` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/test_entity_documents_functional_page.py::test_delete_cancel_preserves_named_qa_file` (function selector; runner resolves the collected class/parameter node IDs)

### CR-093 — Entity consent document download and preview (P1)

- `tests/ui/test_entity_documents_functional_page.py::test_verify_consent_letter_preview_opens_and_closes` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/test_entity_documents_functional_page.py::test_verify_download_existing_consent_letter` (function selector; runner resolves the collected class/parameter node IDs)

### CR-094 — Individual KYC save, reload and discarded changes (P0)

- `tests/ui/profiles/individual/test_individual_kyc_page.py::test_positive_kyc_functional_save_and_restore` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_kyc_page.py::test_negative_kyc_functional_unsaved_changes_not_persisted` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_kyc_page.py::test_positive_kyc_final_address_save_restore` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_kyc_page.py::test_positive_kyc_final_nationality_country_save_restore` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_kyc_page.py::test_positive_kyc_final_wealth_save_restore` (function selector; runner resolves the collected class/parameter node IDs)

### CR-095 — Entity risk score and Low/Medium/High classification (P0)

- `tests/ui/test_entity_sections_functional_page.py::test_risk_score_and_classification` (function selector; runner resolves the collected class/parameter node IDs)

### CR-096 — Individual risk persistence and recalculation (P0)

- `tests/ui/profiles/individual/test_individual_risk_assessment_page.py::test_save_risk_scenario_and_verify_after_reload` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_risk_assessment_page.py::test_save_existing_values_does_not_change_risk` (function selector; runner resolves the collected class/parameter node IDs)

### CR-097 — Profiles search, pagination and Excel reconciliation (P0)

- `tests/ui/profiles/test_profiles_page.py::test_search_by_client_id` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/test_profiles_page.py::test_search_by_name` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/test_profiles_page.py::test_negative_search_no_unrelated_results` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/test_profiles_page.py::test_pagination_all_pages_have_unique_client_ids` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/test_profiles_page.py::test_excel_export_after_client_id_search` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/test_profiles_page.py::test_excel_export_last_page` (function selector; runner resolves the collected class/parameter node IDs)

### CR-098 — Individual profile activities search and export; no incorrect Add Transaction (P0)

- `tests/ui/profiles/individual/test_individual_activities_page.py::test_negative_empty_search_does_not_restore_add_transaction` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_activities_page.py::test_positive_export_xlsx_can_be_opened` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/profiles/individual/test_individual_activities_page.py::test_positive_search_matches_existing_transaction_id_case_exact` (function selector; runner resolves the collected class/parameter node IDs)

### CR-099 — Transaction party and field persistence (P0)

- `tests/functions/test_transaction_functions.py::test_new_transaction_saves_buyer_and_seller` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_edit_property_address_is_saved` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_edit_property_type_is_saved` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_edit_payment_method_is_saved` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_edit_currency_is_saved` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_edit_contract_sale_value_is_saved` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_edit_deposit_amount_is_saved` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_edit_transaction_date_is_saved` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_cancel_edit_does_not_save` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_cancel_add_does_not_create_record` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/functions/test_transaction_functions.py::test_document_is_saved_with_transaction` (function selector; runner resolves the collected class/parameter node IDs)

### CR-100 — Transaction export content (P1)

- `tests/ui/test_transaction_page.py::test_positive_export_excel_content` (function selector; runner resolves the collected class/parameter node IDs)

### CR-101 — Form 6/6A draft and PDF field accuracy (P0)

- `tests/ui/forms/test_forms_functional_page.py::test_positive_save_draft_and_reopen` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/forms/test_forms_functional_page.py::test_positive_pdf_contains_client_name` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/forms/test_forms_functional_page.py::test_positive_pdf_contains_property_address` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/forms/test_forms_functional_page.py::test_positive_pdf_contains_licensee_name` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/forms/test_forms_functional_page.py::test_positive_pdf_contains_commission` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/forms/test_forms_functional_page.py::test_positive_pdf_contains_latest_values` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/forms/test_forms_functional_page.py::test_negative_download_pdf_clears_form_data` (function selector; runner resolves the collected class/parameter node IDs)

### CR-102 — Form signature cancellation and unapproved recipient protection (P0)

- `tests/ui/forms/test_forms_signature_page.py::test_negative_cancel_unsaved_signature` (function selector; runner resolves the collected class/parameter node IDs)

### CR-103 — Form signature recipient safety (P0)

- `tests/ui/forms/test_forms_functional_page.py::test_negative_unapproved_signature_recipient` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/forms/test_forms_functional_page.py::test_negative_missing_approved_signature_recipients` (function selector; runner resolves the collected class/parameter node IDs)
- Coverage gap: These test local protections; do not establish actual client signing.

### CR-104 — Screening match resolution persistence (P0)

- `tests/ui/screening/test_screening_resolution_persistence.py::test_positive_resolution_persists_after_refresh` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/screening/test_screening_resolution_persistence.py::test_positive_resolution_category_count_persistence` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/screening/test_screening_resolution_persistence.py::test_negative_unsaved_resolution_not_persisted` (function selector; runner resolves the collected class/parameter node IDs)

### CR-105 — Daily screening search by name and profile ID (P0)

- `tests/ui/screening/test_screening_daily_page.py::test_positive_daily_search_by_name` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/screening/test_screening_daily_page.py::test_positive_daily_search_by_profile_id` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/screening/test_screening_daily_page.py::test_positive_daily_clear_search` (function selector; runner resolves the collected class/parameter node IDs)

### CR-106 — Screening mandatory name and client search (P0)

- `tests/ui/screening/test_screening_page.py::test_negative_blank_name_analyze_rejected` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/screening/test_screening_page.py::test_positive_client_search_existing_name` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/screening/test_screening_page.py::test_negative_client_search_nonexistent_name` (function selector; runner resolves the collected class/parameter node IDs)

### CR-107 — Activity log filtering and Excel content (P1)

- `tests/ui/settings/test_activity_logs_page.py::test_positive_activity_all_filters_combined` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_activity_logs_page.py::test_positive_activity_excel_client_id_filter` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_activity_logs_page.py::test_positive_activity_excel_combined_filters` (function selector; runner resolves the collected class/parameter node IDs)

### CR-108 — User required data and cancellation protection (P0)

- `tests/ui/settings/test_access_control_page.py::test_negative_add_user_empty_form` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_access_control_page.py::test_negative_cancelled_user_not_added_to_table` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_access_control_page.py::test_negative_edit_user_cancelled_name_not_saved` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_access_control_page.py::test_negative_cancelled_invitation_delete_preserves_record` (function selector; runner resolves the collected class/parameter node IDs)

### CR-109 — Tenant config switch persistence and restoration (P0)

- `tests/ui/settings/test_config_page.py::test_positive_config_switch_state_and_persistence` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_config_page.py::test_positive_saved_validity_persists` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_config_page.py::test_positive_reminder_switch_persistence` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_config_page.py::test_positive_unsaved_validity_discarded` (function selector; runner resolves the collected class/parameter node IDs)

### CR-110 — Profile settings reload and protected access (no personal data changes) (P1)

- `tests/ui/settings/test_profile_settings_page.py::test_positive_reload` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_profile_settings_page.py::test_negative_direct_access_without_login` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/settings/test_profile_settings_page.py::test_negative_access_after_logout` (function selector; runner resolves the collected class/parameter node IDs)

### CR-111 — Invitation email delivery and consent cabinet (P0)

- `tests/ui/header/test_invitation_e2e.py::test_positive_invitation_email_and_temporary_login` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_positive_entity_consent_letter_cabinet` (function selector; runner resolves the collected class/parameter node IDs)

### CR-112 — Entity invitation sandbox payment success and recovery (P0)

- `tests/ui/header/test_invitation_e2e.py::test_positive_entity_complete_invitation_e2e` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_negative_entity_fraudulent_payment` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_positive_entity_3ds_popup_and_cancel` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_negative_entity_cancel_payment` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_positive_entity_retry_after_decline` (function selector; runner resolves the collected class/parameter node IDs)

### CR-113 — Individual invitation sandbox payment success and recovery (camera) (P0)

- `tests/ui/header/test_invitation_e2e.py::test_positive_individual_camera_complete_invitation_e2e` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_negative_individual_camera_declined_payment` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_negative_individual_camera_fraudulent_payment` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_positive_individual_camera_3ds_popup_and_cancel` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_negative_individual_camera_cancel_payment` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invitation_e2e.py::test_positive_individual_camera_retry_after_decline` (function selector; runner resolves the collected class/parameter node IDs)

### CR-114 — Duplicate and invalid invitation validation (P0)

- `tests/ui/header/test_invite_client_page.py::test_negative_duplicate_invitation` (function selector; runner resolves the collected class/parameter node IDs)
- `tests/ui/header/test_invite_client_page.py::test_negative_invalid_email` (function selector; runner resolves the collected class/parameter node IDs)

### CR-115 — Authenticated cross-tenant isolation (P0)

- Coverage gap: Use two approved synthetic tenants; verify foreign record access is denied through UI and API. No dedicated cross-tenant assertion established.

### CR-116 — OTP validity, expiry and replay (P0)

- Coverage gap: Verify valid, invalid, expired and previously used OTP through approved private test mailbox.

### CR-117 — Risk approval by authorized role (P0)

- Coverage gap: Verify approval/rejection, signature persistence and unauthorized role rejection for both client types.

### CR-118 — Configuration dependent behavior including Source of Wealth (P0)

- Coverage gap: Verify switch states affect client portal, Forms and property listing as required; restore baseline.

### CR-119 — Ongoing screening removal (P0)

- Coverage gap: Verify removal from Daily Screening survives reload and applies to the exact selected profile; dedicated persistence evidence required.

### CR-120 — New user activation and effective permissions (P0)

- Coverage gap: Verify approved invitation/activation, login and permission changes; never use a public staff mailbox.

### CR-121 — Complete entity KYC, ownership and final completion (P0)

- Coverage gap: Create disposable entity, save KYC/ownership, assess risk and complete same record; verify completed profile.

### CR-122 — Full Form 6/6A signing lifecycle (P0)

- Coverage gap: Send only to controlled synthetic recipients, sign, verify completed listing and signed PDF.

### CR-123 — Payment idempotency and submission retry (P0)

- Coverage gap: Verify repeated submission/refresh cannot duplicate charge or profile, using sandbox only.

### CR-124 — Audit event correlation (P0)

- Coverage gap: Verify newly executed create/edit/approval event matches actor, record, action and time.

### CR-125 — Independent OCR and face verification accuracy (P0)

- Coverage gap: Use approved identity fixtures and real camera as applicable; compare expected fields and mismatch handling.

### CR-126 — Pending resume and final completion for both client types (P0)

- Coverage gap: Resume known pending references, finish remaining steps and verify same references appear in completed profiles.

## Run in the original project

Extract only the three files into the existing sentinel-automation root (where pytest.ini, config, pages and tests already exist). No new venv or tenant migration is required. The old runner and manifest are untouched.

```powershell
python run_release_critical.py --collect-only
python run_release_critical.py --no-camera --collect-only
python run_release_critical.py --camera-only --collect-only
```

Live commands (only after reviewing and approving the original NoLimit QA data, side effects and provider settings):

```powershell
python run_release_critical.py --no-camera --approved-qa
python run_release_critical.py --camera-only --headed --approved-qa
```

The runner preserves the original fixtures and settings. It does not add a network guard, change credentials, alter assertions, enable skipped tests, or configure third-party providers. Existing config/execution_defaults.py enables some writes, screening, payment, camera and public Mailinator staff-domain defaults; review .env and that file before live execution. Use a controlled private mailbox for staff accounts, confirmed disposable client IDs, synthetic identity documents, approved external providers and Stripe test mode only. Some existing tests have further per-module opt-ins. The --approved-qa flag records your confirmation; it is not a network firewall. The camera split uses existing markers and sets camera-disable variables for the non-camera run; unmarked indirect camera use is not ruled out. Do not change the known pending pagination failure to skip or xfail. Verify current requirements for zero-value transactions (historical behavior and existing assertions may differ). Run serially, not alongside other QA users who change shared settings.

Reports: reports/release_critical/<timestamp>/critical_release.html, critical_release.json, critical_release.pdf. The existing report gate is deliberately NOT CLEARED if any mapped case fails/skips or manual/partial requirements remain. Camera-only and non-camera runs are separate reports; review both and record manual evidence, not a combined automatic approval.

This selection is specific to the original NoLimit project. It does not migrate or claim to support all other tenants. Additional review is required for tenant-specific behavior and release changes.
