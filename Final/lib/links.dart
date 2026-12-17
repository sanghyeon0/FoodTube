// 공유 링크 경로 (#/place/12, #/creator/성시경) 생성과 해석.

String placePath(String id) => '/${Uri(pathSegments: ['place', id])}';
String creatorPath(String name) => '/${Uri(pathSegments: ['creator', name])}';

/// '/place/12' → (type: 'place', value: '12'). 알 수 없는 경로면 null.
({String type, String value})? parseDeepLink(String route) {
  final uri = Uri.tryParse(route);
  if (uri == null) return null;
  final s = uri.pathSegments.where((e) => e.isNotEmpty).toList();
  if (s.length != 2 || (s[0] != 'place' && s[0] != 'creator')) return null;
  return (type: s[0], value: s[1]);
}
