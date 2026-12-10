"""Process-isolated scheduling. Serial QA phase completes before parallel reads."""
import json, sys, subprocess, html
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def write_summary(folder, rows, results, excluded, gate, production, prerelease=False):
    def status(n):
        o=results.get(n,{})
        if n in excluded:return 'EXCLUDED'
        if 'failed' in o.values():return 'FAIL'
        if all(o.get(k)=='passed' for k in ('setup','call','teardown')):return 'PASS'
        return 'NOT VERIFIED'
    ids=sorted({n for r in rows for n in r['executions']})
    counts={s:sum(status(n)==s for n in ids) for s in ('PASS','FAIL','NOT VERIFIED','EXCLUDED')}
    body=''.join(f'<tr><td>{html.escape(n)}</td><td>{status(n)}</td></tr>' for n in ids)
    req=''.join(f'<tr><td>{html.escape(r["id"])}</td><td>{html.escape(r["title"])}</td><td>{r["status"]}</td></tr>' for r in rows)
    scope='Ann pre-release: full catalogue accounting; unreviewed scenarios blocked; incomplete release coverage' if prerelease else ('Production smoke only; not full release certification' if production else 'QA critical regression')
    smoke='PASS' if production and counts['PASS'] and not counts['FAIL'] and all(status(n)=='PASS' for n in ids if n not in excluded) else 'NOT VERIFIED / FAIL'
    (folder/'critical_release.html').write_text(f'<!doctype html><meta charset=utf-8><title>Sentinel release</title><style>body{{font:15px Arial;margin:32px;color:#18334d}}td,th{{padding:8px;border-bottom:1px solid #ddd}}table{{border-collapse:collapse;width:100%}}</style><h1>Sentinel critical verification</h1><p>{scope}</p><h2>Full release gate: {gate}</h2><p>{counts}</p>'+ (f'<p>Smoke scope: {smoke}</p>' if production and not prerelease else '')+f'<h2>Requirements</h2><table>{req}</table><h2>Executions</h2><table>{body}</table>',encoding='utf-8')

def run_parallel(args, root, catalogue, pdf_report):
    folder=root/'reports'/'release_critical'/(args.tenant or 'nolimit_legacy')/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    folder.mkdir(parents=True)
    base=[sys.executable,str(root/'run_release_critical.py'),'--no-camera','--workers',str(args.workers)]
    if args.tenant:base+=['--tenant',args.tenant]
    for name in ('approved_qa','allow_writes','production_smoke','approved_production','headed'):
        if getattr(args,name):base+=['--'+name.replace('_','-')]
    for name in ('retry_failed','retry_skipped'):
        if getattr(args,name):base+=['--'+name.replace('_','-'),str(getattr(args,name).resolve())]
    def run(phase,index):
        cmd=base+['--phase',phase,'--worker-index',str(index)]
        p=subprocess.run(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
        # Each child prints its unique report folder. Never guess from directory ordering.
        paths=[Path(line[9:].strip()) for line in p.stdout.splitlines() if line.startswith('Reports: ')]
        if not args.production_smoke:(folder/f'{phase}_{index}.log').write_text(p.stdout,encoding='utf-8')
        if len(paths)!=1 or not (paths[0]/'critical_release.json').is_file():return None
        return json.loads((paths[0]/'critical_release.json').read_text(encoding='utf-8'))
    parts=[]
    if not args.production_smoke:parts.append(run('serial',0))
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        parts.extend(pool.map(lambda i:run('parallel',i),range(args.workers)))
    results={}; reasons={}; excluded=set(); scope=set(); mapping={r['id']:set() for r in catalogue}; errors=0
    for part in parts:
        if part is None:errors+=1;continue
        if part.get('pytest_exit') not in (0,1,5):errors+=1
        results.update(part['execution_results']);reasons.update(part['skip_reasons']);excluded.update(part['excluded_nodeids']);scope.update(part.get('scope_excluded_nodeids',[]))
        for r in part['scenarios']:mapping[r['id']].update(r['executions'])
    rows=[]
    for r in catalogue:
        ids=sorted(mapping[r['id']]); outcomes=[results.get(n,{}) for n in ids]
        if any('failed' in o.values() for o in outcomes):status='FAIL'
        elif ids and all(n in excluded|scope for n in ids):status='EXCLUDED'
        elif not ids or any(not all(o.get(k)=='passed' for k in ('setup','call','teardown')) for n,o in zip(ids,outcomes) if n not in excluded|scope):status='NOT VERIFIED'
        elif r['gap'] or any(n in excluded|scope for n in ids):status='PARTIAL'
        else:status='PASS'
        rows.append({**r,'executions':ids,'status':status})
    gate='GO' if not errors and not args.production_smoke and all(r['status']=='PASS' for r in rows) else 'NO-GO'
    code=0 if gate=='GO' else 1
    (folder/'critical_release.json').write_text(json.dumps({'tenant':args.tenant or 'nolimit_legacy','scenarios':rows,'execution_results':results,'skip_reasons':reasons,'excluded_nodeids':sorted(excluded),'scope_excluded_nodeids':sorted(scope),'release_decision':gate,'production_smoke':args.production_smoke,'worker_errors':errors,'pytest_exit':code},indent=2),encoding='utf-8')
    write_summary(folder,rows,results,excluded|scope,gate,args.production_smoke)
    pdf_report(folder/'critical_release.pdf',rows,code)
    print('Release decision:',gate,'Worker report errors:',errors)
    print('Reports:',folder)
    return code
