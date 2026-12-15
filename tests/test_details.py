import numpy as np
from scipy.spatial.transform import Rotation as R
from app.motion import NAMES,OFFSETS,FINGER_CHAINS,fk,add_hands,solve,sam_hands,export
from app.details import prepare_details

def test_sam_finger_order_matches_anatomical_mhr():
    raw=np.arange(70*3).reshape(70,3)
    left,right=sam_hands(raw)
    assert np.array_equal(left[[0,1,4,5,8,17,20]],raw[[62,45,42,49,46,61,58]])
    assert np.array_equal(right[[0,1,4,5,8,17,20]],raw[[41,24,21,28,25,40,37]])

def test_finger_curl_survives_export_and_local_rotations(tmp_path):
    q=np.zeros((20,len(NAMES),4));q[:,:,3]=1
    proximal=FINGER_CHAINS[('Left',1)][0]
    q[:,proximal]=R.from_euler('z',-45,degrees=True).as_quat()
    p=fk(q,np.tile([0,1,0],(20,1)),OFFSETS)
    rotations,roots,offsets,positions,_=solve(p,20,0)
    a,b=FINGER_CHAINS[('Left',1)][:2]
    expected=p[0,b]-p[0,a];actual=positions[0,b]-positions[0,a]
    assert np.dot(actual/np.linalg.norm(actual),expected/np.linalg.norm(expected))>.999
    detail=prepare_details([[.3,.8]]*20,['eyeBlinkLeft','eyeBlinkRight'],[[True,False]]*20,20,0,False,False)
    export(tmp_path,'Fingers',20,rotations,roots,offsets,positions,{'bodyEnabled':True},detail)
    import json
    doc=json.loads((tmp_path/'motion.json').read_text())
    assert len(doc['jointNames'])==61
    assert doc['frames'][0]['face']==[.3,.8]
    assert doc['frames'][0]['handsTracked']==[True,False]

def test_face_mirror_and_lost_frame_flags():
    d=prepare_details([[.1,.8],None,[.3,.6]],['eyeBlinkLeft','eyeBlinkRight'],[[True,False]]*3,10,0,True,False)
    assert d['faceTracked']==[True,False,True]
    assert d['handsTracked']==[[False,True]]*3
    assert np.allclose(d['face'][1],[.7,.2])

def test_long_face_loss_returns_neutral_not_fake_tracking():
    face=[[.7]]+[None]*20+[[.2]]
    d=prepare_details(face,['jawOpen'],[[False,False]]*22,10,0,False,False)
    assert d['face'][10]==[0]
    assert not d['faceTracked'][10]
