/// Travel destinations use the recorded province/local_area, never inferred coordinates.
class Destination {
  final String name, province, area;
  final List<String> foods;
  const Destination(this.name,this.province,this.area,this.foods);
  bool contains(String p,String a)=>p==province&&(area.isEmpty||a==area);
}
const destinations=<Destination>[
  Destination('부산','부산','',['돼지국밥','밀면','해산물','어묵']),
  Destination('제주','제주','',['흑돼지','돔베고기','고기국수','갈치','보말','해산물','전복','몸국','고사리육개장','접짝뼈국']),
  Destination('서울','서울','',['냉면','국밥','설렁탕','불고기']),
  Destination('강릉','강원','강릉시',['순두부','장칼국수','커피','생선찜','두부']),
  Destination('속초','강원','속초시',['물회','오징어순대','가자미','막국수','생선구이','물곰탕','감자옹심이']),
  Destination('전주','전북','전주시',['비빔밥','콩나물국밥','한정식','연탄불고기','피순대','떡갈비']),
  Destination('경주','경북','경주시',['쌈밥','한정식','황남빵','콩국','갈비살','회덮밥']),
  Destination('여수','전남','여수시',['게장','갈치','해산물','아귀','삼합','장어탕']),
  Destination('대구','대구','',['막창','따로국밥','찜갈비','중화비빔밥','뭉티기','돼지국밥']),
  Destination('군산','전북','군산시',['짬뽕','해산물']),
  Destination('포항','경북','포항시',['과메기','물회','해산물']),
  Destination('대전','대전','',['칼국수','두부두루치기','국밥']),
  Destination('공주','충남','공주시',['짬뽕','국밥']),
  Destination('인천','인천','',['짜장', '간짜장', '냉면', '만두', '민어회', '쫄면']),
  Destination('양산','경남','양산시',['돼지국밥','뒷고기','해산물']),
];
const travelFoods=['전체','지역 대표 음식','한식','고기','해산물','중식','일식','분식','면요리','양식','치킨','간식','카페·디저트','식사'];
const companions=['혼자','친구','연인','가족'];
bool matchesTravelFood(Destination d,String food,String category,String menu,String name){
 if(food=='전체')return true;
 if(food=='식사')return !['간식','카페·디저트','기타'].contains(category);
 if(food=='지역 대표 음식')return (d.foods.contains('해산물')&&category=='해산물')||d.foods.any((word)=>'$name $menu'.replaceAll(' ','').contains(word.replaceAll(' ','')));
 return food==category;
}
int compareTravel({required int aChannels,required int bChannels,required bool aVideo,required bool bVideo,required String aName,required String bName}){
 final n=bChannels.compareTo(aChannels);if(n!=0)return n;
 final v=(bVideo?1:0).compareTo(aVideo?1:0);return v!=0?v:aName.compareTo(bName);
}

/// Address availability is a reference, not an accuracy or taste score.
int compareTripOptions({required String sort,required bool aAddress,required bool bAddress,required int aChannels,required int bChannels,required bool aVideo,required bool bVideo,required String aName,required String bName}) {
  if(sort=='가나다순')return aName.compareTo(bName);
  if(sort=='주소 있는 순') {final n=(bAddress?1:0).compareTo(aAddress?1:0);if(n!=0)return n;}
  return compareTravel(aChannels:aChannels,bChannels:bChannels,aVideo:aVideo,bVideo:bVideo,aName:aName,bName:bName);
}
