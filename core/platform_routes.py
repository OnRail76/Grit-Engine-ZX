"""Original ENCOFREITOR route helper adapted to accept tile IDs explicitly.
MIT, Tony C. Ware. See provenance/arcade48_sources.md.
This searches the abstract geometry; original tests execute the routes on Z80.
"""
import heapq,itertools
def astar(g,start,goal,lift,solid,L):
 def supported(x,y):return 2<=x<=29 and 5<=y<=22 and g[y][x] in solid
 def edges(p):
  x,y=p
  for d in (-1,1):
   if supported(x+d,y):yield (x+d,y),('walk',d),3
   # jump to a reachable same-height surface; 17 logic ticks, 5 cell worst-case reach
   for n in range(2,6):
    xx=x+d*n
    if supported(xx,y) and any(not supported(x+d*k,y) for k in range(1,n)):
     yield (xx,y),('jump',d),19
  if y>5 and g[y-1][x]==L:yield (x,y-1),('ladder',-1),3
  if y<22 and g[y][x]==L and supported(x,y+1):yield (x,y+1),('ladder',1),3
  if lift:
   lx,top,bot=lift;land=lx-2 if lx>16 else lx+2
   if x==land and top<=y<=bot and (22-y)%3==0:
    for yy in range(top,bot+1,3):
     if yy!=y and supported(land,yy):yield (land,yy),('lift',lx),90+abs(yy-y)*12
 # Dijkstra; if player is in lift shaft, route disembark specially in caller
 if start==goal:return []
 q=[(0,0,start)];seen={start:0};parent={};serial=itertools.count(1)
 while q:
  cost,_,p=heapq.heappop(q)
  if cost!=seen[p]:continue
  if p==goal:
   out=[]
   while p!=start:
    prev,act=parent[p];out.append((p,act));p=prev
   return out[::-1]
  for n,a,w in edges(p):
   nc=cost+w
   if nc<seen.get(n,10**9):seen[n]=nc;parent[n]=(p,a);heapq.heappush(q,(nc,next(serial),n))
 raise AssertionError(('route',start,goal,sorted(seen),lift))
