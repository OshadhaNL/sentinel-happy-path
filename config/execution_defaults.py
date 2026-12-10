"""One-time QA settings. Existing .env/terminal overrides take precedence."""
import os
from urllib.parse import urlsplit

# Previously used QA read-only references; verify they still exist.
ENTITY_READ_ID = 'SENTINEL474D1208E0C1FE2'
INDIVIDUAL_READ_ID = 'SENTINELE7CE963CAACEA23'
# Fill only with confirmed disposable records, never production clients.
ENTITY_WRITE_ID = ''
# REQUIRED for risk persistence: enter an approved disposable individual ID.
# Do not use INDIVIDUAL_READ_ID. Existing write gates remain intact.
INDIVIDUAL_WRITE_ID = 'SENTINELE22D741738B560D'
CONNECTED_PARTY_ID = ''
# Approved for synthetic QA users only; Mailinator inboxes are public.
USER_EMAIL_DOMAIN = "mailinator.com"
SCREENING_NAME = 'Automation QA Synthetic Test'
# Enable only after approving the relevant data/service.
ALLOW_QA_WRITES = True
ALLOW_SCREENING = True
ALLOW_TEST_PAYMENT = True
ALLOW_CAMERA = True

# Optional scenario-specific settings; fill once if needed.
OPTIONAL = {
    'TEST_REUSE_CLIENT_ID': '',
    'TEST_LOGIN_RATE_LIMIT': '0',
    'TEST_ENTITY_ALLOW_DELETE': '0',
    'TEST_ENTITY_ALLOW_DELETE_CANCEL': '0',
    'TEST_ENTITY_DELETE_FILENAME': '',
    'TEST_ENTITY_DELETE_GROUP': '',
    'TEST_RATE_LIMIT_EMAIL': '',
    'SCREENING_PERSISTENCE_NAME': '',
    'SCREENING_PERSISTENCE_PROFILE_ID': '',
    'EXISTING_ENTITY_NAME': '',
    'EXISTING_INDIVIDUAL_DOCUMENT': '',
    'EXISTING_ENTITY_DOCUMENT': '',
    'DASHBOARD_DOCUMENTS_API_PATTERN': '',
    'DASHBOARD_DOCUMENTS_EMPTY_JSON': '',
    'DASHBOARD_DOCUMENTS_EMPTY_TEXT': '',
    'DASHBOARD_DOCUMENTS_ERROR_TEXT': '',
}

# The tenant runner has already loaded explicit data before importing this module.
from config.tenant_loader import active, tenant_data
if active():
    ENTITY_READ_ID = tenant_data('TEST_ENTITY_CLIENT_ID', '')
    INDIVIDUAL_READ_ID = tenant_data('TEST_INDIVIDUAL_CLIENT_ID', '')
    ENTITY_WRITE_ID = tenant_data('TEST_ENTITY_WRITE_CLIENT_ID', '')
    INDIVIDUAL_WRITE_ID = tenant_data('TEST_INDIVIDUAL_WRITE_CLIENT_ID', '')
    CONNECTED_PARTY_ID = tenant_data('TEST_CONNECTED_PARTY_CLIENT_ID', '')
    USER_EMAIL_DOMAIN = tenant_data('HAPPY_PATH_USER_EMAIL_DOMAIN', '')
    SCREENING_NAME = tenant_data('SCREENING_TEST_NAME', '')
    ALLOW_QA_WRITES = tenant_data('HAPPY_PATH_ALLOW_WRITES', '') == '1'
    ALLOW_SCREENING = tenant_data('SCREENING_ALLOW_ANALYZE', '') == '1'
    ALLOW_TEST_PAYMENT = tenant_data('HAPPY_PATH_ALLOW_TEST_PAYMENT', '') == '1'
    ALLOW_CAMERA = tenant_data('HAPPY_PATH_ALLOW_CAMERA', '') == '1'

def apply_defaults(base_url):
    if active():
        return
    url = urlsplit(base_url)
    if (url.scheme, url.netloc, url.path.rstrip('/')) != ('https', 'sentinel-austrac-qa.northlark.com', '/nolimit/login'):
        return
    values = dict(OPTIONAL)
    values.update({
        'TEST_ENTITY_CLIENT_ID': ENTITY_READ_ID,
        'TEST_INDIVIDUAL_CLIENT_ID': INDIVIDUAL_READ_ID,
        'TEST_ENTITY_WRITE_CLIENT_ID': ENTITY_WRITE_ID,
        'TEST_INDIVIDUAL_WRITE_CLIENT_ID': INDIVIDUAL_WRITE_ID,
        'ACTIVITIES_WRITE_CLIENT_ID': INDIVIDUAL_WRITE_ID,
        'RISK_TEST_WRITE_CLIENT_ID': INDIVIDUAL_WRITE_ID,
        'HAPPY_PATH_USER_EMAIL_DOMAIN': USER_EMAIL_DOMAIN,
        'SCREENING_TEST_NAME': SCREENING_NAME,
        'TEST_ENTITY_ENABLE_DOWNLOAD': '1',
    })
    for key in ('HAPPY_PATH_ALLOW_WRITES','TRANSACTIONS_ALLOW_WRITES','TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED'):
        values[key] = str(int(ALLOW_QA_WRITES))
    for key in ('SCREENING_ALLOW_ANALYZE','SCREENING_ALLOW_WRITES','SCREENING_DISPOSABLE_DATA_CONFIRMED'):
        values[key] = str(int(ALLOW_SCREENING and ALLOW_QA_WRITES))
    values['HAPPY_PATH_ALLOW_TEST_PAYMENT'] = str(int(ALLOW_TEST_PAYMENT))
    values['HAPPY_PATH_ALLOW_CAMERA'] = str(int(ALLOW_CAMERA))
    values['HAPPY_PATH_ALLOW_USER_CREATION'] = str(int(ALLOW_QA_WRITES and bool(USER_EMAIL_DOMAIN)))
    for key in ('TEST_ENTITY_ALLOW_WRITES','TEST_ENTITY_ALLOW_RISK_CHANGES','TEST_ENTITY_ALLOW_SUBMIT'):
        values[key] = str(int(ALLOW_QA_WRITES and bool(ENTITY_WRITE_ID) and ENTITY_WRITE_ID != ENTITY_READ_ID))
    for key in ('TEST_INDIVIDUAL_ALLOW_DOCUMENT_CHANGES','ACTIVITIES_ALLOW_WRITES','ACTIVITIES_AUTO_SEED','RISK_TEST_ALLOW_CHANGES'):
        values[key] = str(int(ALLOW_QA_WRITES and bool(INDIVIDUAL_WRITE_ID) and INDIVIDUAL_WRITE_ID != INDIVIDUAL_READ_ID))
    for key, value in values.items():
        if value != '':
            os.environ.setdefault(key, value)
