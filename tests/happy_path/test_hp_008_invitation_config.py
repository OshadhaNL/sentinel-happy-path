import pytest
from tests.ui.settings.test_config_invitation_e2e import TestConfigInvitationE2E as ConfigWorkflow
pytestmark = [pytest.mark.ui, pytest.mark.happy_path]

def test_hp_008_invitation_reminders_and_expiry(invitation_config, browser):
    # Reuse the exact passing V6 workflow and restoration fixture.
    ConfigWorkflow().test_positive_invitation_reminders_and_expiry(invitation_config, browser)
