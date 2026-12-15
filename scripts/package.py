"""Assemble support files and source/Windows ZIPs after a PyInstaller build."""
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
APP=DIST/'KrispyKleenMotionStudio'

def archive(folder,target,source=False):
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as output:
        for path in folder.rglob('*'):
            if not path.is_file():continue
            relative=path.relative_to(folder)
            if {'.git','.venv','__pycache__','.pytest_cache'}.intersection(relative.parts):continue
            if relative.parts[0] in {'data','build','dist'}:continue
            if relative.name=='runtime-path.txt' or path.suffix=='.pyc':continue
            if source and relative.parts[0]=='models':continue
            output.write(path,folder.name+'/'+relative.as_posix())

if __name__=='__main__':
    if not (APP/'KrispyKleenMotionStudio.exe').is_file():
        raise SystemExit('Build the Windows executable into dist first; see README.md.')
    for name in ['README.md','ATTRIBUTION.md','VALIDATION.md','LICENSE','SAM-LICENSE.txt','Setup-GPU.ps1','requirements-sam.txt','Jeru-VerificationSample.anim']:
        shutil.copy2(ROOT/name,APP/name)
    for name in ['integrations','scripts','vendor','docs']:
        shutil.copytree(ROOT/name,APP/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.git'))
    archive(APP,DIST/'KrispyKleenMotionStudio-Windows.zip')
    archive(ROOT,DIST/'KrispyKleenMotionStudio-Source.zip',source=True)
    print('Created Windows and source archives in dist/. Local takes and SAM weights excluded.')
