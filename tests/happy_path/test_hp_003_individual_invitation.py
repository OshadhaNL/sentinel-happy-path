import os
import pytest
from tests.ui.header.test_invitation_e2e import prepare_individual_camera_payment, verify_successful_submission
from pages.homePage import HomePage
pytestmark = [pytest.mark.ui, pytest.mark.happy_path, pytest.mark.camera]

def test_hp_003_individual_invitation_camera(invitation_write, external_pages):
    if os.getenv('HAPPY_PATH_ALLOW_CAMERA') != '1' or os.getenv('HAPPY_PATH_ALLOW_TEST_PAYMENT') != '1':
        pytest.skip('Enable approved camera and Stripe test payment explicitly')
    payment, name, reference = prepare_individual_camera_payment(invitation_write, external_pages)
    verify_successful_submission(payment, invitation_write, name, reference)
    HomePage(invitation_write.page).logout()
