from pathlib import Path
import urllib.request

if __name__=='__main__':
    target=Path(__file__).resolve().parents[1]/'models/face_landmarker.task'
    target.parent.mkdir(exist_ok=True)
    urllib.request.urlretrieve('https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task',target)
    print('Local face expression model installed.')
