# 기술 설명 (V113). 코드를 읽고 쓴 것: 기술이 바뀌면 여기도 같이 고칠 것. {캐릭터: (Q, E)}
_SK_DESC = {
"ranger": ("내 체력을 조금 쓰고 크고 강한 한 발을 쏨. 맞히면 체력을 돌려받음", "뒤로 빠지면서 부채꼴로 쏨. 맞은 적은 느려지고 나는 잠깐 은신"),
"tank": ("앞으로 돌진해 부딪힌 적을 끌어당김. 가까운 아군에게 보호막", "앞에 벽을 세우고 나와 아군에게 보호막. 내 체력도 조금 회복"),
"assassin": ("부채꼴로 표창 10개. 맞은 적은 몇 초 동안 피를 흘림", "앞으로 길게 파고들어 도착한 곳의 적을 벰"),
"toji": ("1초 동안 몸이 흐려져 공격이 안 맞음", "체력이 가장 적은 적 바로 뒤로 순간이동해 벰"),
"medic": ("가까운 아군 중 체력이 가장 낮은 사람을 크게 회복 (없으면 나). 넘친 회복은 보호막", "내 자리에 치유 장판을 깖. 위에 있는 동안 계속 회복"),
"grenadier": ("벽에 튕기는 수류탄 8개를 부채꼴로 던짐. 준 피해만큼 회복", "앞에 지뢰 장판을 설치. 밟고 있으면 아주 아픔"),
"guardian": ("체력을 회복하고 보호막을 두름. 내 자리에 성역도 생김", "사방으로 큰 빛 탄 20개. 맞은 적은 스킬이 막히고 나에게 끌려옴"),
"artillery": ("드론을 불러 옆에 띄움. 적 탄을 레이저로 없애고 계속 사격", "바라보는 쪽으로 포격이 다섯 번 줄지어 떨어짐"),
"vanguard": ("앞으로 돌진하며 부딪힌 적을 밀어내고 쏨. 맞히면 스킬이 빨리 돌아옴", "앞으로 칼날 7개. 맞은 만큼 회복하고 다 맞히면 바로 다시 쓸 수 있음"),
"trapper": ("앞쪽으로 독 함정을 줄지어 설치. 1초 뒤에 켜짐", "앞에 속박 함정 하나. 밟으면 잠깐 묶이고 크게 다침 (1초 뒤에 켜짐)"),
"storm": ("앞쪽으로 번개 탄을 넓게 뿌림. 맞으면 잠깐 얼어붙음", "사방으로 번개 탄을 쏟아냄. 맞으면 잠깐 얼어붙음"),
"scout": ("4~5초 동안 공격력이 오르고 잠깐 빨라짐", "넓은 범위의 적을 드러내고 피해. 나는 5초 동안 빨라지고 세짐"),
"bruiser": ("지금 자리에 자동으로 쏘는 포탑을 설치", "주변 적을 밀어내고 잠깐 기절. 몇 초 동안 광전사 상태"),
"toxic": ("앞에 독 웅덩이를 만들고 독가스를 흩뿌림", "넓은 독 장판. 안에 있던 적은 바로 다치고 중독"),
"frost": ("주변을 내리쳐 피해를 주고 얼림. 맞힌 수만큼 쿨타임이 줄고 회복", "앞에 눈보라를 부르고 고드름을 쏨. 가운데 있던 적은 얼어붙음"),
"warden": ("땅을 내리쳐 주변 적을 밀어내고 느리게 함", "6초 동안 방벽을 두르고 주변 아군을 회복"),
"ember": ("앞에 불기둥과 불길 고리를 만듦. 안에 있으면 계속 탐", "운석과 불꽃 탄. 불붙은 적은 불이 한꺼번에 터짐"),
"zeropang": ("적이 있는 곳에 에너지 함정. 1초 뒤에 켜짐", "작은 부하들을 불러 같이 싸움 (한 팀에 5마리까지)"),
"voltrix": ("전기 탄을 부채꼴로 쏟아냄. 맞으면 옆 적에게도 전기가 옮겨감", "터지는 전기 구슬. 맞히면 주변 적 기절, 나는 회복하고 강해짐"),
"spiderman": ("사방으로 거미줄을 쏴 맞은 적을 띄우고 기절", "5갈래 거미줄. 벽에 붙으면 내가 날아가고 적에게 붙으면 끌어와 기절"),
"mocobomb": ("바라보는 쪽으로 폭탄이 줄지어 터짐", "앞에 아주 큰 폭발 장판. 적을 밀어냄"),
"crashno": ("앞으로 폭발하는 탄 4발. 적을 쓰러뜨리면 바로 다시 쓸 수 있음", "지그재그로 파고들며 연달아 내려찍음. 뒤로 갈수록 세짐"),
"nebulloid": ("체력이 가장 적은 적과 자리를 맞바꿈. 폭발로 적은 다치고 아군은 회복", "주변 적을 빨아들이는 큰 블랙홀"),
"gojo": ("붉은 척력 구체를 쏴 적을 밀어내며 피해", "적에게 파고들어 흑섬을 꽂음. 각성하면 기술이 더 강하게 바뀜"),
"sukuna": ("앞으로 세 갈래 거대 참격을 날림", "1.5초 힘을 모은 뒤 영역을 펼침. 안에 있는 적은 계속 베임"),
"reaper": ("영혼을 부채꼴 5발로 날려 피해를 주고 체력을 빼앗음", "주변 적을 밀쳐내고 피 흘리게 함. 6초 동안 빨라지고 세지고 흡혈"),
"leesin": ("음파를 맞히면 표식. 다시 쓰면 그 적에게 날아감", "주변을 때리고 밀어냄. 준 피해만큼 회복하고 받는 피해가 줄어듦"),
"psyker": ("앞에 염동력 장판 4개. 가까운 적은 밀려남", "내 주변에 폭풍이 몇 초 동안 따라다님"),
"higuruma": ("적의 스킬을 몰수하고 느리게 함. 쌓인 죄목만큼 길고 셈", "8초 동안 처형인의 검. 죄목이 3개인 적은 한 번에 쓰러짐"),
"hakari": ("큰 컨테이너를 던짐. 맞은 적은 밀려나고 잠깐 멈춤", "1~7 번호 뽑기: 완전 회복, 폭발, 극연사, 이속, 철벽, Q 5연발, 7번은 대박"),
"grabber": ("갈고리를 던져 적을 끌어옴. 끌어올수록 강해짐", "날아오는 탄을 붙잡아 두었다가 한꺼번에 되돌려 줌"),
"reze": ("폭발하며 앞으로 도약. 연달아 4번까지 쓸 수 있음", "주변을 통째로 날리는 큰 폭발. 많이 쓰러뜨릴수록 세짐"),
"bunnyhop": ("폭탄을 던지고 잠깐 빨라짐", "당근 탄 13개를 부채꼴로. 맞힐수록 스킬이 빨리 돌아옴"),
"sacrifice": ("3초 동안 통치자. 맞으면 오히려 회복하고 최대 체력이 오름", "굵은 혈사포로 앞을 관통. 내 체력이 적을수록 세고 맞은 적은 느려짐"),
"shockworld": ("큰 충격탄. 맞은 자리에서 한 번 더 터짐", "7초 동안 주변 땅이 갈라지며 적을 공격. 쓸수록 세짐"),
"jogo": ("적이 있는 곳에 화산 폭발. 적을 밀어내고 용암이 남음", "7초 동안 화산 영역. 안에 있는 적은 계속 다침"),
"mahoraga": ("앞쪽을 넓게 크게 벰. 맞힌 만큼 회복", "체력을 회복하고 적응이 크게 쌓임. 2초 동안 단단해짐"),
"nytrom": ("바라보는 쪽으로 짧게 순간이동하며 피해", "주변을 밀쳐냄. 오버클럭 중이면 가까운 적에게 돌진"),
"erceus": ("부채꼴로 탄 20발을 난사", "5초 동안 연사와 이동이 아주 빨라짐"),
"denji": ("앞으로 돌진하며 길에 있는 적을 전기톱으로 벰", "모은 피를 마셔 회복. 피가 많으면 6초 동안 흑체인소로 각성"),
"reinhard": ("멀리 뻗는 검기를 날림. 가호 중에는 더 크고 셈", "체력을 가득 채우고 잠깐 무적. 10초 동안 강해지는 가호"),
"shadow": ("앞으로 길게 도약하며 주변 적을 밀쳐냄", "2초쯤 힘을 모아 초대형 폭발. 모으는 동안 단단하고, 맞힌 수만큼 회복"),
"aizen": ("가장 가까운 적 뒤로 순간이동. 환각을 남기고 3초 동안 빨라짐", "시간을 들여 검은 상자로 적을 가둠. 맞은 적은 스킬이 봉인됨"),
"gundevil": ("가까운 적 쪽으로 아주 빠르게 돌진. 부딪힌 적을 튕겨냄", "넓게 늘어선 관통탄 일제 사격. 3초 동안 받는 피해 절반"),
"yokai": ("결계를 펴고 요괴 여럿을 풀어 적을 쫓게 함", "그 자리로 순간이동해 주변 적을 때리고 기절"),
"okinawa": ("거대한 푸른 용을 앞으로 보냄. 3초 동안 빨라짐", "파도처럼 돌진하며 길에 있는 적을 벰"),
"infinity_detector": ("넓은 범위를 스캔해 적 장비 하나를 끄고 플라즈마를 쏨", "주변 적의 보호막과 강화를 지우고 전투 드론 2대를 부름"),
"mogger": ("몇 초 동안 주변에서 두더지가 계속 터져 나옴. 보호막도 생김", "땅을 파고 무적으로 돌진. 지나간 길의 적을 크게 때림"),
"oblivion": ("앞에 공허 장판. 모은 조각을 쓴 만큼 크고 오래감", "앞으로 파고들어 주변을 벰. 맞은 적은 느려지고 잠깐 멈춤"),
"red_dragon_apocalypse": ("불덩이 8개를 부채꼴로. 분노가 쌓일수록 크고 셈", "주변을 불태우고 용으로 각성. 10초쯤 빨라지고 세짐"),
"magma": ("앞으로 용암 파도. 열기가 높을수록 크고 셈 (열기를 씀)", "앞으로 뛰어올라 쿵. 착지한 곳에 용암. 열기가 높으면 불덩이가 더 튐"),
"soul_master": ("해골과 유령을 불러 적에게 보냄", "소환한 영혼들을 터뜨려 피해. 맵의 적도 느려짐"),
"nebula": ("사방으로 탄막을 퍼뜨림", "짧게 순간이동하면서 떠 있는 내 탄도 같이 옮김"),
"baldwin_iv": ("철갑 돌진. 부딪힌 적을 밀치고 기절. 잠깐 기절과 둔화가 안 걸림", "5초 동안 역병 오라. 주변 적은 느려지고 다치며, 맞은 피해를 되돌림"),
"sheep_eat_human": ("앞에 있는 적 하나를 끌어와 제압하고 계속 씹음", "분신을 남기고 적 뒤로 사라짐. 다음 공격이 강해짐"),
"marionettist": ("앞을 할퀴어 피 흘리게 함. 실이 쌓인 적에게 더 아픔", "실이 가장 많이 걸린 적을 잠깐 강제로 조종"),
"shironi": ("앞에 환영 장벽. 적 탄을 튕겨냄", "적 뒤로 순간이동해 얼리고 주변까지 피해"),
"midorini": ("앞에 독 웅덩이. 들어온 적은 아주 느려지고 계속 다침", "가까운 적을 덩굴로 묶음. 묶인 적은 더 아프게 맞음 (멀어지면 풀림)"),
"akani": ("주변 적을 끌어당기고 갑옷을 약하게 만듦", "잠깐 화염 방패로 막음"),
"aoni": ("앞으로 순간이동. 적 뒤에 닿으면 기습으로 잠깐 묶음", "땅을 내리쳐 주변 적 기절. 4초 동안 피해가 크게 오름"),
"alea": ("룰렛을 돌림: 잭팟, 강화, 꽝, 느려짐 중 하나", "칩을 부채꼴로 한꺼번에 던짐. 기절, 묶임, 둔화, 침묵이 제멋대로 걸림"),
"warigari": ("앞이나 옆으로 순간이동. 떠난 자리가 터지고 도착한 곳의 적은 잠깐 묶임", "방향이 제멋대로인 버그 탄을 쏟아냄"),
"aizo": ("앞을 얼려 맞은 적의 시간을 멈춤", "앞으로 순간이동. 지나간 자리에 잔상이 남음"),
"cheater": ("4초 동안 에임봇. 평타가 저절로 따라감", "바로 앞에 벽을 세움. 7초 뒤 사라짐"),
"yuta": ("가까운 적의 Q를 베껴서 바로 씀", "15초 동안 리카를 불러 세지고 빨라지고 덜 아프게 맞음"),
"naoya": ("1초쯤 초가속. 닿은 적에게 규칙을 걺. 급하게 방향을 꺾으면 얼어붙음", "가까운 적에게 순식간에 붙어 때림. 잠시 뒤 되감아 한 번 더"),
"full_rage": ("2초 동안 돌면서 탄을 뿌리고 날아오는 탄을 쳐냄", "가까운 적 등 뒤로 순간이동. 아주 잠깐 멈추고 스킬을 막음"),
"sans": ("1초 예고 뒤 해골이 직선으로 광선을 쏨", "1초 예고 뒤 적을 파랗게 붙잡아 멈추고 내던짐"),
"charger": ("제자리에서 힘을 모아 관통 광선 2발. 다시 누르면 일찍 쏨", "앞에 방벽을 세움. 내 탄만 통과"),
"inferno": ("앞쪽 바닥을 넓게 불태움. 불씨가 쌓일수록 셈", "5초 동안 내 주변이 온통 불바다"),
"coco": ("부채꼴로 뜨거운 초콜릿 바닥을 깖", "코코아 거품으로 날아오는 탄을 흡수"),
"saitama": ("1.8초 동안 앞쪽을 연속 펀치. 치면서 방향을 바꿀 수 있음", "무적으로 길게 질주. 지나간 길에 바람 피해"),
"avantgarde": ("맵에 칠해 둔 내 물감이 전부 폭발. 겹칠수록 셈", "붓질하며 돌진해 물감 길을 만듦. 내 물감 위에서는 빨라짐"),
"yoin": ("칼을 난무. 평타를 못 쓰는 대신 탄을 피하고 준 피해로 회복", "적 등 뒤로 순간이동해 암살. 쓰러뜨리면 스킬이 초기화되고 은신"),
"yoon_suk_yeol": ("지난 3초 동안 받은 피해를 2초에 걸쳐 되돌림", "계엄군 6명을 소환. 2명은 앞에서 싸우고 4명은 나를 지킴"),
"hitman": ("잠깐 조준한 뒤 벽을 뚫는 한 발. 계약이 쌓이면 더 강함", "옆으로 구르고 8초 동안 잠입. 숨어 있는 동안 회복하고 함정을 남김"),
"saber": ("0.5초 동안 받아치기. 그때 맞으면 피해 없이 바로 반격", "무적으로 돌진하며 벰. 맞히면 마무리 일격"),
"claude": ("2초 동안 받는 피해가 크게 줄고 체력 회복", "직선으로 관통하는 검색. 맞은 적은 느려지고 더 아프게 맞음"),
"eclipse": ("2초 동안 어둠을 깔고 은신. 공격도 강해짐", "가까운 적 뒤로 순간이동해 벰. 달 게이지가 참"),
"slasher": ("갈고리 사슬로 적을 끌어와 잠깐 멈추게 함", "은신했다가 다시 누르면 적에게 달려들어 기습"),
"ragdoller": ("내 몸을 던져 벽에 튕기며 부딪힘. 날아가는 동안 무적", "앞에 인형 지뢰를 놓음. 3개까지"),
"nonbreath": ("체력을 조금 바쳐 주변에 충격파. 아군은 회복, 나는 잠깐 고음 상태", "숨을 모아 큰 소리를 내지름"),
"bibimmyeon": ("앞에 비빔 양념 장판을 4초 깖", "앞에 있는 적을 후루룩 끌어와 피해. 나는 조금 회복"),
"rainbowking": ("무지개를 타고 무적으로 행진", "주변 적을 날려 버리고 아군과 나를 회복"),
"memory_patcher": ("포인터를 쏴 맞은 적의 움직임을 고정", "조금 전의 높았던 체력으로 되돌아감. 가까운 적은 오버플로 피해"),
"saptipus": ("앞에 구덩이를 팜. 빠진 적은 기절", "돌진해서 부딪힌 적을 파묻음. 구덩이에 빠진 적이면 두 배"),
"marcus": ("앞에 5초짜리 바리케이드를 세우고 보호막", "돌진해 부딪힌 적을 밀치고 4초 동안 표식"),
"excusemesir": ("가까운 적을 불러 세워 1초쯤 멈추게 함", "우산을 펴고 2초 동안 앞에서 오는 탄을 튕겨냄"),
"void_worm": ("2초 동안 땅속으로. 무적이고, 나올 때 주변 적을 기절", "앞으로 튀어 나가 문 적을 1.3초 동안 삼킴"),
"lane_devil": ("두 모습을 바꿈. 한쪽은 밀쳐내고 빨라지고, 한쪽은 보호막", "모습에 따라 앞에 선을 긋거나, 적에게 달려들어 큰 한 방"),
"greek_gifter": ("선물 상자를 놓음 (3개까지). 폭발, 병사, 저주 중 하나가 나옴", "3초 동안 목마 속에 숨어 단단해짐. 나올 때 창과 병사가 쏟아짐"),
"obsidian": ("모은 열기를 다 써서 주변에 폭발. 3초 동안 결정 껍질과 보호막", "바라보는 쪽으로 용암 균열이 터짐. 열기가 높으면 더 셈"),
"bad_idol": ("바닥에 조명을 5초 비춤. 조명 안의 적은 더 아프게 맞음", "춤추며 세 번 폭발. 추는 동안 무적이고 마지막에 적을 끌어와 기절"),
"chaos_rand": ("룰렛: 운석, 회복, 자리 바꾸기, 조작 반전, 잭팟 중 하나", "가까운 적 옆 아무 데나 순간이동해 때리고 당황시킴"),
"death_deal": ("남은 총알을 한꺼번에 난사", "적 하나와 5초 거래. 그 안에 쓰러뜨리면 완전 회복, 못 하면 내가 다침"),
"dragunov": ("5초 동안 총을 거치. 자리를 지키면 저격이 강해짐", "연막탄. 연기 속 적은 시야가 막힘"),
"kimoi": ("가까운 적 얼굴에 달라붙어 계속 깨묾", "허물을 벗어 둠. 묶임과 둔화가 풀리고 2초 동안 빨라짐"),
"hunter": ("앞쪽 적을 노려봄. 피해를 주고 스킬을 막고 느리게 함", "2.5초 동안 눈빛으로 앞에서 오는 탄을 막음"),
"worms": ("9마리로 흩어져 저마다 적을 물고 다시 뭉침", "땅속으로 들어가 적 발밑에서 튀어나옴"),
"kite": ("연을 크게 두 바퀴 돌려 연줄에 닿은 적을 계속 베고 느리게 함", "연이 있는 곳으로 날아가 내려찍음. 나는 동안 안 맞음 (벽도 넘음)"),
"samul": ("다음 네 박자마다 북소리가 넓게 퍼져 적을 때리고 밀어냄", "5초 동안 박자가 두 배로 빨라짐. 끝날 때 크게 터지며 기절. 흥이 쌓일수록 셈"),
"baduk": ("상대 둘레에 바둑돌 셋을 떨어뜨림. 평타가 떨어진 자리에도 돌이 남음", "바둑돌로 에워싼 땅을 집으로 만들어 터뜨림. 돌이 많을수록 강하고, 맞으면 느려짐"),
"owl": ("고개를 돌리며 회전 광선. 나를 보던 적은 기절, 아니면 느려짐", "날아가 발톱으로 잡아 원래 자리로 끌고 옴"),
"indominus": ("포효로 주변 적을 멀리 밀치고 스킬을 막음. 3.5초 동안 단단해짐", "직선으로 돌진해 묾. 기절하고 피를 흘림"),
"trickster": ("움직이던 쪽으로 순간이동. 떠난 자리에서 잔상이 터짐", "벡터 표식을 남김. 다시 쓰면 표식으로 돌아가며 회복"),
"rewinder": ("1.6초 동안 가까이 온 적 탄을 적에게 되돌려 보냄", "떠 있는 적 탄을 전부 터뜨림. 탄 근처의 적이 다침 (탄이 없으면 안 써짐)"),
"makima": ("가장 가까운 적에게 사슬. 반드시 맞고, 큰 체력일수록 아픔", "손가락 총 '빵'. 반드시 맞음"),
"despair": ("직선으로 낙인을 찍음. 연결된 적들은 피해를 나눠 받고 회복이 절반", "주변에 어둠을 펼쳐 끌어당기고 느리게 함"),
"chunram": ("바람 칼날 8개를 사방으로. 3번 맞은 적은 기절", "그 자리에 폭풍. 적을 가운데로 끌어당기며 계속 피해"),
"reguard": ("3초 동안 탄을 되돌리고 빨라짐. 가까운 적은 밀려남", "적이 있는 곳에 트랩. 2.5초 뒤 끌어당기며 폭발"),
"corrupted_toxic": ("독 포자 탄을 부채꼴로. 체력이 낮을수록 셈", "체력을 바쳐 부패 장판. 체력이 낮을수록 셈"),
"tokyo_madness": ("앞에 스피커 무대. 주변 적을 가운데로 끌어당김", "5초 동안 괴수로 폭주. 빨라지고 벽을 부수지만 더 아프게 맞음"),
"yoru": ("전쟁 악마를 불러 같이 싸움", "바라보는 쪽으로 대검이 차례로 내리꽂힘. 마지막이 가장 큼"),
"villain": ("작은 탄을 초고속으로 난사. 맞은 적은 렉 걸린 듯 움직임이 끊김", "순간이동하고 떠난 자리에 잔상. 잔상 근처 적은 계속 다침"),
"death_creator": ("해골 병사들을 불러 적을 쫓게 함", "영역을 정해 칼을 난사. 해골이 3개 넘으면 거대 해골도 나옴"),
"alphamale": ("5초 동안 공격력과 이동 속도가 오름", "발을 굴러 주변 적을 기절시키고 밀어냄"),
"shield_counter": ("관통탄. 맞은 적의 보호막과 무적을 없애고 3초 동안 더 아프게 맞게 함", "주변 적의 보호막과 무적을 없애고 기절. 6초 동안 내가 강해짐"),
"perfect_face": ("주변에 얼굴 영역을 펼침. 안에 있는 적은 방해받음", "앞으로 순간이동하고 분신을 남김"),
"subaru": ("10초 동안 주변을 짓누르는 아우라. 안의 적은 느려짐", "주변에 아우라를 터뜨림. 짓눌린 적일수록 더 아프고 밀려남"),
"leesin_corrupted": ("어둠의 음파. 맞히면 표식, 다시 쓰면 그 적에게 날아감. 체력을 조금 씀", "체력을 바쳐 6초쯤 어둠 영역. 체력이 낮을수록 셈"),
"gojo_shibuya": ("첫 번째는 적을 끌어오고, 두 번째는 날려 버림. 벽에 부딪히면 기절", "잠깐 멈춰 체력을 크게 회복. 그동안 덜 아프게 맞음"),
}


# ======================= V113: 도감 스킬 시연 (실제 게임이 작은 창에서 돌아감) =======================
_DM_W, _DM_H = 800, 500


class _SkillDemo:
    """고른 캐릭터를 AI 가 조종해서 연습 상대에게 기술을 쓰는 작은 경기. slot: all / hit / Q / E"""

    def __init__(self, arch):
        self.arch, self.slot = arch, "all"
        self.surf = pygame.Surface((WIDTH, HEIGHT)).convert()
        self.font = pygame.font.SysFont("malgungothic", 20)
        self.cam = None
        self.w = None
        self.err = 0
        self.make()

    def make(self):
        g = globals()
        old = (g.get("_BOSS_NEXT"), _RL[0], _MIRROR[0], _MIRROR_RAW[0], TOUCHUI.ANDROID)
        try:
            g["_BOSS_NEXT"], _RL[0], _MIRROR[0], TOUCHUI.ANDROID = False, None, None, False
            foe = "tank" if self.arch != "tank" else "ranger"
            _MIRROR_RAW[0] = False
            w = World(self.surf, self.font, mode="knockout", two_players=True, practice_pair=None, competitive_lineups=([self.arch], [foe]),
                      competitive_loadouts={0: [default_loadout_for_brawler(self.arch)], 1: [default_loadout_for_brawler(foe)]}, key_config=load_key_config(),
                      is_3p=False, is_training=False, training_brawler=None)
            w.grid = GridMap(mode="knockout", map_data=generate_empty_map())
            _bs_relocate(w)
            w.check_round_end = lambda: None
            w.gas_start = 1e9
            w.powerups = []
            w._tut = True                                                         # 처치 알림 · 미션에 안 잡히게
            self.w = w
            self.h = next(p for p in w.players if p.team == 0)
            self.e = next(p for p in w.players if p.team == 1)
            self.h.pos = vec2(WIDTH / 2 - 170, HEIGHT / 2)
            self.e.pos = vec2(WIDTH / 2 + 170, HEIGHT / 2)
            self.e.name = "연습 상대"
            self.e.max_hp = self.e.hp = 6000.0
            self.idle = 0.0
            self.used = None
            self.rd = {}
        finally:
            g["_BOSS_NEXT"], _RL[0], _MIRROR[0], _MIRROR_RAW[0], TOUCHUI.ANDROID = old

    def pick(self, slot):
        self.slot = slot
        self.idle = 0.9
        try:
            self.make()
        except Exception:
            self.err = 99

    def step(self, n=2):
        w, h, e = self.w, self.h, self.e
        android, inm = TOUCHUI.ANDROID, TOUCHUI.in_match
        TOUCHUI.ANDROID = TOUCHUI.in_match = False
        try:
            for _ in range(n):
                t = w.time
                for p in (h, e):
                    p.net_ai = True
                    p._bs_force_pro = True
                    p.hyper_charge = 0.0
                h.hp = max(h.hp, h.max_hp * 0.55)
                if e.hp < e.max_hp * 0.35:
                    e.hp = e.max_hp
                w.time_in_round = min(w.time_in_round, 5.0)
                w.remaining = 99.0
                w.next_powerup_time = 1e9
                for s in (e.skill_q, e.skill_e):                                  # 상대는 평타만 가끔
                    s.ready_at = max(s.ready_at, t + 1.0)
                e.next_fire = max(getattr(e, "next_fire", 0.0), t + 0.02) if int(t * 0.7) % 3 else getattr(e, "next_fire", 0.0)
                self.idle += 1 / 60.0
                for k, s in (("Q", h.skill_q), ("E", h.skill_e)):
                    r0 = self.rd.get(k, s.ready_at)
                    if s.ready_at > max(r0, t) + 0.35 and self.slot in ("all", k):
                        self.used = (k, _bs_time.time())
                        self.idle = 0.0
                    if self.slot in ("all", k):
                        s.ready_at = min(s.ready_at, t + (3.6 if self.slot == "all" else 2.6))
                    else:
                        s.ready_at = max(s.ready_at, t + 1.0)
                    self.rd[k] = s.ready_at
                    if self.slot == k and self.idle > 3.2 and t >= s.ready_at and h.alive and t >= getattr(h, "frozen_until", 0.0):      # AI 가 아끼면 대신 써 줌
                        d = e.pos - h.pos
                        s.use(h, t, w.bullets, d.normalize() if d.length_squared() > 1 else vec2(1, 0))
                        self.idle = 1.6
                w.update(1 / 60.0)
                if w.state != "playing":
                    w.state = "playing"
                if not h.alive or not e.alive or h not in w.players or e not in w.players:
                    self.make()
                    return
        finally:
            TOUCHUI.ANDROID, TOUCHUI.in_match = android, inm

    def draw(self, sc, rc):
        w = self.w
        android, inm = TOUCHUI.ANDROID, TOUCHUI.in_match
        TOUCHUI.ANDROID = TOUCHUI.in_match = False
        try:
            self.surf.fill((0, 0, 0))
            w.damage_texts = w.damage_texts[-14:]
            w.draw()
        finally:
            TOUCHUI.ANDROID, TOUCHUI.in_match = android, inm
        d = self.e.pos - self.h.pos
        c = self.h.pos + d * min(0.5, 220.0 / max(1.0, d.length()))
        self.cam = c if self.cam is None else self.cam + (c - self.cam) * 0.08
        x = int(max(0, min(WIDTH - rc.w, self.cam.x - rc.w / 2)))
        y = int(max(116, min(HEIGHT - 150 - rc.h, self.cam.y - rc.h / 2)))
        sc.blit(self.surf, rc.topleft, (x, y, rc.w, rc.h))

    def frame(self, sc, rc):
        """한 장 진행하고 그림. 못 돌리는 캐릭터면 False"""
        if self.err > 3:
            return False
        try:
            self.step()
            self.draw(sc, rc)
            return True
        except Exception as ex:
            self.err += 1
            print("demo fail", self.arch, self.slot, repr(ex)[:120])
            try:
                self.make()
            except Exception:
                self.err = 99
            return self.err <= 3


def _moveset_popup(screen, arch):
    """무브셋 카드 + 실제로 움직이는 시연. 바깥을 누르면 닫힘"""
    name, role, hp, rows = _move_info(arch)
    st = random.getstate()
    ui = _ui_for_screen()
    bg = screen.copy()
    shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    shade.fill((8, 6, 30, 200))
    bg.blit(shade, (0, 0))
    p = pygame.Rect(0, 0, 1500, 860)
    p.center = (WIDTH // 2, HEIGHT // 2)
    rc = pygame.Rect(p.x + 40, p.y + 180, _DM_W, _DM_H)
    clk = pygame.time.Clock()
    pygame.event.clear()
    demo = None
    x = rc.right + 40
    items = [("all", "전부 보기", "AI가 알아서 싸워요", None), ("hit", "평타", "", None)] + [(s, n, k, cd) for s, n, k, cd in rows if s in ("Q", "E")]
    R = [(it, pygame.Rect(x, rc.y + i * 122, p.right - x - 40, 108)) for i, it in enumerate(items)]
    dash = next(((n, cd) for s, n, k, cd in rows if s == "DASH"), None)
    close = pygame.Rect(p.right - 190, p.y + 36, 150, 70)
    COL = {"Q": (90, 140, 255), "E": (190, 100, 250), "all": (70, 190, 130), "hit": (240, 150, 70)}
    n = 0
    try:
        while True:
            clk.tick(30)
            n += 1
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    return
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_BACKSPACE):
                    return
                if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                    if close.collidepoint(ev.pos) or not p.collidepoint(ev.pos):
                        return
                    for it, r in R:
                        if r.collidepoint(ev.pos) and demo is not None:
                            demo.pick(it[0])
                            _sfx("tick", 0.8)
            ui.update_mouse()
            screen.blit(bg, (0, 0))
            GLASSUI.panel(screen, p, (48, 44, 120), 240, 44, 0, glow=(196, 182, 255), sh=False)
            im = _hero(arch, 130)
            tx = p.x + 40
            if im is not None:
                screen.blit(im, im.get_rect(midbottom=(p.x + 106, p.y + 160)))
                tx = p.x + 190
            ui.text(screen, name, (tx, p.y + 40), 52, (255, 255, 255))
            ui.text(screen, ("%s · 체력 %d" % (role, hp) if hp else role) + (" · 이동기 %s" % dash[0] + (" %g초" % round(dash[1], 1) if dash[1] else "") if dash else ""), (tx + 2, p.y + 114), 26, (206, 200, 246), bold=False)
            _ml_badge(screen, arch, close.x - 24, p.y + 72, 1.3)
            ui.button(screen, close, "닫기", "mv_close", (52, 54, 66), size=30)
            pygame.draw.rect(screen, (12, 12, 26), rc, border_radius=18)
            ok = True
            if n >= 3:                                                            # 창을 먼저 보여 준 다음 시연 준비
                if demo is None:
                    try:
                        demo = _SkillDemo(arch)
                    except Exception as ex:
                        print("demo make fail", arch, repr(ex)[:120])
                        demo = False
                ok = bool(demo) and demo.frame(screen, rc)
            if n < 3 or not ok:
                ui.text(screen, "시연 준비 중" if n < 3 else "이 캐릭터는 시연을 못 보여 줘요", (rc.centerx, rc.centery - 20), 32, (200, 206, 236), center=True, bold=False)
            pygame.draw.rect(screen, (150, 140, 230), rc, 3, border_radius=18)
            sel = demo.slot if demo else "all"
            if demo and demo.used is not None and _bs_time.time() - demo.used[1] < 1.3:                 # 지금 쓴 기술 이름
                k = demo.used[0]
                nm = next((q[1] for q in rows if q[0] == k), k).split(" (")[0]
                t = _ui_font_big(30).render("%s  %s" % (k, nm), True, (255, 255, 255))
                b = pygame.Rect(rc.x + 18, rc.y + 16, t.get_width() + 40, 50)
                pygame.draw.rect(screen, COL[k], b, border_radius=25)
                screen.blit(t, t.get_rect(center=b.center))
            for (s, nm, kind, cd), r in R:
                on = s == sel
                screen.blit(GLASSUI.slab(r.w, r.h, tuple(int(c * 0.6) for c in COL[s]) if on else (38, 36, 100), 235 if on else 200, 26, 0, glow=COL[s] if on else None), r.topleft)
                o = GLASSUI.orb(66, COL[s])
                screen.blit(o, o.get_rect(center=(r.x + 56, r.centery)))
                if s in ("Q", "E"):
                    ui.text(screen, s, (r.x + 56, r.centery - 18), 28, (255, 255, 255), center=True)
                elif s == "all":
                    pygame.draw.polygon(screen, (255, 255, 255), [(r.x + 47, r.centery - 14), (r.x + 47, r.centery + 14), (r.x + 71, r.centery)])
                else:
                    pygame.draw.circle(screen, (255, 255, 255), (r.x + 56, r.centery), 12)
                f = _ui_font_big(30)
                t = f.render(nm, True, (255, 255, 255))
                mw = r.w - 130
                if t.get_width() > mw:
                    t = pygame.transform.smoothscale(t, (mw, t.get_height() * mw // t.get_width()))
                sub = kind + ("" if not cd else " · 쿨타임 %g초" % round(cd, 1))
                screen.blit(t, (r.x + 110, r.y + (18 if sub else 34)))
                if sub:
                    ui.text(screen, sub, (r.x + 111, r.y + 62), 23, (212, 208, 246), bold=False)
            _dm_desc(ui, screen, arch, sel, pygame.Rect(p.x + 44, rc.bottom + 18, p.w - 88, p.bottom - rc.bottom - 30))
            pygame.display.flip()
    finally:
        random.setstate(st)
        if demo:
            demo.w = demo.h = demo.e = None


def _dm_line(ui, screen, x, y, k, text, size, w):
    """'Q 설명' 한 줄"""
    c = {"Q": (90, 140, 255), "E": (190, 100, 250)}[k]
    pygame.draw.circle(screen, c, (x + 18, y + int(size * 0.68)), 18)
    ui.text(screen, k, (x + 18, y + int(size * 0.68) - 16), 24, (255, 255, 255), center=True, shadow=False)
    t = ui._lab(text, size, (236, 238, 255), False)
    if t.get_width() > w - 50:
        t = pygame.transform.smoothscale(t, (w - 50, t.get_height() * (w - 50) // t.get_width()))
    screen.blit(t, (x + 50, y))


def _dm_desc(ui, screen, arch, sel, r):
    """시연 아래 설명"""
    q = _SK_DESC.get(arch)
    if q is None:
        return
    if sel in ("Q", "E"):
        _dm_line(ui, screen, r.x, r.y + 26, sel, q[0 if sel == "Q" else 1], 34, r.w)
    else:
        _dm_line(ui, screen, r.x, r.y + 4, "Q", q[0], 28, r.w)
        _dm_line(ui, screen, r.x, r.y + 54, "E", q[1], 28, r.w)
    ui.text(screen, "오른쪽에서 기술을 누르면 그 기술만 되풀이해서 보여 줘요", (r.x, r.bottom - 34), 22, (184, 188, 226), bold=False)


def _dm_pause(ui, screen, world, ask):
    """일시정지 화면 아래에 내 캐릭터 기술 설명"""
    if ask:
        return
    try:
        me = world._find_me() or world.human
        q = _SK_DESC.get(me.archetype)
        if q is None:
            return
        n = BRAWLER_SKILL_NAMES.get(me.archetype, {})
        r = pygame.Rect(WIDTH // 2 - 760, 940, 1520, 116)
        ui.panel(screen, r)
        for i, k in enumerate("QE"):
            _dm_line(ui, screen, r.x + 24, r.y + 10 + i * 50, k, "%s: %s" % (n.get(k, k).split(" (")[0], q[i]), 28, r.w - 48)
    except Exception:
        pass
