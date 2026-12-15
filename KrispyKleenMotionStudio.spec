# PyInstaller Windows desktop distribution. GPU inference stays in its own Python runtime.
from PyInstaller.utils.hooks import collect_data_files, collect_submodules
a=Analysis(['launch.py'],pathex=['.'],
    binaries=[],datas=[('app/static','app/static'),('models/face_landmarker.task','models'),('app/sam_worker.py','app'),('app/motion.py','app'),('app/video.py','app'),('app/__init__.py','app')]+collect_data_files('mediapipe')+collect_data_files('imageio_ffmpeg'),
    hiddenimports=['app.server','app.engines','app.motion','app.details','app.video','backports.tarfile']+collect_submodules('mediapipe'),
    excludes=['torch','torchvision','jax','jaxlib','pytest','IPython','notebook'],noarchive=False)
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,[],exclude_binaries=True,name='KrispyKleenMotionStudio',console=True)
coll=COLLECT(exe,a.binaries,a.datas,strip=False,upx=False,name='KrispyKleenMotionStudio')
