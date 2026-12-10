from config.tenant_loader import tenant_text, tenant_data
from urllib.parse import urlsplit
import os
import pytest
from pages.login.loginPage import LoginPage

@pytest.fixture
def login_screen(page, base_url):
    screen = LoginPage(page)
    screen.open(base_url)
    return screen

@pytest.fixture
def login_credentials():
    email, password = os.getenv('TEST_EMAIL'), os.getenv('TEST_PASSWORD')
    assert email and password, 'Set TEST_EMAIL and TEST_PASSWORD'
    return email, password

@pytest.fixture
def auth_endpoint():
    endpoint = os.getenv('TEST_LOGIN_API_URL', '').strip()
    if not endpoint:
        pytest.skip('Set TEST_LOGIN_API_URL to the observed authentication request URL')
    parsed = urlsplit(endpoint)
    assert (parsed.scheme == "https" and parsed.netloc == tenant_text("sentinel-austrac-qa-be.northlark.com")
            and parsed.path == "/api/v1/auth/login" and not parsed.query and not parsed.fragment), (
        "TEST_LOGIN_API_URL must be the plain approved QA authentication URL"
    )
    return endpoint
