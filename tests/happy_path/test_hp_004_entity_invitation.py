import os
import pytest
from tests.ui.header.test_invitation_e2e import prepare_entity_payment, verify_successful_submission
from pages.homePage import HomePage
pytestmark = [pytest.mark.ui, pytest.mark.happy_path]

def test_hp_004_entity_invitation(invitation_write, external_pages):
    if os.getenv('HAPPY_PATH_ALLOW_TEST_PAYMENT') != '1':
        pytest.skip('Enable Stripe test payment explicitly')
    payment, name, reference = prepare_entity_payment(invitation_write, external_pages)
    verify_successful_submission(payment, invitation_write, name, reference)
    HomePage(invitation_write.page).logout()
