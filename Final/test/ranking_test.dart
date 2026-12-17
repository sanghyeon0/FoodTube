import 'package:flutter_test/flutter_test.dart';
import 'package:foodtube/ranking.dart';
void main(){
 test('ranking counts distinct linked channels, not links or source count',(){expect(linkedChannels([{'creator':'A','video':'aaaaaaaaaaa'},{'creator':'A','video':'bbbbbbbbbbb'},{'creator':'B','video':'ccccccccccc'},{'creator':'C','video':'ccccccccccc'},{'creator':'D','video':''}]),2);});
 test('ranking ignores excluded channels',(){expect(linkedChannels([{'creator':'풍자','video':'aaaaaaaaaaa'},{'creator':'또간집','video':'bbbbbbbbbbb'}]),0);});
 test('rank count descending and names ascending on ties',(){expect(compareRank(3,'B',2,'A'),lessThan(0));expect(compareRank(2,'A',2,'B'),lessThan(0));});
}
