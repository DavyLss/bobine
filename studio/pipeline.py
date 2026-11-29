from pathlib import Path
import sys,json,re,difflib,unicodedata,subprocess,traceback
import requests,numpy as np,soundfile as sf
from faster_whisper import WhisperModel
from config import ROOT,MODELS,VOICE,VOICE_PYTHON,OLLAMA_URL,OLLAMA_MODEL
from narration import DUO_ID,speaker_ids,reference_hashes
HERE=Path(__file__).resolve().parent
def emit(stage,message,progress,**extra):print('@studio '+json.dumps(dict(stage=stage,message=message,progress=progress,**extra),ensure_ascii=False),flush=True)
def norm(s):return re.sub('[^a-z0-9]','', ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c)))
def stamp(s):
    ms=round(s*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def editorial_issues(scenes):
    """Spot conspicuous repetition, keeping necessary technical vocabulary."""
    tokens=[re.findall(r"[a-zà-ÿ]+",str(scene.get('text','')).lower()) for scene in scenes]
    starts=[' '.join(words[:3]) for words in tokens if len(words)>=3]
    issues=[]
    if any(starts.count(start)>2 for start in starts):issues.append('Varier les débuts de phrases : une même amorce revient plus de deux fois.')
    team=sum(words.count('équipe')+words.count('équipes') for words in tokens)
    if team>max(3,len(scenes)//3):issues.append(f'Le mot équipe revient {team} fois. Alléger les sujets répétitifs sans empiler des synonymes.')
    for i,words in enumerate(tokens):
        if any(len(words)>=10 and len(previous)>=10 and difflib.SequenceMatcher(None,previous,words,autojunk=False).ratio()>.78 for previous in tokens[:i]):
            issues.append('Deux plans reformulent presque la même phrase : faire avancer le propos.');break
    return issues

def scenario_issues(scenes,config,count,budget):
    words=sum(len(s.get('text','').split()) for s in scenes)
    issues=editorial_issues(scenes)
    if config.get('voice')==DUO_ID:
        if any(re.search(r'\b(?:de|du|des|le|la|les|un|une|et|mais|pour|avec|à|au|aux|en|dans|sur)[.!?…]*$',s.get('text','').strip(),re.I) for s in scenes):issues.append('Terminer chaque phrase : une réplique reste coupée sur un mot de liaison.')
        if any(re.search(r'\b(?:animateur|animatrice)\b',s.get('text',''),re.I) for s in scenes):issues.append('Écrire des paroles directes, sans animateur/animatrice dans text, sans narrateur externe ni noms de rôles.')
    unsupported=set(re.findall(r'\d+(?:[.,]\d+)?',' '.join(s.get('text','') for s in scenes)))-set(re.findall(r'\d+(?:[.,]\d+)?',config['title']+' '+config['description']))
    if unsupported:issues.append('Retirer les chiffres absents du brief : '+', '.join(sorted(unsupported))+'. Ne promettre aucun délai de résolution.')
    if not .7*budget<=words<=1.35*budget:issues.append(f'{words} mots actuellement : viser {budget} mots sans redites.')
    if len(scenes)!=count:issues.append(f'Produire exactement {count} plans.')
    if any(not 5<=len(s.get('text','').split())<=45 for s in scenes):issues.append('Respecter 5 à 45 mots par passage.')
    return words,issues

def sentence_condensation(data,config,budget):
    """Conservative fallback: whole existing sentences, never a word/character slice.

    Keep opening/closing plans, each plan's first idea, questions and explicit
    contrasts. If these do not fit, leave the editorial failure visible.
    """
    units=[];chosen=[]
    for i,scene in enumerate(data['scenes']):
        parts=re.split(r'(?<=[.!?…])\s+(?=[A-ZÀ-Ý«“])',scene['text'].strip())
        if any(not re.search(r'[.!?…][»”"\']?$',p) for p in parts):return None
        keep=set(range(len(parts))) if i in [0,len(data['scenes'])-1] else {0}
        keep.update(j for j,p in enumerate(parts) if '?' in p or re.search(r'\b(?:mais|cependant|pourtant|toutefois|sauf|attention)\b',p,re.I))
        while sum(len(parts[j].split()) for j in keep)<5:
            missing=next((j for j in range(len(parts)) if j not in keep),None)
            if missing is None:return None
            keep.add(missing)
        units.append(parts);chosen.append(keep)
    def candidate():return [{**s,'text':' '.join(p for j,p in enumerate(parts) if j in keep)} for s,parts,keep in zip(data['scenes'],units,chosen)]
    scenes=candidate();words=sum(len(s['text'].split()) for s in scenes)
    if words>1.35*budget or any(len(s['text'].split())>45 for s in scenes):return None
    # Add remaining sentences in rounds across plans, keeping their original order.
    for j in range(max(map(len,units))):
        for i,parts in enumerate(units):
            if j>=len(parts) or j in chosen[i]:continue
            size=len(parts[j].split());current=sum(len(parts[k].split()) for k in chosen[i])
            if words+size<=budget and current+size<=45:chosen[i].add(j);words+=size
    scenes=candidate();_,issues=scenario_issues(scenes,config,len(scenes),budget)
    return {**data,'scenes':scenes} if not issues else None

def compress_scenario(data,config,budget,out,reviews):
    """Length-only repair: immutable plans/visuals, complete rewrites, bounded retries."""
    scenes=data['scenes'];count=len(scenes)
    quotas=[budget//count+(i<budget%count) for i in range(count)]
    original=[s['text'] for s in scenes]
    problems=[]
    for retry in range(2):
        # Tight JSON character caps can force an otherwise fluent model to stop mid-word.
        # Word budgets are verified after generation; the schema leaves room to finish.
        fields={f'plan_{i+1}':{'type':'string','minLength':15,'maxLength':600,'description':f'Une phrase complète, au maximum {quota} mots.'} for i,quota in enumerate(quotas)}
        schema={'type':'object','properties':fields,'required':list(fields),'additionalProperties':False}
        prompt=f'''Raccourcis cette narration française à environ {budget} mots AU TOTAL. Ne fais pas une nouvelle vidéo.
Conserve dans chaque plan son idée essentielle, ses causes, ses nuances et sa place dans le raisonnement. Garde l'accroche et la conclusion utile. Reformule avec des phrases complètes, sans couper une phrase ou un mot, sans inventer de faits ni de chiffres. Aucun remplissage ni nom d'animateur. Si c'est un dialogue, conserve qui pose la question et qui répond.
Écris UNE SEULE phrase complète par plan. Réécris-la plus simplement, ne recopie pas les premières phrases du texte. Respecte le plafond de mots indiqué pour CHAQUE plan, au minimum 5 mots par plan. Les titres et illustrations sont déjà conservés et ne doivent pas être renvoyés.
Retourne seulement les champs plan_1, plan_2, etc., chacun contenant les paroles raccourcies.
'''+json.dumps([{'champ':f'plan_{i+1}','maximum_mots':quotas[i],'texte':text} for i,text in enumerate(original)],ensure_ascii=False)
        if problems:prompt+='\nCorrection de la tentative précédente : '+' '.join(problems)
        emit('scenario',f'Ajustement de la durée : condensation plan par plan vers {budget} mots (essai {retry+1}/2)…',13+retry)
        response=requests.post(OLLAMA_URL+'/api/chat',json={'model':OLLAMA_MODEL,'messages':[{'role':'system','content':'Tu es un éditeur français. Tu condenses sans changer les faits. Respecte les budgets par plan et termine toutes les phrases.'},{'role':'user','content':prompt}],'stream':False,'think':False,'format':schema,'keep_alive':0,'options':{'temperature':.2,'num_predict':3500,'num_ctx':8192}},timeout=(5,300))
        response.raise_for_status();rewrites=json.loads(response.json()['message']['content'])
        candidate=[{**scene,'text':str(rewrites.get(f'plan_{i+1}','')).strip()} for i,scene in enumerate(scenes)]
        words,problems=scenario_issues(candidate,config,count,budget)
        if any(not re.search(r'[.!?…][»”"\']?$',s['text']) or re.search(r'\b(?:de|du|des|le|la|les|un|une|et|mais|pour|avec|à|au|aux|en|dans|sur)[.!?…]*$',s['text'],re.I) for s in candidate):problems.append('Terminer chaque passage par une phrase complète et ponctuée.')
        reviews.append({'attempt':len(reviews)+1,'phase':'condensation','words':words,'target_words':budget,'issues':problems,'scenes':candidate})
        (out/'Relecture.json').write_text(json.dumps(reviews,ensure_ascii=False,indent=2),encoding='utf-8')
        if not problems:return {**data,'scenes':candidate}
    fallback=sentence_condensation(data,config,budget)
    if fallback:
        words,_=scenario_issues(fallback['scenes'],config,count,budget)
        emit('scenario',f'Durée ajustée : {words} mots, en conservant des phrases complètes du scénario.',15)
        reviews.append({'attempt':len(reviews)+1,'phase':'condensation_par_phrases','words':words,'target_words':budget,'issues':[],'scenes':fallback['scenes']})
        (out/'Relecture.json').write_text(json.dumps(reviews,ensure_ascii=False,indent=2),encoding='utf-8')
        return fallback
    raise ValueError('La narration reste trop longue ou incomplète après condensation ciblée. '+' '.join(problems))

def scenario(config,out):
    duo=config.get('voice')==DUO_ID
    count=max(3,min(16,round(config['duration']/8)))
    if duo:count=max(4,count+count%2)
    budget=round((config['duration']-count*(.35 if duo else .65))*2.2)
    schema={'type':'object','properties':{'scenes':{'type':'array','minItems':count,'maxItems':count,'items':{'type':'object','properties':{'title':{'type':'string'},'text':{'type':'string'},'visual':{'type':'string','enum':['flow','cycle','compare','steps','target','people','chart','question']},'labels':{'type':'array','items':{'type':'string'},'minItems':2,'maxItems':3}},'required':['title','text','visual','labels']}}},'required':['scenes']}
    # A character minimum proportional to the duration encouraged needless padding.
    schema['properties']['scenes']['items']['properties']['text'].update(minLength=20,maxLength=800)
    schema['properties']['scenes']['items']['properties']['title']['maxLength']=70
    prompt=f'''Crée une vidéo pédagogique en français accessible. Sujet : {config['title']}.
Description fournie par l'utilisateur : {config['description']}
Durée cible {config['duration']} secondes, environ {budget} mots de narration AU TOTAL, {count} plans.
Ouvre par une accroche concrète, explique simplement avec un exemple, termine par une action utile. Chaque texte est prêt à être lu, sans titres, markdown ni didascalies. Ne pas inventer de chiffres ou de références. Ne pas ajouter de publicité. Respecte les relations de cause et conséquence. Une résolution doit montrer une action corrective. Ne promets pas de supprimer tous les risques.
Chaque plan a un title court (maximum 35 caractères), text d'environ {round(budget/count)} mots (5 à 45 autorisés, le budget total prime), un visual pertinent, et 2 ou 3 labels courts (maximum 18 caractères chacun) à afficher dans l'illustration. Les labels ne sont pas des phrases de narration.
flow=élément qui traverse des étapes, cycle=retour d'information, compare=deux situations, steps=étapes successives, target=objectif atteint, people=collaboration, chart=comparaison illustrative non chiffrée, question=question/action finale.
Ne pas choisir la même illustration pour plus de deux plans. Le dernier plan utilise question. Ne fournis que le JSON conforme au schéma : {json.dumps(schema)}'''
    prompt+='''
RÈGLES ÉDITORIALES PRIORITAIRES : écris comme un créateur qui maîtrise son sujet et le raconte à une personne curieuse. Travaille le fond avant les formulations : une idée centrale précise, une confusion à lever, un mécanisme expliqué et une nuance utile.
Ouvre directement par une tension, une question précise ou une conséquence concrète. Évite les amorces automatiques « L'équipe », « Aujourd'hui nous allons » et « Imaginez un monde ». Pas de slogans ni de faux suspense.
Suis UN exemple cohérent : mêmes personnages, faits et chronologie. Accroche, problème, explication, action, conséquence, nuance puis conclusion utile. Chaque plan apporte une information nouvelle ou fait avancer l'action. Ne recommence pas le problème après sa résolution et ne redis pas les bénéfices avec des mots différents.
Contrainte de style : le mot « équipe » ne doit apparaître que DEUX FOIS maximum dans toute la narration. Aucun passage ne commence par « L'équipe ». Fais des actions et des objets concrets les sujets des phrases, au lieu de renommer le collectif. Varie les constructions et les débuts de phrases. Évite de nommer « l'équipe » à chaque plan ; privilégie les actions, un personnage identifié et des pronoms clairs. Conserve les termes techniques utiles, explique-les, sans synonymes artificiels.
Ton oral et naturel, phrases de longueurs variées, transitions liées au raisonnement, adresse ponctuelle au spectateur. Termine par une action spécifique issue de l'exemple, sans récapitulation supplémentaire ni « c'est maintenant ».
Vérifie les causes et conséquences, les limites et les confusions possibles. N'invente pas de chiffres ni de résultats garantis. Les consignes de rédaction ne doivent pas être récitées dans la narration.
La longueur de chaque passage doit surtout répartir le budget total de mots : 5 à 45 mots autorisés, et pas de remplissage pour atteindre la durée.'''
    editor={'role':'system','content':"Tu es un auteur de vulgarisation. Raconte un seul exemple cohérent, avec une vraie progression : problème, mécanisme, action, résultat et nuance. Chaque plan apporte un élément nouveau. Écris pour être entendu, pas comme une fiche de cours. Varie les débuts. Limite le mot équipe à deux occurrences et ne commence pas les phrases par L’équipe : privilégie les actions, un personnage nommé et les pronoms clairs, sans remplacer équipe par un synonyme à chaque phrase. N’invente ni chiffres ni promesses de rapidité. Pas de répétition des bénéfices, pas de conclusion générique. Respecte le JSON demandé."}
    if 'blameless' in (config['title']+' '+config['description']).lower():
        # Curated grounding, available offline: https://sre.google/sre-book/postmortem-culture/
        prompt+='\nFond à respecter pour ce sujet : après un incident, reconstituer les faits et les informations disponibles au moment des décisions, chercher les facteurs contributifs dans le système, puis attribuer et suivre des actions préventives concrètes. Absence de blâme ne veut pas dire absence de responsabilité. Ne pas réduire ce concept à partager les logs ou corriger plus vite. Aucun délai de résolution garanti.'
    if duo:
        prompt+=f'\nChaque réplique vise {round(budget/count)} mots, pour {budget} mots dans tout l’échange.'
        prompt+='\nMODE DUO : écris un vrai échange entre un animateur et une animatrice, une réplique par plan. Les plans impairs sont dits par l’animateur, les plans pairs par l’animatrice. Chaque réplique répond à la précédente, rebondit, questionne ou apporte une nuance. Les deux expliquent et posent des questions, sans rôle stéréotypé. Phrases courtes et orales, un seul exemple partagé et une conclusion commune. Évite deux monologues alternés, les salutations, les noms des locuteurs dans text, les didascalies et les acquiescements de remplissage. Garde le même budget total : la durée ne double pas.'
        editor['content']="Tu écris le dialogue oral de deux présentateurs. Chaque champ text contient UNIQUEMENT les mots prononcés par UN seul interlocuteur, à la première ou deuxième personne. Jamais de narrateur externe, de nom de locuteur, de didascalie ni de phrase décrivant qui parle. Ne dis jamais « l’animateur », « l’animatrice », « il demande » ou « elle répond ». Les plans impairs sont les paroles de l’homme, les plans pairs celles de la femme. Une vraie question appelle une réponse puis un rebond. Exemple de forme : plan 1 text=On cherche un coupable, ou une explication ? plan 2 text=Une explication. Sinon, comment changer ce qui a rendu cette erreur possible ? Tu dois expliquer le sujet demandé, pas décrire des gens qui en parlent. Répliques courtes et naturelles, pas de remplissage. Respecte le budget total de mots et le JSON."
    messages=[editor,{'role':'user','content':prompt}];reviews=[]
    for attempt in range(3):
        response=requests.post(OLLAMA_URL+'/api/chat',json={'model':OLLAMA_MODEL,'messages':messages,'stream':False,'think':False,'format':schema,'keep_alive':0,'options':{'temperature':.5,'num_predict':5000,'num_ctx':8192}},timeout=(5,300))
        response.raise_for_status();data=json.loads(response.json()['message']['content']);scenes=data.get('scenes',[])
        words,issues=scenario_issues(scenes,config,count,budget)
        reviews.append({'attempt':attempt+1,'words':words,'issues':issues,'scenes':scenes})
        (out/'Relecture.json').write_text(json.dumps(reviews,ensure_ascii=False,indent=2),encoding='utf-8')
        # Always review the draft; allow one final targeted repair.
        if attempt>=1 and not issues:break
        if attempt==2:
            length_only=words>1.35*budget and len(scenes)==count and all('mots actuellement' in issue or issue=='Respecter 5 à 45 mots par passage.' for issue in issues)
            if length_only:
                data=compress_scenario(data,config,budget,out,reviews);scenes=data['scenes'];break
            raise ValueError('Le scénario nécessite encore une correction éditoriale après réécriture. '+' '.join(issues))
        emit('scenario','Relecture éditoriale : progression, rythme et répétitions…',12)
        messages=[editor,{'role':'user','content':prompt},{'role':'assistant','content':json.dumps(data,ensure_ascii=False)},{'role':'user','content':'Réécris ce brouillon en rédacteur en chef. Supprime les idées redondantes, corrige les contradictions et approfondis le mécanisme avec un seul exemple cohérent. Ne remplace pas simplement les mots par des synonymes. Conserve le format JSON et le budget de mots. Points à corriger : '+(' '.join(issues)+' IMPORTANT : réécris de zéro les phrases concernées. Si le mot équipe est signalé, ne l’utilise PLUS DU TOUT dans cette version : raconte les actions avec un personnage nommé et des pronoms clairs, sans multiplier les synonymes du collectif.' if issues else 'Affiner la progression pédagogique, la précision et le naturel oral.')}]
    if len(scenes)!=count:raise ValueError('Le modèle de texte n’a pas produit le nombre de plans demandé. Relancez la génération.')
    for scene in scenes:
        scene['title']=str(scene['title']).strip()[:70];scene['text']=str(scene['text']).strip()
        if not 5<=len(scene['text'].split())<=45:raise ValueError('Un passage du scénario est trop court ou trop long. Précisez la description et relancez.')
        if scene['visual'] not in schema['properties']['scenes']['items']['properties']['visual']['enum']:raise ValueError('Illustration non reconnue.')
        scene['labels']=[str(s).strip()[:24] for s in scene['labels'][:3]]
    # Retain a practical closing composition even when the small local model ignores it.
    scenes[-1]['visual']='question'
    for scene in scenes:
        scene['text']=re.sub(r'\bsans risque\b','en limitant les risques',scene['text'],flags=re.IGNORECASE)
        scene['text']=re.sub(r'\béviter toutes les erreurs\b','réduire les erreurs',scene['text'],flags=re.IGNORECASE)
    if duo:
        for scene,speaker in zip(scenes,speaker_ids(DUO_ID,scenes)):scene['speaker']=speaker
    data.update(title=config['title'],target_duration=config['duration'],voice=config.get('voice','Narrateur-Homme-01'),reference_sha256=reference_hashes(config.get('voice','Narrateur-Homme-01')))
    (out/'Scenario.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');return data
def voice(out,indices=None):
    exe=VOICE_PYTHON
    result=subprocess.run([str(exe),'-u',str(HERE/'voice.py'),str(out),*[str(i) for i in (indices or [])]],cwd=ROOT)
    if result.returncode:raise RuntimeError('La synthèse vocale locale a échoué. Le journal contient le détail.')
def recognize(model,path,text):
    segments,_=model.transcribe(str(path),language='fr',word_timestamps=True,beam_size=5,condition_on_previous_text=False)
    words=[w for segment in segments for w in segment.words if norm(w.word)]
    observed=''.join(norm(w.word) for w in words);match=difflib.SequenceMatcher(None,norm(text),observed,autojunk=False)
    return words,match
def align(out,data):
    model=WhisperModel(str(MODELS/'whisper-base'),device='cpu',compute_type='int8')
    checks=[];recognized=[];bad=[]
    for i,s in enumerate(data['scenes']):
        words,match=recognize(model,out/f'Phrase-{i+1:02}.wav',s['text']);recognized.append((words,match))
        if match.ratio()<.84 or not words:bad.append(i)
    if bad:
        emit('voice',f'Reprise de {len(bad)} passage(s) avec la même voix…',65);voice(out,bad)
        for i in bad:
            recognized[i]=recognize(model,out/f'Phrase-{i+1:02}.wav',data['scenes'][i]['text'])
    sr=24000;cursor=.25;parts=[np.zeros(round(cursor*sr))];timing=[];entries=[]
    for i,(scene,(ws,match)) in enumerate(zip(data['scenes'],recognized)):
        ratio=match.ratio();checks.append({'index':i,'agreement':ratio,'transcript':' '.join(w.word for w in ws)})
        if ratio<.84 or not ws:
            (out/'Controle-texte.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
            raise ValueError(f'Le texte du passage {i+1} n’est pas suffisamment reconnu après reprise. Relancez avec une formulation plus simple.')
        audio,rate=sf.read(out/f'Phrase-{i+1:02}.wav');assert rate==sr
        left=max(0,ws[0].start-.1);right=min(len(audio)/sr,ws[-1].end+.18);clip=audio[round(left*sr):round(right*sr)].copy()
        active=clip[np.abs(clip)>.008]
        if len(active)<sr*.15:raise ValueError(f'Le passage {i+1} ne contient pas de parole exploitable.')
        clip*=np.clip(.105/np.sqrt(np.mean(active**2)),.65,1.7);peak=np.max(np.abs(clip))
        if peak>.88:clip*=.88/peak
        fade=min(round(.006*sr),len(clip)//2);clip[:fade]*=np.linspace(0,1,fade);clip[-fade:]*=np.linspace(1,0,fade);duration=len(clip)/sr
        tokens=[]
        for word in scene['text'].split():
            if norm(word):tokens.append(word)
            elif tokens:tokens[-1]+=' '+word
        mapping={a+k:b+k for a,b,n in match.get_matching_blocks() for k in range(n)};owners=[j for j,w in enumerate(ws) for _ in norm(w.word)];offset=0
        for j,word in enumerate(tokens):
            chars=[owners[mapping[n]] for n in range(offset,offset+len(norm(word))) if n in mapping];offset+=len(norm(word))
            a=ws[chars[0]].start-left if chars else duration*j/len(tokens);b=ws[chars[-1]].end-left if chars else duration*(j+1)/len(tokens)
            a=max(0,min(duration-.04,a));b=max(a+.04,min(duration,b));entries.append({'cue':i,'text':word,'start':cursor+a,'end':cursor+b})
        timing.append({'start':cursor,'end':cursor+duration,'text':scene['text'],**({'speaker':scene['speaker']} if scene.get('speaker') else {})});pause=(.3 if data.get('voice')==DUO_ID else .6) if i<len(data['scenes'])-1 else 1.1
        parts.extend([clip,np.zeros(round(pause*sr))]);cursor+=duration+pause
    sf.write(out/'Narration.wav',np.concatenate(parts),sr,subtype='PCM_16')
    for name,value in [('Chronologie.json',timing),('Mots-alignes.json',{'words':entries}),('Controle-texte.json',checks)]:
        (out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'Sous-titres.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(t["start"])} --> {stamp(t["end"])}\n{t["text"]}' for i,t in enumerate(timing)),encoding='utf-8')
    return cursor
def main(out):
    config=json.loads((out/'Request.json').read_text(encoding='utf-8'))
    emit('scenario','Écriture du scénario et choix des illustrations…',5)
    data=scenario(config,out);emit('voice',f'Scénario prêt · {len(data["scenes"])} plans. Chargement de la voix…',16,scene_count=len(data['scenes']))
    voice(out);emit('alignment','Vérification de la parole et alignement des sous-titres…',65)
    duration=align(out,data);emit('render','Préparation des animations…',74,actual_duration=round(duration,2))
    from renderer import render
    render(out,config,data,lambda p:emit('render',f'Rendu vidéo · {p} % des images',74+round(p*.23)))
    emit('verify','Contrôle de la vidéo et du son…',98)
    from moviepy import VideoFileClip
    from PIL import Image
    with VideoFileClip(str(out/'Video.mp4')) as clip:
        expected=[1080,1920] if config['format']=='reel' else [1920,1080]
        assert clip.size==expected and clip.audio is not None and abs(clip.duration-duration)<.15
        a=clip.audio.to_soundarray(fps=24000);peak=float(np.max(np.abs(a)));assert np.isfinite(a).all() and .03<peak<1
        Image.fromarray(clip.get_frame(min(2,clip.duration/2))).save(out/'Poster.jpg',quality=90)
        verification={'duration':clip.duration,'size':clip.size,'fps':clip.fps,'audio_peak':peak,'reference_sha256':data['reference_sha256'],'scope':'Contrôles techniques et transcription. Le scénario IA et le naturel de la voix restent à relire et écouter avant publication.'}
    (out/'Verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
    warning=''
    emit('metadata','Titre, description, hashtags et miniatures · génération locale…',99)
    try:
        from social_assets import create
        create(out,config,data)
    except Exception as error:
        (out/'Publication-Erreur.txt').write_text(str(error),encoding='utf-8')
        warning='Vidéo prête, mais le kit de publication local a échoué. Le régénérer avant tout envoi.'
    if abs(duration-config['duration'])>max(8,config['duration']*.25):warning=(warning+' La durée réelle s’écarte de la cible ; le débit de la voix et les pauses ont été conservés.').strip()
    emit('done','Vidéo prête.',100,actual_duration=round(duration,2),warning=warning)
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    try:main(out)
    except Exception as e:
        (out/'error.txt').write_text(str(e),encoding='utf-8');traceback.print_exc();sys.exit(1)
