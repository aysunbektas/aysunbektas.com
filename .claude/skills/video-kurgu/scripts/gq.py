import json,sys
def bad(r):
    if r[1] is None: return 'n'
    if r[5]>0.5: return 'b'   # blink
    if r[1]>0.72: return 'D'
    if abs(r[2])>0.4: return 'S'
    if r[1]>0.6: return 'd'
    return '.'
def show(g):
    for k,R in g.items():
        s=''.join(bad(r) for r in R); n=sum(c in 'DS' for c in s)
        print(f"{k:8s} {R[0][0]:8.2f} bad={n:2d}/{len(s)} {s}")
if __name__=='__main__':
    for f in sys.argv[1:]: show(json.load(open(f)))
