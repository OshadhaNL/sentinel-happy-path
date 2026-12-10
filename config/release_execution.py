"""Exact, conservative production/parallel selection; no module-wide permission."""
from pathlib import PurePosixPath
import hashlib

# Only navigation, display, search and verification; no exports, logout,
# negative credentials, pending process navigation or mutation scenarios.
SAFE = {
 'tests/ui/login/test_login_page.py': {'test_valid_email_valid_password','test_password_characters_masked'},
 'tests/ui/home/test_home_page.py': {'test_welcome_heading'},
 'tests/ui/dashboard/test_dashboard_page.py': {'test_dashboard_refresh_keeps_heading_and_cards','test_dashboard_refresh_keeps_charts','test_dashboard_sidebar_home_and_return','test_negative_documents_have_valid_uploaded_and_expiry_dates','test_negative_documents_client_links_match_ids'},
 'tests/ui/onboarding/test_pending_onboarding_page.py': {'test_positive_search_by_reference_id','test_positive_analyst_filter_records','test_positive_combined_search_and_analyst_filter','test_positive_search_resets_pagination','test_negative_duplicate_records_across_pages'},
 'tests/ui/profiles/test_profiles_page.py': {'test_search_by_client_id','test_search_by_name','test_negative_search_no_unrelated_results','test_pagination_all_pages_have_unique_client_ids'},
 'tests/ui/profiles/individual/test_individual_verification_page.py': {'test_verification_survives_reload','test_switch_away_and_back'},
 'tests/ui/profiles/individual/test_individual_risk_assessment_page.py': {'test_current_saved_selections_match_score_and_classification','test_total_score_is_sum_of_five_selected_factors','test_approval_record_fields_present','test_approval_signature_image_visible'},
}
# Additional source-reviewed navigation and audit-log reads. No exports.
SAFE['tests/ui/dashboard/test_dashboard_page.py'].add('test_document_client_type_links_are_valid')
SAFE['tests/ui/settings/test_activity_logs_page.py'] = {
    'test_positive_activity_all_filters_combined',
    'test_positive_activity_client_id_and_date_filters',
    'test_positive_activity_modal_description_matches_row',
    'test_positive_activity_search_by_client_id',
}
SAFE['tests/ui/home/test_home_page.py'].add('test_negative_protected_routes_require_login')

def independent(item):
    path=item.nodeid.split('::')[0].replace('\\','/')
    name=getattr(item,'originalname',None) or item.name.split('[')[0]
    return name in SAFE.get(path,set()) and not item.get_closest_marker('camera')

def shard(nodeid, count):
    return int(hashlib.sha256(nodeid.encode()).hexdigest(),16)%count

# Ann-specific permissions, independent of production smoke and parallel policy.
ANN_EXTRA = {
 'tests/ui/login/test_login_page.py': {'test_negative_blank_email_blank_password','test_negative_valid_email_blank_password','test_negative_direct_home_access_without_login','test_negative_unregistered_email','test_negative_password_not_in_url'},
 'tests/ui/home/test_home_page.py': {'test_negative_logout_prevents_home_access','test_negative_browser_back_after_logout_does_not_show_home'},
 'tests/ui/sidebar/test_sidebar_page.py': {'test_positive_main_navigation','test_positive_settings_navigation','test_positive_collapsed_main_navigation','test_positive_collapsed_settings_navigation'},
 'tests/ui/forms/test_forms_functional_page.py': {'test_positive_download_valid_pdf','test_positive_pdf_contains_client_name','test_positive_pdf_contains_property_address','test_positive_pdf_contains_licensee_name','test_positive_pdf_contains_commission','test_positive_pdf_contains_latest_values','test_negative_download_pdf_clears_form_data'},
 'tests/ui/screening/test_screening_named_categories.py': {'test_positive_category_totals_reconcile'},
}
def ann_reviewed(item):
    path=item.nodeid.split('::')[0].replace('\\','/')
    name=getattr(item,'originalname',None) or item.name.split('[')[0]
    return not item.get_closest_marker('camera') and name in ANN_EXTRA.get(path,set())

# Read-only navigation and unsent draft scenarios inspected in the existing source.
ANN_EXTRA.update({
 'tests/ui/test_entity_onboarding_functional_gaps.py': {'test_positive_entity_gap_resume_exact_pending_client','test_negative_entity_gap_pending_navigation_isolation','test_positive_entity_gap_tab_roundtrip_identity','test_negative_entity_gap_process_access_after_logout'},
 'tests/ui/test_individual_onboarding_functional_gaps.py': {'test_positive_individual_gap_resume_exact_pending_client','test_negative_individual_gap_pending_client_navigation_isolation'},
 'tests/ui/test_listing_invitation_gaps.py': {'test_negative_pending_search_switch_no_stale_rows','test_negative_profiles_search_switch_no_stale_rows','test_negative_invitation_unsent_draft_after_reload'},
 'tests/ui/test_settings_functional_gaps.py': {'test_negative_activity_client_search_switch'},
})

# Exact additional non-payment navigation, validation and local export scenarios.
for _path, _names in {
 'tests/ui/onboarding/test_main_onboarding_page.py': {'test_negative_individual_proceed_without_role','test_negative_unsubmitted_client_not_in_pending'},
 'tests/ui/onboarding/test_pending_onboarding_page.py': {'test_positive_reference_id_navigation'},
 'tests/ui/profiles/test_profiles_page.py': {'test_profile_link_navigates_to_correct_client','test_excel_export_last_page','test_excel_export_after_client_id_search'},
 'tests/ui/settings/test_activity_logs_page.py': {'test_positive_activity_excel_client_id_filter','test_positive_activity_excel_combined_filters'},
 'tests/ui/settings/test_access_control_page.py': {'test_negative_access_control_without_login','test_negative_access_control_after_logout'},
 'tests/ui/settings/test_profile_settings_page.py': {'test_positive_reload','test_negative_direct_access_without_login','test_negative_access_after_logout'},
 'tests/ui/test_settings_functional_gaps.py': {'test_negative_settings_direct_access_after_logout','test_positive_access_control_table_schema_roundtrip','test_positive_config_state_after_navigation'},
 'tests/ui/screening/test_screening_security.py': {'test_negative_screening_access_after_logout','test_negative_browser_back_after_screening_logout'},
 'tests/ui/header/test_invite_client_page.py': {'test_negative_invalid_email'},
 'tests/ui/test_transaction_page.py': {'test_negative_access_after_logout'},
}.items():
    ANN_EXTRA.setdefault(_path,set()).update(_names)

# Ann pre-release: reviewed local UI, read-only and authorized screening/config.
for _path, _names in {
 'tests/happy_path/test_hp_006_screening.py': {'test_hp_006_single_screening'},
 'tests/ui/screening/test_screening_page.py': {'test_positive_client_search_existing_name','test_negative_client_search_nonexistent_name','test_negative_blank_name_analyze_rejected'},
 'tests/ui/screening/test_screening_daily_page.py': {'test_positive_organization_screening_results'},
 'tests/ui/forms/test_forms_signature_page.py': {'test_positive_save_drawn_signature','test_negative_cancel_unsaved_signature'},
 'tests/ui/header/test_header_page.py': {'test_negative_individual_cancel_discards_draft','test_negative_entity_cancel_discards_draft','test_positive_theme_switch_back'},
 'tests/ui/test_entity_profile_documents_risk_gaps.py': {'test_positive_entity_profile_exact_identity_after_reload','test_negative_entity_profile_direct_access_after_logout','test_positive_entity_documents_upload_reload','test_positive_entity_risk_saved_state_after_reload','test_negative_entity_risk_state_after_client_switch'},
 'tests/ui/test_entity_remaining_gaps.py': {'test_positive_entity_ownership_reload','test_positive_entity_kyc_reload','test_negative_entity_screening_client_switch','test_negative_entity_activities_nonexistent_search'},
 'tests/ui/test_transaction_page.py': {'test_negative_future_date_disabled','test_positive_export_excel_content'},
 'tests/ui/settings/test_config_page.py': {'test_positive_config_switch_state_and_persistence','test_positive_saved_validity_persists','test_positive_reminder_switch_persistence','test_positive_unsaved_validity_discarded'},
}.items():
    ANN_EXTRA.setdefault(_path,set()).update(_names)

ANN_WRITE_REQUIRED = {}
for _path, _names, _keys in [
 ('tests/functions/test_transaction_functions.py', 'test_new_transaction_saves_buyer_and_seller test_edit_property_address_is_saved test_edit_property_type_is_saved test_edit_payment_method_is_saved test_edit_currency_is_saved test_edit_contract_sale_value_is_saved test_edit_deposit_amount_is_saved test_edit_transaction_date_is_saved test_cancel_edit_does_not_save test_cancel_add_does_not_create_record test_document_is_saved_with_transaction', ('TEST_TRANSACTION_BUYER','TEST_TRANSACTION_SELLER')),
 ('tests/ui/test_transaction_page.py', 'test_negative_empty_form_is_rejected test_negative_financial_submission test_negative_create_transaction_with_zero_amounts test_negative_edit_positive_amounts_to_zero test_negative_same_client_both_roles test_positive_document_upload_and_delete', ('TEST_TRANSACTION_BUYER','TEST_TRANSACTION_SELLER')),
 ('tests/happy_path/test_hp_005_transaction.py', 'test_hp_005_transaction_create_edit_search', ('TEST_TRANSACTION_BUYER','TEST_TRANSACTION_SELLER')),
 ('tests/ui/profiles/individual/test_individual_documents_page.py', 'test_valid_upload_persists_and_cleanup test_invalid_file_does_not_persist test_delete_cancel_preserves_document', ('TEST_INDIVIDUAL_WRITE_CLIENT_ID',)),
 ('tests/ui/profiles/individual/test_individual_kyc_page.py', 'test_positive_kyc_functional_save_and_restore test_negative_kyc_functional_unsaved_changes_not_persisted test_positive_kyc_final_address_save_restore test_positive_kyc_final_nationality_country_save_restore test_positive_kyc_final_wealth_save_restore', ('TEST_INDIVIDUAL_KYC_WRITE_ID',)),
 ('tests/ui/profiles/individual/test_individual_risk_assessment_page.py', 'test_update_single_factor_and_verify_after_reload test_save_risk_scenario_and_verify_after_reload test_save_existing_values_does_not_change_risk', ('RISK_TEST_WRITE_CLIENT_ID',)),
 ('tests/ui/profiles/individual/test_individual_activities_page.py', 'test_negative_empty_search_does_not_restore_add_transaction test_positive_export_xlsx_can_be_opened test_positive_search_matches_existing_transaction_id_case_exact', ('ACTIVITIES_TEST_CLIENT_ID',)),
 ('tests/ui/login/test_login_page.py', 'test_negative_correct_email_wrong_password', ()),
 ('tests/ui/forms/test_forms_functional_page.py', 'test_negative_unapproved_signature_recipient test_negative_missing_approved_signature_recipients', ()),
 ('tests/ui/header/test_header_page.py', 'test_positive_notification_switch_to_read test_positive_notification_switch_to_unread test_negative_invite_empty_form_submission', ()),
 ('tests/ui/settings/test_access_control_page.py', 'test_negative_add_user_empty_form test_negative_cancelled_user_not_added_to_table', ()),
 ('tests/ui/screening/test_screening_daily_page.py', 'test_positive_ongoing_screening_added_to_daily test_positive_daily_search_by_name test_positive_daily_search_by_profile_id test_positive_daily_clear_search', ()),
 ('tests/ui/header/test_invitation_e2e.py', 'test_positive_invitation_email_and_temporary_login test_positive_entity_consent_letter_cabinet', ()),
 ('tests/ui/header/test_invite_client_page.py', 'test_negative_duplicate_invitation', ()),
 ('tests/happy_path/test_hp_007_user_management.py', 'test_hp_007_add_user_and_verify_record', ()),
 ('tests/happy_path/test_hp_009_forms.py', 'test_hp_009_form_draft_reopen', ()),
 ('tests/ui/test_individual_onboarding_functional_gaps.py', 'test_negative_individual_gap_process_access_after_logout', ()),
]:
    for _name in _names.split():
        ANN_EXTRA.setdefault(_path,set()).add(_name)
        ANN_WRITE_REQUIRED[(_path,_name)] = _keys

# Additional reviewed non-payment scenarios.
for _path, _names in {
 'tests/ui/profiles/individual/test_individual_risk_assessment_page.py': {'test_negative_unsaved_changes_not_persisted_after_reload'},
 'tests/ui/settings/test_access_control_page.py': {'test_negative_cancelled_invitation_delete_preserves_record'},
 'tests/ui/test_entity_sections_functional_page.py': {'test_incomplete_kyc_save_disabled'},
 'tests/happy_path/test_hp_008_invitation_config.py': {'test_hp_008_invitation_reminders_and_expiry'},
}.items():
    ANN_EXTRA.setdefault(_path,set()).update(_names)
