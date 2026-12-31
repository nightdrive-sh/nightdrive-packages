# run.py QS [GROUP]: each group in a home and process of its own, side by side, each with a /var/tmp of its own, as Quickshell without the patch watches that too. A throwaway home, offscreen; counts the scans and follows the apps the config sees.
import os, sys, atexit, subprocess, tempfile, time, shutil, threading
qs=sys.argv[1]
if len(sys.argv)<3:
    ps=[subprocess.Popen(['bwrap','--dev-bind','/','/','--tmpfs','/var/tmp','--die-with-parent',sys.executable,'-I',__file__,qs,g],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for g in ('basic','dup','deep','moved','remade','existing','links','unreadable')]
    for p in ps: print(p.communicate(timeout=60)[0],end='')
    bad=sum(p.returncode!=0 for p in ps); print('ALL OK' if not bad else f'{bad} GROUPS FAILED'); sys.exit(bool(bad))
G=sys.argv[2]; H=tempfile.mkdtemp(prefix='qs6382-',dir='/var/tmp'); home=H+'/home'; sysd=H+'/sys'
os.makedirs(home); os.makedirs(sysd+'/applications'); os.makedirs(H+'/cfg'); os.makedirs(H+'/run',0o700)
def app(path,name,inplace=False):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    t=path if inplace else path+'.new~'
    open(t,'w').write(f'[Desktop Entry]\nType=Application\nName={name}\nExec=true\n')
    if not inplace: os.rename(t,path)
app(sysd+'/applications/a.desktop','A'); app(sysd+'/applications/dup.desktop','DupSys')
if G=='existing':
    app(home+'/.local/share/applications/dup.desktop','DupHome'); app(home+'/.local/share/applications/b.desktop','B')
open(H+'/cfg/shell.qml','w').write('''import QtQuick
import Quickshell
ShellRoot {
  property var seen: ({}); property int n: 0
  function show() {
    const v = DesktopEntries.applications.values.slice().sort((a,b) => a.id < b.id ? -1 : 1)
    console.warn("APPS " + v.map(e => e.id + "=" + e.name).join(","))
  }
  Connections { target: DesktopEntries.applications; function onObjectInsertedPost(o, i) { console.warn("INSERT " + o.id) } }
  Timer { interval: 150; running: true; repeat: true; triggeredOnStart: true; onTriggered: show() }
}''')
env={'HOME':home,'XDG_DATA_HOME':home+'/.local/share','XDG_DATA_DIRS':sysd,'XDG_RUNTIME_DIR':H+'/run','PATH':'/usr/bin','LANG':'C.UTF-8','QT_QPA_PLATFORM':'offscreen','QT_QPA_PLATFORMTHEME':'generic','DBUS_SESSION_BUS_ADDRESS':f'unix:path={H}/no','LD_LIBRARY_PATH':os.environ.get('LD_LIBRARY_PATH','')}
# Its output to a pipe is buffered: a terminal's isn't.
import pty; m,sl=pty.openpty()
p=subprocess.Popen([qs,'--no-color','-p',H+'/cfg','--log-rules','quickshell.desktopentry.debug=true'],env=env,stdin=subprocess.DEVNULL,stdout=sl,stderr=sl)
os.close(sl); out=os.fdopen(m,errors='replace')
log=[]; 
def reader():
    try:
        for l in out: log.append(l)
    except OSError: pass
threading.Thread(target=reader,daemon=True).start()
scans=lambda: sum('performing full rescan' in l for l in log)
ins=lambda: sum('INSERT' in l for l in log)
def apps():
    l=[l for l in log if 'APPS ' in l]; return l[-1].split('APPS ')[1].strip() if l else None
def step(what,do,want=None,quiet=False):
    s,i=scans(),ins(); do(); end=time.time()+(1.5 if quiet else 3)
    while time.time()<end and (quiet or apps()!=want): time.sleep(.05)
    time.sleep(.4)
    ok = scans()==s and ins()==i if quiet else apps()==want
    print('ok  ' if ok else 'FAIL',G,what,f'scans+{scans()-s} inserts+{ins()-i}',apps(),flush=True); return ok
L=home+'/.local/share/applications'
def many():
    for i in range(10): open(f'{home}/.f{time.time()}','x').close(); time.sleep(.15)
def stop():
    p.terminate()
    try: p.wait(5)
    except subprocess.TimeoutExpired: p.kill()
    shutil.rmtree(H)
atexit.register(stop)
r=[]; base='a=A,dup=DupSys'
def t(*a,**k): r.append(step(*a,**k))
e=time.time()+10
while not apps() and time.time()<e: time.sleep(.05)
if apps()!=('a=A,b=B,dup=DupHome' if G=='existing' else base): print('FAIL',G,'start',apps(),*log[-15:]); sys.exit(1)
if G=='basic':
    t('files in home',many,quiet=True)
    t('applications made later (with ~/.local)',lambda:app(L+'/b.desktop','B'),'a=A,b=B,dup=DupSys')
    t('new app later in it',lambda:app(L+'/c.desktop','C'),'a=A,b=B,c=C,dup=DupSys')
    t('file in ~/.local/share',lambda:open(home+'/.local/share/x','w').close(),quiet=True)
    t('changed by rename',lambda:app(L+'/c.desktop','C2'),'a=A,b=B,c=C2,dup=DupSys')
    t('changed in place',lambda:app(L+'/c.desktop','C3',True),'a=A,b=B,c=C3,dup=DupSys')
    t('in place again',lambda:app(L+'/c.desktop','C4',True),'a=A,b=B,c=C4,dup=DupSys')
    t('removed',lambda:os.unlink(L+'/c.desktop'),'a=A,b=B,dup=DupSys')
    t('files in home at the end',many,quiet=True)
if G=='dup':
    t('override in home',lambda:app(L+'/dup.desktop','DupHome'),'a=A,dup=DupHome')
    i=ins(); t('another app',lambda:app(L+'/d.desktop','D'),'a=A,d=D,dup=DupHome')
    r.append(ins()-i==1); print('ok  ' if r[-1] else 'FAIL',G,'only d inserted, dup keeps its object')
    t('override removed',lambda:os.unlink(L+'/dup.desktop'),'a=A,d=D,dup=DupSys')
    def hide():
        with open(L+'/a.desktop','w') as f: f.write('[Desktop Entry]\nType=Application\nName=A\nExec=true\nHidden=true\n')
    t('hidden in home',hide,'d=D,dup=DupSys')
    t('shown again',lambda:os.unlink(L+'/a.desktop'),'a=A,d=D,dup=DupSys')
if G=='deep':
    t('subfolders two deep',lambda:app(L+'/s/t/e.desktop','E'),base+',s-t-e=E')
    t('another there',lambda:app(L+'/s/t/f.desktop','F'),base+',s-t-e=E,s-t-f=F')
    t('app beside a deeper folder',lambda:app(L+'/s/g.desktop','G'),base+',s-g=G,s-t-e=E,s-t-f=F')
if G=='moved':
    t('home app',lambda:app(L+'/b.desktop','B'),'a=A,b=B,dup=DupSys')
    t('applications moved away',lambda:os.rename(L,home+'/old'),base)
    t('change in the moved one',lambda:app(home+'/old/z.desktop','Z'),quiet=True)
    os.makedirs(home+'/dots'); app(home+'/dots/g.desktop','G')
    t('applications is a symlink',lambda:os.symlink(home+'/dots',L),base+',g=G')
    t('app in the symlinked',lambda:app(home+'/dots/h.desktop','H'),base+',g=G,h=H')
if G=='remade':
    t('home app',lambda:app(L+'/b.desktop','B'),'a=A,b=B,dup=DupSys')
    t('~/.local moved away',lambda:os.rename(home+'/.local',home+'/.l2'),base)
    t('~/.local made anew',lambda:app(L+'/i.desktop','I'),base+',i=I')
    t('applications removed',lambda:shutil.rmtree(L),base)
    t('and made anew',lambda:app(L+'/j.desktop','J'),base+',j=J')
    t('app there later',lambda:app(L+'/k.desktop','K'),base+',j=J,k=K')
if G=='existing':
    b='a=A,b=B,dup=DupHome'
    t('files in home',many,quiet=True)
    t('file in ~/.local/share',lambda:open(home+'/.local/share/x','w').close(),quiet=True)
    t('changed in place',lambda:app(L+'/b.desktop','B2',True),b.replace('=B','=B2'))
    i=ins(); t('new app',lambda:app(L+'/c.desktop','C'),'a=A,b=B2,c=C,dup=DupHome')
    r.append(ins()-i==1); print('ok  ' if r[-1] else 'FAIL',G,'only c inserted, dup keeps its object')
    t('removed',lambda:os.unlink(L+'/c.desktop'),'a=A,b=B2,dup=DupHome')
if G=='links':
    os.makedirs(home+'/dots/x'); app(home+'/dots/x/l.desktop','L'); os.makedirs(L)
    t('app is a symlink',lambda:os.symlink(home+'/dots/x/l.desktop',L+'/l.desktop'),base+',l=L')
    t('its target gone',lambda:os.rename(home+'/dots/x/l.desktop',home+'/l'),base)
    t('and back',lambda:os.rename(home+'/l',home+'/dots/x/l.desktop'),base+',l=L')
    t('the folder of its target gone',lambda:os.rename(home+'/dots',home+'/away'),base)
    t('files in home with a broken link',many,quiet=True)
    t('and back',lambda:os.rename(home+'/away',home+'/dots'),base+',l=L')
    shutil.rmtree(L); t('applications a broken symlink',lambda:os.symlink(home+'/later/apps',L),base)
    t('its target made',lambda:app(home+'/later/apps/m.desktop','M'),base+',m=M')
if G=='unreadable':
    os.makedirs(L+'/s'); os.chmod(L+'/s',0); time.sleep(.5)
    t('folder readable later',lambda:(os.chmod(L+'/s',0o700),time.sleep(.5),app(L+'/s/n.desktop','N')),base+',s-n=N')
    t('app there later',lambda:app(L+'/s/o.desktop','O'),base+',s-n=N,s-o=O')
if p.poll() is not None: print('FAIL',G,'qs ended',p.returncode); r.append(False)
sys.exit(not all(r))
