import pytest
from urllib.parse import urlsplit, unquote_plus
pytestmark = pytest.mark.ui

def test_negative_synthetic_password_leakage(login_screen):
    s = login_screen
    password = 'SyntheticLeakCheck-928374!'
    leaked = []
    s.page.on('console', lambda m: leaked.append(True) if password in m.text else None)
    s.page.on('request', lambda r: leaked.append(True) if password in unquote_plus(r.url) else None)
    s.login('qa@example.com', password)
    s.verify_authentication_rejected()
    s.verify_login_fields_usable()
    assert not leaked, 'Synthetic password exposed in console or request URL'
    assert not s.page.evaluate('(p) => [localStorage,sessionStorage].some(s => Object.values(s).some(v => v.includes(p)))', password), 'Password exposed in browser storage'
    assert not any(password in unquote_plus(c['value']) for c in s.page.context.cookies()), 'Password exposed in cookie'
    assert password not in unquote_plus(s.page.url)

@pytest.mark.parametrize('route', ['onboarding','profiles','dashboard'])
def test_negative_protected_route_after_failed_login(login_screen, route):
    s = login_screen
    s.login('qa@example.com','Synthetic123!')
    s.verify_authentication_rejected()
    s.verify_login_fields_usable()
    url = urlsplit(s.page.url)
    s.page.goto(f'{url.scheme}://{url.netloc}/nolimit/app/{route}', wait_until='domcontentloaded')
    s.verify_still_on_login_page()
