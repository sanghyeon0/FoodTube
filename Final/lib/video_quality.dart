/// Conservative format rule: >180 seconds is a long-form candidate, not a playback guarantee.
int? referenceSeconds(Object? duration) {
  if (duration is! String || duration.isEmpty) return null;
  // Explicit lower bound from video chapter timestamps; never treated as an exact duration.
  final pieces = duration.replaceFirst(RegExp(r'\s+이상$'), '').split(':');
  if (pieces.length < 2 || pieces.length > 3) return null;
  final nums = pieces.map(int.tryParse).toList();
  if (nums.any((n)=>n==null || n<0)) return null;
  if (nums.skip(1).any((n)=>n!>=60)) return null;
  return nums.fold<int>(0,(a,b)=>a*60+b!);
}
class VideoQuality {
  final Map<String,dynamic> metadata;
  final int? referenceViews;
  final Object? duration;
  const VideoQuality(this.metadata,{this.referenceViews,this.duration});
  int? get views => metadata.isEmpty ? referenceViews : metadata['views'] as int?;
  int? get seconds => metadata.isEmpty ? referenceSeconds(duration) : metadata['seconds'] as int?;
  bool get blocked => ['unavailable','restricted'].contains(metadata['state']);
  bool get longForm => !blocked && (seconds??0)>180 && (metadata.isEmpty || metadata['format']=='long');
  bool get recommended => longForm && (views??0)>=100000;
  bool get canEmbed => !blocked && metadata['embeddable']!=false;
  String get label => blocked?'공개·지역 제한 확인':recommended?'3분 초과 · 10만 이상 (${metadata.isEmpty?'출처 참고값':'API 확인값'})':longForm?'3분 초과 · 조회수 기준 미충족/미확인':'일반 영상 여부 미확인';
}
