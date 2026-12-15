#if UNITY_EDITOR
using System;
using UnityEditor;
using UnityEngine;
using Jeru.MotionStudio;

public sealed class JeruMotionBaker : EditorWindow
{
    Animator character;
    TextAsset source;
    [MenuItem("Krispy Kleen/Motion Studio/Bake Animation")]
    static void Open() => GetWindow<JeruMotionBaker>("Krispy Kleen Motion Baker");
    void OnGUI() {
        GUILayout.Label("Capture → Jeru",EditorStyles.boldLabel);
        EditorGUILayout.HelpBox("Assign Jeru's Humanoid Animator and motion.json. A temporary character copy is used for baking. The result is a Humanoid .anim with muscle curves; your scene remains untouched.",MessageType.Info);
        character=(Animator)EditorGUILayout.ObjectField("Character",character,typeof(Animator),true);
        source=(TextAsset)EditorGUILayout.ObjectField("Motion JSON",source,typeof(TextAsset),false);
        EditorGUILayout.HelpBox("Place the character in its neutral T-pose before baking. Finger muscles and matching facial blendshapes are baked together. Root travel is not baked; clips are in-place. Facial curves target this character's mesh paths.",MessageType.None);
        using(new EditorGUI.DisabledScope(!character || !source || !character.isHuman)) if(GUILayout.Button("Bake Humanoid .anim")) Bake();
    }
    void Bake() {
        string path=EditorUtility.SaveFilePanelInProject("Save Jeru animation","JeruCapture","anim","Save the baked animation");
        if(string.IsNullOrEmpty(path))return;
        BakeToAsset(character,source,path);
    }
    public static void BakeToAsset(Animator character,TextAsset source,string path) {
        GameObject clone=null; HumanPoseHandler handler=null;
        try {
            clone=Instantiate(character.gameObject); clone.name="JeruMotionBakeTemporary"; clone.hideFlags=HideFlags.HideAndDontSave;
            // Stop existing gesture/show components from competing with the sampled motion.
            foreach(var component in clone.GetComponentsInChildren<MonoBehaviour>(true)) component.enabled=false;
            var anim=clone.GetComponent<Animator>(); anim.enabled=false;
            var player=clone.AddComponent<JeruMotionPlayer>(); player.enabled=false; player.animator=anim; player.weight=1; player.loop=false;
            player.Load(source.text);
            handler=new HumanPoseHandler(anim.avatar,anim.transform);
            var clip=new AnimationClip {name=player.Data.name,frameRate=player.Data.fps};
            var curves=new AnimationCurve[HumanTrait.MuscleCount]; for(int i=0;i<curves.Length;i++)curves[i]=new AnimationCurve();
            var rootCurves=new AnimationCurve[7];for(int i=0;i<7;i++)rootCurves[i]=new AnimationCurve();
            var bindings=player.FaceBindings;var faceCurves=new AnimationCurve[bindings.Length];for(int i=0;i<bindings.Length;i++)faceCurves[i]=new AnimationCurve();
            var pose=new HumanPose(); Quaternion previous=Quaternion.identity;
            for(int frame=0;frame<player.Data.frames.Length;frame++) {
                float t=frame/player.Data.fps; player.Sample(t); handler.GetHumanPose(ref pose);
                for(int i=0;i<curves.Length;i++)curves[i].AddKey(new Keyframe(t,pose.muscles[i]));
                var q=pose.bodyRotation;if(Quaternion.Dot(previous,q)<0)q=new Quaternion(-q.x,-q.y,-q.z,-q.w);previous=q;
                float[] values={pose.bodyPosition.x,pose.bodyPosition.y,pose.bodyPosition.z,q.x,q.y,q.z,q.w};
                for(int i=0;i<7;i++)rootCurves[i].AddKey(new Keyframe(t,values[i]));
                for(int i=0;i<bindings.Length;i++) if(bindings[i].renderer && bindings[i].shapeIndex>=0)
                    faceCurves[i].AddKey(new Keyframe(t,bindings[i].renderer.GetBlendShapeWeight(bindings[i].shapeIndex)));
            }
            if(player.Data.version<2 || player.Data.bodyCaptured)
                for(int i=0;i<curves.Length;i++)AnimationUtility.SetEditorCurve(clip,EditorCurveBinding.FloatCurve("",typeof(Animator),HumanTrait.MuscleName[i]),curves[i]);
            string[] rootNames={"RootT.x","RootT.y","RootT.z","RootQ.x","RootQ.y","RootQ.z","RootQ.w"};
            if(player.Data.version<2 || player.Data.bodyCaptured)
                for(int i=0;i<7;i++)AnimationUtility.SetEditorCurve(clip,EditorCurveBinding.FloatCurve("",typeof(Animator),rootNames[i]),rootCurves[i]);
            for(int i=0;i<bindings.Length;i++) if(bindings[i].renderer && bindings[i].shapeIndex>=0) {
                string meshPath=AnimationUtility.CalculateTransformPath(bindings[i].renderer.transform,anim.transform);
                AnimationUtility.SetEditorCurve(clip,EditorCurveBinding.FloatCurve(meshPath,typeof(SkinnedMeshRenderer),"blendShape."+bindings[i].targetShape),faceCurves[i]);
            }
            clip.EnsureQuaternionContinuity(); AssetDatabase.CreateAsset(clip,path);AssetDatabase.SaveAssets();Selection.activeObject=clip;
            Debug.Log("Krispy Kleen Motion Studio baked "+path+" with "+bindings.Length+" mapped facial curves.");
        } catch(Exception e) {Debug.LogException(e);if(Application.isBatchMode)throw;EditorUtility.DisplayDialog("Bake failed",e.Message,"OK");}
        finally {handler?.Dispose();if(clone)DestroyImmediate(clone);}
    }
}
#endif
