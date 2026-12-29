import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    g=getattr(p,sys.argv[1]).launch().new_context().new_page(); e=[]; g.on('pageerror',lambda x:e.append(str(x)))
    for q in ['','?sound=old','?sound=old&lean=1','?lean=1','?sound=dll','?track=1','?record=1','?engine=jitLegacyNoTail','?engine=jitLegacyNoTail&sound=new','?sound=foo','?patch=stream']:
        g.goto('http://localhost:8766/'+q); g.wait_for_timeout(3500)
        l=g.evaluate("document.getElementById('log-view').value"); import re
        print(q or '(plain)','|',re.findall(r'cache files for engine (\S+)',l)[-1:],re.findall(r'\?sound=\S+ is not known',l),'midi',g.evaluate('!!window.AnyTouhouMidi'))
    print('errors',e)
