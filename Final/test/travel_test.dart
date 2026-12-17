import 'package:flutter_test/flutter_test.dart';
import 'package:foodtube/travel.dart';
void main(){
  final busan=destinations.firstWhere((d)=>d.name=='부산');
  final gangneung=destinations.firstWhere((d)=>d.name=='강릉');
  test('province selection does not leak other provinces',(){expect(busan.contains('부산','수영구'),isTrue);expect(busan.contains('경남','양산시'),isFalse);});
  test('city selection uses exact local area',(){expect(gangneung.contains('강원','강릉시'),isTrue);expect(gangneung.contains('강원','속초시'),isFalse);});
  test('representative food uses existing menu or name only',(){expect(matchesTravelFood(busan,'지역 대표 음식','한식','돼지 국밥','식당'),isTrue);expect(matchesTravelFood(busan,'지역 대표 음식','한식','백반','식당'),isFalse);});
  test('food categories are exact and all accepts any',(){expect(matchesTravelFood(busan,'고기','고기','삼겹살','식당'),isTrue);expect(matchesTravelFood(busan,'고기','한식','백반','식당'),isFalse);expect(matchesTravelFood(busan,'전체','한식','백반','식당'),isTrue);});
  test('seafood representative, meal filter and Incheon',(){expect(matchesTravelFood(busan,'지역 대표 음식','해산물','생선구이','식당'),isTrue);expect(matchesTravelFood(busan,'식사','간식','빵','빵집'),isFalse);expect(matchesTravelFood(busan,'식사','한식','국밥','식당'),isTrue);expect(destinations.firstWhere((d)=>d.name=='인천').contains('인천','제물포구'),isTrue);});
  test('rank uses linked channel count then eligible video then name',(){expect(compareTravel(aChannels:2,bChannels:1,aVideo:false,bVideo:true,aName:'나',bName:'가'),lessThan(0));expect(compareTravel(aChannels:1,bChannels:1,aVideo:true,bVideo:false,aName:'나',bName:'가'),lessThan(0));expect(compareTravel(aChannels:1,bChannels:1,aVideo:false,bVideo:false,aName:'가',bName:'나'),lessThan(0));});
  test('address priority is explicit, name sort ignores channel count',(){
    int cmp(String sort)=>compareTripOptions(sort:sort,aAddress:false,bAddress:true,aChannels:5,bChannels:1,aVideo:true,bVideo:false,aName:'가',bName:'나');
    expect(cmp('주소 있는 순'),greaterThan(0));expect(cmp('연결 채널순'),lessThan(0));expect(cmp('가나다순'),lessThan(0));
  });
}
