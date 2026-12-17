// Search normalization handles case, whitespace and common separators.
String normalized(String value) => value.toLowerCase().replaceAll(RegExp(r'[\s·,._\-]+'), '');
bool matchesWords(String query, String text) => query.trim().split(RegExp(r'\s+')).every((word) => normalized(text).contains(normalized(word)));
List<String> updateRecent(List<String> recent, String value) {
  final q=value.trim();
  if(q.isEmpty) return recent;
  return [q, ...recent.where((v)=>normalized(v)!=normalized(q))].take(6).toList();
}
bool validVideoId(String id)=>RegExp(r'^[A-Za-z0-9_-]{11}$').hasMatch(id);
