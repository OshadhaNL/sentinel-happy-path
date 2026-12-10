import re
import pytest
from playwright.sync_api import expect
pytestmark = pytest.mark.ui

def test_positive_email_accessible_label(login_screen):
    expect(login_screen.email_input).to_have_accessible_name(re.compile('Email Address'))

def test_positive_password_accessible_label(login_screen):
    expect(login_screen.password_input).to_have_accessible_name(re.compile('Password'))

def test_positive_keyboard_navigation(login_screen):
    s = login_screen
    s.email_input.focus()
    s.page.keyboard.press('Tab')
    expect(s.password_input).to_be_focused()
    s.page.keyboard.press('Shift+Tab')
    expect(s.email_input).to_be_focused()

def test_positive_logo_loaded(login_screen):
    expect(login_screen.logo).to_be_visible()
    assert login_screen.logo.evaluate('(img) => img.complete && img.naturalWidth > 0')


def test_positive_password_toggle_accessible_name(login_screen):
    expect(login_screen.password_visibility_button).to_have_accessible_name(re.compile(r"(?:show|hide|toggle).*password", re.I))

@pytest.mark.parametrize("field", ["email", "password"])
def test_positive_input_editable_and_retains_value(login_screen, field):
    control = login_screen.email_input if field == "email" else login_screen.password_input
    value = "qa@example.com" if field == "email" else "Synthetic123!"
    expect(control).to_be_editable()
    control.fill(value)
    expect(control).to_have_value(value)
    control.clear()
    expect(control).to_have_value("")
