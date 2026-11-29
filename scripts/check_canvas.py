"""Real Chromium: eight directions, twenty-seven diagrams, two layouts, local media export."""
import sys,json,tempfile,os,subprocess
import imageio_ffmpeg
from pathlib import Path
import numpy as np,soundfile as sf
from PIL import Image
from moviepy import VideoFileClip
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'studio'))
from renderer_canvas import canvas_page,payload_for
from renderer import render
from scene_actions import VISUALS
from lemo_math import gear_points,mesh_angle,explode_of,ik_point,fold_scale
from batches import BatchRequest,validate_batch
from social_assets import make_thumbnail

with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp);kinds=list(VISUALS)
 data={'scenes':[{'title':'Comprendre le changement','text':'Un exemple pour comprendre.','visual':kind,'labels':['Observation','Action','Résultat']} for kind in kinds]}
 (out/'Chronologie.json').write_text(json.dumps([{'start':i*5,'end':i*5+4.7} for i in range(len(kinds))]),encoding='utf-8')
 (out/'Mots-alignes.json').write_text(json.dumps({'words':[{'cue':0,'text':'Comprendre','start':0,'end':4}]}),encoding='utf-8')
 for theme,alias in [('isometrique','scènes isométriques'),('tableau','tableau blanc'),('swiss','Swiss Motion'),('blueprint','Blueprint'),('pictogrammes','pictogrammes animés'),('chaine','chaîne de production'),('personnages','personnages dessinés'),('metro','plan de métro')]:
  items,_=validate_batch(BatchRequest(csv=f'titre;description;charte;voix\nUn exemple;Une description suffisamment longue;{alias};duo'))
  assert items[0]['theme']==theme and items[0]['voice']=='Duo-Homme-Femme'
  for aspect in ['reel','standard']:
   cfg={'theme':theme,'format':aspect,'title':'Une nouvelle direction'};payload=payload_for(out,cfg,data,len(kinds)*5)
   with canvas_page(payload) as (page,errors):
    # Verify extracted JS and Python ports agree, including staggered assembly.
    actual=page.evaluate("""async()=>{const m=await import('./vendor/lemo/mechanics.js');return {points:m.gearPts(350,370,24,10,.4),angle:m.meshAngle(.4,24,16,[350,370],[550,370]),explode:[0,.4,1].map(p=>m.explodeOf('big',p))};}""")
    assert np.allclose(actual['points'],gear_points(350,370,24,10,.4))
    assert np.isclose(actual['angle'],mesh_angle(.4,24,16,[350,370],[550,370]))
    assert np.allclose(actual['explode'],[explode_of('big',p) for p in [0,.4,1]])
    physical=page.evaluate("""async()=>{const m=await import('./vendor/lemo/motion.js');return {elbow:m.ik([250,300,0],[650,320,0],220,220,[0,-1,0]),fold:[0,.25,.5,.75,1].map(p=>m.foldS(p)),curve:m.noodle([160,350],[500,520],22,16,22)};}""")
    assert np.allclose(physical['elbow'],ik_point([250,300,0],[650,320,0],220,220,[0,-1,0]))
    assert np.allclose(physical['fold'],[fold_scale(p) for p in [0,.25,.5,.75,1]])
    assert np.isfinite(physical['curve']).all()
    for i,kind in enumerate(kinds):
     shots=[]
     for dt in [.45,2.8]:
      page.evaluate('t=>window.render(t)',i*5+dt);assert not errors,errors
      bounds=page.evaluate('window.TEXTS()')
      w,h=(1080,1920) if aspect=='reel' else (1920,1080)
      assert bounds and all(b['x0']>=0 and b['y0']>=0 and b['x1']<=w and b['y1']<=h for b in bounds),(theme,aspect,kind,bounds)
      shots.append(page.screenshot(type='jpeg'))
     assert shots[0]!=shots[1],(theme,kind)
    for kind in ['marker','reroute','conveyor','unfold','grasp','elastic']:
     t=kinds.index(kind)*5+2.8
     page.evaluate('t=>window.render(t)',t);first=page.screenshot(type='jpeg')
     page.evaluate('window.render(0)');page.evaluate('t=>window.render(t)',t)
     assert first==page.screenshot(type='jpeg'),(theme,kind,'seek must be deterministic')
    path=page.evaluate("""async()=>{const m=await import('./vendor/lemo/routes.js');const p=m.rounded([[300,400],[410,230],[630,230],[740,400],[870,400]],35);return {total:p.total,start:m.pointAt(p,0),end:m.pointAt(p,p.total)};}""")
    assert path['total']>500 and path['start']==[300,400] and path['end']==[870,400]
    page.screenshot(path=str(out/'Poster.jpg'))
   for vertical in [True,False]:assert make_thumbnail(out,cfg,{'thumbnail_text':'Comprendre le changement'},vertical).exists()
  sf.write(out/'Narration.wav',np.sin(2*np.pi*220*np.arange(14400)/24000)*.1,24000)
  os.environ['STUDIO_VIDEO_CODEC']='libx264'
  progress=[];render(out,{'theme':theme,'format':'reel'},data,progress.append)
  with VideoFileClip(str(out/'Video.mp4')) as clip:
   assert clip.size==[1080,1920] and clip.audio is not None and .5<clip.duration<.8
   pcm=subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(out/'Video.mp4'),'-vn','-f','s16le','-ac','1','-ar','24000','pipe:1'],creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   assert len(pcm)>20000 and np.max(np.abs(np.frombuffer(pcm,dtype=np.int16).astype(float)))>650
  assert progress[-1]==100 and progress==sorted(progress)
  print('OK:',theme,'aliases, 27 diagrams, 2 formats, text bounds, motion, thumbnails, H.264/AAC',flush=True)
