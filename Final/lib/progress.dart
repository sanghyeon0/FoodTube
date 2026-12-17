// 방문 진행률(정복 현황)과 배지 계산. Flutter에 의존하지 않는 순수 로직이라 단위 테스트가 쉽다.

/// 방문한 것으로 셀 상태. '방문 예정'은 제외한다.
const visitedStatuses = {'방문 완료', '재방문 희망'};
bool isVisited(String? status) => status != null && visitedStatuses.contains(status);

/// 진행률 계산에 필요한 식당 정보만 담은 값 객체.
class VisitItem {
  final String id, category, district, province;
  final List<String> channels;
  const VisitItem(this.id, this.category, this.district, this.channels, {this.province='서울'});
}

class Progress {
  final int visited, total;
  const Progress(this.visited, this.total);
  double get ratio => total == 0 ? 0 : visited / total;
  int get percent => (ratio * 100).round();
  bool get complete => total > 0 && visited == total;
}

Progress progressOf(Iterable<VisitItem> items, Map<String, String> visits) {
  final list = items.toList();
  return Progress(list.where((p) => isVisited(visits[p.id])).length, list.length);
}

/// 유튜버·지역·카테고리 등 기준별 진행률. 한 식당이 여러 기준(채널)에 속할 수 있다.
Map<String, Progress> progressBy(
    Iterable<VisitItem> items, Map<String, String> visits, Iterable<String> Function(VisitItem) keys) {
  final total = <String, int>{}, done = <String, int>{};
  for (final p in items) {
    for (final k in keys(p).toSet()) {
      total[k] = (total[k] ?? 0) + 1;
      if (isVisited(visits[p.id])) done[k] = (done[k] ?? 0) + 1;
    }
  }
  return {for (final k in total.keys) k: Progress(done[k] ?? 0, total[k]!)};
}

class FoodBadge {
  final String title, description;
  final int current, goal;
  const FoodBadge(this.title, this.description, this.current, this.goal);
  bool get earned => current >= goal;
  int get shown => current > goal ? goal : current;
}

List<FoodBadge> badgesFor(List<VisitItem> items, Map<String, String> visits) {
  final all = progressOf(items, visits).visited;
  final districts = progressBy(items.where((p)=>p.province=='서울'), visits, (p) => [p.district]).values.where((v) => v.visited > 0).length;
  MapEntry<String, Progress>? bestCategory;
  for (final e in progressBy(items, visits, (p) => [p.category]).entries) {
    if (bestCategory == null || e.value.visited > bestCategory.value.visited) bestCategory = e;
  }
  final categoryCount = bestCategory?.value.visited ?? 0;
  final conquered = progressBy(items, visits, (p) => p.channels).values.where((v) => v.total >= 3 && v.complete).length;
  return [
    FoodBadge('첫 걸음', '맛집 1곳 방문', all, 1),
    FoodBadge('맛집 탐험가', '맛집 10곳 방문', all, 10),
    FoodBadge('맛집 마스터', '맛집 30곳 방문', all, 30),
    FoodBadge('서울 산책가', '서울의 서로 다른 5개 구 방문', districts, 5),
    FoodBadge('전국 맛집 탐험가', '서로 다른 5개 시·도 방문', progressBy(items,visits,(p)=>[p.province]).values.where((p)=>p.visited>0).length, 5),
    FoodBadge(categoryCount == 0 ? '장르 마니아' : '${bestCategory!.key} 마니아', '같은 종류 음식점 5곳 방문', categoryCount, 5),
    FoodBadge('채널 정복자', '3곳 이상 소개한 유튜버의 맛집을 모두 방문', conquered, 1),
  ];
}
