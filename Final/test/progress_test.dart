import 'package:flutter_test/flutter_test.dart';
import 'package:foodtube/progress.dart';
import 'package:foodtube/links.dart';

const items = [
  VisitItem('1', '한식', '중구', ['성시경', '쯔양']),
  VisitItem('2', '한식', '종로구', ['성시경']),
  VisitItem('3', '일식', '마포구', ['성시경']),
  VisitItem('4', '고기', '강남구', ['쯔양']),
];

void main() {
  test('방문 예정은 방문으로 세지 않음', () {
    expect(isVisited('방문 완료'), isTrue);
    expect(isVisited('재방문 희망'), isTrue);
    expect(isVisited('방문 예정'), isFalse);
    expect(isVisited(null), isFalse);
  });

  test('전체 진행률과 퍼센트', () {
    final p = progressOf(items, {'1': '방문 완료', '2': '방문 예정'});
    expect(p.visited, 1);
    expect(p.total, 4);
    expect(p.percent, 25);
    expect(p.complete, isFalse);
    expect(const Progress(0, 0).ratio, 0); // 0으로 나누지 않음
  });

  test('유튜버별 진행률: 한 식당이 여러 채널에 포함', () {
    final by = progressBy(items, {'1': '방문 완료', '4': '재방문 희망'}, (v) => v.channels);
    expect(by['성시경']!.visited, 1);
    expect(by['성시경']!.total, 3);
    expect(by['쯔양']!.complete, isTrue);
  });

  test('배지: 첫 걸음과 채널 정복자', () {
    final none = badgesFor(items, {});
    expect(none.where((b) => b.earned), isEmpty);
    final visits = {'1': '방문 완료', '2': '방문 완료', '3': '방문 완료'};
    final badges = {for (final b in badgesFor(items, visits)) b.description: b};
    expect(badges['맛집 1곳 방문']!.earned, isTrue);
    expect(badges['맛집 10곳 방문']!.shown, 3);
    expect(badges['3곳 이상 소개한 유튜버의 맛집을 모두 방문']!.earned, isTrue); // 성시경 3/3
    expect(badges['같은 종류 음식점 5곳 방문']!.title, '한식 마니아');
  });

  test('시도별 진행률과 전국 배지', () {
    final rows = [for(final r in ['서울','부산','대구','인천','제주']) VisitItem(r,'한식','중구',['성시경'],province:r)];
    final visits = {for(final row in rows) row.id:'방문 완료'};
    final by = progressBy(rows,visits,(p)=>[p.province]);
    expect(by.length,5);
    expect(by['부산']!.percent,100);
    expect(badgesFor(rows,visits).firstWhere((b)=>b.title=='전국 맛집 탐험가').earned,isTrue);
    expect(badgesFor(rows,visits).firstWhere((b)=>b.title=='서울 산책가').earned,isFalse);
  });
  test('공유 링크 경로 생성과 해석', () {
    expect(placePath('12'), '/place/12');
    expect(parseDeepLink(placePath('12')), (type: 'place', value: '12'));
    expect(parseDeepLink(creatorPath('맛있겠다 Yummy')), (type: 'creator', value: '맛있겠다 Yummy'));
    expect(parseDeepLink('/'), isNull);
    expect(parseDeepLink('/unknown/1'), isNull);
  });
}
