using System;
using UnityEngine;

namespace Jeru.MotionStudio
{
    [Serializable] public class MotionFrame { public float[] root; public float[] rotations; public float[] face; public bool faceTracked; public bool[] handsTracked; }
    [Serializable] public class MotionData { public int version; public bool bodyCaptured; public string name; public float fps; public string[] jointNames; public int[] parents; public string[] faceNames; public MotionFrame[] frames; }
    [Serializable] public class FaceBinding { public string sourceChannel; public SkinnedMeshRenderer renderer; public string targetShape; public float gain=1; [NonSerialized] public int sourceIndex=-1,shapeIndex=-1; }

    // Add to a Humanoid character. Capture rest pose before any procedural performance runs.
    [DefaultExecutionOrder(1000)]
    public sealed class JeruMotionPlayer : MonoBehaviour
    {
        public Animator animator;
        public TextAsset motionJson;
        public bool playOnStart=true, loop=true, applyRootMotion=false;
        public bool applyFace=true,autoMapFace=true;
        public FaceBinding[] faceBindings;
        [Range(0,1)] public float weight=1;
        public float speed=1;
        public float time;
        MotionData data;
        Transform[] bones;
        Quaternion[] rest;
        Vector3 rootOrigin;
        float sourceRootY;
        bool playing;

        public MotionData Data => data;
        public FaceBinding[] FaceBindings => faceBindings;
        public float Duration => data==null ? 0 : data.frames.Length/data.fps;
        void Start() { if(motionJson) Load(motionJson.text); playing=playOnStart; }
        public void Load(string json)
        {
            if(!animator) animator=GetComponentInChildren<Animator>();
            if(!animator || !animator.isHuman) throw new InvalidOperationException("Assign a valid Humanoid Animator.");
            data=JsonUtility.FromJson<MotionData>(json);
            if(data==null || data.version<1 || data.version>2 || data.frames==null || data.frames.Length<1 || data.fps<=0 || data.jointNames==null || data.parents==null || data.parents.Length!=data.jointNames.Length)
                throw new InvalidOperationException("Invalid Motion Studio JSON.");
            bones=new Transform[data.jointNames.Length]; rest=new Quaternion[bones.Length];
            var inverse=Quaternion.Inverse(animator.transform.rotation);
            for(int j=0;j<bones.Length;j++) {
                if(!Enum.TryParse(data.jointNames[j],out HumanBodyBones id)) continue;
                bones[j]=animator.GetBoneTransform(id);
                if(bones[j]) rest[j]=inverse*bones[j].rotation;
                if(data.parents[j]>=j || data.parents[j]<-1) throw new InvalidOperationException("Invalid skeleton hierarchy.");
            }
            foreach(var frame in data.frames) if(frame.root==null || frame.root.Length!=3 || frame.rotations==null || frame.rotations.Length!=bones.Length*4)
                throw new InvalidOperationException("Invalid frame channels.");
            rootOrigin=bones[0] ? bones[0].position : transform.position;
            sourceRootY=data.frames[0].root[1]; time=0;
            MapFace();
        }
        void MapFace() {
            if(data.faceNames==null || data.faceNames.Length==0) {faceBindings=Array.Empty<FaceBinding>();return;}
            if(autoMapFace) {
                var list=new System.Collections.Generic.List<FaceBinding>();
                foreach(var skin in animator.GetComponentsInChildren<SkinnedMeshRenderer>(true)) {
                    var mesh=skin.sharedMesh;if(!mesh)continue;
                    for(int j=0;j<data.faceNames.Length;j++) {
                        string channel=data.faceNames[j];if(channel=="_neutral")continue;
                        for(int k=0;k<mesh.blendShapeCount;k++) {
                            string name=mesh.GetBlendShapeName(k);
                            if(name.Equals(channel,StringComparison.OrdinalIgnoreCase) || name.EndsWith("."+channel,StringComparison.OrdinalIgnoreCase))
                                list.Add(new FaceBinding {sourceChannel=channel,renderer=skin,targetShape=name,sourceIndex=j,shapeIndex=k});
                        }
                    }
                }
                faceBindings=list.ToArray();
            }
            if(faceBindings==null)faceBindings=Array.Empty<FaceBinding>();
            foreach(var binding in faceBindings) {
                binding.sourceIndex=Array.IndexOf(data.faceNames,binding.sourceChannel);
                binding.shapeIndex=binding.renderer && binding.renderer.sharedMesh ? binding.renderer.sharedMesh.GetBlendShapeIndex(binding.targetShape) : -1;
            }
        }
        public void Play() {playing=true;}
        public void Pause() {playing=false;}
        void LateUpdate() { if(data==null)return; if(playing)time+=Time.deltaTime*speed; Sample(time); }
        static Quaternion Rotation(MotionFrame f,int j) {
            int k=j*4;
            // Reflection across Z converts the exported right-handed system to Unity.
            return new Quaternion(-f.rotations[k],-f.rotations[k+1],f.rotations[k+2],f.rotations[k+3]).normalized;
        }
        public void Sample(float seconds)
        {
            if(data==null)return;
            float t=loop ? Mathf.Repeat(seconds,Duration) : Mathf.Clamp(seconds,0,Duration-1/data.fps);
            float sample=t*data.fps; int a=Mathf.FloorToInt(sample), b=Mathf.Min(a+1,data.frames.Length-1); float blend=sample-a;
            var globals=new Quaternion[bones.Length]; var actor=animator.transform.rotation;
            for(int j=0;j<bones.Length;j++) {
                Quaternion local=Quaternion.Slerp(Rotation(data.frames[a],j),Rotation(data.frames[b],j),blend);
                int parent=data.parents[j]; globals[j]=parent>=0 ? globals[parent]*local : local;
                if(bones[j] && (data.version<2 || data.bodyCaptured)) bones[j].rotation=Quaternion.Slerp(bones[j].rotation,actor*globals[j]*rest[j],weight);
            }
            if(applyRootMotion && bones[0] && (data.version<2 || data.bodyCaptured)) {
                var ar=data.frames[a].root; var br=data.frames[b].root;
                var p=Vector3.Lerp(new Vector3(ar[0],ar[1]-sourceRootY,-ar[2]),new Vector3(br[0],br[1]-sourceRootY,-br[2]),blend);
                bones[0].position=Vector3.Lerp(bones[0].position,rootOrigin+animator.transform.TransformVector(p),weight);
            }
            if(applyFace && data.faceNames!=null && data.frames[a].face!=null && data.frames[b].face!=null) {
                foreach(var binding in faceBindings) {
                    int i=binding.sourceIndex;if(!binding.renderer || i<0 || binding.shapeIndex<0 || i>=data.frames[a].face.Length || i>=data.frames[b].face.Length)continue;
                    float expression=Mathf.Clamp01(Mathf.Lerp(data.frames[a].face[i],data.frames[b].face[i],blend)*binding.gain)*100;
                    binding.renderer.SetBlendShapeWeight(binding.shapeIndex,Mathf.Lerp(binding.renderer.GetBlendShapeWeight(binding.shapeIndex),expression,weight));
                }
            }
        }
    }
}
