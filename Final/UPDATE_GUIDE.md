> 14.1 현재 권장 방식은 API 없는 로컬 관리자입니다. [OFFLINE_UPDATE_GUIDE.md](OFFLINE_UPDATE_GUIDE.md)를 먼저 확인하세요. 아래 14.0 API/자동화 설명은 이전 버전 참고용이며 예약 워크플로는 14.1에서 기본 제외됩니다.

# FoodTube 14.0 월간 업데이트 안내

## 현재 상태
- 13.6의 Flutter, 화면, 영상 썸네일, 272곳 후보, 19개 채널, 브라우저 개인 기록 키를 유지했습니다.
- 업데이트 상태/이력 UI, 관리자 수동 편집, 신규 등록 승인 파일, YouTube 및 일반음식점 API 수집 코드, GitHub Actions 예약 작업을 추가했습니다.
- 초기 `assets/update_status.json`에는 실행 날짜를 임의로 기록하지 않았습니다. API 키가 없으므로 실제 외부 정보 갱신은 아직 실행하지 않았습니다.
- 신규 영상은 공식 채널 주소를 확인했던 4개 채널만 수집합니다. 나머지 15개는 공식 채널 ID를 확인한 후 `tools/monthly_update.py`의 `CHANNELS`에 추가해야 합니다. 식당을 자동 확정하지 않습니다.
- 일반음식점 API는 상호명으로 조회하고 정확한 상호/도로명주소 일치를 검토 후보로 제공하는 보수적 구현입니다. 일치하지 않는 자료나 검색되지 않는 식당은 자동 폐업 처리하지 않습니다. 실제 응답 구조와 호출량은 인증 후 확인해야 합니다.
- 기존 개인 기록은 월간 갱신과 무관하게 즉시 브라우저에 저장됩니다. Firebase 설정은 기존 문서를 참고하세요.

## 1. 실행 (Windows PowerShell)
압축을 풀고 `pubspec.yaml`이 있는 `FoodTube_14_0` 폴더에서 PowerShell을 실행합니다.

```powershell
$env:Path += ";C:\src\flutter\bin"
flutter pub get
flutter run -d chrome --web-port=8766
```

## 2. API 키 없이 지금 바로 수동 업데이트
Python 3.10 이상을 설치하고 프로젝트 폴더에서 실행합니다.

```powershell
python tools/manual_review.py
```

1. 가게명을 검색하고 주소를 확인하여 대상 번호를 고릅니다.
2. 실제 확인한 메뉴, 가격, 영업시간, 전화번호, 영업 상태 안내만 입력합니다. Enter만 누르면 기존 값을 유지합니다.
3. 실제 확인한 HTTPS 출처와 날짜를 입력하고 YES로 확정합니다.
4. `assets/places.json`과 `assets/update_status.json`, `preview.html`이 갱신됩니다. 원본 데이터는 `updates/backups`에 백업됩니다.
5. 실행 중인 Flutter를 Ctrl+C로 종료하고 재실행하면 반영됩니다. 배포 사이트는 다시 빌드/배포해야 합니다.

위치·영상 수정 및 신규 등록은 `updates/reviewed_changes.json`에 검토된 내용만 작성하여 다음 명령으로 먼저 검사한 후 실제 적용합니다. 빈 배열은 변경을 만들지 않습니다. `source`, `checked_on`, `expected_name`, `expected_address`와 `approved: true`가 필요합니다. 기존 ID는 유지하며 새 가게는 고유 문자열 ID, 실제 좌표와 좌표 출처/날짜, 영상 ID 및 채널, 확인한 원본 영상 출처/날짜를 포함한 place 객체를 작성합니다. 위치 수정은 주소·좌표·좌표 출처·확인일을 함께 작성합니다. 영상 수정은 video, creator, related_videos, video_evidence, video_evidence_checked_on을 함께 작성합니다. 동일 파일을 다시 적용하기 전 신규 등록 항목을 비워 중복되지 않도록 합니다.

```powershell
python tools/monthly_update.py --apply updates/reviewed_changes.json --dry-run
python tools/monthly_update.py --apply updates/reviewed_changes.json
```

`changes` 항목 구조: `approved`(true/false), `id`(기존 가게 ID), `expected_name`, `expected_address`, `source`, `checked_on`(YYYY-MM-DD), `fields`(변경 항목 객체). `additions` 항목 구조: `approved`, `source`, `checked_on`, `place`(신규 전체 데이터 객체). 실제 확인한 자료만 입력합니다. 스키마를 복사할 때 기존 `assets/places.json`을 참고하되 기존 식당의 검증 근거를 새 식당에 복제하지 마세요.

## 3. API 설정 후 월간 수집
- YouTube: https://console.cloud.google.com/ 에서 YouTube Data API v3 활성화, API 키 발급 및 해당 API로 제한. 영상 조회 API: https://developers.google.com/youtube/data/reference/rest/v3/videos/list
- 공공데이터: https://www.data.go.kr/data/15154916/openapi.do 에서 활용 신청. 승인된 상세기능의 **실제 일반음식점 데이터 조회 호출 URL(키와 쿼리 제외)** 을 확인해 `PUBLIC_DATA_ENDPOINT`에 입력합니다. 기본 도메인/경로는 https://apis.data.go.kr/1741000/general_restaurants 입니다. 발급된 명세에 따라 실제 오퍼레이션 주소와 응답 스키마를 확인해야 합니다.
- 키는 공개 GitHub, 코드, ZIP, Flutter/HTML에 넣지 마세요. 로컬 사용 시 PowerShell의 임시 환경 변수 또는 GitHub Secrets를 사용합니다. 채팅에 키를 보내지 마세요.

```powershell
# 로컬 임시 세션: 입력 시 키가 화면에 보이지 않도록 SecureString 사용
$secret = Read-Host 'YouTube API key' -AsSecureString
$env:YOUTUBE_API_KEY = [System.Net.NetworkCredential]::new('', $secret).Password
python tools/monthly_update.py --youtube
Remove-Item Env:YOUTUBE_API_KEY
```

공공데이터 키와 URL을 각각 `PUBLIC_DATA_API_KEY`, `PUBLIC_DATA_ENDPOINT` 환경 변수로 설정한 뒤 `python tools/monthly_update.py --public-data`를 실행할 수 있습니다. 두 API를 모두 설정한 후 `python tools/monthly_update.py --monthly`로 통합 점검합니다. `--dry-run`은 파일 변경을 하지 않지만 키를 설정했다면 실제 API 요청은 발생합니다.

- `assets/video_metadata.json`: 기존 영상 API 상태와 조회수. 50개씩 요청. API 공개 상태는 실제 식당 방문 및 재생 성공과 다릅니다.
- `updates/new_video_candidates.json`: 최근 약 35일간 확인한 4개 공식 채널의 미등록 영상 검토 후보. Shorts/실제 식당 매칭은 관리자 검토가 필요합니다.
- `updates/business_review.json`: 기존 식당별 공공데이터 일치/영업상태 검토 후보. 실제 응답이 예상 스키마와 다르면 안전하게 실패합니다.
- `assets/update_status.json`: 실제 실행 결과 및 마지막 반영일, 최대 12개 이력. API가 없으면 미설정, 실패하면 기존 자료 유지. 수집만으로 새 식당을 등록하지 않습니다.

## 4. 월 1회 자동 수집 및 웹 배포 (별도 저장소 추천)
기존 수업 제출 저장소는 수정하지 않았습니다. 필요할 때 14.0용 별도 GitHub 저장소를 만든 후 **프로젝트 폴더 내부**를 저장소 루트에 올리세요. `.github/workflows/monthly-update.yml`이 기본 브랜치 루트 기준 위치에 있어야 합니다. Week3 하위 폴더에만 올리면 실행되지 않습니다.

1. Settings → Secrets and variables → Actions → Secrets: `YOUTUBE_API_KEY`, `PUBLIC_DATA_API_KEY` 추가.
2. Variables에 `PUBLIC_DATA_ENDPOINT`(공식 오퍼레이션 URL) 추가.
3. Actions → FoodTube monthly update → Run workflow로 수동 테스트.
4. 정기 스케줄: 매월 1일 06:00 KST 목표로 월간 수집/검토 자료 생성. 매월 15일 06:00 KST 목표로 영상 메타데이터만 재확인. UTC cron으로 실행 후보 날짜를 만들고 한국 날짜로 분기합니다. 실제 Actions 실행 시간은 지연될 수 있습니다. 공개 저장소는 60일간 활동이 없으면 예약 실행이 비활성화될 수 있습니다.
5. 실행 결과의 Artifacts에서 `foodtube-update-review` ZIP을 내려받아 검토합니다. 다음 실행에서 상태 이력 전용 artifact를 복원하도록 구성했습니다. 영상 API 자료는 Git에 자동 커밋하지 않습니다.
6. 자동 웹 반영이 필요할 때에만 Settings → Pages → Source: GitHub Actions 선택 후 Variables에 `FOODTUBE_PUBLISH_PAGES=true` 추가. 기본값은 배포하지 않음입니다. 워크플로는 Flutter 웹 빌드 후 Pages에 배포하도록 구성했으며 실제 GitHub/Pages 연결은 미검증입니다. 관리자 승인 신규 식당 데이터는 로컬에서 반영한 뒤 검토된 카탈로그를 저장소에 반영해야 다음 빌드에 포함됩니다.

API 데이터는 적용되는 YouTube 정책에 따라 30일 이내 갱신/삭제해야 합니다. 이 프로젝트는 28일 이상 된 영상 메타데이터를 화면에서 사용하지 않고, 월중 영상 갱신을 추가했습니다. 외부 API로 받은 메타데이터, 수집 결과, 이를 포함한 preview.html 또는 build/web은 Git 이력에 커밋하지 말고 단기 artifact와 운영 배포에만 사용하세요. 작업이 중단되면 기존 배포/캐시/수집 파일도 정책에 맞게 삭제 또는 갱신해야 합니다.

공식 문서: https://developers.google.com/youtube/terms/developer-policies / https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows / https://www.data.go.kr/data/15154916/openapi.do

## 5. 검증 범위
`python tools/test_monthly.py` 8개 단위 테스트, 기존 `tools/test_data.py` 14개 데이터 검사, `tools/test_final.py` 모의 브라우저 검사 통과. 실제 외부 API, 실제 Flutter 빌드 및 Pages 배포는 환경과 키가 없어 검증하지 못했습니다. 실제 식당 신규 등록이나 영업 상태 확정은 이번 제작에서 수행하지 않았습니다.
