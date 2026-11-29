"""Local, fixed Canvas templates. Only trusted shipped JavaScript is executed."""
import json,math,subprocess,threading
from pathlib import Path
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
import imageio_ffmpeg
from moviepy import AudioFileClip
from encoding import encoder

THEMES={'isometrique','tableau','swiss','blueprint','pictogrammes','chaine','personnages','metro'}
ROOT=Path(__file__).resolve().parent/'canvas'

class Assets(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

@contextmanager
def canvas_page(payload):
    from playwright.sync_api import sync_playwright,Error
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Assets,directory=str(ROOT)))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    origin=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as pw:
            try:browser=pw.chromium.launch(headless=True)
            except Error as exc:raise RuntimeError('Moteur Canvas indisponible. Relancer Installer.ps1 ou exécuter le Python du studio avec -m playwright install chromium.') from exc
            try:
                w,h=(1080,1920) if payload['format']=='reel' else (1920,1080)
                page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
                # No CDN, remote fonts, telemetry, or uploaded narration. Assets only.
                page.route('**/*',lambda route:route.continue_() if urlsplit(route.request.url).netloc==urlsplit(origin).netloc else route.abort())
                errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
                page.goto(origin+'/index.html',wait_until='networkidle')
                page.wait_for_function('window.READY===true',timeout=15000)
                page.evaluate('data=>window.setup(data)',payload)
                yield page,errors
            finally:browser.close()
    finally:
        server.shutdown();server.server_close();thread.join(timeout=3)

def payload_for(out,config,data,duration):
    words=json.loads((out/'Mots-alignes.json').read_text(encoding='utf-8'))['words'];groups=[]
    for k in range(len(data['scenes'])):
        ws=[word for word in words if word['cue']==k]
        groups.extend(ws[i:i+3] for i in range(0,len(ws),3))
    return {'theme':config['theme'],'format':config['format'],'duration':duration,'scenes':data['scenes'],
            'timing':json.loads((out/'Chronologie.json').read_text(encoding='utf-8')),'groups':groups}

def render(out,config,data,progress):
    with AudioFileClip(str(out/'Narration.wav')) as audio:duration=audio.duration
    payload=payload_for(out,config,data,duration);codec,params=encoder()
    tmp=out/'Video-canvas-temp.mp4';process=None
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y',
         '-f','image2pipe','-vcodec','mjpeg','-r','30','-i','pipe:0','-i',str(out/'Narration.wav'),
         '-map','0:v:0','-map','1:a:0','-c:v',codec,*params,'-c:a','aac','-b:a','192k','-t',str(duration),str(tmp)]
    try:
        with canvas_page(payload) as (page,errors), (out/'Rendu-canvas.log').open('wb') as log:
            process=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log,
                                     creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            last=-1;total=math.ceil(duration*30)
            for i in range(total):
                page.evaluate('t=>window.render(t)',i/30)
                if errors:raise RuntimeError('Animation Canvas : '+errors[0])
                process.stdin.write(page.screenshot(type='jpeg',quality=95))
                pct=int((i+1)/total*100)
                if pct>=last+2:progress(pct);last=pct
            process.stdin.close()
            if process.wait(timeout=180)!=0:raise RuntimeError('Échec du rendu Canvas. Voir Rendu-canvas.log.')
        tmp.replace(out/'Video.mp4');progress(100)
    finally:
        if process and process.poll() is None:process.kill();process.wait(timeout=10)
        if tmp.exists():tmp.unlink()
