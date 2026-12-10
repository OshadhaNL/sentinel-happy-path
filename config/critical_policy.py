"""Conservative critical selection prerequisites. Skips are NOT VERIFIED."""
from pathlib import PurePosixPath
import os

# Module-wide requirements deliberately over-block a few read-only scenarios.
REQUIRED = {
 'test_individual_verification_page': ['TEST_INDIVIDUAL_CLIENT_ID'],
 'test_individual_documents_page': ['TEST_INDIVIDUAL_CLIENT_ID','TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID','TEST_INDIVIDUAL_WRITE_CLIENT_ID'],
 'test_individual_kyc_page': ['TEST_INDIVIDUAL_KYC_CLIENT_ID','TEST_INDIVIDUAL_KYC_WRITE_ID'],
 'test_individual_risk_assessment_page': ['RISK_TEST_READ_CLIENT_ID'],
 'test_individual_activities_page': ['ACTIVITIES_TEST_CLIENT_ID'],
 'test_entity_documents_functional_page': ['TEST_ENTITY_CLIENT_ID'],
 'test_entity_sections_functional_page': ['TEST_ENTITY_CLIENT_ID'],
 'test_transaction_functions': ['TEST_TRANSACTION_SELLER','TEST_TRANSACTION_BUYER'],
 'test_hp_005_transaction': ['TEST_TRANSACTION_SELLER','TEST_TRANSACTION_BUYER'],
 'test_hp_006_screening': ['SCREENING_TEST_NAME'],
 'test_hp_007_user_management': ['HAPPY_PATH_USER_EMAIL_DOMAIN'],
 'test_screening_resolution_persistence': ['SCREENING_PERSISTENCE_NAME','SCREENING_PERSISTENCE_PROFILE_ID'],
}
READ_MODULES={'test_login_page','test_home_page','test_dashboard_page','test_sidebar_page','test_pending_onboarding_page','test_profiles_page','test_individual_verification_page','test_individual_activities_page','test_individual_onboarding_functional_gaps','test_entity_onboarding_functional_gaps','test_entity_profile_documents_risk_gaps','test_entity_remaining_gaps','test_listing_invitation_gaps','test_settings_functional_gaps','test_activity_logs_page','test_profile_settings_page','test_screening_security'}
READ_NAMES={
 'test_header_page': {'test_negative_entity_cancel_discards_draft','test_negative_individual_cancel_discards_draft','test_positive_notification_switch_to_read','test_positive_notification_switch_to_unread'},
 'test_invite_client_page': {'test_negative_invalid_email'},
 'test_access_control_page': {'test_negative_access_control_after_logout','test_negative_access_control_without_login'},
 'test_main_onboarding_page': {'test_negative_individual_proceed_without_role','test_negative_unsubmitted_client_not_in_pending'},
 'test_transaction_page': {'test_negative_access_after_logout','test_negative_future_date_disabled','test_positive_export_excel_content'},
 'test_individual_risk_assessment_page': {'test_approval_record_fields_present','test_approval_signature_image_visible','test_current_saved_selections_match_score_and_classification','test_total_score_is_sum_of_five_selected_factors'},
 'test_screening_page': {'test_negative_client_search_nonexistent_name','test_positive_client_search_existing_name'},
}
FEATURE_MODULES={
 'forms':['test_hp_009_forms','test_forms_signature_page','test_forms_functional_page'],
 'transactions':['test_hp_005_transaction','test_transaction_page','test_transaction_functions','test_individual_activities_page'],
 'screening':['test_hp_006_screening','test_screening_daily_page','test_screening_named_categories','test_screening_resolution_persistence','test_screening_page','test_screening_security'],
 'invitations':['test_hp_003_individual_invitation','test_hp_004_entity_invitation','test_hp_008_invitation_config','test_invitation_e2e','test_invite_client_page'],
}
def blockers(item,d,writes):
    path=PurePosixPath(item.nodeid.split('::')[0].replace('\\','/')); mod=path.stem; name=getattr(item,'originalname',None) or item.name.split('[')[0]
    required=list(REQUIRED.get(mod,[])); read=mod in READ_MODULES or name in READ_NAMES.get(mod,set())
    if mod=='test_transaction_page' and not read and name!='test_negative_empty_form_is_rejected': required+=['TEST_TRANSACTION_SELLER','TEST_TRANSACTION_BUYER']
    if mod=='test_individual_risk_assessment_page' and not read: required+=['RISK_TEST_WRITE_CLIENT_ID']
    if mod=='test_entity_sections_functional_page' and name=='test_risk_score_and_classification': required+=['TEST_ENTITY_WRITE_CLIENT_ID']
    if mod=='test_entity_documents_functional_page' and 'consent_letter' not in name: required+=['TEST_ENTITY_WRITE_CLIENT_ID']
    if mod=='test_entity_documents_functional_page' and 'delete_cancel' in name: required+=['TEST_ENTITY_DELETE_FILENAME','TEST_ENTITY_DELETE_GROUP']
    if mod=='test_individual_onboarding_functional_gaps' and ('process_access_after_logout' in name or name == 'test_verification_stages_expected_document_sides'): read=False
    reasons=[]
    for feature,modules in FEATURE_MODULES.items():
        if mod in modules and d.get('features',{}).get(feature) is not True and not (d.get('features',{}).get(feature) is None and feature in __import__('config.runtime_registry',fromlist=['_features'])._features): reasons.append('feature disabled or unconfirmed: '+feature)
    missing=[k for k in sorted(set(required)) if not os.getenv(k)]
    if missing:reasons.append('missing tenant data: '+', '.join(missing))
    if not read and not writes:reasons.append('requires explicit disposable QA write review and --allow-writes')
    # Mail delivery includes a public mailbox in existing code. Never silently enable.
    email=mod in {'test_invitation_e2e','test_hp_003_individual_invitation','test_hp_004_entity_invitation','test_hp_008_invitation_config','test_hp_007_user_management'} or 'duplicate_invitation' in name
    payment=mod in {'test_hp_003_individual_invitation','test_hp_004_entity_invitation'} or (mod=='test_invitation_e2e' and any(x in name for x in ('payment','3ds','complete','retry')))
    if email and d.get('approved_synthetic_email') is not True:reasons.append('synthetic email provider not approved')
    if payment and d.get('approved_sandbox_payment') is not True:reasons.append('sandbox payment not approved')
    return reasons
