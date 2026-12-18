"""Connected IEC-style solution for TEA seed-station S=p(ab+ac+bc).
Only the named demonstration netlist is implemented. No arbitrary routing claim.
"""
from html import escape
from functional_diagrams import root,txt,rect,line
from compose_figure import compose
from itertools import product
GATES=[('u','AND','a','b'),('v','AND','a','c'),('w','AND','b','c'),('z','OR','u','v','w'),('S','AND','z','p')]
def evaluate(bits):
    env=dict(zip('pabc',bits))
    for g,op,*args in GATES:env[g]=int(all(env[x] for x in args) if op=='AND' else any(env[x] for x in args))
    return env['S']
def drawing():
    b='';bus={'p':38,'a':86,'b':134,'c':182}
    for n,x in bus.items():b+=txt(x,17,n,17)+line(x,25,x,285 if n=='p' else 240)
    def junction(x,y):return f'<circle cx="{x}" cy="{y}" r="3.2" fill="#222"/>'
    def route(points):return ''.join(line(*a,*c) for a,c in zip(points,points[1:]))
    def gate(x,y,w,h,s):return rect(x,y,w,h)+txt(x+w/2,y+h/2+6,s,22)
    ports=[]
    for j, (name,_,a,c) in enumerate(GATES[:3]):
        y=42+j*80; b+=gate(285,y,102,54,'&')
        for n,t in [(a,y+16),(c,y+38)]:b+=line(bus[n],t,285,t)+junction(bus[n],t)
        ports.append((387,y+27));b+=txt(407,y+19,name,15)
    b+=gate(530,115,94,68,'≥1')
    for port,x,yp in [(ports[0],455,130),(ports[1],480,149),(ports[2],505,168)]:b+=route([port,(x,port[1]),(x,yp),(530,yp)])
    b+=txt(645,141,'z',15)+gate(714,121,90,64,'&')+route([(624,149),(679,149),(679,137),(714,137)])
    b+=junction(38,285)+route([(38,285),(691,285),(691,169),(714,169)])
    b+=line(804,153,850,153)+txt(845,143,'S',18)
    return compose(root(870,305,b),[],178)
if __name__=='__main__':
    for bits in product((0,1),repeat=4):
        p,a,b,c=bits;assert evaluate(bits)==int(p and (a+b+c>=2))
    print('16/16 semantic netlist cases')
