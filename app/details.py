"""Independent face blendshape capture, with explicit per-frame availability."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from .engines import ROOT

class FaceEngine:
    def __init__(self):
        import mediapipe as mp
        self.mp=mp
        self.names=[]
        model=ROOT/'models/face_landmarker.task'
        if not model.is_file():raise ValueError('Face model missing. Run scripts/download_face.py.')
        options=mp.tasks.vision.FaceLandmarkerOptions(
            # Solution graphs change MediaPipe's global resource root. A model buffer
            # keeps the Tasks face tracker independent of Windows path resolution.
            base_options=mp.tasks.BaseOptions(model_asset_buffer=model.read_bytes()),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,num_faces=1,
            output_face_blendshapes=True,output_facial_transformation_matrixes=False)
        self.tracker=mp.tasks.vision.FaceLandmarker.create_from_options(options)
    def predict(self,rgb,timestamp):
        image=self.mp.Image(image_format=self.mp.ImageFormat.SRGB,data=np.ascontiguousarray(rgb))
        result=self.tracker.detect_for_video(image,timestamp)
        if not result.face_blendshapes:return None
        coefficients=result.face_blendshapes[0]
        self.names=[c.category_name for c in coefficients]
        return [float(c.score) for c in coefficients]
    def close(self):self.tracker.close()

def prepare_details(face,names,hands,fps,smoothing,mirror,loop):
    count=len(hands);tracked=np.array([f is not None for f in face])
    coefficients=np.zeros((count,len(names)))
    if tracked.any():
        valid=np.where(tracked)[0]
        for i in valid:coefficients[i]=face[i]
        # Only short gaps are interpolated. Longer gaps fade to neutral, never imply a capture.
        for i in np.where(~tracked)[0]:
            prev=valid[valid<i];nxt=valid[valid>i]
            if len(prev) and len(nxt) and (nxt[0]-prev[-1])/fps<=.5:
                a=prev[-1];b=nxt[0];f=(i-a)/(b-a);coefficients[i]=(1-f)*coefficients[a]+f*coefficients[b]
        if smoothing>0:coefficients=gaussian_filter1d(coefficients,smoothing*fps,axis=0,mode='nearest')
    if mirror:
        lookup={n:i for i,n in enumerate(names)}
        order=[lookup.get(n.replace('Left','Right') if 'Left' in n else n.replace('Right','Left') if 'Right' in n else n,i) for i,n in enumerate(names)]
        coefficients=coefficients[:,order];hands=np.asarray(hands)[:,::-1].tolist()
    if loop and count>8:
        width=min(round(fps*.25),count//4)
        for k in range(width):
            a=(k+1)/width;i=count-width+k;coefficients[i]=(1-a)*coefficients[i]+a*coefficients[0]
    return {'faceNames':names,'face':np.clip(coefficients,0,1).tolist(),'faceTracked':tracked.tolist(),
            'handsTracked':[[bool(v) for v in h] for h in hands]}
