"""Semantic action selection and both original Pillow directions."""
import sys,json,tempfile
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'studio'))
from scene_actions import ACTIONS,plan_actions
from renderer import Film
texts=['On transmet le dossier au collègue.','Choisir un chemin selon le contexte.','Réparer la liaison avant de continuer.','Observer le détail pour comprendre.','Arbitrer le compromis entre les contraintes.','Écouter une explication simple.','Corriger le problème pour conclure.']
scenes=[{'title':'Un exemple','text':s,'visual':'flow','labels':['Départ','Arrivée']} for s in texts]
changes=plan_actions(scenes)
assert [s['visual'] for s in scenes]==[*ACTIONS,'flow','flow']
assert len(changes)==5
with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp)
 (out/'Chronologie.json').write_text(json.dumps([{'start':i*5,'end':i*5+4.8} for i in range(7)]))
 (out/'Mots-alignes.json').write_text('{"words":[]}')
 for theme in ['dark','light']:
  for aspect in ['reel','standard']:
   film=Film(out,{'theme':theme,'format':aspect,'title':'Démonstration'},{'scenes':scenes});film.duration=35
   for i in range(5):
    a=film.frame(i*5+.3);b=film.frame(i*5+3.5)
    assert np.mean(np.abs(a.astype(float)-b.astype(float)))>.01
print('OK: five semantic actions, unrelated text and closing preserved; dark/light, both formats, movement.')
