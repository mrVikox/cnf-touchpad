"""python test_mod.py <folder with SDL3.dll (the mod) and SDL3_real.dll> forward.def"""
import ctypes as C,sys,time
d=sys.argv[1]; V=C.c_void_p
m=C.CDLL(d+'\\SDL3.dll',winmode=8); r=C.CDLL(d+'\\SDL3_real.dll',winmode=8)
names=[l.split(' = ')[0].strip() for l in open(sys.argv[2]) if ' = ' in l]
bad=[n for n in names if C.cast(getattr(m,n),V).value!=C.cast(getattr(r,n),V).value]
print('forwarded',len(names),'wrong',len(bad)); assert not bad
class Desc(C.Structure):
    _fields_=[('version',C.c_uint32)]+[(n,C.c_uint16) for n in 'type padding vendor product naxes nbuttons nballs nhats ntouchpads nsensors p0 p1'.split()]+[('button_mask',C.c_uint32),('axis_mask',C.c_uint32),('name',C.c_char_p)]+[('p%d'%i,V) for i in range(2,13)]
def fn(n,res,*a,lib=m):
    f=getattr(lib,n); f.restype=res; f.argtypes=a; return f
err=fn('SDL_GetError',C.c_char_p)
def ok(x):
    assert x,err(); return x
ok(fn('SDL_InitSubSystem',C.c_bool,C.c_uint32)(0x2000))
t=Desc(type=1,naxes=6,nbuttons=21,button_mask=(1<<21)-1,axis_mask=63,name=b'test'); t.version=C.sizeof(Desc)
j=ok(fn('SDL_AttachVirtualJoystick',C.c_uint32,V)(C.byref(t)))
pad=ok(fn('SDL_OpenGamepad',V,C.c_uint32)(j)); joy=ok(fn('SDL_GetGamepadJoystick',V,V)(pad))
setb=fn('SDL_SetJoystickVirtualButton',C.c_bool,V,C.c_int,C.c_bool); upd=fn('SDL_UpdateGamepads',None)
A=(V,C.c_int); gm=fn('SDL_GetGamepadButton',C.c_bool,*A); gr=fn('SDL_GetGamepadButton',C.c_bool,*A,lib=r)
def state(g): return {b for b in range(21) if g(pad,b)}
for p in range(21):
    ok(setb(joy,p,True)); upd(); a,b=state(gr),state(gm)
    assert a=={p},(p,a); assert b==({p,4} if p==20 else {p}),(p,b)
    ok(setb(joy,p,False)); upd(); assert not state(gm)
for p in(4,20): setb(joy,p,True)
upd(); assert state(gm)=={4,20}; setb(joy,4,False); upd(); assert 4 in state(gm); setb(joy,20,False); upd(); assert not state(gm)
assert gm(None,4) is False
print('buttons: all 21 correct; touchpad also gives Back; released cleanly')
n=C.c_int(); ids=fn('SDL_GetGamepads',C.POINTER(C.c_uint32),V)(C.byref(n))
for k in range(n.value):
    if ids[k]==j: continue
    q=fn('SDL_OpenGamepad',V,C.c_uint32)(ids[k])
    mp=fn('SDL_GetGamepadMapping',C.c_char_p,V)(q) or b''
    print('real pad:',fn('SDL_GetGamepadName',C.c_char_p,V)(q),'type',fn('SDL_GetRealGamepadTypeForID',C.c_int,C.c_uint32)(ids[k]),[x for x in mp.decode().split(',') if x.split(':')[0] in('back','touchpad')])
    fn('SDL_CloseGamepad',None,V)(q)
print('PASS')
