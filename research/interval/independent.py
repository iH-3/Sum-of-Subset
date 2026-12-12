"""Independent combinatorial checks, without external packages."""
import itertools as it

def need(ok,msg):
    if not ok:
        raise ValueError(msg)

def check():
    # Sorted categories L,c,b,a,D,-a',-b',-c',-L'.  D means one core slot.
    # Every category word not bounded coordinatewise by L,c,b,a has to occur.
    allowed={w for w in it.combinations_with_replacement(range(9),4)
             if any(z<i for i,z in enumerate(w))}
    inventory=[]
    inventory.extend((0,0,x,y) for x,y in it.combinations_with_replacement(range(9),2))
    inventory.extend((i,1,1,x) for i in (0,1) for x in range(1,9))
    inventory.extend([(0,1,2,2),(0,2,2,2),(1,1,2,2),(1,2,2,2),(2,2,2,2)])
    need(set(inventory)==allowed and len(inventory)==len(allowed),'top inventory')
    need([sum(w.count(4)==i for w in inventory) for i in range(3)]==[55,10,1],'slots')
    base=set(range(-31,32))|{sign*x for sign in (1,-1) for x in (93,155,217,713)}
    fs={0}
    for x in base:
        fs|={t+x for t in fs}
    two={x+y for x in base for y in base}
    four={x+y for x in two for y in two}
    need(len(base)==71 and fs==set(range(-1674,1675)) and fs<=four,'71 example')
    print('PASS 66 sorted categories and 3349 targets of the 71-point example')
if __name__=='__main__':
    check()
