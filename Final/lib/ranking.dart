/// Count distinct named channels with syntactically valid, unique video IDs.
/// Candidate links are not evidence of verified viewing or actual visits.
int linkedChannels(Iterable<Map<String,dynamic>> videos) {
  final byId=<String,String>{};
  for(final v in videos){
    final id=v['video']?.toString()??'', name=v['creator']?.toString().trim()??'';
    if(RegExp(r'^[A-Za-z0-9_-]{11}$').hasMatch(id)&&name.isNotEmpty&&!name.contains('풍자')&&!name.contains('또간집'))byId.putIfAbsent(id,()=>name);
  }
  return byId.values.toSet().length;
}
int compareRank(int a,String aName,int b,String bName){final n=b.compareTo(a);return n==0?aName.compareTo(bName):n;}
