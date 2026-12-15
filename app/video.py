"""Sequential CFR video sampling, including low-rate webcam upsampling."""
import math
import cv2

class FrameSampler:
    def __init__(self,capture):
        self.capture=capture
        self.rate=float(capture.get(cv2.CAP_PROP_FPS))
        self.count=int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if not math.isfinite(self.rate) or self.rate<=0 or self.count<=0:
            raise ValueError('Video has invalid frame metadata.')
        self.index=-1
        self.frame=None

    def at(self,seconds):
        # Timestamp seeks round up on some OpenCV/FFmpeg builds. A sample in
        # the final frame's display interval must reuse that frame, not seek EOF.
        target=min(self.count-1,max(0,math.floor(seconds*self.rate+1e-8)))
        if target<self.index:raise ValueError('FrameSampler requires increasing sample times.')
        while self.index<target:
            ok,frame=self.capture.read()
            if not ok:
                raise ValueError(f'Video decoding failed at source frame {self.index+1} of {self.count}.')
            self.index+=1
            self.frame=frame
        return self.frame
