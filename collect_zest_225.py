"""Offline exact Ann baseline collection for Zest; never executes test bodies."""
import json, os
from pathlib import Path
import pytest
from config.tenant_loader import load_tenant, activate
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
rows=json.loads((ROOT/'zest_225_manifest.json').read_text(encoding='utf-8'))
class Exact:
    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, config, items):
        selected=[]; errors=[]; mapped=[]
        for row in rows:
            hits=[i for i in items if i.nodeid.split('::')[0].replace('\\','/')==row['path'] and i.name==row['name']+'['+row['param']+']']
            if len(hits)!=1 or (hits and hits[0].get_closest_marker('camera')):
                errors.append(f"{row['id']}: {row['path']}::{row['name']}[{row['param']}] — matches={len(hits)} or camera marker")
            else:
                selected.append(hits[0]); mapped.append({**row,'nodeid':hits[0].nodeid})
        (ROOT/'zest_225_collection.json').write_text(json.dumps({'matched':len(mapped),'errors':errors,'tests':mapped},indent=2),encoding='utf-8')
        if errors or len(set(i.nodeid for i in selected))!=225:
            raise pytest.UsageError('Exact selection not verified:\n'+'\n'.join(errors))
        config.hook.pytest_deselected(items=[i for i in items if i not in selected]); items[:]=selected
        print('Exact Zest baseline: 225/225 matched. No tests executed.')
if __name__=='__main__':
    tenant=load_tenant('zest-property-partners')
    assert tenant['login_url']=='https://sentinel.northlark.com/zest-property-partners/login'
    assert tenant['api_origin']=='https://sentinel-be.northlark.com'
    activate('zest-property-partners',tenant,collect=True,production=True)
    raise SystemExit(pytest.main(sorted({r['path'] for r in rows})+['--collect-only','-n','0','--browser','chromium','-q'],plugins=[Exact()]))
