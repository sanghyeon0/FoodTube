import 'package:flutter_test/flutter_test.dart';
import 'package:latlong2/latlong.dart';
import 'package:foodtube/explore.dart';

void main() {
  test('Distance in km: identical location', () {
    const p = LatLng(37.5665, 126.9780);
    expect(kmBetween(p,p), 0);
  });
  test('Distance symmetry and 0.01 degree latitude', () {
    const a = LatLng(37.5665,126.9780), b = LatLng(37.5765,126.9780);
    expect(kmBetween(a,b),closeTo(1.112,0.005));
    expect(kmBetween(a,b),closeTo(kmBetween(b,a),0.00001));
  });
  test('Coordinate validation', () {
    expect(validSeoul(37.5665,126.9780),isTrue);
    expect(validSeoul(126.9780,37.5665),isFalse);
    expect(validSeoul(double.nan,126.978),isFalse);
  });
  test('Nationwide region filter and coordinate range', () {
    expect(provinceCenters.length,17);
    expect(provinceOrder.toSet(),provinceCenters.keys.toSet());
    expect(validKorea(35.1796,129.0756),isTrue);
    expect(validKorea(33.38,126.55),isTrue);
    expect(validKorea(129.0,35.0),isFalse);
    expect(matchesProvince('전국','부산'),isTrue);
    expect(matchesProvince('서울','부산'),isFalse);
  });
  test('Twenty-five district reference locations', () {
    expect(districtCenters.length,25);
    expect(districtCenters.values.every((p)=>validSeoul(p.latitude,p.longitude)),isTrue);
  });
}
