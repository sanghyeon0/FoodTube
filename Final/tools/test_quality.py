import unittest, copy
import quality_audit as q
import monthly_update as m
P=m.read(q.ROOT/'assets/places.json')
class Quality(unittest.TestCase):
 def test_original(self):
  s,rows=q.audit(P);self.assertEqual(len(rows),len(P));self.assertFalse(s['live_verified']);self.assertEqual(s['places'],len(P));self.assertEqual(s['unique_videos'],len({v['video'] for p in P for v in m.videos(p)}));self.assertTrue(all(r['video_url'].startswith('https://www.youtube.com/watch?v=') for r in rows))
 def test_duplicate(self):
  with self.assertRaises(ValueError):q.audit(P+[copy.deepcopy(P[0])])
 def test_invalid_coord(self):
  p=copy.deepcopy(P);p[0]['latitude']=0
  with self.assertRaises(ValueError):q.audit(p)
 def test_shared_video(self):
  p=copy.deepcopy(P[:2]);p[1]['video']=p[0]['video'];s,rows=q.audit(p);self.assertEqual(s['shared_videos'],1);self.assertTrue(all('공유 영상' in r['flags'] for r in rows))
if __name__=='__main__':unittest.main(verbosity=2)
