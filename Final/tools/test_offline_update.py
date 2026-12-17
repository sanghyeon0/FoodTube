import copy, csv, io, json, tempfile, shutil, unittest
from pathlib import Path
from unittest.mock import patch
import offline_update as o
P=o.catalog();p=P[0];SOURCE=o.SOURCE;TODAY=o.today()
def raw(rows):
 s=io.StringIO();w=csv.DictWriter(s,fieldnames=['상호명','도로명주소','위도','경도','대표메뉴','상가업소번호']);w.writeheader();w.writerows(rows);return s.getvalue().encode('cp949')
def row(**kw):return dict({'상호명':p['name'],'도로명주소':p['address'],'위도':p['latitude'],'경도':p['longitude'],'대표메뉴':p['menu'],'상가업소번호':p['coordinate_record']},**kw)
class Test(unittest.TestCase):
 def test_csv(self):
  doc,s=o.csv_review(P,raw([row(대표메뉴='테스트 전용')]),SOURCE,TODAY);self.assertEqual(s['matched'],1);self.assertEqual(len(doc['changes']),1);out,n,a,d=o.apply_doc(P,doc);self.assertEqual((n,a,d),(1,0,0));self.assertEqual(out[0]['menu'],'테스트 전용')
 def test_missing_not_closed(self):
  doc,s=o.csv_review(P,raw([row(상호명='없는 가게',도로명주소='다른 주소')]),SOURCE,TODAY);self.assertEqual(doc['changes'],[]);self.assertEqual(s['unmatched'],len(P));self.assertEqual(len(s['moved']),1)
 def test_ambiguous(self):
  doc,s=o.csv_review(P,raw([row(대표메뉴='A'),row(대표메뉴='B')]),SOURCE,TODAY);self.assertEqual(doc['changes'],[]);self.assertEqual(s['ambiguous'],[p['name']])
 def test_delete_confirm(self):
  x={'action':'delete','id':p['id'],'source':SOURCE,'checked_on':TODAY,'reason':'테스트','confirm_name':'틀린 이름'}
  with self.assertRaises(ValueError):o.manual_doc(x,P)
  x['confirm_name']=p['name'];out,n,a,d=o.apply_doc(P,o.manual_doc(x,P));self.assertEqual(len(out),len(P)-1);self.assertEqual(d,1)
 def test_duplicate(self):
  item=o.change(p,{'menu':'테스트'},SOURCE,TODAY)
  with self.assertRaises(ValueError):o.apply_doc(P,{'changes':[item,item]})
 def test_add(self):
  fields={k:p[k] for k in ['name','province','local_area','category','address','menu','creator','video','latitude','longitude']};fields.update(name='테스트 전용 상호')
  out,n,a,d=o.apply_doc(P,o.manual_doc({'action':'add','source':SOURCE,'checked_on':TODAY,'fields':fields},P));self.assertEqual(a,1);self.assertEqual(len(out),len(P)+1)
 def test_commit_and_backup(self):
  with tempfile.TemporaryDirectory() as td:
   dest=Path(td);shutil.copytree(o.ROOT/'assets',dest/'assets');shutil.copytree(o.ROOT/'tools',dest/'tools');(dest/'preview.html').write_text('original',encoding='utf-8')
   with patch.object(o,'ROOT',dest):
    rev=o.revision();res=o.commit({'changes':[o.change(p,{'menu':'테스트 전용'},SOURCE,TODAY)]},rev,True);self.assertEqual(res['changed'],1);self.assertEqual(len(list((dest/'updates/backups').glob('*.json'))),1);self.assertEqual(o.catalog()[0]['menu'],'테스트 전용');self.assertIn('테스트 전용',(dest/'preview.html').read_text(encoding='utf-8'));self.assertIsNotNone(o.m.read(dest/'assets/update_status.json')['last_monthly_check'])
    with self.assertRaises(ValueError):o.commit({},rev,True)
 def test_invalid_json(self):
  with self.assertRaises(ValueError):o.apply_doc(P,{'changes':'not a list'})
if __name__=='__main__':unittest.main(verbosity=2)
