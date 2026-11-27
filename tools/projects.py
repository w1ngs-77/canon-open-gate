import urllib.request as u,json,concurrent.futures,pathlib
def get(url):
 return json.load(u.urlopen('https://api.github.com/repos/'+url,timeout=20))
def check(t):
 try:
  repo,branch=t
  meta=get(repo)
  tree=get(repo+'/git/trees/'+branch+'?recursive=1')
  paths=[e['path'] for e in tree['tree']]
  keep=[p for p in paths if ('r5' in p.lower() and ('platform/' in p or 'digic' in p.lower())) or p.endswith(('models.c','d8_oracle.py'))]
  return dict(repo=repo,branch=branch,commit=tree['sha'],pushed_at=meta['pushed_at'],truncated=tree['truncated'],selected_paths=keep[:100],top_level=[p for p in paths if '/' not in p][:120])
 except Exception as e: return dict(repo=t[0],error=str(e))
pairs=[('reticulatedpines/magiclantern_simplified','dev'),('reticulatedpines/qemu-eos','qemu-eos-v4.2.1'),('lclevy/d8_oracle','HEAD'),('lclevy/cbasic_examples','main'),('ArcaneLantern/fx3-open-gate-test','main')]
with concurrent.futures.ThreadPoolExecutor() as ex: print(json.dumps(list(ex.map(check,pairs)),indent=2))
