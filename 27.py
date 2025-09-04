#106031
"""Файл для примера работы программы"""
from math import dist
def dbscan(a,r):
    cl = []
    while a:
        cl.append([a.pop(0)])
        for i in cl[-1]:
            for j in a[:]:
                if dist(i,j) <= r:
                    cl[-1].append(j)
                    a.remove(j)
    return cl
f = open('temp/27_b.txt')
s = f.readline()
a = [list(map(float, i.replace(',','.').split())) for i in f]
cl1 = dbscan(a,0.65)
px = []
py = []
for sys1 in cl1:
    max_perimetr = 0
    stars = []
    if len(sys1) > 10:
        cl2 = dbscan(sys1,0.01)
        for sys2 in cl2:
            if len(sys2) == 3:
                dists = [dist(sys2[0],sys2[1]), dist(sys2[1],sys2[2]),dist(sys2[2],sys2[0])]
                if dists[0] <= 0.01 and dists[1] <= 0.01 and dists[2] <= 0.01:
                    if max(dists)**2 < (min(dists)**2 + (sum(dists) - min(dists) - max(dists))**2):
                        if sum(dists) > max_perimetr:
                            max_perimetr = sum(dists)
                            stars = sys2
    if stars:
        for x,y in stars:
            px.append(x)
            py.append(y)
print(int(sum(px)/len(px)*10000))
print(int(sum(py)/len(py)*10000))