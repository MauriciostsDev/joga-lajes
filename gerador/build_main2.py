import json, subprocess, sys
sys.path.insert(0, 'gen')
from build_main import pix, VOLLEY
data = json.loads(subprocess.check_output(['python3', 'gen/gen_soft.py', 'canvas/project']).decode())
anch = data['anchors']
ICON_BALL = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><path d="M12 7.2l3.6 2.6-1.4 4.2H9.8L8.4 9.8z" fill="currentColor"/><path d="M12 7.2V2.6M15.6 9.8l4.3-1.6M14.2 14l2.7 3.9M9.8 14l-2.7 3.9M8.4 9.8L4.1 8.2"/></svg>'
ICON_VOLLEY = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><path d="M12 2.5c-1.5 4-1 8 1.5 10.5M21 9.5c-4-.8-7.6.4-9.5 3.5M5 19c2-3.4 5.3-5.6 8.5-6M13.5 13c1.8 3 1.6 6.3.5 8.4M13.5 13c3.6.5 6.3 2.3 7.4 4.3"/></svg>'
ICON_TICKET = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M3 8a2 2 0 012-2h14a2 2 0 012 2v2a2 2 0 000 4v2a2 2 0 01-2 2H5a2 2 0 01-2-2v-2a2 2 0 000-4z"/><path d="M14.5 6v12" stroke-dasharray="2 2.2"/></svg>'
ICON_TICKET_SM = ICON_TICKET.replace('width="30" height="30"', 'width="22" height="22"')
PX = {'I': '#1b2140', 'W': '#ffffff', 'Y': '#ffd23f', 'B': '#93c5fd'}
import build_main
build_main.COL.update(PX)
PIXEL_BALL = pix(VOLLEY, 20)
s = open('gen/Main2.tpl.html').read()
s = s.replace('%%HULLS%%', json.dumps(data['hulls'], ensure_ascii=False))
for k, v in anch.items():
    s = s.replace(f'%%AX_{k}%%', str(v[0])).replace(f'%%AY_{k}%%', str(v[1]))
for k, v in dict(ICON_BALL=ICON_BALL, ICON_VOLLEY=ICON_VOLLEY, ICON_TICKET_SM=ICON_TICKET_SM, ICON_TICKET=ICON_TICKET, PIXEL_BALL='').items():
    s = s.replace(f'%%{k}%%', v)
assert '%%' not in s, s[s.index('%%')-40:s.index('%%')+40]
open('canvas/project/Main.dc.html', 'w').write(s)
print(anch, len(s))
