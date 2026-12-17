import 'package:flutter_test/flutter_test.dart';
import 'package:foodtube/video_quality.dart';
import 'package:foodtube/links.dart';
void main(){
  test('reference duration parsing',(){expect(referenceSeconds('8:40'),520);expect(referenceSeconds('1:02:03'),3723);expect(referenceSeconds('1:99'),isNull);expect(referenceSeconds('8:47 이상'),527);expect(referenceSeconds('1:29:14 이상'),5354);});
  test('strict cutoff and reference views',(){expect(const VideoQuality({},referenceViews:100000,duration:'3:01').recommended,isTrue);expect(const VideoQuality({},referenceViews:99999,duration:'3:01').recommended,isFalse);expect(const VideoQuality({},referenceViews:100000,duration:'3:00').recommended,isFalse);});
  test('API state overrides old estimates',(){expect(const VideoQuality({'state':'unavailable'},referenceViews:1000000,duration:'10:00').recommended,isFalse);expect(const VideoQuality({'state':'public','seconds':300,'views':120000,'format':'long','embeddable':false}).canEmbed,isFalse);});
  test('deep links encode and decode Korean channel names',(){expect(parseDeepLink(creatorPath('김사원세끼'))?.value,'김사원세끼');expect(parseDeepLink(placePath('42'))?.value,'42');expect(parseDeepLink('/invalid/42'),isNull);});
}
