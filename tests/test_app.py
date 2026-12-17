import io,os,sys,tempfile,unittest
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app
class T(unittest.TestCase):
    def test_flow(self):
        d=tempfile.mkdtemp()
        c=create_app({"DATABASE":d+"/t.db","API_KEY":""}).test_client()
        for p in ("/","/analyzer","/history","/analytics"): self.assertEqual(c.get(p).status_code,200)
        self.assertEqual(c.post("/api/analyze",json={"review":""}).status_code,400)
        r=c.post("/api/analyze",json={"review":"The staff were rude and service was terrible."}).get_json()
        self.assertEqual(r["sentiment"],"Negative")
        with open("sample_reviews.csv","rb") as f: data=f.read()
        u=c.post("/api/upload",data={"file":(io.BytesIO(data),"a.csv")}).get_json()
        self.assertEqual(u["saved"],4)
        self.assertEqual(c.get("/api/stats").get_json()["total"],5)
        self.assertEqual(c.get("/api/reviews?q=rude").get_json()["total"],2)
        self.assertIn(b"rude",c.get("/api/export").data)
        c.delete(f"/api/reviews/{r['id']}")
        self.assertEqual(c.get("/api/stats").get_json()["total"],4)
if __name__=="__main__": unittest.main()
