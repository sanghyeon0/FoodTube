# FoodTube 7.4 — 여행 추천 사용성 개선

500개 식당 후보, 457개 고유 영상 후보와 기존 식당 ID를 유지했습니다. 기존 7.3 기능을 이어받되 여행 추천 결과를 즉시 갱신하고 동행 유형(추천 점수에 반영되지 않았던 입력)을 제거했습니다. 여행지별 후보 수, 주소 참고값 수, 영상 길이·조회수 기준 충족 식당 수를 표시합니다. 대표 음식 클릭 검색, 키워드 검색, 주소/영상 조건, 정렬 3종, 여행 저장 버튼 및 모바일 레이아웃을 개선했습니다. 식당 3곳의 공개 주소 참고값을 보완했습니다. 실방문/영업/영상 재생 검증은 별도이며 좌표는 15곳 그대로입니다.

Windows에서 `run_flutter.bat`를 실행하거나 프로젝트 폴더에서 `flutter pub get` 및 `flutter run -d chrome`을 실행하세요. `preview.html`은 별도 HTML 시안입니다. 이번 버전 검증 범위는 `TEST_RESULTS.md`를 확인하세요.

## 이전 버전 이력 및 공통 사용법

# FoodTube 7.3 — 여행지에서 만나는 유튜버 맛집 (Flutter Web)

## 규모 및 검증 범위
7.2의 기존 390곳에 여행지별 후보 110곳을 추가했습니다. 총 **500곳 / 전국 17개 시·도 / 23개 채널 / 고유 영상 링크 후보 457편 / 식당-영상 연결 640건**입니다. 식당 500곳 목표 달성, 영상 600편과 채널 30개는 아직 목표치입니다. 실제 방문 및 재생까지 모두 검증한 목록이 아닙니다. 신규 데이터는 공개 영상 연결 목록에서 수집한 후보이며, 출처는 JSON/CSV에 있습니다. 일부 지점은 지역만 확인되었거나 위치 추정 상태입니다.

- 조회수·3분 초과 기준 충족 참고값 6편 (기존 4편 + 원본 설명의 마지막 타임스탬프와 조회수를 확인한 2편). 미검증 영상 직접 재생 링크 및 썸네일은 일반 화면에서 숨기고 YouTube 검색으로 연결합니다. 풍자·또간집 채널 및 쇼츠 전용 메뉴 제외. 전체 후보의 실제 Shorts 여부는 미검증입니다.
- 상세주소 포함 122곳, 좌표 참고값 15곳. 신규 지역의 좌표는 임의 생성하지 않았습니다. 전국/서울 구별 회색 숫자 마커는 지역 분포 참고점일 뿐 식당의 실제 위치가 아닙니다. 주변 맛집은 식당 좌표가 있는 항목만 사용합니다.
- 새 영상은 36개이며 일부 기존 영상에 추가 식당을 연결했습니다. 3분 초과의 근거가 마지막 챕터 시각인 경우 길이는 하한(이상)으로 표기합니다.

## Windows 실행
ZIP을 압축 해제하고 내부 `FoodTube_7_3` 폴더의 `run_flutter.bat` 실행 또는 PowerShell:
```powershell
flutter pub get
flutter run -d chrome
```
포트는 자동 선택합니다. `pubspec.yaml`이 있는 폴더에서 실행하세요. Flutter SDK 및 Chrome 필요. `preview.html`은 Flutter와 별개인 HTML 시안입니다. 지도와 영상은 인터넷이 필요합니다.

## 주요 기능
- 첫 화면은 여행 추천. 부산, 제주, 서울, 강릉, 속초, 전주, 경주, 여수, 대구, 군산, 포항, 대전, 공주, 인천, 양산 15개 목적지를 지원합니다. 기본값은 전체 음식이며 식사·간식·치킨·카페 분류를 추가했습니다. 시 단위 목적지는 정확한 local_area로 필터링하고 시·도 목적지는 해당 시·도 전체를 사용합니다.
- 전체/지역 대표 음식/음식 카테고리를 선택해 10개씩 후보 추천 (더 보기로 전체 확인). 연결된 서로 다른 채널 수 → 영상 기준 충족 참고값 여부 → 이름순으로 정렬합니다. 동행 선택은 여행 계획 표시용이며 단체 적합성의 근거로 사용하지 않습니다. 대표 음식은 예시이며 메뉴/식당명 문자열 일치 및 해산물 분류를 사용합니다.
- 여행지별 맛집 리스트에 저장/해제, MY에서 조회/삭제 및 추천으로 이동. 기존 찜과 방문 기록과는 별도 LocalStorage 키(`foodtube.tripLists`)에 저장. 같은 브라우저 출처에서 새로고침 시 유지됩니다.
- 추천 결과에서 식당 상세, 외부 지도 검색, 지역 랭킹 연결. 이동 경로/소요시간은 좌표 부족으로 제공하지 않습니다.
- 신규 식당 110곳의 공개 목록 출처와 주소 참고값, 영상 후보 ID는 assets/places.json에 포함. 두 영상의 공개 조회수 참고값 및 타임스탬프 하한 외에는 원본 재생·쇼츠 여부·조회수는 미검증이며 미검증 직접 영상 링크는 숨김 정책 유지.
- 홈, 여행, 유튜버, 지도, MY 5개 메뉴. 여행 페이지에서 지역별 공통 랭킹에 이동할 수 있습니다. 전국 및 17개 시·도 선택 상태가 메뉴 간 유지됩니다. 시·군·구(세종 일부는 읍·면/도로 단위)와 음식 분류로 추가 필터링합니다.
- 유튜버별 지역 목록, 지역별 맛집 수 및 영상 모아보기. 채널별 등록 후보 수를 집계합니다.
- 지역별 공통 맛집 랭킹: 유효한 형태의 서로 다른 원본 영상 ID에 연결된 채널 수 기준. 2개 이상 후보가 없는 지역은 '한 채널 후보도 포함'을 선택할 수 있습니다. 맛, 평점이나 실제 방문이 검증된 순위는 아닙니다. 동점은 이름순입니다.
- MY에서 전체/지역별/유튜버별 방문률, 기존 배지 및 전국 맛집 탐험가 배지(서로 다른 5개 시·도 방문). 기존 서울 식당 ID는 유지하고 새 식당 ID는 별도로 할당했습니다. 동일 웹 출처에서 저장된 찜과 방문 상태는 유지할 수 있습니다.
- 전국 지도 분포 및 식당 지도 검색, 현재 위치 기반 직선거리 추천(등록 좌표만 사용). 위치 권한 실패 안내.
- 기존 데이터 검증 정책, 즐겨찾기, 방문 기록, 공유 링크, 자동 빌드 설정 유지. 개발자용 데이터 갱신 도구도 유지했습니다.

## 선택: 좌표 및 영상 검증 (Python 3 필요)
카카오 Developers에서 로컬 REST API 키 발급, Google Cloud Console에서 YouTube Data API v3 활성화. 키는 개인 PC의 환경변수로만 사용하고 공유하지 마세요. 서비스별 이용약관과 저장/재배포 조건을 확인하세요.
```powershell
$env:KAKAO_REST_API_KEY = "본인 키"
python tools/geocode_kakao.py --limit 5 --dry-run
python tools/geocode_kakao.py
# assets/geocode_review.csv에서 지점/주소 일치 검토 후 coordinates.csv 확인
python tools/import_coordinates.py
python tools/sync_assets.py
Remove-Item Env:KAKAO_REST_API_KEY

$env:YOUTUBE_API_KEY = "본인 키"
python tools/verify_youtube.py --limit 5 --dry-run
python tools/verify_youtube.py
python tools/sync_assets.py
Remove-Item Env:YOUTUBE_API_KEY
```
좌표 수집 도구는 전국 지역명과 업종, 식당명, 주소 일치를 검사하고 복수 후보는 검토 대상으로 분류합니다. 자동 선별 결과도 검토 후 반영하세요. API 키가 제공되지 않아 실제 조회는 하지 않았습니다. YouTube API는 길이, 조회수, 공개 상태 및 지역 제한, 임베드 가능 여부 등을 갱신합니다. 실제 영상과 식당 일치는 별도 확인하세요.

## 검사/빌드
```powershell
python tools/test_data.py
flutter pub get
flutter analyze
flutter test
flutter build web
```
또는 `build_web.bat`. Python 검사 11개 통과. HTML JS 문법 검사 및 모의 DOM/저장소에서 지역 필터/랭킹/방문률 로직 검사 통과. 실제 HTML 브라우저 렌더링은 이번 버전에서 미검증입니다. 모의 DOM/저장소에서 여행 추천, 저장, 더 보기, 인천 및 식사 필터 로직을 검사했습니다. Flutter SDK가 없는 환경에서 Flutter 컴파일, 27개 Dart 테스트 실행 및 실제 지도/영상 연결 검증은 하지 못했습니다. GitHub Actions 설정은 포함되지만 저장소에는 올리지 않았습니다.

## 파일
- `lib/main.dart`: Flutter 웹 UI 및 상태 관리
- `lib/explore.dart`: 17개 시·도 참고점, 지역 필터, 거리 계산
- `lib/progress.dart`: 지역별/채널별 정복률 및 배지
- `assets/places.json`, `assets/video_metadata.json`: 앱 데이터
- `assets/places_review.csv`, `assets/videos_unique.csv`, `assets/videos_review.csv`, `assets/coordinates.csv`: 검토 자료
- `tools/`: 수집/검증 도구, 동기화, 오프라인 검사
- `preview.html`: 독립 HTML 시안(Flutter 결과물 아님)
- `.github/workflows/flutter-check.yml`: 이후 GitHub 자동 검사/빌드 설정

신규 데이터의 출처는 각 식당/영상에 기록했습니다. 지도 © OpenStreetMap contributors. 실제 위치, 메뉴, 가격, 영업 여부는 방문 전에 확인하세요.
