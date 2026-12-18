import math
import unittest
from engine import Explorer, project, unproject, prepare_area, contains, nearest_two

class GeometryTests(unittest.TestCase):
    def test_roundtrip(self):
        for lon,lat in [(16.37,48.21),(16.5,48.3),(16.2,48.1)]:
            a,b=unproject(*project(lon,lat))
            self.assertAlmostEqual(a,lon,places=9)
            self.assertAlmostEqual(b,lat,places=9)
    def test_holes(self):
        g={"type":"Polygon","coordinates":[[[16.3,48.2],[16.4,48.2],[16.4,48.3],[16.3,48.3],[16.3,48.2]],
            [[16.34,48.24],[16.36,48.24],[16.36,48.26],[16.34,48.26],[16.34,48.24]]]}
        a=prepare_area(g)
        self.assertTrue(contains(a,*project(16.32,48.22)))
        self.assertFalse(contains(a,*project(16.35,48.25)))
    def test_nearest(self):
        pts=[{"id":"a","x":3,"y":4},{"id":"b","x":0,"y":10},{"id":"c","x":30,"y":0}]
        self.assertEqual(nearest_two(0,0,pts),[(5.0,"a"),(10.0,"b")])
    def test_vienna_scale(self):
        a,b=project(16.37,48.21),project(16.38,48.21)
        self.assertTrue(730<math.dist(a,b)<750)

class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.x=Explorer()
    def test_snapshot(self):
        self.assertEqual(len(self.x.districts),23)
        self.assertGreater(len(self.x.cells),1000)
        self.assertTrue(all(self.x.points[k] for k in ("playgrounds","water","transit")))
    def test_closure_monotonic(self):
        site=self.x.cells[0]["play"][0][1]
        r=self.x.scenario({"mode":"closure","site":site,"threshold":500})
        self.assertLessEqual(r["scenario_covered"],r["baseline_covered"])
        self.assertTrue(all(c["delta"] is None or c["delta"]>=0 for c in r["cells"]))
    def test_addition_monotonic(self):
        c=self.x.cells[len(self.x.cells)//2]
        r=self.x.scenario({"mode":"addition","xy":[c["x"],c["y"]],"threshold":500})
        self.assertGreaterEqual(r["scenario_covered"],r["baseline_covered"])
        self.assertTrue(all(c["delta"] is None or c["delta"]<=0 for c in r["cells"]))
    def test_invalid(self):
        for data in [{"mode":"closure","site":"missing"},{"mode":"addition","xy":[1e9,1e9]},
                     {"threshold":float("nan")},{"threshold":0},{"mode":"unknown"}]:
            with self.assertRaises(ValueError): self.x.scenario(data)
    def test_threshold_monotonic(self):
        a=self.x.scenario({"threshold":100})
        b=self.x.scenario({"threshold":2000})
        self.assertLessEqual(a["baseline_covered"],b["baseline_covered"])

if __name__=="__main__": unittest.main()

class IndependentChecks(unittest.TestCase):
    def test_project_vs_haversine(self):
        for a,b in [((16.37,48.21),(16.40,48.23)),((16.25,48.16),(16.27,48.18))]:
            lon1,lat1=map(math.radians,a);lon2,lat2=map(math.radians,b)
            h=math.sin((lat2-lat1)/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
            great_circle=2*6371008.8*math.asin(math.sqrt(h))
            planar=math.dist(project(*a),project(*b))
            self.assertLess(abs(planar-great_circle)/great_circle,.01)
