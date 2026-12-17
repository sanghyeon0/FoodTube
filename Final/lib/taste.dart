/// Deterministic local taste score. Ratings are positive evidence only (4–5).
int tasteWeight(Map<dynamic,dynamic> record) {
  if(record['status']!='방문 완료') return 1;
  final stars=record['stars'];
  return stars is num && stars>=4 ? 4 : stars is num && stars>=1 && stars<=2 ? 0 : 2;
}
int tastePoints(int channelMatches,int foodWeight,int areaWeight) => 5*channelMatches+2*foodWeight+areaWeight;
