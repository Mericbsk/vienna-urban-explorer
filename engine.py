"""Approximate, reproducible spatial scenario analysis in a local metric plane."""
import json
import math
from pathlib import Path

R = 6371008.8
LAT0, LON0 = 48.21, 16.37
SCALE = R * math.cos(math.radians(LAT0))
CELL = 500
ROOT = Path(__file__).resolve().parent

def project(lon, lat):
    return (math.radians(lon-LON0)*SCALE, math.radians(lat-LAT0)*R)

def unproject(x, y):
    return (LON0+math.degrees(x/SCALE), LAT0+math.degrees(y/R))

def in_ring(x, y, ring):
    inside = False
    for (x1,y1),(x2,y2) in zip(ring, ring[1:]+ring[:1]):
        if (y1>y) != (y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1:
            inside = not inside
    return inside

def polygons(geometry):
    return [geometry["coordinates"]] if geometry["type"]=="Polygon" else geometry["coordinates"]

def prepare_area(geometry):
    result = []
    for polygon in polygons(geometry):
        rings = [[project(*p[:2]) for p in ring] for ring in polygon]
        if not rings or not rings[0]:
            continue
        xs, ys = zip(*rings[0])
        result.append((min(xs), min(ys), max(xs), max(ys), rings))
    return result

def contains(area, x, y):
    for left,bottom,right,top,rings in area:
        if left <= x <= right and bottom <= y <= top and in_ring(x,y,rings[0]) and not any(in_ring(x,y,h) for h in rings[1:]):
            return True
    return False

def segment_distance_sq(p, a, b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))) if dx or dy else 0
    return (p[0]-a[0]-t*dx)**2+(p[1]-a[1]-t*dy)**2

def simplify(points, tolerance=25):
    if len(points)<4: return points
    keep, stack = {0,len(points)-1}, [(0,len(points)-1)]
    while stack:
        a,b=stack.pop()
        if b-a<2: continue
        distance,i=max((segment_distance_sq(points[j],points[a],points[b]),j) for j in range(a+1,b))
        if distance>tolerance*tolerance:
            keep.add(i);stack.extend([(a,i),(i,b)])
    return [points[i] for i in sorted(keep)]

def nearest_two(x, y, points):
    first = second = (math.inf, None)
    for p in points:
        d=(x-p["x"])**2+(y-p["y"])**2
        if d<first[0]:
            second,first=first,(d,p["id"])
        elif d<second[0]:
            second=(d,p["id"])
    return [(round(math.sqrt(d),1) if math.isfinite(d) else None,i) for d,i in (first,second)]

class Explorer:
    def __init__(self, path=ROOT/"data"/"vienna.json"):
        self.data=json.loads(Path(path).read_text(encoding="utf-8"))
        self.areas=[]
        self.districts=[]
        all_bounds=[]
        for d in self.data["districts"]:
            area=prepare_area(d["geometry"])
            self.areas.append((d["id"],area))
            all_bounds.extend(a[:4] for a in area)
            paths=[]
            for _,_,_,_,rings in area:
                for ring in rings:
                    pts=simplify(ring)
                    paths.append(pts)
            self.districts.append({"id":d["id"],"name":d["name"],"rings":paths})
        self.points={}
        for key in ("playgrounds","water","transit"):
            self.points[key]=[{**p,"x":project(*p["xy"])[0],"y":project(*p["xy"])[1]} for p in self.data[key]]
        self.play_ids={p["id"] for p in self.points["playgrounds"]}
        self.bounds=(min(b[0] for b in all_bounds),min(b[1] for b in all_bounds),
                     max(b[2] for b in all_bounds),max(b[3] for b in all_bounds))
        l,b,r,t=self.bounds
        self.cells=[]
        for ix in range(math.floor(l/CELL),math.ceil(r/CELL)):
            for iy in range(math.floor(b/CELL),math.ceil(t/CELL)):
                x,y=(ix+.5)*CELL,(iy+.5)*CELL
                district=next((i for i,a in self.areas if contains(a,x,y)),None)
                if district is None: continue
                play=nearest_two(x,y,self.points["playgrounds"])
                water=nearest_two(x,y,self.points["water"])[0][0]
                transit=nearest_two(x,y,self.points["transit"])[0][0]
                self.cells.append({"id":f"{ix}:{iy}","x":x,"y":y,"district":district,
                                   "play":play,"water":water,"transit":transit})

    def base(self):
        return {"bounds":self.bounds,"cell_size":CELL,"districts":self.districts,
                "points":self.points,"cells":self.cells,"metadata":self.data["metadata"]}

    def scenario(self, data):
        mode=data.get("mode","baseline")
        if mode not in ("baseline","closure","addition"): raise ValueError("Unknown scenario.")
        try: threshold=float(data.get("threshold",500))
        except (ValueError,TypeError): raise ValueError("Invalid threshold.")
        if not math.isfinite(threshold) or not 100 <= threshold <= 2000: raise ValueError("Threshold must be 100–2000 m.")
        close=data.get("site")
        candidate=None
        if mode=="closure" and close not in self.play_ids: raise ValueError("Select an existing play space.")
        if mode=="addition":
            xy=data.get("xy")
            if not isinstance(xy,list) or len(xy)!=2 or not all(type(v) in (float,int) and math.isfinite(v) for v in xy):
                raise ValueError("Select a location on the map.")
            candidate=tuple(xy)
            if not any(contains(a,*candidate) for _,a in self.areas):
                raise ValueError("Candidate must be inside Vienna.")
        rows=[]; before=after=changed=0
        for c in self.cells:
            (d,site),(second,_) = c["play"]
            new=d
            if mode=="closure" and site==close: new=second
            if candidate is not None:
                dist=round(math.hypot(c["x"]-candidate[0],c["y"]-candidate[1]),1)
                new=dist if new is None else min(new,dist)
            b=d is not None and d<=threshold
            a=new is not None and new<=threshold
            before+=b;after+=a
            if new!=d: changed+=1
            rows.append({"id":c["id"],"distance":new,"covered":a,"delta":round(new-d,1) if new is not None and d is not None else None})
        return {"mode":mode,"threshold":threshold,"site":close if mode=="closure" else None,
                "xy":candidate,"baseline_covered":before,"scenario_covered":after,
                "changed_cells":changed,"total_cells":len(rows),"cells":rows}
