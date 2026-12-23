# J리그 프로 사커 클럽을 만들자! 2 (새턴 JP Rev D) — 초기 조사 (2026-12-23)

- 트랙 1 MODE1/2352, 원본 md5 2e9caf9c5de263c26285dfd61cee97d2(D:·F: 같음). 트랙 2 CD-DA. 디스크 파일 642개.
- 받은 스테이트 41개 = work/st/. 사용자 폴더 C:\claude\roms\ss\j리그2 (읽기만).

## 글꼴
- `ZENFONT.BIN` 16×16 1비트 3,952칸, RAM 0x200000. 칸 = (앞바이트−0x81)×192+(뒤−0x40), 한자는 0x8890 → 768번, 0x89xx~0x98xx → 880+(앞−0x89)×192+(뒤−0x40).
  빈 그리스·키릴 자리(0x839F~, 0x8440~) 일부에 2수준 한자 37자.
- `HANFONT.BIN` 반각, RAM 0x21DE00.
- 시합 중 = `ETC_MDL.BIN` 안 12×12(18바이트 비트 연속), 빈칸 없이 JIS 순. «試» = 0x408B2.

## 글
- 전부 SJIS, NUL 끝. 오버레이(적재 0x6028000 / 0x220000 / 0x248000 …) 안에서 32비트 포인터(4바이트 정렬)로 가리킴. 문자열 시작은 홀수 주소도 있고 사이 채움은 FF·찌꺼기.
- 추출 = `tools/extract.py`(적재 주소 투표) → work/ext.pkl. 고유 8,659.
- `ALLWAV.BIN` 뉴스 진행자 글 1,746개(#ONNNA#·#MAIN# 등 매크로, 이어 붙임). 찾아가는 방식은 미확인.
- `LIVE.PCM`(LBA 67232, 277MB) = 실황 음성 + 클립 첫 섹터(2048)에 SJIS 글(줄바꿈은 글자 `\n`). 고유 6,836.
- 토큰: %s %d %m %p %D %o %g %T …, 0x0B = 색 바꿈, @, #이름#.
- 선수 명단 48바이트 레코드(앞 2바이트 번호 + 이름), 여러 파일에 같은 사본.

# 2판 — v0.9 (2026-12-23)

- 설치·배포 같은 판: 패치md5 **B1AD59551FA7AF785D4B3B0ECBF4622C** = F: 트랙 1 = dist/JClub2_KR_v0.9.zip. 실기 미확인.

## 빌드 순서
1. `python tools/build_text.py` (글·이름·이름 입력 글자판 → work/new_t) → `tools/build_font.py` → `tools/build_live.py`(해설·뉴스)
2. `python tools/scan_gfx.py` : tools/gfxspec1~7.py 를 돌려 바뀐 그림 조각 목록 work/rec.pkl (1,164조각)
3. `python tools/build_gfx.py` : 조각의 원본 바이트를 모든 파일·풀린 압축 자료에서 찾아 사본까지 교체 → work/new (123개)
4. `python tools/build_disc.py` → work/T1_kr.bin (EDC/ECC·되읽기·범위 밖 0 검산, LIVE.PCM 글 섹터 포함) → `tools/make_dist.py`

## 압축 두 가지 (tools/pack.py 가 최소 길이로 다시 압축, 원본보다 작다)
- bz(8비트): 깃발 바이트 LSB 먼저, 1=그대로, `1ddddlll`=거리 32-(v>>3)·길이 (v&7)+2, `0ddddddd nn`=거리 128-v·길이 nn+1, `00 00`=끝.
- lz(16비트): 깃발 워드 LSB 먼저, 1=워드, 0=[-거리 워드][길이-1], `0000`=끝.
- `work/comp.pkl` 목록에는 우연히 풀리는 «거짓 압축»이 많다 → 끝 표시까지 맞는지 다시 볼 것.

## 배경(VDP2)
- 위 띠(년·차·월·주·전반·후반·억·만 엔) = 8×8 8bpp 칸, B_MONTH.BIN 0x26f78 과 32개 파일 사본. 팔레트 = 스테이트 CRAM(바이트 뒤집어 읽기) 첫 묶음.
- CHART/CHART2~4/GCHART = 16×16 칸 0x1e000 + 지도 0x800(칸 번호 = 값/2) + 팔레트 0x200.
- DG2: `4443`=RGB555, `5050`=팔레트 0x200 + 8bpp. MN_01~12 = 달 이름, EVBG44 = 우승(바탕은 OPEN_BG 와 같은 그림을 밝기만 맞춰 씀).
- PHOTO_FG.BIN(0x7000 간격)·PHOTO.BIN(0x8000 간격, 512+축소 80×69 뒤 208×128) = 사진 49장 설명.

## 함정
- 포인터 고침이 압축 그림 속 같은 4바이트를 건드린 자리 하나(TITLE.BIN 0x47aac) — build_text 에서 제외.
- 글 자리와 그림 자리가 맞닿은 파일(RECON.BIN 0x10960) — 그림 시작을 한 줄 앞으로 잡으면 글을 덮는다. 빌드 뒤 «글을 덮은 그림 0» 검사.
- 이름 입력 글쇠 = 자음 10묶음 × 모음 5묶음(tools/build_name.py). 저장 자료 이름은 글자 번호라 trans/charmap.txt 는 v0.9 배포 뒤 고정(새 글자는 뒤에만).

## 다음 세션
- 실기에서 볼 곳: 이름 입력, 위 띠 날짜, 순위표 머리, 경기 중 실황 글, 도시 정보판, 달 바뀜, 우승 화면.
- 스태프 롤(STAFF.BIN)은 원문 그대로.

# 3판 — 12-23 밤 (v0.9 교체, 패치md5 6D6B1F4CCB3163BE069D04E853F167FB, zip md5 8C5CD21CB299D1220429CAD228615EDE) = F:
- 라이벌 클럽 이름 빈칸: 11바이트 간격 표(TEAMEDIT 0x1cd0c)의 첫 줄만 포인터가 있어 글 넣기가 첫 줄만 옮김 → 나머지 줄을 엉뚱한 자리에서 읽음. 스폰서(64)·선수 기록(48)·득점 순위(34) 표도 같았음.
- `tools/tables.py`: 간격 표 12곳은 제자리 번역·보호. 추출이 건너뛴 묶음 첫 문장(EXTRA/EXT)도 여기. 새 표를 찾으면 여기에 추가.
- build_text 끝에서 «덮임» 대조(가리키는 글 = 넣은 글), 끝 줄바꿈 살림. 빌드 뒤 `python tools/check_tables.py`(표 12곳 ✅) 필수.
- 이름 뒤 괄호 조사 20문장은 조사 없는 문장으로 바꿈(하스피 지시). 새 문장도 괄호 조사 금지.
- 일부러 남긴 원문: NAME.BIN 금지어, 저장 파일용 클럽 약칭(반각 5자), BUTL.BIN(저장 관리), STAFF.BIN.
- 실기에서 볼 곳: 라이벌 클럽 정해지는 장면, 스폰서 계약, 협상 화면, 일정표 설명, 득점 순위.

## 4판 (2026-12-23 밤) — 글자 회색 얼룩·빠진 지방 이름
- 글자 = 16×16 1비트 → 48×48 로 늘림(0x06040B6C) → 4×4 합 0~16 으로 12×12 줄임(0x06040AEC) → 회색 단계 색표. 획이 칸 경계에 걸리면 회색. 같은 함수가 59개 파일.
- 고침: `tools/build_aa.py`(합 ≥8 이면 흰색, 아니면 0) + `tools/build_font.py`(줄인 뒤 Galmuri11 이 그대로 나오는 16×16 역산, 전각 영숫자도). 검산 = work/aa_test.py(SH2 흉내, 2,352자 다름 0).
- 빌드 순서: build_text → build_font → build_live → **build_aa** → build_gfx → check_tables → build_disc → make_dist.
- 묶음 맨 앞 글 누락(앞 코드와 붙어 추출이 건너뜀): 홋카이도(TOWNSEL·DRAFT_E·SP_EVENT)·한 달 지시(PRACTICE). 전수 = `tools/leftover.py`(번역된 글 옆에 남은 원문). 지방 이름 中国 = 츄고쿠(나라 중국과 구분, tables.REGION).
- F: 설치 패치md5 E1B04654C9CE732618D376A8F0C0A247 · zip D3B4D6324FE8A31B1DE3ACA0A691CDB0 (실기 확인 전)
