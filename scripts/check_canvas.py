"""Real Chromium: eight directions, eight diagrams, two layouts, local media export."""
import sys,json,tempfile,os,subprocess
import imageio_ffmpeg
from pathlib import Path
import numpy as np,soundfile as sf
from PIL import Image
from moviepy import VideoFileClip
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'studio'))
from renderer_canvas import canvas_page,payload_for
from renderer import render
from batches import BatchRequest,validate_batch
from social_assets import make_thumbnail

with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp);kinds=['flow','cycle','compare','steps','target','people','chart','question']
 data={'scenes':[{'title':'Comprendre le changement','text':'Un exemple pour comprendre.','visual':kind,'labels':['Observation','Action','Résultat']} for kind in kinds]}
 (out/'Chronologie.json').write_text(json.dumps([{'start':i*5,'end':i*5+4.7} for i in range(8)]),encoding='utf-8')
 (out/'Mots-alignes.json').write_text(json.dumps({'words':[{'cue':0,'text':'Comprendre','start':0,'end':4}]}),encoding='utf-8')
 for theme,alias in [('isometrique','scènes isométriques'),('tableau','tableau blanc'),('swiss','Swiss Motion'),('blueprint','Blueprint'),('pictogrammes','pictogrammes animés'),('chaine','chaîne de production'),('personnages','personnages dessinés'),('metro','plan de métro')]:
  items,_=validate_batch(BatchRequest(csv=f'titre;description;charte;voix\nUn exemple;Une description suffisamment longue;{alias};duo'))
  assert items[0]['theme']==theme and items[0]['voice']=='Duo-Homme-Femme'
  for aspect in ['reel','standard']:
   cfg={'theme':theme,'format':aspect,'title':'Une nouvelle direction'};payload=payload_for(out,cfg,data,40)
   with canvas_page(payload) as (page,errors):
    for i,kind in enumerate(kinds):
     shots=[]
     for dt in [.45,2.8]:
      page.evaluate('t=>window.render(t)',i*5+dt);assert not errors,errors
      bounds=page.evaluate('window.TEXTS()')
      w,h=(1080,1920) if aspect=='reel' else (1920,1080)
      assert bounds and all(b['x0']>=0 and b['y0']>=0 and b['x1']<=w and b['y1']<=h for b in bounds),(theme,aspect,kind,bounds)
      shots.append(page.screenshot(type='jpeg'))
     assert shots[0]!=shots[1],(theme,kind)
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
  print('OK:',theme,'aliases, 8 diagrams, 2 formats, text bounds, motion, thumbnails, H.264/AAC',flush=True)
