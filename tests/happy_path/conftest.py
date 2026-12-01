"""Serial, explicitly authorized QA business journeys."""
import os
from urllib.parse import urlsplit
import pytest
from tests.ui.header.conftest import (
    readonly_page, review_origin, invitation, invitation_write, external_pages,
)
from tests.ui.settings.test_config_page import config, config_write, invitation_config

@pytest.fixture(autouse=True)
def happy_path_guard(request, base_url):
    url = urlsplit(base_url)
    assert (url.scheme, url.netloc) == ('https', 'sentinel-austrac-qa.northlark.com'), 'Happy paths are QA-only'
    if request.config.getoption('numprocesses', default=0) not in (0, None) or hasattr(request.config, 'workerinput'):
        pytest.fail('Happy paths require serial execution: -n 0')
    if os.getenv('HAPPY_PATH_ALLOW_WRITES') != '1':
        pytest.skip('Set HAPPY_PATH_ALLOW_WRITES=1 after confirming disposable QA data')
