"""Shared right-handed, Y-up, metre skeleton and animation export pipeline."""
import base64
import json
import warnings
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R

NAMES = ['Hips','Spine','Chest','Neck','Head','LeftShoulder','LeftUpperArm','LeftLowerArm','LeftHand','RightShoulder','RightUpperArm','RightLowerArm','RightHand','LeftUpperLeg','LeftLowerLeg','LeftFoot','LeftToes','RightUpperLeg','RightLowerLeg','RightFoot','RightToes']
PARENTS = [-1,0,1,2,3,2,5,6,7,2,9,10,11,0,13,14,15,0,17,18,19]
OFFSETS = np.array([[0,1,0],[0,.18,0],[0,.18,0],[0,.18,0],[0,.13,0],[.10,.12,0],[.10,0,0],[.28,0,0],[.25,0,0],[-.10,.12,0],[-.10,0,0],[-.28,0,0],[-.25,0,0],[.09,-.04,0],[0,-.43,0],[0,-.43,0],[0,-.04,.14],[-.09,-.04,0],[0,-.43,0],[0,-.43,0],[0,-.04,.14]],float)
# Three Humanoid phalanges plus a terminal fingertip for each digit.
FINGER_CHAINS={}; additions=[]
for side,wrist,sign in [('Left',8,1),('Right',12,-1)]:
    for digit,label in enumerate(['Thumb','Index','Middle','Ring','Little']):
        chain=[];parent=wrist
        for segment,suffix in enumerate(['Proximal','Intermediate','Distal','Tip']):
            j=len(NAMES);NAMES.append(side+label+suffix);PARENTS.append(parent);chain.append(j);parent=j
            offset=[sign*([.028,.028,.023,.019][segment]),0,0]
            if segment==0:offset=[sign*(.018 if digit==0 else .055),-.012 if digit==0 else 0,(2-digit)*.022]
            additions.append(offset)
        FINGER_CHAINS[(side,digit)]=chain
OFFSETS=np.vstack([OFFSETS,additions])
CHILDREN = [[i for i,p in enumerate(PARENTS) if p==j] for j in range(len(NAMES))]

def add_hands(body,left=None,right=None):
    """Hand arrays have 21 points in wrist/thumb/index/middle/ring/little order."""
    from scipy.spatial.transform import Rotation
    result=list(np.asarray(body))
    # Default missing hands to a neutral extension aligned with the forearm.
    for side,wrist,elbow,sign,hand in [('Left',8,7,1,left),('Right',12,11,-1,right)]:
        direction=body[wrist]-body[elbow];direction/=max(np.linalg.norm(direction),1e-8)
        rest=np.array([sign,0,0]);cross=np.cross(rest,direction);q=np.r_[cross,1+np.dot(rest,direction)]
        rotation=Rotation.from_quat(q/np.linalg.norm(q)) if np.linalg.norm(q)>1e-6 else Rotation.from_euler('y',np.pi)
        for digit in range(5):
            chain=FINGER_CHAINS[(side,digit)];p=body[wrist].copy()
            for segment,j in enumerate(chain):
                p=p+rotation.apply(OFFSETS[j]);result.append(hand[1+digit*4+segment] if hand is not None else p.copy())
    return np.asarray(result)

def sam_hands(points):
    left=np.asarray(points)[[62,45,44,43,42,49,48,47,46,53,52,51,50,57,56,55,54,61,60,59,58]]
    right=np.asarray(points)[[41,24,23,22,21,28,27,26,25,32,31,30,29,36,35,34,33,40,39,38,37]]
    return left,right

def canonical(points, indices):
    """Map body landmarks to Humanoid joints; inferred torso segments are explicit."""
    q = np.asarray(points)[indices]
    ls,rs,le,re,lw,rw,lh,rh,lk,rk,la,ra,lt,rt,head=q
    hip=(lh+rh)/2; shoulder=(ls+rs)/2
    neck=shoulder+(head-shoulder)*.35
    body=np.array([hip,hip+(shoulder-hip)*.33,hip+(shoulder-hip)*.66,neck,head,
        shoulder+(ls-shoulder)*.5,ls,le,lw,shoulder+(rs-shoulder)*.5,rs,re,rw,
        lh,lk,la,lt,rh,rk,ra,rt])
    return body

def fill_gaps(points, fps, max_gap=.5):
    valid=np.isfinite(points).all(axis=(1,2))
    if valid.sum()<max(3,len(points)*.25):
        raise ValueError('Too few usable body detections. Keep one full body visible with even lighting.')
    gaps=[]; start=None
    for i,v in enumerate(np.r_[valid,True]):
        if not v and start is None: start=i
        if v and start is not None:
            gaps.append((start,i)); start=None
    if any((b-a)/fps>max_gap for a,b in gaps):
        raise ValueError('Body lost for more than 0.5 seconds. Trim the clip or record with the whole body visible.')
    t=np.arange(len(points))
    for j in range(points.shape[1]):
        for axis in range(3): points[:,j,axis]=np.interp(t,t[valid],points[valid,j,axis])
    return points, int((~valid).sum())

def solve(points, fps, smoothing=0.08, in_place=True, mirror=False, loop=False):
    points=np.asarray(points,float).copy()
    points,filled=fill_gaps(points,fps)
    if mirror:
        points[:,:,0]*=-1
        for a,b in [(5,9),(6,10),(7,11),(8,12),(13,17),(14,18),(15,19),(16,20)]:
            points[:,[a,b]]=points[:,[b,a]]
        for digit in range(5):
            a=FINGER_CHAINS[('Left',digit)];b=FINGER_CHAINS[('Right',digit)]
            if points.shape[1]>21:points[:,a+b]=points[:,b+a]
    if smoothing>0: points=gaussian_filter1d(points,smoothing*fps,axis=0,mode='nearest')
    # Enforce fixed proportions in FK, retaining estimated pose directions.
    lengths=[]
    offsets=OFFSETS.copy()
    for j in range(1,len(NAMES)):
        length=float(np.median(np.linalg.norm(points[:,j]-points[:,PARENTS[j]],axis=1)))
        length=float(np.clip(length,.015,.65)); lengths.append(length)
        offsets[j]*=length/np.linalg.norm(offsets[j])
    roots=points[:,0].copy()
    roots[:,0]-=roots[0,0]; roots[:,2]-=roots[0,2]
    floor=np.percentile(points[:,[15,19],1],5)
    roots[:,1]-=floor
    if in_place: roots[:,[0,2]]=0
    local=np.zeros((len(points),len(NAMES),4)); local[:,:,3]=1
    for f,pose in enumerate(points):
        globals=[]
        for j,children in enumerate(CHILDREN):
            parent=PARENTS[j]
            if not children: rotation=globals[parent]
            elif j in [8,12] and len(children)>1:
                # Multi-point palm frame retains wrist roll, not just forearm direction.
                targets=np.array([pose[c]-pose[j] for c in children]);rests=offsets[children]
                try:rotation,_=R.align_vectors(targets,rests)
                except ValueError:rotation=globals[parent]
            elif j in [0,2]:
                # Fit torso and shoulder/hip lateral axes to recover heading.
                a,b=(13,17) if j==0 else (6,10)
                right=pose[a]-pose[b]; up=pose[children[0]]-pose[j]
                up/=max(np.linalg.norm(up),1e-8)
                right-=up*np.dot(up,right); right/=max(np.linalg.norm(right),1e-8)
                forward=np.cross(right,up)
                matrix=np.column_stack([right,up,forward])
                rotation=R.from_matrix(matrix) if abs(np.linalg.det(matrix))>.5 else (globals[parent] if parent>=0 else R.identity())
            else:
                child=children[0]; target=pose[child]-pose[j]; rest=offsets[child]
                target/=max(np.linalg.norm(target),1e-8); rest=rest/np.linalg.norm(rest)
                cross=np.cross(rest,target); dot=np.clip(np.dot(rest,target),-1,1)
                if dot < -.99999:
                    axis=np.cross(rest,[0,0,1]); axis/=max(np.linalg.norm(axis),1e-8)
                    rotation=R.from_rotvec(axis*np.pi)
                else:
                    quat=np.r_[cross,1+dot]; quat/=max(np.linalg.norm(quat),1e-8)
                    rotation=R.from_quat(quat)
            globals.append(rotation)
            local[f,j]=(globals[parent].inv()*rotation if parent>=0 else rotation).as_quat()
    # Ensure adjacent quaternion keys share a hemisphere.
    for f in range(1,len(local)):
        mask=np.sum(local[f]*local[f-1],axis=1)<0; local[f,mask]*=-1
    if loop and len(local)>8:
        # Crossfade tail into the first pose. User must choose a naturally periodic take.
        count=min(round(fps*.25),len(local)//4)
        for k in range(count):
            a=(k+1)/count; i=len(local)-count+k
            q0=local[0].copy(); q0[np.sum(q0*local[i],axis=1)<0]*=-1
            local[i]=(1-a)*local[i]+a*q0; local[i]/=np.linalg.norm(local[i],axis=1)[:,None]
            roots[i]=(1-a)*roots[i]+a*roots[0]
    positions=fk(local,roots,offsets)
    return local,roots,offsets,positions,filled

def fk(local,roots,offsets):
    result=np.zeros((len(local),len(NAMES),3))
    for f,frame in enumerate(local):
        rotations=[]
        for j,p in enumerate(PARENTS):
            r=R.from_quat(frame[j]); rotations.append(rotations[p]*r if p>=0 else r)
            result[f,j]=result[f,p]+rotations[p].apply(offsets[j]) if p>=0 else roots[f]
    return result

def export(folder, name, fps, local, roots, offsets, positions, metadata,details=None):
    folder=Path(folder)
    clip={'version':2,'name':name,'fps':fps,'bodyCaptured':metadata.get('bodyEnabled',True),'coordinateSystem':'right-handed Y-up metres; +X anatomical left; +Z forward',
          'jointNames':NAMES,'parents':PARENTS,'offsets':offsets.tolist(), 'metadata':metadata,
          'frames':[{'root':p.tolist(),'rotations':q.reshape(-1).tolist()} for p,q in zip(roots,local)]}
    if details:
        clip['faceNames']=details['faceNames']
        for i,frame in enumerate(clip['frames']):
            frame.update(face=details['face'][i],faceTracked=details['faceTracked'][i],handsTracked=details['handsTracked'][i])
        (folder/'face.json').write_text(json.dumps({'fps':fps,**details},allow_nan=False),encoding='utf-8')
    (folder/'motion.json').write_text(json.dumps(clip,allow_nan=False),encoding='utf-8')
    preview={'fps':fps,'names':NAMES,'parents':PARENTS,'positions':np.round(positions,5).tolist(),'metadata':metadata}
    if details:preview['details']=details
    (folder/'preview.json').write_text(json.dumps(preview,allow_nan=False),encoding='utf-8')
    export_bvh(folder/'motion.bvh',fps,local,roots,offsets)
    export_gltf(folder/'motion.gltf',name,fps,local,roots,offsets)

def export_bvh(path,fps,local,roots,offsets):
    lines=['HIERARCHY']; order=[]
    def joint(j,depth):
        indent='  '*depth; order.append(j)
        lines.extend([indent+('ROOT ' if j==0 else 'JOINT ')+NAMES[j],indent+'{',indent+'  OFFSET '+' '.join(f'{v:.6f}' for v in (np.zeros(3) if j==0 else offsets[j])),indent+'  CHANNELS '+('6 Xposition Yposition Zposition ' if j==0 else '3 ')+'Zrotation Xrotation Yrotation'])
        for child in CHILDREN[j]: joint(child,depth+1)
        if not CHILDREN[j]: lines.extend([indent+'  End Site',indent+'  {',indent+'    OFFSET 0 0.05 0',indent+'  }'])
        lines.append(indent+'}')
    joint(0,0); lines.extend(['MOTION',f'Frames: {len(local)}',f'Frame Time: {1/fps:.9f}'])
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); angles=R.from_quat(local.reshape(-1,4)).as_euler('ZXY',degrees=True).reshape(len(local),len(NAMES),3)
    angles=np.rad2deg(np.unwrap(np.deg2rad(angles),axis=0))
    for root,frame in zip(roots,angles): lines.append(' '.join(f'{v:.6f}' for v in np.r_[root,frame[order].reshape(-1)]))
    Path(path).write_text('\n'.join(lines)+'\n',encoding='utf-8')

def export_gltf(path,name,fps,local,roots,offsets):
    binary=bytearray(); views=[]; accessors=[]
    def accessor(data,kind):
        data=np.asarray(data,dtype='<f4'); offset=len(binary); binary.extend(data.tobytes())
        views.append({'buffer':0,'byteOffset':offset,'byteLength':data.nbytes})
        item={'bufferView':len(views)-1,'componentType':5126,'count':len(data),'type':kind}
        if kind=='SCALAR': item.update(min=[float(data.min())],max=[float(data.max())])
        accessors.append(item); return len(accessors)-1
    times=accessor(np.arange(len(local))/fps,'SCALAR'); samplers=[]; channels=[]
    def channel(j,data,kind,prop):
        out=accessor(data,kind); samplers.append({'input':times,'output':out,'interpolation':'LINEAR'})
        channels.append({'sampler':len(samplers)-1,'target':{'node':j,'path':prop}})
    channel(0,roots,'VEC3','translation')
    for j in range(len(NAMES)): channel(j,local[:,j],'VEC4','rotation')
    nodes=[{'name':n,'translation':(roots[0] if j==0 else offsets[j]).tolist(),**({'children':CHILDREN[j]} if CHILDREN[j] else {})} for j,n in enumerate(NAMES)]
    doc={'asset':{'version':'2.0','generator':'Krispy Kleen Motion Studio'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':nodes,
         'buffers':[{'uri':'data:application/octet-stream;base64,'+base64.b64encode(binary).decode(),'byteLength':len(binary)}],
         'bufferViews':views,'accessors':accessors,'animations':[{'name':name,'samplers':samplers,'channels':channels}]}
    Path(path).write_text(json.dumps(doc,allow_nan=False),encoding='utf-8')
