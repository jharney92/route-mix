"""Reconcile a closed dry stream. Quantities are integer grams."""
from fractions import Fraction as F
from itertools import product

def assess(rows, target):
    if type(target)!=int or not 0<=target<=100:
        raise ValueError('target must be an integer percent')
    ledger={k:0 for k in ('opening','in','recovered','reject','closing')}
    ids=set()
    counts={k:0 for k in ledger}
    for ident,k,gross,tare in rows:
        if (not isinstance(ident,str) or not ident.strip() or ident.strip() in ids
            or not isinstance(k,str) or k not in ledger or type(gross)!=int
            or type(tare)!=int or not 0<=tare<=gross):
            return 'chain',dict(status='invalid ticket')
        ids.add(ident.strip())
        ledger[k]+=gross-tare
        counts[k]+=1
    if counts['opening']!=1 or counts['closing']!=1:
        return 'chain',dict(status='stock count missing or duplicated')
    start,supply,shipped,waste,end=ledger.values()
    gap=start+supply-shipped-waste-end
    if gap:
        return 'gap',dict(status='hold',unexplained_g=gap)
    if not supply:
        return 'idle',dict(status='undefined')
    low=max(0,shipped-start)
    high=min(shipped,supply)
    status=('met' if low*100>=target*supply else
            'missed' if high*100<target*supply else 'trace lots')
    # Construct both extreme allocations. Fill remaining intake into rejects first.
    def witness(amount):
        rejected=min(waste,supply-amount)
        return dict(recovered=amount,reject=rejected,closing=supply-amount-rejected)
    return ('carry' if status=='trace lots' else 'clear'),dict(status=status,
        minimum_pct=str(F(100*low,supply)),maximum_pct=str(F(100*high,supply)),
        incoming_at_min=witness(low),incoming_at_max=witness(high))

def tickets(a,b,c,d,e):
    return [(str(i),k,n+7,7) for i,(k,n) in enumerate(zip(
        ('opening','in','recovered','reject','closing'),(a,b,c,d,e)))]

main=tickets(40000,100000,110000,10000,20000)
cases={'mixed':(main,80,'carry'),'boundary':(main,70,'clear'),
       'short':(tickets(5,20,9,6,10),50,'clear'),
       'empty':(tickets(100,0,90,5,5),80,'idle'),
       'loss':(tickets(10,20,10,8,9),60,'gap'),
       'gain':(tickets(10,20,15,8,9),60,'gap'),
       'repeat':(main+[main[1]],80,'chain'),'missing':(main[1:],80,'chain'),
       'tare':(main+[('x','in',4,6)],80,'chain')}
if __name__=='__main__':
    total=0
    for a,b in product(range(9),repeat=2):
        for c in range(a+b+1):
            for d in range(a+b-c+1):
                e=a+b-c-d
                rows=tickets(a,b,c,d,e)
                # Independent enumeration of all possible intake allocations.
                feasible=[(x,y,b-x-y) for x in range(c+1) for y in range(d+1)
                          if 0<=b-x-y<=e]
                for limit in (0,1,25,33,50,66,75,80,99,100):
                    total+=1
                    mode,res=assess(rows,limit)
                    assert assess(rows[::-1],limit)==(mode,res)
                    if not b:
                        assert mode=='idle'
                        continue
                    rates=[F(z[0]*100,b) for z in feasible]
                    assert [F(res[k]) for k in ('minimum_pct','maximum_pct')]==[min(rates),max(rates)]
                    for k in ('incoming_at_min','incoming_at_max'):
                        assert tuple(res[k].values()) in feasible
                    states={r>=limit for r in rates}
                    assert res['status']==('trace lots' if len(states)==2 else 'met' if True in states else 'missed')
    print(total,'ledger and threshold combinations plus reversed inputs passed')
