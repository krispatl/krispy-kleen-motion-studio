import cv2
import numpy as np
import pytest
from app.video import FrameSampler

def test_low_fps_video_can_be_sampled_to_last_output_frame(tmp_path):
    path=tmp_path/'low-rate.mp4'
    writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),25/3,(64,64))
    for i in range(63):writer.write(np.full((64,64,3),i*3,dtype=np.uint8))
    writer.release()
    cap=cv2.VideoCapture(str(path));sampler=FrameSampler(cap)
    count=int(np.floor(sampler.count/sampler.rate*24))
    frames=[sampler.at(i/24).copy() for i in range(count)]
    assert count==181
    assert sampler.index==62
    assert len(frames)==181
    assert np.mean(frames[-1])>175
    cap.release()

class BrokenCapture:
    def get(self,key):return 10 if key==cv2.CAP_PROP_FPS else 100
    def read(self):return False,None

def test_real_decode_failure_is_not_hidden():
    with pytest.raises(ValueError,match='source frame 0 of 100'):FrameSampler(BrokenCapture()).at(0)
