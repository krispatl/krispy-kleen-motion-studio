"""Runs in the dedicated CUDA environment, without importing the web server."""
import argparse
import json
import os
from pathlib import Path
import sys
import cv2
import numpy as np

def write_progress(marker, progress, message):
    """Publish advisory progress; Windows readers may briefly lock the destination."""
    temp=marker.with_suffix('.tmp')
    try:
        temp.write_text(json.dumps({'progress':progress,'message':message}),encoding='utf-8')
        os.replace(temp,marker)
    except OSError:
        # A later frame retries. Telemetry must never discard completed inference.
        return False
    return True

def main():
    parser=argparse.ArgumentParser()
    for flag in ['repo','checkpoint','mhr','input','output','options']: parser.add_argument('--'+flag,required=True)
    args=parser.parse_args(); sys.path.insert(0,args.repo)
    import torch
    if not torch.cuda.is_available(): raise RuntimeError('CUDA PyTorch and an NVIDIA GPU are required for SAM. The CPU capture engine remains available.')
    from sam_3d_body import load_sam_3d_body, SAM3DBodyEstimator
    from motion import canonical,add_hands,sam_hands,NAMES
    from video import FrameSampler
    model,cfg=load_sam_3d_body(args.checkpoint,device='cuda',mhr_path=args.mhr)
    estimator=SAM3DBodyEstimator(model,cfg)
    options=json.loads(Path(args.options).read_text()); fps=options['fps']; start=options['start']; end=options['end']
    cap=cv2.VideoCapture(args.input); source_fps=cap.get(cv2.CAP_PROP_FPS)
    count=cap.get(cv2.CAP_PROP_FRAME_COUNT); duration=count/source_fps
    end=min(end if end>0 else duration,duration); frame_count=max(0,int(np.floor((end-start)*fps)))
    if frame_count<3 or frame_count>18000: raise ValueError('Clip must contain 3–18000 sampled frames.')
    points=[]; params=[]; confidences=[];sampler=FrameSampler(cap)
    previous_index=-1;previous_outputs=None
    # Crop is a normalized rectangle around ONE performer. No detector identity switching.
    crop=options.get('crop',[0,0,1,1])
    for i in range(frame_count):
        bgr=sampler.at(start+i/fps)
        h,w=bgr.shape[:2]; x,y,cw,ch=crop
        boxes=np.array([[x*w,y*h,(x+cw)*w,(y+ch)*h]],np.float32)
        if sampler.index==previous_index:outputs=previous_outputs
        else:
            outputs=estimator.process_one_image(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB),bboxes=boxes,inference_type='full')
            previous_index=sampler.index;previous_outputs=outputs
        if not outputs: points.append(np.full((len(NAMES),3),np.nan)); params.append(None); confidences.append(0)
        else:
            out=outputs[0]; p=np.asarray(out['pred_keypoints_3d']).copy()
            p+=np.asarray(out['pred_cam_t']).reshape(1,3); p[:,1:]*=-1
            body=canonical(p,[5,6,7,8,62,41,9,10,11,12,13,14,15,18,0])
            points.append(add_hands(body,*(sam_hands(p) if options.get('hands',True) else (None,None)))); confidences.append(1)
            params.append({k:np.asarray(out[k]).tolist() for k in ['mhr_model_params','global_rot','body_pose_params','hand_pose_params','shape_params','scale_params','pred_cam_t']})
        write_progress(Path(args.output).parent/'sam-progress.json',.05+.85*(i+1)/frame_count,f'SAM frame {i+1} / {frame_count}')
    cap.release()
    np.savez_compressed(args.output,points=np.asarray(points),confidence=confidences,fps=fps)
    Path(args.output).with_name('sam-parameters.json').write_text(json.dumps(params))

if __name__=='__main__': main()
