# V70 빌드 보고
- buildozer: BUILD_OK, APK 20997188 bytes, md5 cc1a13136ceb, AndroidManifest 포함, 내부 netplay 모듈 포함(BUILD=70 소스로 빌드)
- 문법 검사 통과, 패치 앵커 전부 일치
- 동기화 테스트: 2P "fixes [0, 0] bad [0, 0]", 3P "fixes [0, 0] bad [0, 0]"
- 메뉴 테스트 통과
- 실제 맵 4모드 × 3맵 = 12경기 (시뮬 약 1700초) 크래시 없음
- 밴픽 한 번 계산 PC 8.6ms (드래프트당 6번)
- 확인 못 한 것: 실제 폰 설치·실행, 폰 프레임, 실제 온라인 접속
