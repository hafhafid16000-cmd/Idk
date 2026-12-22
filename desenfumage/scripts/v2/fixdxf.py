import sys
src, dst = sys.argv[1], sys.argv[2]
lines = open(src, 'rb').read().split(b'\r\n')
out=[]; i=0; n=len(lines); fixes=0
while i < n-1:
    code=lines[i]
    try: int(code); 
    except ValueError:
        # stray continuation line: merge into previous value
        out[-1]=out[-1]+b' '+code.strip(); i+=1; fixes+=1; continue
    out.append(code); out.append(lines[i+1]); i+=2
open(dst,'wb').write(b'\r\n'.join(out)+b'\r\n')
print("fixes",fixes)
