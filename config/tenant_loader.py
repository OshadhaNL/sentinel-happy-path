"""Tenant configuration for the existing critical suite. No source copying."""
import json, os, re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PREFIXES = ('TEST_', 'HEADER_', 'CONFIG_', 'HAPPY_PATH_', 'SCREENING_', 'TRANSACTIONS_', 'ACTIVITIES_', 'RISK_TEST_', 'FORMS_', 'EXISTING_', 'DASHBOARD_', 'ACTIVITY_LOG_', 'SENTINEL_')
PROTECTED = {'TEST_EMAIL','TEST_PASSWORD','SENTINEL_ACTIVE_CRITICAL_TENANT','SENTINEL_NO_REAL_CAMERA','SENTINEL_CRITICAL_ORIGIN','SENTINEL_CRITICAL_API','SENTINEL_CRITICAL_SLUG','SENTINEL_CRITICAL_ROUTE_PREFIX'}
# Only explicitly reviewed flags are allowed; defaults stay disabled.
WRITE_FLAGS = {
 'HAPPY_PATH_ALLOW_WRITES','TRANSACTIONS_ALLOW_WRITES','TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED',
 'SCREENING_ALLOW_ANALYZE','SCREENING_ALLOW_WRITES','SCREENING_DISPOSABLE_DATA_CONFIRMED',
 'TEST_ENTITY_ALLOW_WRITES','TEST_ENTITY_ALLOW_RISK_CHANGES','TEST_ENTITY_ALLOW_SUBMIT',
 'TEST_INDIVIDUAL_ALLOW_DOCUMENT_CHANGES','ACTIVITIES_ALLOW_WRITES','RISK_TEST_ALLOW_CHANGES',
 'CONFIG_ALLOW_PERSISTENT_WRITES','CONFIG_ALLOW_TEMPORARY_UI','HAPPY_PATH_ALLOW_USER_CREATION',
 'HEADER_ALLOW_INVITATION_WRITES','HEADER_ALLOW_MAILINATOR_E2E','HAPPY_PATH_ALLOW_TEST_PAYMENT','HEADER_ALLOW_TEST_PAYMENT','CONFIG_ALLOW_INVITATION_E2E',
 'FORMS_ALLOW_WRITES','FORMS_ALLOW_DRAFT_SAVE','TEST_ENTITY_ALLOW_DELETE_CANCEL',
}
EMAIL_FLAGS={'HEADER_ALLOW_INVITATION_WRITES','HEADER_ALLOW_MAILINATOR_E2E','HAPPY_PATH_ALLOW_USER_CREATION','CONFIG_ALLOW_INVITATION_E2E'}
PAYMENT_FLAGS={'HAPPY_PATH_ALLOW_TEST_PAYMENT','HEADER_ALLOW_TEST_PAYMENT'}

def active(): return bool(os.getenv('SENTINEL_ACTIVE_CRITICAL_TENANT'))
def tenant_data(key, original):
    if not active(): return original
    # A unique impossible value preserves distinct parameters at collection; the
    # runner blocks relevant tests until the corresponding data is present.
    return os.getenv(key) or ('UNCONFIGURED_'+key if original else '')
def tenant_text(value):
    if not active(): return value
    slug=os.environ['SENTINEL_CRITICAL_SLUG']; host=urlsplit(os.environ['SENTINEL_CRITICAL_ORIGIN']).netloc; api=urlsplit(os.environ['SENTINEL_CRITICAL_API']).netloc
    login_path=urlsplit(os.environ['BASE_URL']).path or '/'
    route_prefix=os.environ['SENTINEL_CRITICAL_ROUTE_PREFIX']
    # Login assertions use the exact configured path; other routes use the independent prefix.
    login_replacement=re.escape(login_path) if any(c in value for c in ('$', '.*', '(?:', '/?')) else login_path
    mapping={'/nolimit/login':login_replacement,r'sentinel-austrac-qa\.northlark\.com': re.escape(host), 'sentinel-austrac-qa-be.northlark.com':api,'sentinel-austrac-qa.northlark.com':host,'/nolimit/':route_prefix+'/'}
    return re.sub('|'.join(map(re.escape,mapping)),lambda m:mapping[m.group()],value)
def check_login_target(url):
    if active():
        actual=urlsplit(url); expected=urlsplit(os.environ['BASE_URL'])
        assert (actual.scheme,actual.netloc,actual.path.rstrip('/'))==(expected.scheme,expected.netloc,expected.path.rstrip('/')), 'Refusing credentials on unexpected login origin/tenant'

def load_tenant(key):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',key): raise ValueError('Invalid tenant config name')
    d=json.loads((ROOT/'config'/'tenants'/f'{key}.json').read_text(encoding='utf-8-sig'))
    slug=d['slug']; api=d['api_origin']
    supplied=d.get('login_url') or d.get('origin','')
    parsed=urlsplit(supplied)
    if not d.get('login_url') and parsed.path in ('','/'):
        supplied=supplied.rstrip('/')+'/'+slug+'/login'
    parsed=urlsplit(supplied)
    if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.fragment or parsed.query:
        raise ValueError('login_url must be a complete HTTPS URL without credentials, query or fragment')
    origin=f'{parsed.scheme}://{parsed.netloc}'
    d['origin']=origin; d['login_url']=supplied
    prefix=d.get('route_prefix')
    if prefix is None:
        prefix=parsed.path[:-6] if parsed.path.endswith('/login') else '/'+slug
    if not isinstance(prefix,str) or not re.fullmatch(r'(?:/[A-Za-z0-9_-]+)*',prefix):
        raise ValueError('route_prefix must be empty or a path such as /tenant or /v2/tenant, without trailing slash')
    d['route_prefix']=prefix
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',slug): raise ValueError('Invalid tenant slug')
    for u in (origin,api):
        p=urlsplit(u)
        if p.scheme!='https' or not p.hostname or p.username or p.password or p.path or p.query or p.fragment: raise ValueError('Use bare HTTPS origins without trailing slash')
    if not re.fullmatch(r'[A-Z][A-Z0-9_]*',d['credential_prefix']): raise ValueError('Invalid credential_prefix')
    data=d.get('data',{})
    for k,v in data.items():
        if not k.startswith(PREFIXES) or k in PROTECTED or not isinstance(v,str) or any(x in k for x in ('PASSWORD','SECRET','TOKEN')) or not re.fullmatch(r'[A-Z0-9_]+',k): raise ValueError('Invalid data key: '+k)
        if k in WRITE_FLAGS or '_ALLOW_' in k or k.endswith('_CONFIRMED') or k in {'TEST_REUSE_USE_EXISTING','TEST_REUSE_VERIFIED','ACTIVITIES_AUTO_SEED'}: raise ValueError('Execution switches belong to runner, not data: '+k)
    features=d.get('features',{})
    if not isinstance(features,dict) or any(v is not None and type(v) is not bool for v in features.values()): raise ValueError('Feature states must be true, false or null')
    for k,v in data.items():
        if v and (k.endswith('_CLIENT_ID') or k.endswith('_FIRST_ID') or k.endswith('_SECOND_ID') or k=='TEST_INDIVIDUAL_KYC_WRITE_ID') and not re.fullmatch(r'SENTINEL[A-Za-z0-9]+',v): raise ValueError('Invalid Sentinel client reference: '+k)
    if data.get('TEST_LOGIN_API_URL') and data['TEST_LOGIN_API_URL'] != api+'/api/v1/auth/login': raise ValueError('TEST_LOGIN_API_URL must use configured API origin and auth path')
    flags=d.get('enable_flags',[])
    if not isinstance(flags,list) or set(flags)-WRITE_FLAGS: raise ValueError('Unknown enable_flags')
    return d

def activate(key,d,collect=False,allow_writes=False,camera=False, production=False):
    from dotenv import dotenv_values
    local=dotenv_values(ROOT/'.env'); prefix=d['credential_prefix']; email=os.getenv(prefix+'_TEST_EMAIL') or local.get(prefix+'_TEST_EMAIL'); password=os.getenv(prefix+'_TEST_PASSWORD') or local.get(prefix+'_TEST_PASSWORD')
    if not collect and not (email and password): raise ValueError('Set '+prefix+'_TEST_EMAIL and '+prefix+'_TEST_PASSWORD in .env')
    if not collect and (urlsplit(d['origin']).hostname.endswith('.invalid') or urlsplit(d['api_origin']).hostname.endswith('.invalid')): raise ValueError('Replace example origins with approved QA origins')
    if not collect and not production and d.get('approved_qa') is not True: raise ValueError('Confirm this is an approved QA/staging tenant, not production')
    if allow_writes and not collect and d.get('isolated_disposable_qa') is not True: raise ValueError('Writes require an isolated tenant containing only approved disposable data; legacy tests may select the first record')
    if allow_writes and not collect and d.get('reviewed_critical_data_and_rules') is not True: raise ValueError('Review critical test data, configuration and risk rules first')
    if production and (allow_writes or camera or d.get('enable_flags') or d.get('approved_qa') is True): raise ValueError('Production requires disabled QA approvals, write flags and camera')
    flags=set(d.get('enable_flags',[])) if allow_writes else set()
    if flags&EMAIL_FLAGS and d.get('approved_synthetic_email') is not True: raise ValueError('Email approval required. Legacy invitation tests use public Mailinator; use synthetic data only')
    if flags&PAYMENT_FLAGS and d.get('approved_sandbox_payment') is not True: raise ValueError('Sandbox payment approval required')
    if camera and not collect and d.get('approved_camera_fixtures') is not True: raise ValueError('Approve synthetic identity fixtures before camera execution')
    # No generic NoLimit variables inherited from the shell or .env.
    for k in list(os.environ):
        if k.startswith(PREFIXES) or k in {'BASE_URL','ENVIRONMENT','PYTEST_ADDOPTS'}: os.environ.pop(k,None)
    data={k:v for k,v in d.get('data',{}).items() if v.strip()}
    os.environ.update(data)
    for k in WRITE_FLAGS:os.environ[k]='1' if k in flags else '0'
    os.environ.update({'SENTINEL_ACTIVE_CRITICAL_TENANT':key,'SENTINEL_CRITICAL_SLUG':d['slug'],'SENTINEL_CRITICAL_ORIGIN':d['origin'],'SENTINEL_CRITICAL_API':d['api_origin'],'SENTINEL_CRITICAL_ROUTE_PREFIX':d['route_prefix'],'BASE_URL':d['login_url'],'ENVIRONMENT':'production' if production else 'staging','TEST_EMAIL':email or '', 'TEST_PASSWORD':password or '', 'SENTINEL_NO_REAL_CAMERA':'0' if camera else '1','HAPPY_PATH_ALLOW_CAMERA':'1' if camera and allow_writes else '0','HEADER_ALLOW_CAMERA':'1' if camera and allow_writes else '0','TEST_REUSE_USE_EXISTING':'0','TEST_REUSE_VERIFIED':'0'})
    # Prevent read/write fixture overlap (KYC formerly shared a literal ID with documents).
    reads={data.get(k,'').casefold() for k in ('TEST_INDIVIDUAL_CLIENT_ID','TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID','TEST_INDIVIDUAL_KYC_CLIENT_ID','RISK_TEST_READ_CLIENT_ID','TEST_ENTITY_CLIENT_ID','TEST_ENTITY_PROFILE_ID','ACTIVITIES_TEST_CLIENT_ID','TEST_PENDING_ENTITY_FIRST_ID','TEST_PENDING_ENTITY_SECOND_ID','TEST_PENDING_INDIVIDUAL_FIRST_ID','TEST_PENDING_INDIVIDUAL_SECOND_ID')}-{''}
    writes={data.get(k,'').casefold() for k in ('TEST_INDIVIDUAL_WRITE_CLIENT_ID','TEST_INDIVIDUAL_KYC_WRITE_ID','RISK_TEST_WRITE_CLIENT_ID','TEST_ENTITY_WRITE_CLIENT_ID','ACTIVITIES_WRITE_CLIENT_ID')}-{''}
    if reads&writes: raise ValueError('Read-only and disposable write references must not overlap')
    for group in ('INDIVIDUAL','ENTITY'):
        a=data.get(f'TEST_PENDING_{group}_FIRST_ID'); b=data.get(f'TEST_PENDING_{group}_SECOND_ID')
        if a and b and a.casefold()==b.casefold(): raise ValueError('Pending fixture IDs must be distinct: '+group)
    if data.get('TEST_TRANSACTION_BUYER') and data.get('TEST_TRANSACTION_BUYER','').casefold()==data.get('TEST_TRANSACTION_SELLER','').casefold(): raise ValueError('Buyer and seller must differ')
