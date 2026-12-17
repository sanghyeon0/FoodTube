/// Parse only trusted YouTube video URL forms or a bare 11-character ID.
final _id = RegExp(r'^[A-Za-z0-9_-]{11}$');
String? youtubeId(String input) {
  final s = input.trim();
  if (_id.hasMatch(s)) return s;
  final u = Uri.tryParse(s.contains('://') ? s : 'https://$s');
  if (u == null || !['https','http'].contains(u.scheme) || u.userInfo.isNotEmpty || u.hasPort) return null;
  final host = u.host.toLowerCase();
  final p = u.pathSegments;
  String? v;
  if (host == 'youtu.be' && p.length == 1) {
    v = p.first;
  } else if (['youtube.com','www.youtube.com','m.youtube.com','music.youtube.com'].contains(host)) {
    if (u.path == '/watch') v = u.queryParameters['v'];
    if (p.length == 2 && ['embed','live','shorts'].contains(p.first)) v = p[1];
  } else if (['youtube-nocookie.com','www.youtube-nocookie.com'].contains(host) && p.length == 2 && p.first == 'embed') {
    v = p[1];
  }
  return v != null && _id.hasMatch(v) ? v : null;
}
bool isShortsUrl(String input) {
  final s = input.trim();
  final u = Uri.tryParse(s.contains('://') ? s : 'https://$s');
  return u != null && ['youtube.com','www.youtube.com','m.youtube.com','music.youtube.com'].contains(u.host.toLowerCase()) && u.pathSegments.isNotEmpty && u.pathSegments.first=='shorts';
}
String videoUrl(String id, [int? seconds]) => 'https://www.youtube.com/watch?v=$id${seconds==null?'':'&t=${seconds}s'}';
String timeLabel(int seconds) => '${seconds ~/ 60}:${(seconds % 60).toString().padLeft(2,'0')}';
String normalizeVideoText(String s) => s.toLowerCase().replaceAll(RegExp(r'[\s·,._-]+'),'');
bool videoWords(String query,String text) => query.trim().split(RegExp(r'\s+')).every((w)=>normalizeVideoText(text).contains(normalizeVideoText(w)));
