"""Semantic action selection and both original Pillow directions."""
import sys,json,tempfile
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'studio'))
from scene_actions import ACTIONS,VISUALS,plan_actions
from renderer import Film
texts=['On transmet le dossier au collègue.','Choisir un chemin selon le contexte.','Réparer la liaison avant de continuer.','Observer le détail pour comprendre.','Arbitrer le compromis entre les contraintes.','Écouter une explication simple.','Corriger le problème pour conclure.']
scenes=[{'title':'Un exemple','text':s,'visual':'flow','labels':['Départ','Arrivée']} for s in texts]
changes=plan_actions(scenes)
assert [s['visual'] for s in scenes]==[*ACTIONS[:5],'flow','question']
assert len(changes)==6
# Even a model returning the same composition everywhere must yield unique plans.
for n in [3,4,16,len(VISUALS)]:
 for original in VISUALS:
  repeated=[{'title':'Expliquer','text':'Une idée à comprendre.','visual':original,'labels':['Départ','Arrivée']} for _ in range(n)]
  plan_actions(repeated)
  assert len({s['visual'] for s in repeated})==n
  assert repeated[-1]['visual']=='question'
  assert not plan_actions(repeated), 'Planning must be stable on repeated calls'
try:plan_actions([dict(scenes[0]) for _ in range(len(VISUALS)+1)])
except ValueError:pass
else:raise AssertionError('Unsupported count must be rejected')
semantic=[{'title':'Exemple','text':text,'visual':'flow','labels':['Entrée','Sortie']} for text in ['Dessiner un schéma.','Contourner un obstacle.','Transformer une entrée.','Conclure.']]
plan_actions(semantic)
assert [s['visual'] for s in semantic]==['marker','reroute','conveyor','question']
physical=[{'title':'Exemple','text':text,'visual':'flow','labels':['Avant','Après']} for text in ['Déplier une feuille.','Un robot saisit un objet.','Amortir une charge.','Conclure.']]
plan_actions(physical)
assert [s['visual'] for s in physical]==['unfold','grasp','elastic','question']
scenes=[{'title':'Un exemple','text':'','visual':kind,'labels':['Départ','Arrivée','Explication']} for kind in ACTIONS]
with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp)
 (out/'Chronologie.json').write_text(json.dumps([{'start':i*5,'end':i*5+4.8} for i in range(len(scenes))]))
 (out/'Mots-alignes.json').write_text('{"words":[]}')
 for theme in ['dark','light']:
  for aspect in ['reel','standard']:
   film=Film(out,{'theme':theme,'format':aspect,'title':'Démonstration'},{'scenes':scenes});film.duration=len(scenes)*5
   for i in range(len(scenes)):
    a=film.frame(i*5+.3);b=film.frame(i*5+3.5)
    assert np.mean(np.abs(a.astype(float)-b.astype(float)))>.01
print('OK: unique planning up to catalogue capacity, closing reserved, nineteen actions; dark/light, both formats, movement.')
