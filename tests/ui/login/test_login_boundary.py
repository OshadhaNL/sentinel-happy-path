import pytest
pytestmark = [pytest.mark.ui, pytest.mark.boundary]

@pytest.mark.parametrize(
    "password",
    ["a", "ab", "abc", "abcd", "abcde"],
    ids=["1-char", "2-chars", "3-chars", "4-chars", "5-chars"]
)
def test_negative_password_below_minimum(login_screen, password):
    login_screen.login("qa@example.com", password)
    login_screen.verify_password_length_alert()
    login_screen.verify_login_fields_usable()
    login_screen.verify_still_on_login_page()

@pytest.mark.parametrize(
    "password",
    ["abcdef", "abcdefg"],
    ids=["6-chars", "7-chars"]
)
def test_positive_password_minimum_boundary(login_screen, password):
    login_screen.login("qa@example.com", password)
    login_screen.verify_authentication_rejected()
    login_screen.verify_no_password_length_alert()
    login_screen.verify_login_fields_usable()

@pytest.mark.parametrize('password', ['      ','x'*1024,'Unicode-é-123!'])
def test_negative_unregistered_password_variants(login_screen, password):
    login_screen.login('qa@example.com', password)
    login_screen.verify_rejected_and_ready()
