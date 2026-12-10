"""Zest-only exact regression runner. Run from project root."""
import argparse, json, os, re, html
from pathlib import Path
from datetime import datetime
import pytest
ROOT=Path(__file__).resolve().parent
SLUG='zest-property-partners'
LOGIN='https://sentinel.northlark.com/'+SLUG+'/login'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--approved-production',action='store_true',required=True)
    p.add_argument('--restore-only',action='store_true')
    p.add_argument('--previous',required=True,type=Path)
    a=p.parse_args()
    os.chdir(ROOT)
    from config.tenant_loader import load_tenant, activate
    from config.release_execution import independent, ann_reviewed, ANN_WRITE_REQUIRED
    import reportlab
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from xml.sax.saxutils import escape
    tenant=load_tenant(SLUG)
    if (tenant['slug'],tenant['login_url'],tenant['api_origin'],tenant['route_prefix']) != (SLUG,LOGIN,'https://sentinel-be.northlark.com','/'+SLUG): p.error('Unexpected tenant target')
    activate(SLUG,tenant,production=True)
    expected=json.loads((ROOT/'zest_225_collection.json').read_text(encoding='utf-8'))
    manifest=json.loads((ROOT/'zest_225_manifest.json').read_text(encoding='utf-8'))
    rows=expected['tests']; ids=[r['nodeid'] for r in rows]
    if expected['matched']!=225 or expected['errors'] or len(set(ids))!=225 or [{k:r[k] for k in ('id','path','name','param')} for r in rows]!=manifest: p.error('Recollect exact baseline first')
    allowed={'TEST_INDIVIDUAL_CLIENT_ID':'SENTINELFD66DF1BC61054E','TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID':'SENTINELFD66DF1BC61054E','TEST_INDIVIDUAL_KYC_CLIENT_ID':'SENTINELFD66DF1BC61054E','RISK_TEST_READ_CLIENT_ID':'SENTINELFD66DF1BC61054E','ACTIVITIES_TEST_CLIENT_ID':'SENTINELFD66DF1BC61054E','TEST_INDIVIDUAL_WRITE_CLIENT_ID':'SENTINELE0CA2F3C6CBCDB9','TEST_INDIVIDUAL_KYC_WRITE_ID':'SENTINELE0CA2F3C6CBCDB9','RISK_TEST_WRITE_CLIENT_ID':'SENTINELE0CA2F3C6CBCDB9','TEST_ENTITY_CLIENT_ID':'SENTINELA57C3EDAF0A00D1','TEST_ENTITY_WRITE_CLIENT_ID':'SENTINEL1E5BBF3709CC8A5','SCREENING_PERSISTENCE_PROFILE_ID':'SENTINELE7DB1EE50CB8B30','TEST_TRANSACTION_BUYER':'sfa','TEST_TRANSACTION_SELLER':'qwersd','HAPPY_PATH_USER_EMAIL_DOMAIN':'mailinator.com','TEST_ENTITY_DELETE_FILENAME':'asic - extract L Draw 1.pdf','TEST_ENTITY_DELETE_GROUP':'Commercial Registration (ASIC Extract)'}
    for k,v in allowed.items():
        if os.getenv(k)!=v: p.error('Unexpected approved fixture: '+k)
    flags='HAPPY_PATH_ALLOW_WRITES SCREENING_ALLOW_WRITES SCREENING_DISPOSABLE_DATA_CONFIRMED SCREENING_ALLOW_ANALYZE CONFIG_ALLOW_INVITATION_E2E HEADER_ALLOW_INVITATION_WRITES HEADER_ALLOW_MAILINATOR_E2E HAPPY_PATH_ALLOW_USER_CREATION CONFIG_ALLOW_PERSISTENT_WRITES CONFIG_ALLOW_TEMPORARY_UI TRANSACTIONS_ALLOW_WRITES TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED RISK_TEST_ALLOW_CHANGES TEST_INDIVIDUAL_ALLOW_DOCUMENT_CHANGES'.split()
    os.environ.update({k:'1' for k in flags})
    os.environ.update(TEST_ENTITY_PROFILE_ID=allowed['TEST_ENTITY_CLIENT_ID'],TEST_PENDING_ENTITY_FIRST_ID='SENTINELE50DB5497A17C0F',TEST_PENDING_ENTITY_SECOND_ID='SENTINELE16F4D16B53A256',TEST_PENDING_INDIVIDUAL_FIRST_ID='SENTINEL8F1274EAD51F0C8',TEST_PENDING_INDIVIDUAL_SECOND_ID='SENTINELFE60DE2B514B7FD')
    folder=ROOT/'reports'/'release_critical'/SLUG/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); folder.mkdir(parents=True)
    previous=json.loads((a.previous/'zest_225.json').read_text(encoding='utf-8'))
    baseline=json.loads((a.previous/'configuration_baseline.json').read_text(encoding='utf-8'))
    if previous['tenant']!=SLUG or [x['nodeid'] for x in previous['tests']]!=ids: p.error('Previous report does not match exact baseline')
    results={x['nodeid']:previous['execution_results'][x['nodeid']] for x in previous['tests'] if x['status']=='PASS'}
    ids=[n for n in ids if n not in results]
    restored=False; code=2
    def config_session(action):
        from playwright.sync_api import sync_playwright, expect
        from pages.login.loginPage import LoginPage
        from pages.settings.configPage import ConfigPage
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            try:
                page=browser.new_page(); login=LoginPage(page); login.open(LOGIN); login.login(os.environ['TEST_EMAIL'],os.environ['TEST_PASSWORD']); expect(page).to_have_url(re.compile(r'https://sentinel\.northlark\.com/zest-property-partners/app/home/?$'),timeout=45000)
                c=ConfigPage(page); c.open(LOGIN); return action(c)
            finally: browser.close()
    def snapshot(c):
        return {'switches':{s:c.get_switch_state(s) for s in c.SWITCHES if s!=c.REMINDER},'invitation':c.snapshot_invitation_settings()}
    def restore(c):
        for s,v in baseline['switches'].items():
            if c.get_switch_state(s)!=v: c.set_auto_switch(s,v)
        c.restore_invitation_settings(baseline['invitation']); c.reload()
        if snapshot(c)!=baseline: raise RuntimeError('Configuration differs from baseline')
    class Plugin:
        @pytest.hookimpl(trylast=True)
        def pytest_collection_modifyitems(self,config,items):
            lookup={i.nodeid:i for i in items}
            if any(n not in lookup for n in ids): raise pytest.UsageError('Baseline changed; recollect')
            selected=[lookup[n] for n in ids]
            for i in selected:
                if i.get_closest_marker('camera') or not (independent(i) or ann_reviewed(i) or i.nodeid.startswith('tests/ui/onboarding/test_main_onboarding_page.py::TestMainOnboarding::test_positive_entity_create_and_verify_pending_record[')):
                    raise pytest.UsageError('Unreviewed or camera test: '+i.nodeid)
            config.hook.pytest_deselected(items=[i for i in items if i.nodeid not in ids]); items[:]=selected
        @pytest.hookimpl(tryfirst=True)
        def pytest_runtest_setup(self,item):
            key=(item.nodeid.split('::')[0],getattr(item,'originalname',None))
            missing=[k for k in ANN_WRITE_REQUIRED.get(key,()) if not os.getenv(k)]
            if missing: pytest.skip('Missing approved fixture: '+', '.join(missing))
        def pytest_runtest_logreport(self,report):
            results.setdefault(report.nodeid,{})[report.when]='xfail' if hasattr(report,'wasxfail') else report.outcome
    if a.restore_only:
        config_session(restore)
        print('Original configuration restored and verified.')
        return 0
    try:
        config_session(restore)
        baseline=config_session(snapshot)
        (folder/'configuration_baseline.json').write_text(json.dumps(baseline,indent=2),encoding='utf-8')
        code=int(pytest.main(sorted({r['path'] for r in rows})+['-o','addopts=','-n','0','--browser','chromium','-v','-s','-rs','--tb=short'],plugins=[Plugin()]))
    finally:
        if baseline is not None:
            try: config_session(restore); restored=True
            except Exception as e: print('CONFIG RESTORATION FAILED:',type(e).__name__)
        statuses=[]
        for r in rows:
            o=results.get(r['nodeid'],{}); status='FAIL' if 'failed' in o.values() else 'PASS' if all(o.get(k)=='passed' for k in ('setup','call','teardown')) else 'SKIPPED' if 'skipped' in o.values() else 'NOT VERIFIED'
            statuses.append({**r,'status':status})
        counts={s:sum(r['status']==s for r in statuses) for s in ('PASS','FAIL','SKIPPED','NOT VERIFIED')}; gate='GO' if code==0 and counts['PASS']==225 and restored else 'NO-GO'
        summary=f'{gate} | '+ ' | '.join(f'{k}: {v}' for k,v in counts.items())+f' | Configuration restored: {restored}'
        (folder/'zest_225.json').write_text(json.dumps({'tenant':SLUG,'pytest_exit':code,'configuration_restored':restored,'release_decision':gate,'tests':statuses,'execution_results':results},indent=2),encoding='utf-8')
        (folder/'zest_225.html').write_text('<!doctype html><meta charset="utf-8"><title>Zest regression</title><style>body{font:15px Arial;margin:32px}td,th{padding:8px;border-bottom:1px solid #ddd}th{text-align:left}</style><h1>Zest Property Partners | Critical regression</h1><p>'+html.escape(summary)+'</p><table><tr><th>ID</th><th>Test</th><th>Status</th></tr>'+''.join('<tr><td>'+html.escape(r['id'])+'</td><td>'+html.escape(r['nodeid'])+'</td><td>'+r['status']+'</td></tr>' for r in statuses)+'</table>',encoding='utf-8')
        styles=getSampleStyleSheet(); data=[['ID','Test execution','Status']]+[[r['id'],Paragraph(escape(r['name']+' ['+r['param']+']'),styles['BodyText']),r['status']] for r in statuses]; table=Table(data,colWidths=[60,350,85],repeatRows=1); table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#16365c')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef3f8')])]))
        SimpleDocTemplate(str(folder/'zest_225.pdf'),leftMargin=45,rightMargin=45).build([Paragraph('Zest Property Partners | Critical regression',styles['Title']),Paragraph(escape(summary),styles['Normal']),table]); print(summary); print('Reports:',folder)
    return 0 if gate=='GO' else 1
if __name__=='__main__': raise SystemExit(main())
