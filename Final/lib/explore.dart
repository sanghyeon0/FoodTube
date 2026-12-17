import 'dart:math';
import 'package:latlong2/latlong.dart';

// Approximate district reference points ONLY; never used as restaurant coordinates or distances.
const districtCenters = <String, LatLng>{
  '강남구':LatLng(37.518,127.047),'강동구':LatLng(37.530,127.123),
  '강북구':LatLng(37.639,127.025),'강서구':LatLng(37.551,126.850),
  '관악구':LatLng(37.478,126.951),'광진구':LatLng(37.538,127.082),
  '동대문구':LatLng(37.574,127.040),'마포구':LatLng(37.566,126.902),
  '영등포구':LatLng(37.526,126.896),'용산구':LatLng(37.532,126.990),
  '은평구':LatLng(37.603,126.929),'종로구':LatLng(37.584,126.982),
  '중구':LatLng(37.558,126.994),'중랑구':LatLng(37.606,127.093),'금천구':LatLng(37.456,126.895),'송파구':LatLng(37.514,127.105),
  '구로구':LatLng(37.496,126.887),'노원구':LatLng(37.654,127.056),
  '도봉구':LatLng(37.669,127.047),'동작구':LatLng(37.512,126.939),
  '서대문구':LatLng(37.579,126.936),'서초구':LatLng(37.484,127.033),
  '성동구':LatLng(37.563,127.037),'성북구':LatLng(37.589,127.016),
  '양천구':LatLng(37.517,126.866),
};
bool validSeoul(double lat,double lon)=>lat.isFinite&&lon.isFinite&&lat>=37.40&&lat<=37.72&&lon>=126.75&&lon<=127.22;
double kmBetween(LatLng a,LatLng b){
  double radians(double d)=>d*pi/180;
  final x=radians(b.latitude-a.latitude),y=radians(b.longitude-a.longitude);
  final h=pow(sin(x/2),2)+cos(radians(a.latitude))*cos(radians(b.latitude))*pow(sin(y/2),2);
  return 6371*2*asin(sqrt(h.clamp(0,1).toDouble()));
}

// Approximate province reference points for distribution markers only.
const provinceCenters = <String, LatLng>{
 '서울':LatLng(37.5665,126.9780), '부산':LatLng(35.1796,129.0756),
 '대구':LatLng(35.8714,128.6014), '인천':LatLng(37.4563,126.7052),
 '광주':LatLng(35.1595,126.8526), '대전':LatLng(36.3504,127.3845),
 '울산':LatLng(35.5384,129.3114), '세종':LatLng(36.4801,127.2890),
 '경기':LatLng(37.30,127.21), '강원':LatLng(37.75,128.25),
 '충북':LatLng(36.78,127.80), '충남':LatLng(36.50,126.80),
 '전북':LatLng(35.76,127.15), '전남':LatLng(34.93,126.95),
 '경북':LatLng(36.37,128.80), '경남':LatLng(35.32,128.25),
 '제주':LatLng(33.38,126.55),
};
const provinceOrder = ['서울','경기','인천','부산','울산','경남','대구','경북','대전','세종','충북','충남','광주','전북','전남','강원','제주'];
bool validKorea(double lat,double lon)=>lat.isFinite&&lon.isFinite&&lat>=33.0&&lat<=39.0&&lon>=124.0&&lon<=132.0;
bool matchesProvince(String selected,String province)=>selected=='전국'||selected==province;
