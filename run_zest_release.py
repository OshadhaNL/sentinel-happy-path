"""Additive Zest-only runner; never activates Ann or QA write flags."""
import argparse, os
from pathlib import Path
from datetime import datetime
from config.tenant_loader import load_tenant, activate

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--collect-only', action='store_true')
    p.add_argument('--approved-production', action='store_true')
    p.add_argument('--headed', action='store_true')
    p.add_argument('--phase', choices=['fresh','smoke','seed'], default='fresh')
    a=p.parse_args()
    if not a.collect_only and not a.approved_production: p.error('Explicit production approval required')
    root=Path(__file__).resolve().parent
    os.chdir(root)
    d=load_tenant('zest-property-partners')
    if (d['slug'],d['login_url'],d['api_origin'],d['route_prefix'],d['credential_prefix']) != ('zest-property-partners','https://sentinel.northlark.com/zest-property-partners/login','https://sentinel-be.northlark.com','/zest-property-partners','ZEST'): p.error('Unexpected tenant configuration')
    activate('zest-property-partners',d,a.collect_only,False,False,production=True)
    os.environ['ZEST_RELEASE_PHASE']=a.phase
    import pytest
    opts=['tests/zest/test_zest_release.py','-n','0','--browser','chromium','-v','--tb=short','-k', {'fresh':'not seed','smoke':'not empty and not seed','seed':'seed'}[a.phase]]
    if a.headed: opts.append('--headed')
    if a.collect_only: return pytest.main(opts+['--collect-only'])
    folder=root/'reports'/'release_critical'/'zest-property-partners'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    folder.mkdir(parents=True)
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from xml.sax.saxutils import escape
    class Results:
        def __init__(self): self.results={}
        def pytest_collection_finish(self,session): self.results={i.nodeid:{} for i in session.items}
        def pytest_runtest_logreport(self,report): self.results.setdefault(report.nodeid,{})[report.when]=report.outcome
    plugin=Results()
    code=pytest.main(opts,plugins=[plugin])
    rows=[]
    for n,r in plugin.results.items():
        status='FAIL' if 'failed' in r.values() else 'PASS' if all(r.get(k)=='passed' for k in ('setup','call','teardown')) else 'NOT VERIFIED'
        rows.append((n.split('::')[-1],status))
    passed=sum(s=='PASS' for _,s in rows); failed=sum(s=='FAIL' for _,s in rows)
    styles=getSampleStyleSheet(); gate='GO' if code==0 and rows and passed==len(rows) else 'NO-GO'
    story=[Paragraph('Sentinel | Zest '+a.phase+' verification',styles['Title']),Paragraph(f'PASS: {passed} | FAIL: {failed} | TOTAL: {len(rows)} | NOT VERIFIED: {len(rows)-passed-failed}',styles['Normal']),Paragraph('Selected suite: '+gate,styles['Heading2']),Spacer(1,10)]
    from reportlab.lib import colors
    from reportlab.platypus import TableStyle
    t=Table([['Test','Status']]+[[Paragraph(escape(n),styles['BodyText']),s] for n,s in rows],colWidths=[390,100],repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#16365c')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef3f8')]),('VALIGN',(0,0),(-1,-1),'TOP')]))
    story.append(t); SimpleDocTemplate(str(folder/'zest_release.pdf')).build(story)
    print('Report:',folder/'zest_release.pdf')
    return int(code) or (0 if gate=='GO' else 1)
if __name__=='__main__': raise SystemExit(main())

