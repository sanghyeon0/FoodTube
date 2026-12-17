import 'package:flutter_test/flutter_test.dart';
import 'package:foodtube/taste.dart';
void main(){
 test('visit and positive rating weights',(){
  expect(tasteWeight({'status':'방문 예정','stars':5}),1);
  expect(tasteWeight({'status':'방문 완료','stars':5}),4);
  expect(tasteWeight({'status':'방문 완료','stars':1}),0);
  expect(tasteWeight({'status':'방문 완료','stars':0}),2);
  expect(tastePoints(1,4,2),15);
 });
}
