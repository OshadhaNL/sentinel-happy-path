"""Run critical release coverage without modifying existing test files."""
import argparse
import json
from pathlib import Path
from datetime import datetime
import pytest
import os

ROOT = Path(__file__).resolve().parent
ROWS = json.loads((ROOT / 'critical_release_manifest.json').read_text(encoding='utf-8'))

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
    def __init__(self, no_camera=False):
        self.no_camera = no_camera
        self.excluded = set()
        self.selected = {r['id']: [] for r in ROWS}
        self.results = {}
        self.missing = []

    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, config, items):
        keep, drop = [], []
        for item in items:
            hits = [r for r in ROWS if matches(item, r)]
            if hits and self.no_camera and camera_risk(item):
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
        items[:] = keep
        config.hook.pytest_deselected(items=drop)
        for r in ROWS:
            for path, name in r['selectors']:
                if not any(matches(i, r) and i.nodeid.split('::')[0] == path and (getattr(i,'originalname',None) or i.name.split('[')[0]) == name for i in keep + [i for i in drop if i.nodeid in self.excluded]):
                    self.missing.append(f"{r['id']}: {path}::{name}")
        print(f'Critical executions selected: {len(keep)}; camera exclusions: {len(self.excluded)}')
        if self.missing:
            raise pytest.UsageError('Missing critical selectors:\n' + '\n'.join(self.missing))

    def pytest_runtest_logreport(self, report):
        self.results.setdefault(report.nodeid, {})[report.when] = 'xpass' if hasattr(report,'wasxfail') and report.passed else 'xfail' if hasattr(report,'wasxfail') else report.outcome

    def summary(self):
        output=[]
        for r in ROWS:
            ids=self.selected[r['id']]
            outcomes=[self.results.get(i,{}) for i in ids]
            if any('failed' in o.values() for o in outcomes): status='FAIL'
            elif ids and all(i in self.excluded for i in ids): status='EXCLUDED'
            elif not ids or any(o.get('call')!='passed' or o.get('setup')!='passed' or o.get('teardown')!='passed' for o in outcomes): status='NOT VERIFIED'
            elif r['gap']: status='PARTIAL'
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
    story.append(Paragraph('Release gate: '+('PASS' if code==0 and all(r['status']=='PASS' for r in rows) else 'NOT CLEARED'),styles['Heading2']))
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
    parser.add_argument('--headed',action='store_true')
    parser.add_argument('--collect-only',action='store_true')
    parser.add_argument('--no-camera',action='store_true')
    args=parser.parse_args()
    import os
    os.chdir(ROOT)
    paths=sorted({s[0] for r in ROWS for s in r['selectors']})
    missing=[p for p in paths if not Path(p).is_file()]
    if missing: parser.error('Missing project files: '+', '.join(missing))
    plugin=ReleasePlugin(args.no_camera)
    options=paths+['-n','0','-v','-s','-rs','--tb=short','--browser','chromium']
    if args.headed: options.append('--headed')
    if args.collect_only: return int(pytest.main(options+['--collect-only'],plugins=[plugin]))
    import reportlab  # Fail before running if PDF dependency is absent.
    folder=ROOT/'reports'/'critical'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    folder.mkdir(parents=True)
    code=int(pytest.main(options+['--tracing=retain-on-failure',f'--html={folder / "critical_release.html"}','--self-contained-html'],plugins=[plugin]))
    rows=plugin.summary()
    (folder/'critical_release.json').write_text(json.dumps({'pytest_exit':code,'scenarios':rows,'excluded_nodeids':sorted(plugin.excluded),'execution_results':plugin.results},indent=2),encoding='utf-8')
    pdf_report(folder/'critical_release.pdf',rows,code)
    print(f'Reports: {folder}')
    return code or (0 if all(r['status']=='PASS' for r in rows) else 1)

if __name__=='__main__':
    raise SystemExit(main())
