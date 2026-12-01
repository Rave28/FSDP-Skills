"""Exact bounded EF game for simple undirected graphs, no constants, equality included."""
from functools import lru_cache

def cycles(lengths):
    if not lengths or any(type(n) is not int or n<3 for n in lengths): raise ValueError('cycle lengths >=3')
    N=sum(lengths); g=[[0]*N for _ in range(N)]; offset=0
    for n in lengths:
        for i in range(n):
            a=offset+i; b=offset+(i+1)%n; g[a][b]=g[b][a]=1
        offset+=n
    return g

def _graph(G):
    G=tuple(tuple(row) for row in G); n=len(G)
    if n>16 or any(len(row)!=n for row in G): raise ValueError('square adjacency, at most 16 vertices')
    for i in range(n):
        if G[i][i] or any(v not in (0,1) for v in G[i]) or any(G[i][j]!=G[j][i] for j in range(n)): raise ValueError('simple undirected graphs only')
    return G

def ef_equivalent(A,B,q):
    if type(q) is not int or not 0<=q<=3: raise ValueError('exact helper supports q=0..3')
    A=_graph(A); B=_graph(B)
    @lru_cache(None)
    def win(xs,ys,r):
        for i in range(len(xs)):
            for j in range(i):
                if (xs[i]==xs[j])!=(ys[i]==ys[j]) or A[xs[i]][xs[j]]!=B[ys[i]][ys[j]]: return False
        if r==0: return True
        for x in range(len(A)):
            if not any(win(xs+(x,),ys+(y,),r-1) for y in range(len(B))): return False
        for y in range(len(B)):
            if not any(win(xs+(x,),ys+(y,),r-1) for x in range(len(A))): return False
        return True
    return win((),(),q)

def locality_sizes(q):
    if type(q) is not int or q<0 or q>1000: raise ValueError('nonnegative q<=1000')
    L=(q+1)*(2**(q+1)+1)+1
    if L<3: L=3
    return {'component_length':L,'total_vertices':2*L,'connected_lengths':[2*L],'disconnected_lengths':[L,L]}

if __name__=='__main__':
    print('C12 vs C6+C6 at q=3:',ef_equivalent(cycles([12]),cycles([6,6]),3))
    print('C3+C3 vs C6 at q=3:',ef_equivalent(cycles([3,3]),cycles([6]),3))
    print('Constructed finite worlds for q=5:',locality_sizes(5))
