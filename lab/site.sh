# lab site with the plant engine in place of the track engine
cd /home/claude/w; rm -rf scp; mkdir scp; for f in sc5/*; do ln -s /home/claude/w/$f scp/$(basename $f); done
rm scp/boxedwine-jit-legacy-notail-track.*; cd engb && git fetch -q origin +lean-out-plant:refs/remotes/origin/lean-out-plant && for x in js wasm; do git show origin/lean-out-plant:plant/boxedwine.$x > ../scp/boxedwine-jit-legacy-notail-track.$x || exit 1; done
cd ../site; python3 engine-patches/share_groups.py ../scp/boxedwine-jit-legacy-notail-track.js; python3 engine-patches/share_instances.py ../scp/boxedwine-jit-legacy-notail-track.js
python3 - <<'P'
import re
p='/home/claude/w/scp/boxedwine-jit-legacy-notail-track.js'; s=open(p).read()
n=0
for f in 'DrawArrays BindBuffer Uniform4fv UseProgram BindTexture DrawBuffers ActiveTexture ColorMask BlitFramebuffer Disable'.split():
    a=f'emscripten_gl{f}:_emscripten_gl{f}'
    c=len(re.findall(re.escape(a)+r'(?=[,}])',s)); s=re.sub(re.escape(a)+r'(?=[,}])',f'emscripten_gl{f}:plantWrap("eg:{f[0].lower()+f[1:]}",_emscripten_gl{f})',s); n+=c; print(f,c,end=' ')
open(p,'w').write(s); print(n)
P
sed "s#'/home/claude/w/sc5'#'/home/claude/w/scp'#" ../aud/srv.py > /tmp/srvp.py; (setsid nohup python3 /tmp/srvp.py 8768 0 1 >/dev/null 2>&1 &)
