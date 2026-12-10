import pytest
from playwright.sync_api import expect
pytestmark = pytest.mark.ui

@pytest.mark.parametrize("failure", ["network", 500, 503, 429])
def test_negative_authentication_failure_recovers(
    login_screen, auth_endpoint, failure
):
    s = login_screen
    hits = []

    def intercept(route):
        if route.request.method != "POST":
            route.continue_()
            return

        hits.append(failure)

        print(f"Authentication request intercepted: {failure}")

        if failure == "network":
            route.abort("failed")
        else:
            route.fulfill(
                status=failure,
                json={
                    "message": "Simulated QA authentication error"
                }
            )

    s.page.route(auth_endpoint, intercept)

    try:
        if failure == "network":
            with s.page.expect_event(
                "requestfailed",
                predicate=lambda request: (
                    request.url == auth_endpoint
                    and request.method == "POST"
                ),
                timeout=15000
            ):
                s.login("qa@example.com", "Synthetic123!")
        else:
            with s.page.expect_response(
                lambda response: (
                    response.url == auth_endpoint
                    and response.request.method == "POST"
                ),
                timeout=15000
            ) as response_info:
                s.login("qa@example.com", "Synthetic123!")

            response = response_info.value

            assert response.status == failure

            print(f"Confirmed HTTP response: {response.status}")

        assert len(hits) == 1, (
            f"Expected one intercepted request, got {len(hits)}"
        )

        s.verify_authentication_rejected()
        s.verify_login_fields_usable()

    finally:
        s.page.unroute(auth_endpoint, intercept)

def test_positive_loading_button_disabled(login_screen, auth_endpoint):
    s = login_screen
    hits = []
    def intercept(route):
        if route.request.method != 'POST':
            route.continue_()
            return
        hits.append(True)
        try:
            expect(s.page.get_by_role('button', name='Logging in...', exact=True)).to_be_disabled(timeout=3000)
        finally:
            route.fulfill(status=401, json={'message':'Simulated invalid credentials'})
    s.page.route(auth_endpoint, intercept)
    try:
        s.login('qa@example.com','Synthetic123!')
        s.verify_authentication_rejected()
        s.verify_login_fields_usable()
        assert len(hits) == 1
    finally:
        s.page.unroute(auth_endpoint, intercept)


def test_negative_duplicate_submission(login_screen, auth_endpoint):
    s = login_screen
    hits = []
    def intercept(route):
        if route.request.method != "POST":
            route.continue_()
            return
        hits.append(True)
        try:
            expect(s.page.get_by_role("button", name="Logging in...", exact=True)).to_be_disabled(timeout=5000)
        finally:
            route.fulfill(status=500, json={"message": "Simulated QA error"})
    s.page.route(auth_endpoint, intercept)
    try:
        s.enter_email("qa@example.com")
        s.enter_password("Synthetic123!")
        with s.page.expect_response(lambda r: r.url == auth_endpoint and r.request.method == "POST") as result:
            s.login_button.dblclick()
        assert result.value.status == 500
        s.verify_authentication_rejected()
        s.verify_login_fields_usable()
        assert len(hits) == 1, "Duplicate authentication request"
    finally:
        s.page.unroute(auth_endpoint, intercept)


def test_negative_gateway_timeout_response(login_screen, auth_endpoint):
    s = login_screen
    hits = []
    def intercept(route):
        if route.request.method != "POST":
            route.continue_()
            return
        hits.append(True)
        route.fulfill(status=504, json={"message": "Simulated gateway timeout"})
    s.page.route(auth_endpoint, intercept)
    try:
        with s.page.expect_response(lambda r: r.url == auth_endpoint and r.request.method == "POST") as result:
            s.login("qa@example.com", "Synthetic123!")
        assert result.value.status == 504 and len(hits) == 1
        s.verify_authentication_rejected()
        s.verify_login_fields_usable()
    finally:
        s.page.unroute(auth_endpoint, intercept)
