"""Run critical release coverage without modifying existing test files."""
import argparse
import os
import json
from pathlib import Path
from datetime import datetime
import pytest
from config.release_execution import independent, shard

ROOT = Path(__file__).resolve().parent
ROWS = json.loads((ROOT / 'release_critical_catalogue.json').read_text(encoding='utf-8'))

def camera_risk(item):
    return item.get_closest_marker('camera') is not None

def matches(item, row):
    path = item.nodeid.split('::')[0].replace('\\', '/')
    name = getattr(item, 'originalname', None) or item.name.split('[')[0]
    if [path, name] not in row['selectors']:
        return False
    if 'parameter' in row:
        return getattr(getattr(item, 'callspec', None), 'params', {}).get('form_type') == row['parameter']
    return True

class ReleasePlugin:
    def __init__(self, no_camera=False, camera_only=False, tenant=None, writes=False, collect=False, retry=None, production=False, phase=None, worker_index=0, workers=1):
        self.production=production
        self.prerelease = bool(tenant and tenant.get("_prerelease"))
        self.phase=phase
        self.worker_index=worker_index
        self.workers=workers
        self.scope_excluded=set()
        self.tenant = tenant
        self.retry = retry
        self.reasons = {}
        self.writes = writes
        self.collect = collect
        self.no_camera = no_camera
        self.camera_only = camera_only
        self.excluded = set()
        self.selected = {r['id']: [] for r in ROWS}
        self.results = {}
        self.missing = []

    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, config, items):
        keep, drop = [], []
        for item in items:
            hits = [r for r in ROWS if matches(item, r)]
            if hits and ((self.no_camera and camera_risk(item)) or (self.camera_only and not camera_risk(item))):
                self.excluded.add(item.nodeid)
                for r in hits:
                    self.selected[r['id']].append(item.nodeid)
                drop.append(item)
            elif hits:
                keep.append(item)
                for r in hits:
                    self.selected[r['id']].append(item.nodeid)
            else:
                drop.append(item)
        def phase(item):
            name = getattr(item, 'originalname', None) or item.name.split('[')[0]
            if '/login/' in item.nodeid.replace('\\','/'): return 0
            if name == 'test_positive_entity_create_and_verify_pending_record': return 1
            if name.startswith(('test_hp_001_', 'test_hp_002_', 'test_hp_003_', 'test_hp_004_', 'test_hp_005_', 'test_hp_006_', 'test_hp_007_', 'test_hp_009_')) : return 2
            return 3
        keep.sort(key=phase)
        all_critical=list(keep)
        if self.production and not self.prerelease:
            def permitted(i):
                return independent(i) or (self.prerelease and i.nodeid.split("::")[0].replace("\\", "/") == "tests/ui/onboarding/test_main_onboarding_page.py" and getattr(i,"originalname",None) == "test_positive_entity_create_and_verify_pending_record")
            self.scope_excluded.update(i.nodeid for i in keep if not permitted(i))
            drop.extend(i for i in keep if not permitted(i))
            keep=[i for i in keep if permitted(i)]
        if self.phase:
            def parallel_ok(i):
                return independent(i) and (self.production or '/login/' not in i.nodeid.replace('\\','/'))
            selected=[i for i in keep if (not parallel_ok(i) if self.phase=='serial' else parallel_ok(i) and shard(i.nodeid,self.workers)==self.worker_index)]
            drop.extend(i for i in keep if i not in selected)
            keep=selected
        if self.retry is not None:
            drop.extend(i for i in keep if i.nodeid not in self.retry)
            keep = [i for i in keep if i.nodeid in self.retry]
        items[:] = keep
        config.hook.pytest_deselected(items=drop)
        for r in ROWS:
            for path, name in r['selectors']:
                if not any(matches(i, r) and i.nodeid.split('::')[0] == path and (getattr(i,'originalname',None) or i.name.split('[')[0]) == name for i in all_critical + [i for i in drop if i.nodeid in self.excluded]):
                    self.missing.append(f"{r['id']}: {path}::{name}")
        print(f'Critical executions selected: {len(keep)}; camera exclusions: {len(self.excluded)}; production scope exclusions: {len(self.scope_excluded)}; total catalogue executions: {len({n for ids in self.selected.values() for n in ids})}')
        if self.missing and self.retry is None:
            raise pytest.UsageError('Missing critical selectors:\n' + '\n'.join(self.missing))

    @pytest.hookimpl(tryfirst=True)
    def pytest_runtest_setup(self, item):
        if self.prerelease:
            path=item.nodeid.split('::')[0].replace('\\','/')
            name=getattr(item,'originalname',None) or item.name.split('[')[0]
            creation=path=='tests/ui/onboarding/test_main_onboarding_page.py' and name=='test_positive_entity_create_and_verify_pending_record'
            from config.release_execution import ann_reviewed, ANN_WRITE_REQUIRED
            if (path == "tests/ui/header/test_invitation_e2e.py" and ("Payment" in item.nodeid.split("::")[1])) or name in {"test_hp_003_individual_invitation_camera", "test_hp_004_entity_invitation"} or item.get_closest_marker("camera"):
                pytest.skip("Ann: payment or camera-dependent execution excluded")
            missing = [k for k in ANN_WRITE_REQUIRED.get((path,name), ()) if not os.getenv(k)]
            if missing:
                pytest.skip("Ann: verified synthetic prerequisites missing: " + ", ".join(missing))
            if not independent(item) and not creation and not ann_reviewed(item):
                reason='BLOCKED: Ann scenario requires remaining source review or dedicated fixture; payment and camera operations disabled'
                self.reasons[item.nodeid]=reason
                pytest.skip(reason)
        if self.tenant is not None:
            from config.critical_policy import blockers
            reasons = [] if self.prerelease and ann_reviewed(item) else blockers(item, self.tenant, self.writes or (self.prerelease and getattr(item,"originalname",None)=="test_positive_entity_create_and_verify_pending_record" and item.nodeid.startswith("tests/ui/onboarding/test_main_onboarding_page.py::")))
            if reasons:
                pytest.skip("; ".join(reasons))

    def pytest_runtest_logreport(self, report):
        if report.skipped:
            self.reasons.setdefault(report.nodeid, 'Blocked or skipped; inspect authorized local execution' if self.production else str(report.longrepr))
        self.results.setdefault(report.nodeid, {})[report.when] = 'xpass' if hasattr(report,'wasxfail') and report.passed else 'xfail' if hasattr(report,'wasxfail') else report.outcome

    def summary(self):
        output=[]
        for r in ROWS:
            ids=self.selected[r['id']]
            outcomes=[self.results.get(i,{}) for i in ids]
            if any('failed' in o.values() for o in outcomes): status='FAIL'
            elif ids and all(i in self.excluded or i in self.scope_excluded for i in ids): status='EXCLUDED'
            elif not ids or any(o.get('call')!='passed' or o.get('setup')!='passed' or o.get('teardown')!='passed' for o in outcomes): status='NOT VERIFIED'
            elif any(i in self.excluded for i in ids) or r['gap']: status='PARTIAL'
            else: status='PASS'
            output.append({**r,'status':status,'executions':ids})
        return output

def pdf_report(path, rows, code):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from xml.sax.saxutils import escape
    styles=getSampleStyleSheet()
    story=[Paragraph('Sentinel | Critical release verification',styles['Title']),Paragraph(f'{datetime.now():%Y-%m-%d %H:%M} | pytest exit: {code}',styles['Normal']),Spacer(1,12)]
    counts={s:sum(r['status']==s for r in rows) for s in ('PASS','FAIL','PARTIAL','NOT VERIFIED','EXCLUDED')}
    story.append(Paragraph(' | '.join(f'{k}: {v}' for k,v in counts.items()),styles['Normal']))
    story.append(Paragraph('Release gate: '+('GO' if code==0 and all(r['status']=='PASS' for r in rows) else 'NO-GO'),styles['Heading2']))
    data=[['ID','Priority','Scenario / coverage limitation','Status']]
    for r in rows:
        desc=escape(r['title']) + ('<br/><font color="#555555">'+escape(r['gap'])+'</font>' if r['gap'] else '')
        data.append([r['id'],r['priority'],Paragraph(desc,styles['BodyText']),r['status']])
    table=Table(data,colWidths=[55,45,310,85],repeatRows=1)
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#16365c')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef3f8')]),('FONTSIZE',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story.append(table)
    SimpleDocTemplate(str(path),leftMargin=45,rightMargin=45).build(story)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--ann-prerelease',action='store_true',help='Ann only: full catalogue with explicit blocked scenarios')
    parser.add_argument('--production-smoke',action='store_true')
    parser.add_argument('--approved-production',action='store_true',help='Confirm authorized production smoke and account concurrency')
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--retry-failed',type=Path)
    parser.add_argument('--phase',choices=['serial','parallel'],help=argparse.SUPPRESS)
    parser.add_argument('--worker-index',type=int,default=0,help=argparse.SUPPRESS)
    parser.add_argument('--retry-skipped', type=Path, help='Retry skipped node IDs from a prior critical_release.json')
    parser.add_argument('--tenant',help='JSON filename stem under config/tenants')
    parser.add_argument('--audit-data',action='store_true',help='List unconfigured tenant data without running tests')
    parser.add_argument('--allow-writes',action='store_true',help='Run write scenarios after disposable tenant review')
    parser.add_argument('--headed',action='store_true')
    parser.add_argument('--collect-only',action='store_true')
    camera=parser.add_mutually_exclusive_group()
    camera.add_argument('--no-camera',action='store_true')
    camera.add_argument('--camera-only',action='store_true')
    parser.add_argument('--approved-qa',action='store_true',help='Confirm original QA data, writes and external services have been reviewed')
    args=parser.parse_args()
    import os
    os.chdir(ROOT)
    if not 1 <= args.workers <= 8: parser.error('--workers must be 1..8')
    if args.retry_failed and args.retry_skipped: parser.error('Choose one retry report')
    if args.ann_prerelease:
        if args.tenant != 'ann-reardon-real-estate' or args.production_smoke or args.workers != 1 or args.phase:
            parser.error('Ann pre-release requires Ann tenant, serial execution and no smoke mode')
        args.production_smoke=True
    if args.production_smoke:
        if not args.tenant or args.allow_writes or args.approved_qa or args.camera_only: parser.error('Production requires tenant, no QA/write/camera options')
        if not args.collect_only and not args.approved_production: parser.error('Production smoke requires explicit --approved-production')
        if not args.ann_prerelease: args.no_camera=True
    if args.phase and not 0 <= args.worker_index < args.workers: parser.error('Invalid worker index')
    if args.workers>1 and not args.no_camera: parser.error('Parallel execution requires --no-camera')
    tenant = None
    if args.tenant:
        from config.tenant_loader import load_tenant, activate
        try:
            tenant=load_tenant(args.tenant)
            if args.ann_prerelease:
                if (tenant['login_url'],tenant['api_origin']) != ('https://sentinel.northlark.com/ann-reardon-real-estate/login','https://sentinel-be.northlark.com'):
                    parser.error('Ann pre-release requires verified production URLs')
                tenant['_prerelease']=True
            if args.audit_data:
                print('Tenant:',args.tenant, 'URL:',tenant['login_url'])
                from config.critical_policy import REQUIRED
                keys=set(k for v in REQUIRED.values() for k in v)|{'TEST_ENTITY_WRITE_CLIENT_ID','TEST_ENTITY_DELETE_FILENAME','TEST_ENTITY_DELETE_GROUP','RISK_TEST_WRITE_CLIENT_ID','TEST_INDIVIDUAL_WRITE_CLIENT_ID'}
                for k in sorted(keys):print(('SET  ' if tenant['data'].get(k) else 'MISS ')+k)
                for k in ('approved_qa','isolated_disposable_qa','reviewed_critical_data_and_rules','approved_synthetic_email','approved_sandbox_payment','approved_camera_fixtures'):print(k,tenant.get(k,False))
                return 0
            if not args.collect_only and not args.production_smoke and tenant['origin']=='https://sentinel.northlark.com': parser.error('Known production host: use reviewed production smoke only')
            if not args.collect_only and not args.approved_qa and not args.production_smoke:parser.error('Confirm QA approval with --approved-qa')
            activate(args.tenant,tenant,args.collect_only,args.allow_writes,not args.no_camera and not args.ann_prerelease,production=args.production_smoke)
        except (OSError,ValueError,KeyError) as e:parser.error(str(e))
    elif args.audit_data or args.allow_writes:
        parser.error('--tenant required')
    if not args.tenant and not args.collect_only:
        if not args.approved_qa:
            parser.error('Review original QA data and execution defaults; pass --approved-qa only after approval.')
        from dotenv import load_dotenv
        from urllib.parse import urlsplit
        load_dotenv(ROOT / '.env')
        from config.settings import BASE_URL
        url = urlsplit(BASE_URL)
        if url.scheme != 'https' or url.netloc != 'sentinel-austrac-qa.northlark.com' or url.path.rstrip('/') != '/nolimit/login':
            parser.error('This selection is for the original NoLimit QA project only.')
    if args.no_camera or args.ann_prerelease:
        os.environ['SENTINEL_NO_REAL_CAMERA']='1'
        os.environ['HAPPY_PATH_ALLOW_CAMERA']='0'
        os.environ['HEADER_ALLOW_CAMERA']='0'
    if not args.no_camera and not args.ann_prerelease and not args.collect_only and not args.headed:
        parser.error('Camera-inclusive selection requires --headed; use --no-camera for headless.')
    paths=sorted({s[0] for r in ROWS for s in r['selectors']})
    missing=[p for p in paths if not Path(p).is_file()]
    if missing: parser.error('Missing project files: '+', '.join(missing))
    retry = None
    if args.retry_skipped or args.retry_failed:
        previous = json.loads((args.retry_skipped or args.retry_failed).read_text(encoding="utf-8"))
        if previous.get("tenant") != (args.tenant or "nolimit_legacy"):
            parser.error("Retry report belongs to a different tenant")
        if args.ann_prerelease and previous.get("ann_prerelease") is not True:
            parser.error("Ann retry requires an Ann pre-release report")
        retry = {n for n, outcomes in previous["execution_results"].items() if ("failed" if args.retry_failed else "skipped") in outcomes.values()}
        if not retry: parser.error("No matching tests in report")
    if args.ann_prerelease and not args.collect_only:
        from config.dynamic_data import discover_ann_read_data
        discover_ann_read_data()
        # Explicitly authorized external screening; activate clears flags.
        os.environ["SCREENING_ALLOW_ANALYZE"] = "1"
        os.environ["CONFIG_ALLOW_INVITATION_E2E"] = "1"
        os.environ.update(HEADER_ALLOW_INVITATION_WRITES='1', HEADER_ALLOW_MAILINATOR_E2E='1', HAPPY_PATH_ALLOW_USER_CREATION='1', HAPPY_PATH_USER_EMAIL_DOMAIN='mailinator.com', HAPPY_PATH_ALLOW_TEST_PAYMENT='0', HEADER_ALLOW_TEST_PAYMENT='0')
        os.environ["CONFIG_ALLOW_PERSISTENT_WRITES"] = "1"
        os.environ["CONFIG_ALLOW_TEMPORARY_UI"] = "1"
    plugin=ReleasePlugin(args.no_camera, args.camera_only, tenant, args.allow_writes, args.collect_only, retry, args.production_smoke, args.phase, args.worker_index,args.workers)
    options=paths+['-n','0','-v','-s','-rs','--tb=short','--browser','chromium']
    if args.headed: options.append('--headed')
    if args.collect_only: return int(pytest.main(options+['--collect-only'],plugins=[plugin]))
    if args.workers>1 and not args.phase:
        from config.release_parallel import run_parallel
        return run_parallel(args, ROOT, ROWS, pdf_report)
    import reportlab  # Fail before running if PDF dependency is absent.
    folder=ROOT/'reports'/'release_critical'/(args.tenant or 'nolimit_legacy')/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    folder.mkdir(parents=True)
    code=int(pytest.main(options+[f'--output={folder / "browser_artifacts"}']+([] if args.production_smoke else ['--tracing=retain-on-failure',f'--html={folder / "critical_release.html"}','--self-contained-html']),plugins=[plugin]))
    rows=plugin.summary()
    from config.runtime_registry import summary as registry_summary
    gate = 'GO' if code == 0 and all(r['status']=='PASS' for r in rows) else 'NO-GO'
    print('Release decision:', gate)
    (folder/'critical_release.json').write_text(json.dumps({'tenant':args.tenant or 'nolimit_legacy','pytest_exit':code,'scenarios':rows,'excluded_nodeids':sorted(plugin.excluded),'execution_results':plugin.results,'skip_reasons':plugin.reasons,'release_decision':gate,'runtime_registry':registry_summary(),'retry_only':retry is not None,'production_smoke':args.production_smoke and not args.ann_prerelease,'ann_prerelease':args.ann_prerelease,'scope_excluded_nodeids':sorted(plugin.scope_excluded),'phase':args.phase},indent=2),encoding='utf-8')
    from config.release_parallel import write_summary
    if args.production_smoke: write_summary(folder, rows, plugin.results, plugin.scope_excluded | plugin.excluded, 'NO-GO', True, prerelease=args.ann_prerelease)
    pdf_report(folder/'critical_release.pdf',rows,code)
    print(f'Reports: {folder}')
    return code or (0 if all(r['status']=='PASS' for r in rows) else 1)

if __name__=='__main__':
    raise SystemExit(main())
