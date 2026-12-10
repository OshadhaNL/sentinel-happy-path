"""Update an existing tenant without replacing its data or credentials."""
import argparse, json, sys
from pathlib import Path
from config.tenant_loader import load_tenant
p=argparse.ArgumentParser(); p.add_argument('--tenant',required=True); p.add_argument('--login-url',required=True); p.add_argument('--api-origin',required=True); p.add_argument('--route-prefix',required=True); a=p.parse_args()
import re
if not re.fullmatch(r'[a-zA-Z0-9_-]+',a.tenant): p.error('Invalid tenant name')
f=Path(__file__).resolve().parent/'config'/'tenants'/(a.tenant+'.json'); old=f.read_bytes(); d=json.loads(old.decode('utf-8-sig')); d.pop('origin',None); d.update(login_url=a.login_url,api_origin=a.api_origin,route_prefix=a.route_prefix)
# Changing targets invalidates previous environment approvals.
for k in ('approved_qa','isolated_disposable_qa','reviewed_critical_data_and_rules','approved_synthetic_email','approved_sandbox_payment','approved_camera_fixtures'): d[k]=False
backup=f.with_suffix('.json.url-backup'); backup.write_bytes(old)
try:
    f.write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8'); load_tenant(a.tenant)
except Exception:
    f.write_bytes(old); raise
print('Updated',f,'; backup:',backup,'; review approvals and test data before execution.')
