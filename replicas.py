"""Check the matching construction, including loops, twisted pairs, and disjoint components."""
from itertools import product
from math import lcm
from collections import Counter

def pairings(s):
    if not s:
        yield ()
        return
    for j in range(1,len(s)):
        for z in pairings(s[1:j]+s[j+1:]):
            yield ((s[0],s[j]),)+z

def recipe(M):
    h=len(M)
    other=dict(M)|{b:a for a,b in M}
    sign=[0]*h
    lengths=[]
    for j in range(h):
        if sign[j]: continue
        u=2*j
        size=0
        while not sign[u//2]:
            sign[u//2]=2*(u%2)-1
            size+=1
            u=other[u^1]
        assert u==2*j
        lengths.append(size)
    return lcm(*lengths),sign

def verify(M,m,s):
    # labels u = 2j, 2j+1 are the left and right end of place j.
    # Following each edge of M in each copy, followed by an outside join,
    # must go exactly once around the expanded circle.
    q=len(M)
    adj={}
    for a,b in M:
        for t in range(m):
            u=a*m+t;v=b*m+t
            adj[u]=v;adj[v]=u
    front=[];back=[]
    for j in range(q):
        order=range(m)[::s[j]]
        front.extend(2*j*m+t for t in order)
        back.extend((2*j+1)*m+t for t in order)
    arcs={}
    for u,v in zip(back,front[1:]+front[:1]):
        arcs[u]=v;arcs[v]=u
    seen=set()
    u=front[0]
    while u not in seen:
        v=adj[u]
        assert v not in seen
        seen.update((u,v))
        u=arcs[v]
    assert u==front[0] and len(seen)==2*m*q,(M,s,m,len(seen))
    # The same check with all between-place arcs removed.
    for j in range(q):
        u=front[j*m]
        while True:
            v=adj[u]
            if v==back[j*m+m-1]:break
            assert v not in back[m-1::m] and v not in front[::m]
            u=arcs[v]
def main():
    for q in range(1,7):
        count=Counter()
        for M in pairings(tuple(range(q*2))):
            m,s=recipe(M)
            verify(M,m,s)
            count[m]+=1
        print(q,sum(count.values()),'matchings, maximum copies',max(count))
if __name__=='__main__':main()
