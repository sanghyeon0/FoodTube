from pathlib import Path
import datetime as dt, json, copy, unittest
import monthly_update as m
ROOT=Path(__file__).resolve().parents[1]
P=m.read(ROOT/'assets/places.json');TODAY=dt.datetime.now(m.KST).date().isoformat()
class MonthlyTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(m.validate(P),P)
        text=(ROOT/'preview.html').read_text();self.assertEqual(json.loads(text.split('<script id="data" type="application/json">')[1].split('</script>')[0]),P)
        self.assertEqual(json.loads(text.split('<script id="update-status" type="application/json">')[1].split('</script>')[0]),m.read(ROOT/'assets/update_status.json'))
    def test_unapproved(self):
        out,n,k=m.apply_review(P,{'changes':[{'approved':False}]},TODAY);self.assertEqual((out,n,k),(P,0,0))
    def test_approved(self):
        p=P[0];record={'approved':True,'id':p['id'],'expected_name':p['name'],'expected_address':p['address'],'source':'https://example.org/test-only','checked_on':TODAY,'fields':{'menu':'테스트 전용'}}
        out,n,k=m.apply_review(P,{'changes':[record]},TODAY);self.assertEqual((n,k),(1,0));self.assertEqual(out[0]['menu'],'테스트 전용');self.assertNotEqual(P[0]['menu'],'테스트 전용')
    def test_reject(self):
        p=P[0];record={'approved':True,'id':p['id'],'expected_name':p['name'],'expected_address':p['address'],'source':'https://example.org/test-only','checked_on':TODAY,'fields':{'latitude':0}}
        with self.assertRaises(ValueError):m.apply_review(P,{'changes':[record]},TODAY)
        record['fields']={'menu':'test'};record['expected_address']='wrong'
        with self.assertRaises(ValueError):m.apply_review(P,{'changes':[record]},TODAY)
    def test_video_mock(self):
        calls=[]
        def fetch(key,ids):calls.append(ids);return {ids[0]:{'status':{'privacyStatus':'public','uploadStatus':'processed'},'statistics':{'viewCount':'123'},'contentDetails':{'duration':'PT5M'}}}
        result=m.refresh_videos(P,'not-real-key',TODAY+'T00:00:00+09:00',fetch);self.assertEqual(len(result),len({v['video'] for p in P for v in m.videos(p)}));self.assertTrue(all(len(c)<=50 for c in calls));self.assertEqual(result[calls[0][0]]['views'],123);self.assertTrue(any(x['state']=='unavailable' for x in result.values()))
    def test_discover_mock(self):
        def api(url,q):
            if url.endswith('/channels'):return {'items':[{'contentDetails':{'relatedPlaylists':{'uploads':'test'}}}]}
            return {'items':[{'contentDetails':{'videoId':'ZZZZZZZZZZZ','videoPublishedAt':dt.datetime.now(dt.timezone.utc).isoformat()},'snippet':{'title':'test only'}}]}
        out=m.discover(P,'mock',dt.datetime.now(m.KST),api);self.assertEqual(len(out),1);self.assertIn('미검토',out[0]['review'])
    def test_public_mock(self):
        p=P[0]
        def api(url,q):return {'response':{'header':{'resultCode':'00'},'body':{'items':[{'BPLC_NM':p['name'],'ROAD_NM_ADDR':p['address'],'SALS_STTS_NM':'테스트 상태'}]}}}
        out=m.public_lookup([p],'mock','https://apis.data.go.kr/1741000/general_restaurants',api);self.assertEqual(out[0]['matches'],1);self.assertIn('관리자 확인',out[0]['review'])
    def test_failure(self):
        def fetch(key,ids):raise RuntimeError('mock API error')
        before=(ROOT/'assets/places.json').read_bytes()
        with self.assertRaises(RuntimeError):m.refresh_videos(P,'mock',TODAY,fetch)
        self.assertEqual((ROOT/'assets/places.json').read_bytes(),before)
if __name__=='__main__':unittest.main(verbosity=2)
