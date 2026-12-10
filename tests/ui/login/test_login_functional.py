import pytest
from playwright.sync_api import expect
pytestmark = [pytest.mark.ui, pytest.mark.functional]

@pytest.mark.parametrize('variant', ['leading','trailing','both','upper','lower','mixed'])
def test_positive_registered_email_normalization(login_screen, login_credentials, variant):
    email, password = login_credentials
    values = {'leading':' '+email,'trailing':email+' ','both':' '+email+' ', 'upper':email.upper(),'lower':email.lower(),'mixed':email.swapcase()}
    login_screen.login(values[variant], password)
    login_screen.verify_login_successful()

def test_positive_password_retention(login_screen):
    s = login_screen
    s.enter_password('Synthetic123!')
    for _ in range(2):
        s.click_password_eye()
        expect(s.password_input).to_have_value('Synthetic123!')
    s.verify_password_hidden()

def test_positive_recovery_after_required_errors(login_screen, login_credentials):
    login_screen.click_login()
    login_screen.verify_email_required()
    login_screen.verify_password_required()
    login_screen.login(*login_credentials)
    login_screen.verify_login_successful()

def test_positive_recovery_after_wrong_password(login_screen, login_credentials):
    email, password = login_credentials
    login_screen.login(email, password+'-wrong')
    login_screen.verify_authentication_rejected()
    login_screen.verify_login_fields_usable()
    login_screen.login(email,password)
    login_screen.verify_login_successful()

def test_negative_enter_with_populated_fields(login_screen, auth_endpoint):
    s = login_screen
    requests = []
    def intercept(route):
        if route.request.method == 'POST':
            requests.append(route.request.url)
            route.abort('failed')
        else:
            route.continue_()
    s.page.route(auth_endpoint, intercept)
    s.enter_email('qa@example.com')
    s.enter_password('Synthetic123!')
    s.submit_with_enter()
    # Explicit bounded observation window for an event that must not occur.
    from playwright.sync_api import TimeoutError
    try:
        s.page.wait_for_event('request', predicate=lambda r: r.url == auth_endpoint and r.method == 'POST', timeout=1500)
    except TimeoutError:
        pass
    assert not requests, 'Enter unexpectedly submitted authentication'
    s.verify_still_on_login_page()


def test_positive_recovery_after_invalid_email(login_screen, login_credentials):
    s = login_screen
    s.login("invalidemail", "Synthetic123!")
    s.verify_email_format_rejected()
    s.verify_login_fields_usable()
    s.login(*login_credentials)
    s.verify_login_successful()


def test_negative_password_toggle_does_not_submit(login_screen, auth_endpoint):
    s = login_screen
    requests = []
    def intercept(route):
        if route.request.method == "POST":
            requests.append(True)
            route.abort("failed")
        else:
            route.continue_()
    s.page.route(auth_endpoint, intercept)
    try:
        s.enter_email("qa@example.com")
        s.enter_password("Synthetic123!")
        s.click_password_eye()
        s.verify_password_visible()
        s.click_password_eye()
        s.verify_password_hidden()
        from playwright.sync_api import TimeoutError
        try:
            s.page.wait_for_event("request", predicate=lambda r: r.url == auth_endpoint and r.method == "POST", timeout=1500)
        except TimeoutError:
            pass
        assert not requests, "Password toggle submitted authentication"
        s.verify_still_on_login_page()
    finally:
        s.page.unroute(auth_endpoint, intercept)
