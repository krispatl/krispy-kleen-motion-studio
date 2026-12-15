import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from .motion import canonical,add_hands

ROOT=Path(__file__).resolve().parents[1]
BASE=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else ROOT
DATA=Path(os.environ.get('JERU_DATA',BASE/'data'))

def settings():
    path=DATA/'settings.json'
    return json.loads(path.read_text()) if path.exists() else {}

def status():
    cfg=settings(); repo=Path(cfg.get('sam_repo') or BASE/'vendor/sam-3d-body')
    ckpt=Path(cfg.get('sam_checkpoint') or BASE/'models/sam/model.ckpt')
    mhr=Path(cfg.get('sam_mhr') or BASE/'models/sam/assets/mhr_model.pt')
    python=cfg.get('sam_python') or sys.executable
    configured=(repo/'sam_3d_body').is_dir() and ckpt.is_file() and mhr.is_file() and (ckpt.parent/'model_config.yaml').is_file()
    return {'mediapipe':{'ready':importlib.util.find_spec('mediapipe') is not None,'label':'CPU · MediaPipe Pose'},
            'sam':{'ready':configured,'label':'SAM 3D Body · CUDA','detail':'Configured; GPU/dependency check runs on capture.' if configured else 'Model files required. Open Engine setup.',
                   'repo':str(repo),'checkpoint':str(ckpt),'mhr':str(mhr),'python':python}}

class PoseEngine:
    def __init__(self,hands=True):
        import mediapipe as mp
        self.hands=hands
        factory=mp.solutions.holistic.Holistic if hands else mp.solutions.pose.Pose
        self.pose=factory(static_image_mode=False,model_complexity=1,smooth_landmarks=False,
            min_detection_confidence=.5,min_tracking_confidence=.5)
    def predict(self,rgb):
        result=self.pose.process(rgb)
        if not result.pose_world_landmarks: return None,0,[False,False]
        landmarks=result.pose_world_landmarks.landmark
        indices=[11,12,13,14,15,16,23,24,25,26,27,28,31,32,0]
        confidence=float(np.mean([landmarks[i].visibility for i in indices]))
        if confidence<.45: return None,confidence,[False,False]
        world=np.array([[p.x,-p.y,-p.z] for p in landmarks])
        points=canonical(world,indices)
        # Estimate planar root motion from pelvis in image space; no absolute depth claim.
        image=result.pose_landmarks.landmark
        hips=(np.array([image[23].x,image[23].y])+np.array([image[24].x,image[24].y]))/2
        height=max(abs(image[0].y-(image[27].y+image[28].y)/2),.1)
        points+=np.array([-(hips[0]-.5)*1.6/height,0,0])
        hands=[];tracked=[];aspect=rgb.shape[1]/rgb.shape[0]
        for side,wrist,elbow,pj,ej in [('left',8,7,15,13),('right',12,11,16,14)]:
            landmarks=getattr(result,side+'_hand_landmarks',None) if self.hands else None
            tracked.append(landmarks is not None)
            if landmarks:
                hand=np.array([[p.x*aspect,-p.y,-p.z*aspect] for p in landmarks.landmark])
                def imagepoint(p):return np.array([p.x*aspect,-p.y,-p.z*aspect])
                scale=np.linalg.norm(world[pj]-world[ej])/max(np.linalg.norm(imagepoint(image[pj])-imagepoint(image[ej])),1e-6)
                hands.append((hand-hand[0])*scale+points[wrist])
            else:hands.append(None)
        return add_hands(points,*hands),confidence,tracked
    def close(self): self.pose.close()

def run_sam(input_file, output_file, options, progress, cancelled):
    cfg=status()['sam']
    if not cfg['ready']: raise ValueError('SAM weights are missing. Complete Engine setup or select the CPU engine.')
    options_file=output_file.parent/'sam-options.json'; options_file.write_text(json.dumps(options))
    command=[cfg['python'],str(ROOT/'app/sam_worker.py'),'--repo',cfg['repo'],'--checkpoint',cfg['checkpoint'],
             '--mhr',cfg['mhr'],'--input',str(input_file),'--output',str(output_file),'--options',str(options_file)]
    # A separate process isolates SAM's CUDA libraries from the CPU application.
    log=output_file.parent/'sam.log'
    with log.open('w',encoding='utf-8') as stream:
        environment=os.environ.copy()
        environment.pop('PYTHONHOME',None);environment.pop('PYTHONPATH',None)
        if getattr(sys,'frozen',False):
            # PyInstaller's DLL search directory must not contaminate external Python.
            import ctypes
            environment['PATH']=os.pathsep.join(p for p in environment.get('PATH','').split(os.pathsep) if str(ROOT).lower() not in p.lower())
            ctypes.windll.kernel32.SetDllDirectoryW(None)
        try:
            process=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=environment)
        finally:
            if getattr(sys,'frozen',False):ctypes.windll.kernel32.SetDllDirectoryW(str(ROOT))
        try:
            while process.poll() is None:
                if cancelled.wait(.4): process.terminate(); process.wait(timeout=15); raise InterruptedError('Cancelled')
                marker=output_file.parent/'sam-progress.json'
                if marker.exists():
                    try: progress(**json.loads(marker.read_text()))
                    except (json.JSONDecodeError,PermissionError): pass
            if process.returncode:
                tail=log.read_text(encoding='utf-8',errors='replace')[-1600:]
                raise RuntimeError('SAM inference failed. Check Engine setup and sam.log. '+tail)
        finally:
            if process.poll() is None: process.kill(); process.wait()
