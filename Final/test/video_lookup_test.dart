import 'package:flutter_test/flutter_test.dart';
import 'package:foodtube/video_lookup.dart';
void main(){
  test('normal and share URLs match exact ID',(){
    for(final s in ['2wFxyuIHYmo','https://youtu.be/2wFxyuIHYmo?si=x','https://www.youtube.com/watch?v=2wFxyuIHYmo&t=2','https://m.youtube.com/watch?v=2wFxyuIHYmo','https://www.youtube-nocookie.com/embed/2wFxyuIHYmo','https://www.youtube.com/shorts/2wFxyuIHYmo?si=x']) {expect(youtubeId(s),'2wFxyuIHYmo');}
  });
  test('invalid host, playlist and malformed shorts are rejected',(){
    for(final s in ['https://youtube.com.evil.example/watch?v=2wFxyuIHYmo','https://youtube.com@evil.example/watch?v=2wFxyuIHYmo','https://www.youtube.com/playlist?list=abc','https://www.youtube.com/shorts/invalid','not a url']) {expect(youtubeId(s),isNull);}
    expect(isShortsUrl('https://www.youtube.com/shorts/2wFxyuIHYmo'),isTrue);
  });
  test('timestamp URL and label',(){expect(timeLabel(434),'7:14');expect(videoUrl('2wFxyuIHYmo',434),'https://www.youtube.com/watch?v=2wFxyuIHYmo&t=434s');});
  test('keyword matching',(){expect(videoWords('창성옥 용산','떡볶퀸 창성옥 서울 용산구'),isTrue);expect(videoWords('제주','창성옥 서울 용산구'),isFalse);});
}
