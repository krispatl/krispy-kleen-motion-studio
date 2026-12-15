import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import datetime,timezone
import json
import logging
import os
from pathlib import Path
import threading
import subprocess
import uuid
import zipfile
import cv2
import numpy as np
from fastapi import FastAPI,UploadFile,File,Form,HTTPException,Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from .engines import ROOT,DATA,PoseEngine,status,run_sam
from .motion import solve,export,NAMES,OFFSETS,PARENTS,fk
from .details import FaceEngine,prepare_details
from .video import FrameSampler

DATA.mkdir(parents=True,exist_ok=True); TAKES=DATA/'takes'; TAKES.mkdir(exist_ok=True)
executor=ThreadPoolExecutor(max_workers=1); jobs={}; cancels={}; lock=threading.RLock()
MAX_UPLOAD=2*1024**3

class Options(BaseModel):
    engine:str='mediapipe'
    fps:int=Field(24,ge=5,le=60)
    start:float=Field(0,ge=0,le=600)
    end:float=Field(0,ge=0,le=600)
    smoothing:float=Field(.08,ge=0,le=.5)
    in_place:bool=True
    mirror:bool=False
    loop:bool=False
    hands:bool=True
    face:bool=True
    body:bool=True
    crop:list[float]=[0,0,1,1]

def write_job(job):
    with lock:
        path=TAKES/job['id']/'take.json'; tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(job,allow_nan=False),encoding='utf-8'); os.replace(tmp,path)

def update(id,**values):
    with lock: jobs[id].update(values); write_job(jobs[id])

def process(id):
    folder=TAKES/id; job=jobs[id]; cancel=cancels[id]; cap=None; engine=None;face_engine=None
    try:
        if cancel.is_set(): raise InterruptedError()
        update(id,status='processing',progress=.02,message='Opening source')
        opt=Options(**job['options'])
        # MediaRecorder WebM often omits duration; normalize every source to browser-friendly H.264.
        import imageio_ffmpeg
        update(id,message='Preparing video for capture')
        with (folder/'decode.log').open('w') as log:
            decoder=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-nostdin','-i',str(folder/job['source']),
                '-t','600','-an','-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2','-c:v','libx264','-preset','fast','-crf','18',
                '-fps_mode','cfr','-movflags','+faststart',str(folder/'decoded.mp4')],stdout=log,stderr=subprocess.STDOUT)
            try:
                while decoder.poll() is None:
                    if cancel.wait(.2): decoder.terminate();decoder.wait(timeout=10);raise InterruptedError()
                if decoder.returncode:raise ValueError('Video decoding failed. Try a standard MP4 or WebM file; see decode.log.')
            finally:
                if decoder.poll() is None:decoder.kill();decoder.wait()
        cap=cv2.VideoCapture(str(folder/'decoded.mp4'))
        rate=cap.get(cv2.CAP_PROP_FPS); count=cap.get(cv2.CAP_PROP_FRAME_COUNT)
        if not cap.isOpened() or not np.isfinite(rate) or rate<=0 or count<=0: raise ValueError('Cannot decode this video. Try MP4 H.264 or WebM.')
        duration=count/rate; end=min(opt.end or duration,duration)
        if end<=opt.start or end-opt.start>600: raise ValueError('Select a clip between 0.2 seconds and 10 minutes.')
        n=int(np.floor((end-opt.start)*opt.fps))
        if n<3 or n>18000: raise ValueError('Selected range must contain 3–18000 sampled frames. Reduce duration or FPS.')
        if not opt.body:
            identity=np.zeros((n,len(NAMES),4));identity[:,:,3]=1
            points=fk(identity,np.tile([0,1,0],(n,1)),OFFSETS);confidence=np.zeros(n);hand_tracked=[[False,False] for _ in range(n)]
        elif opt.engine=='sam':
            cap.release(); cap=None
            run_sam(folder/'decoded.mp4',folder/'raw.npz',{**opt.model_dump(),'end':end},lambda **v:update(id,**v),cancel)
            raw=np.load(folder/'raw.npz'); points=raw['points']; confidence=raw['confidence']
        else:
            engine=PoseEngine(opt.hands); points=[]; confidence=[];hand_tracked=[]
            x,y,cw,ch=opt.crop;sampler=FrameSampler(cap)
            for i in range(n):
                if cancel.is_set(): raise InterruptedError()
                bgr=sampler.at(opt.start+i/opt.fps)
                h,w=bgr.shape[:2]; bgr=bgr[int(y*h):int((y+ch)*h),int(x*w):int((x+cw)*w)]
                p,c,tracked=engine.predict(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB))
                points.append(p if p is not None else np.full((len(NAMES),3),np.nan)); confidence.append(c);hand_tracked.append(tracked)
                if i%5==0: update(id,progress=.05+.85*(i+1)/n,message=f'Extracting frame {i+1} / {n}')
            points=np.asarray(points); confidence=np.asarray(confidence)
            np.savez_compressed(folder/'raw.npz',points=points,confidence=confidence,fps=opt.fps)
        if cancel.is_set(): raise InterruptedError()
        if not (folder/'raw.npz').exists():np.savez_compressed(folder/'raw.npz',points=points,confidence=confidence,fps=opt.fps)
        face=[];face_names=[]
        if opt.engine=='sam' and opt.body:hand_tracked=[[opt.hands,opt.hands] for _ in range(n)]
        if opt.face:
            update(id,progress=.90,message='Capturing facial expressions')
            face_engine=FaceEngine()
            if cap:cap.release()
            cap=cv2.VideoCapture(str(folder/'decoded.mp4'))
            sampler=FrameSampler(cap)
            x,y,cw,ch=opt.crop
            for i in range(n):
                if cancel.is_set():raise InterruptedError()
                bgr=sampler.at(opt.start+i/opt.fps)
                h,w=bgr.shape[:2];rgb=cv2.cvtColor(bgr[int(y*h):int((y+ch)*h),int(x*w):int((x+cw)*w)],cv2.COLOR_BGR2RGB)
                face.append(face_engine.predict(rgb,round(i/opt.fps*1000)))
                if i%5==0:update(id,progress=.90+.02*(i+1)/n,message=f'Face frame {i+1} / {n}')
            face_names=face_engine.names
        else:face=[None]*n
        details=prepare_details(face,face_names,hand_tracked,opt.fps,opt.smoothing,opt.mirror,opt.loop)
        if not opt.body and not any(details['faceTracked']):raise ValueError('No face detected. Use a well-lit close-up with your face unobstructed.')
        update(id,progress=.92,message='Cleaning motion and writing animation')
        local,roots,offsets,positions,filled=solve(points,opt.fps,opt.smoothing,opt.in_place,opt.mirror,opt.loop)
        metadata={'engine':opt.engine if opt.body else 'face','sourceStart':opt.start,'sourceEnd':end,'smoothingSeconds':opt.smoothing,
                  'inPlace':opt.in_place,'mirrored':opt.mirror,'loopBlend':opt.loop,'gapFilledFrames':filled,
                  'meanVisibility':float(np.mean(confidence)) if opt.engine!='sam' else None,
                  'bodyEnabled':opt.body,'handsEnabled':opt.hands and opt.body,'faceEnabled':opt.face,'faceCoverage':float(np.mean(details['faceTracked'])),
                  'handCoverage':np.mean(details['handsTracked'],axis=0).tolist(),
                  'limitations':'Monocular estimated motion. Fingers need visible hands; SAM hand presence is inferred, not detector confidence. Face scores are estimates and require matching blendshapes on the character.'}
        export(folder,job['name'],opt.fps,local,roots,offsets,positions,metadata,details)
        if cancel.is_set(): raise InterruptedError()
        files=['motion.bvh','motion.gltf','motion.json','preview.json','face.json','raw.npz']
        if (folder/'sam-parameters.json').exists(): files.append('sam-parameters.json')
        message='Animation ready'
        if opt.face and not any(details['faceTracked']):message+=' · face not detected in this take'
        final={'status':'complete','progress':1,'message':message,'frames':len(local),'duration':len(local)/opt.fps,'metadata':metadata}
        with zipfile.ZipFile(folder/'animation.zip','w',zipfile.ZIP_DEFLATED) as z:
            for f in files: z.write(folder/f,f)
            z.writestr('take.json',json.dumps({**jobs[id],**final}))
        update(id,**final)
    except InterruptedError: update(id,status='cancelled',message='Capture cancelled',progress=0)
    except Exception as exc:
        logging.exception('Capture failed'); update(id,status='failed',message=str(exc),progress=0)
    finally:
        if cap: cap.release()
        if engine: engine.close()
        if face_engine:face_engine.close()

@asynccontextmanager
async def lifespan(app):
    for path in TAKES.glob('*/take.json'):
        try:
            job=json.loads(path.read_text()); jobs[job['id']]=job
            if job['status'] in ['queued','processing']:
                update(job['id'],status='failed',message='App stopped during capture. Create a new take from the source.',progress=0)
        except (ValueError,OSError): logging.exception('Could not load take')
    yield
    for event in cancels.values(): event.set()
    executor.shutdown(wait=True,cancel_futures=True)

app=FastAPI(title='Krispy Kleen Motion Studio',lifespan=lifespan)

@app.middleware('http')
async def local_access(request:Request,call_next):
    # Bind loopback only. Reject foreign origins and DNS-rebinding Host headers.
    from urllib.parse import urlparse
    host=request.url.hostname
    if host not in ['127.0.0.1','localhost','testserver']:
        from fastapi.responses import JSONResponse
        return JSONResponse({'detail':'Loopback access only'},status_code=403)
    origin=request.headers.get('origin')
    if origin and urlparse(origin).netloc!=request.headers.get('host'):
        from fastapi.responses import JSONResponse
        return JSONResponse({'detail':'Foreign origin rejected'},status_code=403)
    return await call_next(request)

@app.get('/api/health')
def health(): return {'version':'1.1.0','engines':status(),'dataDirectory':str(DATA),'active':sum(j['status'] in ['queued','processing'] for j in jobs.values())}

@app.get('/api/takes')
def takes():
    with lock: return sorted(jobs.values(),key=lambda j:j['created'],reverse=True)

def get_job(id):
    if id not in jobs: raise HTTPException(404,'Take not found')
    return jobs[id]

@app.get('/api/takes/{id}')
def take(id:str):
    with lock: return get_job(id).copy()

@app.post('/api/takes')
async def upload(file:UploadFile=File(...),options:str=Form('{}'),name:str=Form('Untitled performance')):
    try:
        opt=Options(**json.loads(options))
        if opt.engine not in ['mediapipe','sam']: raise ValueError('Unknown engine')
        if len(opt.crop)!=4: raise ValueError('Crop must have four values')
        x,y,w,h=opt.crop
        if not all(np.isfinite(opt.crop)) or x<0 or y<0 or w<=.02 or h<=.02 or x+w>1.001 or y+h>1.001: raise ValueError('Invalid performer crop')
    except (ValueError,TypeError) as exc: raise HTTPException(422,str(exc))
    if not opt.body and not opt.face:raise HTTPException(422,'Enable body or face capture')
    if opt.body and not status()[opt.engine]['ready']: raise HTTPException(409,'Engine is not configured. Open Engine setup.')
    if sum(j['status'] in ['queued','processing'] for j in jobs.values())>=4: raise HTTPException(429,'Four takes already queued. Wait or cancel one.')
    suffix=Path(file.filename or '').suffix.lower()
    if suffix not in ['.mp4','.mov','.webm','.mkv','.avi','.m4v']: raise HTTPException(415,'Upload MP4, MOV, WebM, MKV, AVI or M4V.')
    id=uuid.uuid4().hex; folder=TAKES/id; folder.mkdir(); size=0
    try:
        with (folder/('source'+suffix)).open('wb') as out:
            while chunk:=await file.read(1024*1024):
                size+=len(chunk)
                if size>MAX_UPLOAD: raise HTTPException(413,'Maximum source size is 2 GB.')
                out.write(chunk)
        if size==0: raise HTTPException(422,'Empty video')
    except Exception:
        (folder/('source'+suffix)).unlink(missing_ok=True); folder.rmdir(); raise
    finally: await file.close()
    job={'id':id,'name':name.strip()[:100] or 'Untitled performance','created':datetime.now(timezone.utc).isoformat(),
         'status':'queued','progress':0,'message':'Waiting for capture engine','source':'source'+suffix,'options':opt.model_dump()}
    jobs[id]=job; cancels[id]=threading.Event(); write_job(job); executor.submit(process,id)
    return job

@app.post('/api/takes/{id}/cancel')
def cancel(id:str):
    job=get_job(id)
    if job['status'] in ['queued','processing']: cancels[id].set()
    return {'ok':True}

@app.delete('/api/takes/{id}')
def delete(id:str):
    job=get_job(id)
    if job['status'] in ['queued','processing']: raise HTTPException(409,'Cancel and wait before deleting')
    import shutil
    # id comes from the in-memory index of application-generated UUIDs.
    shutil.rmtree(TAKES/job['id']); del jobs[id]; cancels.pop(id,None)
    return {'ok':True}

@app.get('/api/takes/{id}/files/{filename}')
def download(id:str,filename:str):
    job=get_job(id)
    allowed={'motion.bvh','motion.gltf','motion.json','preview.json','face.json','animation.zip','sam-parameters.json','sam.log','decoded.mp4','decode.log',job['source']}
    if filename not in allowed: raise HTTPException(404,'Unknown file')
    path=TAKES/job['id']/filename
    if not path.is_file(): raise HTTPException(404,'File not ready')
    return FileResponse(path,filename=filename if filename!=job['source'] else None)

class Setup(BaseModel):
    sam_repo:str=''
    sam_checkpoint:str=''
    sam_mhr:str=''
    sam_python:str=''

@app.post('/api/settings')
def configure(cfg:Setup):
    if any(j['status'] in ['queued','processing'] for j in jobs.values()): raise HTTPException(409,'Wait until capture finishes before changing engines')
    path=DATA/'settings.json'; tmp=path.with_suffix('.tmp'); tmp.write_text(cfg.model_dump_json()); os.replace(tmp,path)
    return status()

@app.get('/api/demo')
def demo():
    # Deliberately labelled synthetic, for preview/export QA only.
    from scipy.spatial.transform import Rotation
    fps=24; local=np.zeros((96,len(NAMES),4)); local[:,:,3]=1
    for i in range(96):
        t=i/fps; local[i,6]=Rotation.from_euler('z',-.8+.5*np.sin(t*3)).as_quat(); local[i,7]=Rotation.from_euler('y',-.4+.3*np.cos(t*3)).as_quat()
        local[i,10]=Rotation.from_euler('z',.8+.5*np.sin(t*3)).as_quat(); local[i,11]=Rotation.from_euler('y',.4+.3*np.cos(t*3)).as_quat()
    roots=np.tile([0,1,0],(96,1)); positions=fk(local,roots,OFFSETS)
    return {'fps':fps,'names':NAMES,'parents':PARENTS,'positions':positions.tolist(),'metadata':{'engine':'synthetic','limitations':'Synthetic preview. Not captured motion.'}}

app.mount('/',StaticFiles(directory=ROOT/'app/static',html=True),name='ui')
