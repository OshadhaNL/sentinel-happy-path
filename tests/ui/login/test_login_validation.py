import pytest
from playwright.sync_api import expect
pytestmark = pytest.mark.ui

def test_positive_initial_validation_clear(login_screen):
    login_screen.verify_no_inline_errors()

@pytest.mark.parametrize('field', ['email', 'password'])
def test_positive_required_error_clears(login_screen, field):
    s = login_screen
    s.click_login()
    if field == 'email':
        s.verify_email_required()
        s.enter_email('qa@example.com')
        s.email_input.blur()
        expect(s.email_required_message).not_to_be_visible()
    else:
        s.verify_password_required()
        s.enter_password('Synthetic123!')
        s.password_input.blur()
        expect(s.password_required_message).not_to_be_visible()

def test_positive_invalid_email_error_clears(login_screen):
    s = login_screen
    s.enter_email('invalidemail')
    s.email_input.blur()
    s.verify_invalid_email_inline_message()
    s.enter_email('qa@example.com')
    s.email_input.blur()
    expect(s.email_required_message).not_to_be_visible()

@pytest.mark.parametrize('email', ['qa123@example.com','qa+tag@example.com','qa@sub.example.com','QA@EXAMPLE.COM'])
def test_positive_email_format(login_screen, email):
    login_screen.enter_email(email)
    login_screen.email_input.blur()
    expect(login_screen.email_required_message).not_to_be_visible()

def test_negative_whitespace_only_email(login_screen):
    login_screen.login('   ', 'Synthetic123!')
    login_screen.verify_rejected_and_ready()


@pytest.mark.parametrize("field", ["email", "password"])
def test_negative_required_error_returns_after_clear(login_screen, field):
    s = login_screen
    s.login("qa@example.com", "") if field == "password" else s.login("", "Synthetic123!")
    verify = s.verify_password_required if field == "password" else s.verify_email_required
    control = s.password_input if field == "password" else s.email_input
    verify()
    control.fill("Synthetic123!" if field == "password" else "qa@example.com")
    control.blur()
    expect(s.password_required_message if field == "password" else s.email_required_message).not_to_be_visible()
    control.fill("")
    s.click_login()
    verify()
