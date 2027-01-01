import struct,sys
def exports(path):
    d=open(path,'rb').read(); pe=struct.unpack_from('<I',d,0x3c)[0]
    n,=struct.unpack_from('<H',d,pe+6); o,=struct.unpack_from('<H',d,pe+20)
    secs=[struct.unpack_from('<IIII',d,pe+24+o+40*i+8) for i in range(n)]
    off=lambda r: next(r-va+raw for vs,va,rs,raw in secs if va<=r<va+rs)
    t=off(struct.unpack_from('<I',d,pe+24+112)[0]); c,=struct.unpack_from('<I',d,t+24); a=off(struct.unpack_from('<I',d,t+32)[0])
    out=[]
    for i in range(c):
        p=off(struct.unpack_from('<I',d,a+4*i)[0]); out.append(d[p:d.index(b'\0',p)].decode())
    return out
if __name__=='__main__':
    names=exports(sys.argv[1]); assert 'SDL_GetGamepadButton' in names
    with open(sys.argv[2],'w',newline='\n') as f:
        f.write('EXPORTS\n  SDL_GetGamepadButton\n'+''.join(f'  {n} = SDL3_real.{n}\n' for n in names if n!='SDL_GetGamepadButton'))
    if len(sys.argv)>3:
        open(sys.argv[3],'w',newline='\n').write('LIBRARY SDL3_real.dll\nEXPORTS\n'+''.join(f'  {n}\n' for n in names if n!='SDL_GetGamepadButton'))
    print(len(names),'exports')
