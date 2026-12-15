import base64
import json
import numpy as np
import pytest
from scipy.spatial.transform import Rotation as R
from app.motion import OFFSETS,PARENTS,NAMES,fk,solve,export,CHILDREN

def rest_clip(n=24):
    q=np.zeros((n,len(NAMES),4));q[:,:,3]=1
    roots=np.tile([0,1,0],(n,1))
    return fk(q,roots,OFFSETS)

def test_rest_pose_and_bone_lengths():
    points=rest_clip();q,roots,offsets,poses,filled=solve(points,24,0)
    assert filled==0
    assert np.allclose(q[:,:,3],1)
    for j,p in enumerate(PARENTS):
        if p>=0:assert np.allclose(np.linalg.norm(poses[:,j]-poses[:,p],axis=1),np.linalg.norm(offsets[j]))

def test_raised_arm_survives_rotation_and_export(tmp_path):
    points=rest_clip()
    pivot=points[0,6].copy();rotation=R.from_euler('z',35,degrees=True)
    points[:,[7,8]]=rotation.apply(points[:,[7,8]].reshape(-1,3)-pivot).reshape(24,2,3)+pivot
    q,roots,offsets,poses,_=solve(points,24,0)
    expected=(points[0,7]-points[0,6]);actual=poses[0,7]-poses[0,6]
    assert np.dot(actual/np.linalg.norm(actual),expected/np.linalg.norm(expected))>.999
    export(tmp_path,'Gesture',24,q,roots,offsets,poses,{'engine':'test'})
    doc=json.loads((tmp_path/'motion.gltf').read_text());assert len(doc['animations'][0]['channels'])==len(NAMES)+1
    binary=base64.b64decode(doc['buffers'][0]['uri'].split(',')[1]);assert len(binary)==doc['buffers'][0]['byteLength']
    # Read BVH hierarchy order and channel frames, reconstruct and compare FK.
    lines=(tmp_path/'motion.bvh').read_text().splitlines();order=[NAMES.index(line.split()[1]) for line in lines if line.strip().startswith(('ROOT ','JOINT '))]
    i=next(i for i,l in enumerate(lines) if l.startswith('Frame Time:'));values=np.array([float(v) for v in lines[i+1].split()])
    bvhq=np.zeros((1,len(NAMES),4));bvhq[:,:,3]=1
    for k,j in enumerate(order): bvhq[0,j]=R.from_euler('ZXY',values[3+k*3:6+k*3],degrees=True).as_quat()
    assert np.allclose(fk(bvhq,values[:3][None],offsets)[0],poses[0],atol=1e-5)
    motion=json.loads((tmp_path/'motion.json').read_text());assert len(motion['frames'])==24

def test_short_gaps_are_filled_and_long_gaps_fail():
    p=rest_clip(48);p[10:14]=np.nan
    assert solve(p,24)[-1]==4
    p[10:27]=np.nan
    with pytest.raises(ValueError,match='lost'):solve(p,24)

def test_mirror_and_loop_quaternions_are_normalized():
    p=rest_clip(48);p[:,7,1]+=.2*np.sin(np.arange(48)/12);p[:,8,1]+=.2*np.sin(np.arange(48)/12)
    q,root,offsets,poses,_=solve(p,24,.08,True,True,True)
    assert np.isfinite(poses).all();assert np.allclose(np.linalg.norm(q,axis=2),1)
    assert np.allclose(q[0],q[-1]);assert np.allclose(root[:,[0,2]],0)
