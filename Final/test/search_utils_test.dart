import 'package:flutter_test/flutter_test.dart';
import 'package:foodtube/search_utils.dart';
void main(){
 test('search whitespace and case',(){expect(matchesWords('광화문 미진','광화문미진 종로구'),isTrue);expect(matchesWords('YUMMY','맛있겠다 Yummy'),isTrue);expect(matchesWords('마포 중식','마포구 한식'),isFalse);});
 test('recent search max and de-duplication',(){expect(updateRecent(['한식','고기'],' 한식 '),['한식','고기']);expect(updateRecent(['1','2','3','4','5','6'],'7').length,6);});
 test('video id validation',(){expect(validVideoId('bg-gz5txWcg'),isTrue);expect(validVideoId('not a video'),isFalse);});
}
