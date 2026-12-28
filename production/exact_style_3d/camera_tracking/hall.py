import pycolmap,numpy as np
from world import S,F,plane
r=pycolmap.Reconstruction(S+'/an/sf/hall/0');IM={int(i.name[:4]):i for i in r.images.values()}  # keys = FILE numbers here
def pose(f):
    M=IM[f].cam_from_world().matrix();return M[:,:3],M[:,3]
def pts(f,b):
    o=[]
    for p in IM[f].points2D:
        if p.has_point3D() and b[0]<=p.xy[0]<=b[2] and b[1]<=p.xy[1]<=b[3]:
            q=r.points3D[p.point3D_id]
            if q.error<1.6 and q.track.length()>=4:o.append((*p.xy,*q.xyz))
    return np.array(o)
def ray(f,x,y):
    R,t=pose(f);d=R.T@np.array([(x-288)/F,(y-512)/F,1.]);return -R.T@t,d
