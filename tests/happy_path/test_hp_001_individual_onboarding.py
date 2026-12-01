import os
import pytest
from playwright.sync_api import expect
from pages.onboarding.mainOnboardingPage import MainOnboardingPage
from pages.individualOnboardingPage import IndividualOnboardingPage
from pages.homePage import HomePage
from pages.dashboardPage import DashboardPage
from tests.ui.header.invitation_test_data import INDIVIDUAL_FRONT, INDIVIDUAL_BACK

pytestmark = [pytest.mark.ui, pytest.mark.happy_path, pytest.mark.camera]

def test_hp_001_individual_onboarding_camera(readonly_page):
    if os.getenv('HAPPY_PATH_ALLOW_CAMERA') != '1':
        pytest.skip('Real camera and approved test identity required: HAPPY_PATH_ALLOW_CAMERA=1')
    if os.getenv('SCREENING_ALLOW_ANALYZE') != '1':
        pytest.skip('SCREENING_ALLOW_ANALYZE=1 required')
    page = readonly_page
    HomePage(page).verify_welcome_heading()
    dashboard = DashboardPage(page)
    dashboard.open_dashboard()
    dashboard.verify_dashboard_heading()
    main = MainOnboardingPage(page)
    main.open_from_sidebar()
    main.open_new()
    ref = main.create_client('individual', main.unique_name('individual'), role='Seller')
    individual = IndividualOnboardingPage(page)
    individual.verify_page_loaded()
    assert INDIVIDUAL_FRONT.is_file() and INDIVIDUAL_BACK.is_file()
    individual.capture_and_verify_photo()
    individual.select_document_type('Driver Licence')
    individual.upload_document_front(INDIVIDUAL_FRONT)
    individual.verify_document_front_uploaded(INDIVIDUAL_FRONT.name)
    individual.upload_document_back(INDIVIDUAL_BACK)
    individual.verify_document_back_uploaded(INDIVIDUAL_BACK.name)
    individual.click_verification_submit()
    individual.wait_for_review_extracted_information()
    individual.verify_review_extracted_information_screen()
    individual.select_first_review_dropdown_option('Gender')
    individual.select_review_occupation('Employee')
    individual.click_review_save_confirm()
    individual.verify_review_submission_successful()
    individual.click_finish_and_view_submitted_documents()
    individual.verify_navigation_after_finish()
    individual.open_screening_main()
    individual.verify_screening_results_header()
    individual.open_kyc_form()
    individual.kyc_assert_loaded()
    individual.kyc_51_verify_save_persistence()
    individual.open_risk_assessment()
    selections = {'Country / Jurisdiction Risk':'low','Politically Exposed Person (PEP) Status':'nonPep','Australian Residential Status':'residence','Transfer of Funds':'bankTransfer','Adverse Media':'noHits'}
    individual.risk_select_multiple(selections)
    assert individual.risk_total_score() == sum(individual.RISK_OPTIONS[k][v] for k,v in selections.items())
    assert individual.risk_classification() == 'Low'
    assert individual.risk_get_current_client_id() == ref
    individual.risk_complete_onboarding()
    individual.risk_verify_onboarding_completed()
    individual.profiles_open_page()
    individual.profiles_search_client(ref)
    individual.profiles_open_individual(ref)
    individual.profile_verify_verification_page(ref)
    HomePage(page).logout()
