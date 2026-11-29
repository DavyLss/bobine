"""Editorial retries run before speech; local model calls are mocked."""
import sys,json,tempfile
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'studio'))
from pipeline import scenario,editorial_issues,sentence_condensation,scenario_issues,expand_scenario,model_json

def draft(texts):return {'scenes':[{'title':'Un exemple','text':text,'visual':'people','labels':['Action','Résultat']} for text in texts]}
repeated=draft(["L'équipe cherche une erreur et l'équipe partage les détails."]*3)
clean=draft(["Une alerte apparaît pendant la mise en production du service.","Camille consulte les journaux puis corrige le paramètre mal configuré.","Au prochain déploiement, vérifiez ce paramètre avec un contrôle automatique."])
assert editorial_issues(repeated['scenes'])
assert not editorial_issues(clean['scenes'])
config={'title':'Un déploiement','description':'Un exemple pédagogique.','duration':15,'voice':'Narratrice-Femme-01'}
def response(data):return SimpleNamespace(raise_for_status=lambda:None,json=lambda:{'message':{'content':json.dumps(data)}})
with tempfile.TemporaryDirectory() as directory:
 out=Path(directory)
 with patch('pipeline.requests.post',side_effect=[response(repeated),response(clean)]) as call:
  result=scenario(config,out)
  assert call.call_count==2 and result['voice']=='Narratrice-Femme-01'
  assert call.call_args.kwargs['json']['messages'][2]['role']=='assistant'
 with patch('pipeline.requests.post',side_effect=[response(clean),response(clean)]) as call:
  scenario(config,out);assert call.call_count==2,'Even a clean draft gets an editorial review'
 (out/'Scenario.json').unlink()
 with patch('pipeline.requests.post',return_value=response(repeated)) as call:
  try:scenario(config,out);raise AssertionError('Repeated script accepted')
  except ValueError:pass
  assert call.call_count==3 and not (out/'Scenario.json').exists()
 # A valid but overlong draft gets a dedicated word-budget repair instead of a fourth full rewrite.
 long=draft([
  'Une alerte apparaît pendant la mise en production du service. Le paiement est bloqué et le client ne peut plus terminer sa commande.',
  'Camille consulte les journaux puis corrige le paramètre mal configuré. Cette observation précise permet de comprendre la cause du dysfonctionnement sans chercher un coupable.',
  'Au prochain déploiement, vérifiez ce paramètre avec un contrôle automatique. Attribuez cette vérification à une personne et suivez sa réalisation pour limiter les incidents similaires.'
 ])
 rewrites={f'plan_{i+1}':s['text'] for i,s in enumerate(clean['scenes'])}
 with patch('pipeline.requests.post',side_effect=[response(long)]*3+[response(rewrites)]) as call:
  result=scenario(config,out)
  assert call.call_count==4 and result['voice']=='Narratrice-Femme-01'
  assert [s['text'] for s in result['scenes']]==[s['text'] for s in clean['scenes']]
  assert [s['labels'] for s in result['scenes']]==[s['labels'] for s in long['scenes']]
  review=json.loads((out/'Relecture.json').read_text(encoding='utf-8'))
  assert review[-1]['phase']=='condensation' and not review[-1]['issues']
 incomplete={**rewrites,'plan_1':'Une alerte apparaît pendant la mise en production du.'}
 with patch('pipeline.requests.post',side_effect=[response(long)]*3+[response(incomplete),response(rewrites)]) as call:
  scenario(config,out);assert call.call_count==5
 (out/'Scenario.json').unlink()
 with patch('pipeline.requests.post',side_effect=[response(long)]*3+[response(incomplete)]*2) as call:
  try:scenario(config,out);raise AssertionError('Incomplete condensation accepted')
  except ValueError:pass
  assert call.call_count==5 and not (out/'Scenario.json').exists()
 # If the model keeps echoing a long draft, preserve complete source sentences.
 extended=draft([long['scenes'][0]['text'],long['scenes'][1]['text'],long['scenes'][2]['text'],
  'Dans la console, un journal décrit précisément ce qui a changé. La comparaison avec la version précédente aide à isoler le réglage responsable.',
  'Pour finir, notez la vérification à effectuer avant chaque mise en production. Gardez une trace de cette action afin de pouvoir suivre sa réalisation.'
 ])
 forty={**config,'duration':40}
 with patch('pipeline.requests.post',side_effect=[response(extended)]*5) as call:
  result=scenario(forty,out);assert call.call_count==5
  words,issues=scenario_issues(result['scenes'],forty,5,81);assert not issues,(words,issues)
  assert result['scenes'][0]['text']==extended['scenes'][0]['text']
  assert result['scenes'][-1]['text']==extended['scenes'][-1]['text']
  assert json.loads((out/'Relecture.json').read_text(encoding='utf-8'))[-1]['phase']=='condensation_par_phrases'
  for before,after in zip(extended['scenes'],result['scenes']):
   assert after['text'].endswith('.') and all(sentence in before['text'] for sentence in after['text'].split('. ') if sentence)
 assert sentence_condensation(draft(['Cette phrase demeure volontairement incomplète sans point']*3),config,29) is None
 # Undersized scripts are rebuilt in small groups, including the final partial group.
 short=draft([' '.join(s['text'].split()[:5])+'.' for s in extended['scenes']])
 grown=[long['scenes'][0]['text']]+[s['text'].split('. ')[0]+'.' for s in extended['scenes'][1:]]
 chunks=[response({f'plan_{i+1}':grown[i] for i in range(4)}),response({'plan_5':grown[4]})]
 with patch('pipeline.requests.post',side_effect=[response(short)]*3+chunks) as call:
  result=scenario(forty,out);assert call.call_count==5
  assert [s['text'] for s in result['scenes']]==grown
  assert json.loads((out/'Relecture.json').read_text(encoding='utf-8'))[-1]['phase']=='developpement_par_groupes'
 assert editorial_issues(draft(['Une même courte phrase revient ici.']*2)['scenes'])
 duplicate=list(grown);duplicate[2]=duplicate[1]
 chunks=[response({f'plan_{i+1}':duplicate[i] for i in range(4)}),response({'plan_5':duplicate[4]})]
 reviews=[]
 with patch('pipeline.requests.post',side_effect=chunks*2+[response({'text':grown[2]})]) as call:
  result=expand_scenario(extended,forty,81,out,reviews);assert call.call_count==5
  assert result['scenes'][2]['text']==grown[2]
  assert reviews[-1]['phase']=='correction_par_plan' and reviews[-2]['scenes'][2]['text']==duplicate[2]
 numeric=draft([clean['scenes'][0]['text'].replace('Une alerte','Une alerte après 15 minutes'),clean['scenes'][1]['text'],clean['scenes'][2]['text']])
 with patch('pipeline.requests.post',side_effect=[response(numeric)]*3+[response({'text':clean['scenes'][0]['text']})]) as call:
  result=scenario(config,out);assert call.call_count==4
  assert result['scenes'][0]['text']==clean['scenes'][0]['text']
  assert json.loads((out/'Relecture.json').read_text(encoding='utf-8'))[-1]['phase']=='correction_chiffres'
extra=SimpleNamespace(json=lambda:{'message':{'content':'```json\n'+json.dumps(clean)+'\n```\nTexte ajouté'}})
assert model_json(extra)==clean
try:model_json(SimpleNamespace(json=lambda:{'message':{'content':'{"scenes":['}}));raise AssertionError('Truncated JSON accepted')
except json.JSONDecodeError:pass
print('OK: editorial review, repetitions, bounded repair, selected voice and no invalid scenario saved.')
