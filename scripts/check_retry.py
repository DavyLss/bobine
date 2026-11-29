"""Retry API: saved inputs, new attempt, deduplication, pause and queue capacity."""
import os,sys,tempfile,json,copy
from pathlib import Path
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'studio'))
with tempfile.TemporaryDirectory() as tmp:
 os.environ.update(STUDIO_DATA_DIR=tmp+'/state',STUDIO_JOBS_DIR=tmp+'/jobs',STUDIO_PORT='8513')
 import server
 server.state['production_paused']=True
 headers={'X-Studio-Request':'1','Origin':'http://127.0.0.1:8513'}
 cfg={'title':'Un incident','description':'Expliquer une analyse après incident.','theme':'metro','format':'reel','duration':120,'voice':'Duo-Homme-Femme'}
 with TestClient(server.app) as client:
  original=client.post('/api/jobs',json=cfg,headers=headers).json();key=original['id']
  server.update(key,status='failed',stage='scenario',progress=12,message='Un scénario trop long.')
  folder=server.JOBS/key;(folder/'generation.log').write_text('ancien journal',encoding='utf-8')
  assert client.post(f'/api/jobs/{key}/retry').status_code==403
  response=client.post(f'/api/jobs/{key}/retry',headers=headers);assert response.status_code==201,response.text
  retry=response.json();assert retry['id']!=key and retry['retry_of']==key and retry['status']=='queued'
  for name,value in cfg.items():assert retry[name]==value
  assert json.loads((server.JOBS/retry['id']/'Request.json').read_text(encoding='utf-8'))['voice']=='Duo-Homme-Femme'
  assert server.find(key)['status']=='failed' and (folder/'generation.log').read_text(encoding='utf-8')=='ancien journal'
  again=client.post(f'/api/jobs/{key}/retry',headers=headers).json();assert again['id']==retry['id']
  assert len(server.state['jobs'])==2 and server.state['production_paused']
  assert client.post(f'/api/jobs/{retry["id"]}/retry',headers=headers).status_code==409
  assert client.post('/api/jobs/inconnu/retry',headers=headers).status_code==404
  server.update(retry['id'],status='done')
  assert client.post(f'/api/jobs/{retry["id"]}/retry',headers=headers).status_code==409
  server.update(key,status='interrupted')
  server.find(key).pop('voice') # older saved jobs take the model's default voice
  second=client.post(f'/api/jobs/{key}/retry',headers=headers).json();assert second['voice']=='Narrateur-Homme-01'
  server.update(second['id'],status='failed',source='import')
  assert client.post(f'/api/jobs/{second["id"]}/retry',headers=headers).status_code==409
  server.state['jobs'].extend({**copy.deepcopy(retry),'id':f'full-{i}','retry_of':None,'status':'queued'} for i in range(500))
  before=len(list(server.JOBS.iterdir()))
  assert client.post(f'/api/jobs/{key}/retry',headers=headers).status_code==409
  assert len(list(server.JOBS.iterdir()))==before
print('OK: retry preserves inputs/logs, new ID, deduplication, capacity, legacy inputs and production pause.')
