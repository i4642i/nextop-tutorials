# 튜토리얼 2. 매일 아침 받는 "내일 주가 전망" 메일

> **투자 권유가 아닙니다 · 뉴스로 만든 전망입니다**

삼성전자, SK하이닉스, NVIDIA, SpaceX의 최신 기사를 모으고, 회사마다 내일 방향(오름, 보합, 내림)과 이유를 쓰고 이유마다 근거가 된 기사 문단을 붙인 뒤, 한 통의 메일로 보내 줍니다. 일하는 직원은 둘(수집, 분석)이고 메일은 프로그램이 만듭니다.

## 완성하면 이렇게 됩니다

한결(수집 담당)이 회사마다 뉴스를 한 번씩 검색해 진짜 기사만 골라 파일 서버(`news`)에 올립니다(태그는 회사 이름, 이미 저장된 기사 주소는 다시 올리지 않습니다). 회사마다 어떤 기사가 저장돼 있는지와 상태(ok, thin, none)는 **프로그램이** 그 태그를 보고 씁니다(`workers/collector/fill.py`). 앞선 실행에서 저장된 기사도 함께 세고, 한결은 주소를 옮겨 적지 않습니다. 다온(분석 담당)은 회사 하나씩 따로 대화하며(그 대화의 입력에는 계획 말고는 그 회사의 기사 카드와 수집 상태가 든 훑기 결과 한 줄만 나옵니다) 방향과 이유를 쓰고, 이유마다 근거가 된 기사 문단의 주소(예: `fs://news/003#1.2`)를 붙입니다. 메일에 실리는 문단의 원문은 **모델이 아니라 프로그램이** 기사에서 그대로 옮깁니다(모델이 옮겨 쓰다 글자를 바꿀 일이 없습니다). 그 주소가 다온이 읽을 수 있는 기사의 본문 문단인지는 프로그램이 검사하고, 아니면 다온에게 돌려보냅니다. 두 이유가 같은 문단을 근거로 써도 되고, 그때 메일은 문단을 한 번만 싣고 "이유 1의 근거 문단과 같습니다"라고 적습니다. 메일은 프로그램이 기사 파일에서 제목, 날짜, 주소를 읽어 만듭니다(모델이 쓴 주소를 믿지 않습니다).

SpaceX는 2026년 6월 나스닥에 상장했습니다(SPCX). 상장하지 않은 회사를 넣으면 메일이 "주가가 없다"고 밝히고, 방향을 "뉴스 분위기"(호재 중심, 섞임·잠잠, 악재 중심)로만 씁니다.

**실제 실행 예 (모델: OpenAI API의 gpt-5.4-mini, nextop 0.5.0)** 아래는 2026년 12월 7일(월)에 실제 Tavily 검색과 실제 모델로, 빈 기사 저장소에서 만든 메일이에요. 기사와 모델에 따라 매번 달라져요. 월요일에 돌려서 다음 거래일은 화요일(12월 8일)이에요.

제목: `[주가 전망·시험] 2026-12-08(화) 삼성전자 보합 · SK하이닉스 보합 · NVIDIA 하락 · SpaceX 상승` (앞의 `[주가 전망·시험]`은 시험 모드(`MAIL_TEST_MODE=1`)일 때만 붙습니다. 메일은 글자판과 HTML 두 가지로 가고, 같은 내용이 `outlooks/2026-12-08.txt`와 `.html`로도 남습니다.)

```
※ 투자 권유가 아닙니다 · 뉴스로 만든 전망입니다

2026-12-08 (화) 주가 전망 (뉴스 수집일 2026-12-07 (월))

▶ 삼성전자: 보합
▶ SK하이닉스: 보합
▼ NVIDIA: 하락
▲ SpaceX: 상승

## 삼성전자 (005930 (KOSPI)) · 보합
뉴스 흐름: 반도체 임원 포상과 메모리 사업 재편 소식이 중심이다.
1. 기사에서는 산업훈장 수상과 고부가 메모리 중심의 포트폴리오 재편을 언급하지만, 이미 알려진 성과 성격이 강해 다음 거래일의 방향을 강하게 한쪽으로 기울일 근거는 약하다.
   기사: Samsung, SK hynix Executives Receive Korea's Highest Industrial Honor - www.thelec.net (2026-12-05)
   https://www.thelec.net/news/articleView.html?idxno=16199
   근거 문단: "Samsung, SK hynix Executives Receive Korea's Highest Industrial Honor. Samsung Electronics Executive Vice President Kim Jae-jun and SK hynix Executive Vice President Kang Jin-soo r ..."
2. 메모리와 모바일 책임자 교체 소식이 있으나 본문에 구체적인 사업 성과나 즉각적인 실적 변화가 없어 주가를 뚜렷하게 밀 재료로 보긴 어렵다.
   기사: Samsung leadership shake-up names new memory and mobile chiefs - Bundle (2026-12-05)
   https://www.bundle.app/tr/bilim/samsung-leadership-shakeup-names-new-memory-and-mobile-chiefs-c47e9f2c-3f1a-5ed4-b5dd-36272acae626
   근거 문단: "Daha akıllı, kolay ve hızlı bir deneyim mi arıyorsun? Kandilli Rasathanesi Afet Hazırlık Binası no:104/12 İç kapı no: 22 Üsküdar İstanbul. # Samsung leadership shake-up names new m ..."

## SK하이닉스 (000660 (KOSPI)) · 보합
뉴스 흐름: 중국의 HBM 생산 시작과 메모리 경쟁 심화가 중심이다.
1. 중국 CXMT의 HBM 생산 시작으로 경쟁이 거세졌지만, 기사에는 SK하이닉스의 생산 효율이 더 높다고만 나와 있어 내일 방향을 한쪽으로 단정하기 어렵습니다.
   기사: CXMT begins HBM production as China tests US chip export limits - Cryptonews.net (2026-12-07)
   https://cryptonews.net/news/mining/33859512
   근거 문단: "Research findings describe the output as limited production of HBM3E, with yield rates reported at 20-30%. SK hynix’s production efficiency is reported at 70%. CXMT, China’s larges ..."
2. 미국의 HBM 대중 수출 금지와 추가 장비 제한 가능성은 업황 불확실성을 키우는 재료지만, 기사만으로는 당장 매도나 매수로 이어질 만큼의 직접 영향은 확인되지 않습니다.
   기사: CXMT begins HBM production as China tests US chip export limits - Cryptonews.net (2026-12-07)
   https://cryptonews.net/news/mining/33859512
   근거 문단: "# CXMT begins HBM production as China tests US chip export limits. For four years, memory looked like the most secure front in Washington’s chip war with Beijing. ChangXin Memory T ..."

## NVIDIA (NVDA (NASDAQ)) · 하락
뉴스 흐름: AI 투자 열기 둔화와 중국 반출 의혹, 공시 지연 우려가 중심이다.
1. OpenAI의 매출 목표 미달 보도가 AI 투자 심리를 식히면서 NVIDIA를 포함한 AI 칩 종목이 함께 밀렸다.
   기사: Nvidia stock drops amid renewed AI trade jitters - Yahoo Finance (2026-12-04)
   https://finance.yahoo.com/technology/article/nvidia-stock-drops-amid-renewed-ai-trade-jitters-145428155.html
   근거 문단: "2. Best 0% APR Cards. Nvidia (NVDA) stock fell more than 7% in early trading Friday, following the rest of the AI trade lower on news that OpenAI missed revenue targets for the fou ..."
2. 젠슨 황의 중국 반출 관련 증언 뒤 투자자들이 반응했고, 회사의 분기 보고서 지연 보도도 매도 압력을 키웠다.
   기사: NVIDIA shares fall almost 9% after Huang says chips were likely smuggled into China - Yahoo Finance (2026-12-04)
   https://finance.yahoo.com/markets/stocks/articles/nvidia-shares-fall-almost-9-155100618.html
   근거 문단: "2. Best 0% APR Cards. Jensen Huang, chief executive of Nvidia Corp (NASDAQ:NVDA, XETRA:NVD), told US senators on Thursday that he believed computers containing the company's AI chi ..."
3. AI 수요 지속성에 대한 의문이 커지며 관련 종목 전반이 약세를 보였고 NVIDIA 주가 하락이 이어졌다.
   기사: OpenAI revenue worries rattle AI trade, chip and neocloud stocks tumble - Yahoo Finance (2026-12-04)
   https://finance.yahoo.com/markets/article/openai-revenue-worries-rattles-ai-trade-chips-and-neocloud-stocks-tumble-132809991.html
   근거 문단: "The AI trade came under pressure on Friday after the Wall Street Journal reported that OpenAI (OPAI.PVT) is falling short of its internal fourth quarter revenue targets, raising qu ..."

## SpaceX (SPCX (NASDAQ)) · 상승
뉴스 흐름: 스타링크 장비 생산 거점 확대와 우주 데이터센터 구상이 중심이다.
1. SpaceX가 우주 데이터센터 인프라를 보내기 시작할 수 있다는 소식은 새로운 성장 기대를 키워 사업 확장 기대에 힘을 싣는다.
   기사: SpaceX shares to nearly double as it starts sending data centers to space, says Bernstein - CNBC (2026-12-04)
   https://www.cnbc.com/2026/12/04/spacex-shares-to-double-on-space-data-center-plans-says-bernstein.html
   근거 문단: "SpaceX is poised to begin sending critical data center infrastructure to space, which may help its shares nearly double, according to Bernstein. The investment firm has an outperfo ..."
2. 베트남에서 Starlink 장비 생산을 글로벌 허브로 키우려는 계획은 제조와 공급망 확대 기대를 높인다.
   기사: SpaceX Taps Vietnam As Global Manufacturing Hub for Starlink Equipment - PCMag (2026-12-04)
   https://www.pcmag.com/news/spacex-taps-vietnam-as-global-manufacturing-hub-for-starlink-equipment
   근거 문단: "# SpaceX Taps Vietnam As Global Manufacturing Hub for Starlink Equipment. SpaceX already has a major factory in Texas pumping out satellite internet dishes, but this manufacturing ..."
3. 베트남 당국이 SpaceX의 투자와 생산 확대 계획을 환영한 점은 현지 사업 확장에 우호적인 분위기로 읽힌다.
   기사: SpaceX aims to make Vietnam a global hub for Starlink equipment production - VnExpress International (2026-12-05)
   https://e.vnexpress.net/news/tech/vietnam-innovation/spacex-aims-to-make-vietnam-a-global-hub-for-starlink-equipment-production-5152671.html
   근거 문단: "Tech news   Enterprises   Personalities   Vietnam innovation   Challenge hub. Tech Tech news Enterprises Personalities Vietnam innovation Challenge hub. # SpaceX aims to make Vietn ..."

※ 투자 권유가 아닙니다 · 뉴스로 만든 전망입니다. 근거 문단은 직원이 고른 기사 문단을 프로그램이 원문 그대로 옮긴 것입니다.
```

(여기서는 근거 문단을 180자쯤에서 잘랐어요. 메일에는 문단 전체가 실리고, 프로그램이 기사에서 옮겨요.)

이 메일에서 확인한 것: 근거 문단은 모두 저장된 기사의 원문이고(프로그램이 주소로 옮김), 주소, 제목, 날짜도 기사 파일에서 왔어요. 흐름 문장과 이유 문장은 모두 한국어이고 한자, 일본 글자가 섞이지 않았어요. 사람이 보기에 아쉬운 점: 삼성전자의 두 번째 이유는 Bundle(터키어 뉴스 모음 사이트) 페이지의 메뉴 글이 든 문단을 근거로 썼어요. 그 문단은 이유를 보여 주지 않아요(이유와 근거의 뜻이 맞는지는 모델이 판단하고, 프로그램은 판단하지 않아요). SpaceX의 세 번째 근거 문단도 사이트 메뉴 글로 시작해요(검색이 준 본문에 들어 있음). SK하이닉스의 두 이유는 같은 기사(CXMT의 HBM 생산)의 다른 문단을 썼어요. SK하이닉스의 두 이유만 '-습니다'로 끝나 다른 문장('-다')과 말투가 달라요.

기사는 문단 쪼개기 부품(`parts/splitter/paragraphs.py`, nextop의 예시 부품)이 문단으로 나눠요. 검색(Tavily)이 준 본문에는 빈 줄이 없는 경우가 많아서, 800자가 넘는 덩어리는 문장 끝에서 400자쯤마다 나눠요(문장은 자르지 않아요). 200자가 넘는 "#" 줄은 제목이 아니라 글로 봐요. 그래서 근거 문단은 기사 한 덩어리가 아니라 몇 문장짜리 문단이에요. 문단 안에는 빈 줄이 없어요. 분석가 검사가 빈 줄이 든 근거를 기사나 섹션 전체로 보고 돌려보내기 때문이에요. 그래서 빈 줄 사이의 짧은 덩어리(시세 페이지의 숫자 하나, "24.46%" 같은 것)도 그대로 한 문단이에요.

**다온이 도구로 하는 일** (실행 기록 `tools.jsonl`에서): 다온의 모델 호출 13번에서 `get` 20번, `query` 7번을 불렀어요. 기사에 `get`을 하면 그 기사의 문단이 주소와 글을 함께 와요(`fs://news/001#1.2`, ...). 이 실행에서는 돌려보내진 저장이 없었어요. 다른 실행에서는 모델이 회사 대화에서 네 회사 몫을 한꺼번에 저장하려 하면 프로그램이 받지 않았어요(`이 대화는 SK하이닉스만 다룹니다. 그 몫만 저장하세요. ...`). 그래서 어느 대화도 다른 대화의 몫을 덮어쓰지 않아요. 최종 결과는 4개 항목이에요(삼성전자 이유 2개, SK하이닉스 2개, NVIDIA 3개, SpaceX 3개).

**한결이 도구로 하는 일.** 한결의 모델은 뉴스 파일 서버에서 `upload`만 받습니다(`file_servers/news/file_server.json`의 접근 표(access), 아래 "어떻게 동작하나" 참고). 한결은 검색하고, 고른 기사를 회사 이름 태그와 함께 올리고, 수집 결과(coverage)에 회사마다 한 문장(note)을 써요. 회사마다 기사 주소(articles)와 상태(status)는 자동 칸(auto field, `workers/collector/worker.json`의 `"auto": "fill"`)이에요. 한결의 모델에는 보이지 않고, 저장할 때마다 `workers/collector/fill.py`가 태그가 그 회사 이름인 저장된 기사(이번에 올린 것과 앞선 실행에서 저장된 것)를 적고, 개수로 상태를 정해요(2건 이상 ok, 1건 thin, 0건 none). 이번 실행에서 올렸는데 태그에 계획의 회사 이름이 없는 기사는 프로그램이 셀 수 없으니 한결에게 돌려보내요(같은 파일을 같은 제목으로 다시 올리면 태그가 더해져요). 한결이 골랐지만 올리지 않은 기사는 저장되지 않았으니 세지지 않아요.

**프로그램이 근거 문단을 검사하는 모습.** 이유가 문단이 아니라 기사 전체를 근거로 쓰면 검사가 이런 문장을 돌려보냅니다.

```
삼성전자: source "fs://news/001": 기사 전체의 주소입니다. 그 기사의 문단 하나를 쓰세요(query나 get 결과에 있는 fs://news/003#1.2 같은 주소)
```

상태에 맞지 않는 이유 개수와 이유 문장에 섞인 한자도 돌려보내요. 검사 규칙과 돌려보내는 문장은 직원이 읽는 글이라 한국어로 썼어요.

**걸린 시간과 비용** (OpenAI API의 gpt-5.4-mini와 Tavily, 2026-12-07, nextop 0.5.0, 빈 기사 저장소. 모델과 인터넷에 따라 크게 달라져요.)

| 일 | 결과 |
|---|---|
| 한결: 검색 4번 + 기사 고르기 + 11건 올리기 (모델 호출 3번) | 11,741 토큰 |
| 다온: 훑기 + 회사마다 전망 (모델 호출 13번, 한 회사 대화에서 가장 많이 3번, 한도 14번) | 58,509 토큰 |
| 전체 실행 (모델 호출 16번) | 37.2초, 70,250 토큰 |

## 만드는 데 걸리는 시간과 준비물

약 1시간. 이미 만들어진 프로젝트를 읽고 설정을 채워 돌려 보는 튜토리얼입니다.

- Python 3.11~3.13과 nextop 0.5.0: 아래 0단계의 `setup.bat`이 모두 설치합니다(직접 하려면 `pip install -r requirements.txt`). 이 튜토리얼은 nextop 0.5.0의 파일 서버(유형 폴더, 공통 도구, 문단 주소)로 쓰였습니다. `requirements.txt`가 nextop 0.5.0을 고정하고 `project.json`의 `"nextop": ">=0.5,<0.6"`가 이 프로젝트에 필요한 버전을 알립니다(다른 버전이면 `nextop check`가 어떻게 고치는지 알려 줍니다). 이미 다른 nextop이 깔려 있으면 `setup.bat`이 0.5.0으로 맞추고, 끝에 깔린 버전을 보여 줍니다.
- OpenAI API 키 (기본값입니다. 다른 OpenAI 호환 API도 됩니다. 아래 설정 참고)
- 웹 검색 키: [Tavily](https://tavily.com)에서 받은 `TAVILY_API_KEY` (한 번 실행에 검색 4번)
- 메일 보내는 계정의 SMTP 정보 (선택. 비워 두면 메일이 `outbox/`에 `.eml` 파일로 저장됩니다)

OpenAI API 키와 Tavily 검색 키를 `.env`에 채우면 돌아갑니다. 키가 없으면 프로그램이 돌지 않는 것이 정상입니다.

## 이 튜토리얼로 배우는 nextop 기능

- 일하는 직원 둘(한결, 다온)과 프로그램 블록(`plan`, `mail_outlook`)이 섞인 흐름 만들기
- 도구(tool)로 바깥에서 가져오기: 웹 검색은 파일 서버가 아니라 프로젝트 도구(`news_search`)가 하고, 직원은 고른 기사만 올립니다
- 파일 서버를 유형 폴더로 정의하기: `file_servers/news/file_server.json`(이름, 설명, 수명, 접근 표, 공유 선)과 `types/articles/type.json`(md 기사, 문단 쪼개기, 첫 문장 요약)
- 문단 쪼개기 부품(`parts/splitter/paragraphs.py`, nextop 예시 부품을 복사한 것): 기사를 문단으로 나눠 문단마다 주소(`fs://news/003#1.2`)를 줍니다
- 공통 파일 서버 도구 `upload`, `query`, `get`: 도구 이름에 파일 서버 이름이 없고, 주소가 무엇을 다룰지 고릅니다
- 오래 남는 파일 서버(`lifetime: project`)와 태그, 만료(`expire_after`): 기사는 7일 동안 남고, 올릴 때 회사 이름을 태그로 붙입니다
- 단계(steps)와 `for_each`: 다온은 먼저 회사별 뉴스를 훑고(scan), 그다음 회사마다 따로 대화합니다(judge). 한 대화의 입력에는 그 회사의 기사 카드와 훑기 결과 한 줄만 나옵니다. 모든 회사의 기사 주소가 든 수집 결과(`coverage`)는 받지 않습니다(다만 읽기 도구는 다온이 읽을 수 있는 모든 기사에 닿습니다)
- 접근 표(`file_server.json`의 `access`): 누가 뉴스 파일 서버를 읽고 쓰는지, 직원의 모델이 어떤 도구를 받는지(`model`)를 정합니다. 한결의 모델은 `upload`만 받고, 한결의 검색 도구는 저장된 기사 주소를 여전히 읽습니다. 다온(`get`, `list`, `query`, `grep`)과 메일 함수는 읽기만 합니다
- 자동 칸(auto field, `"auto": "fill"`)과 `fill.py`: 회사마다 저장된 기사와 상태(다온의 훑기 결과에 옮기는 상태도)처럼 프로그램이 아는 값은 프로그램이 쓰고, 모델은 판단이 필요한 것만 씁니다
- 문단 단위 근거: 다온은 문단 주소만 고르고, 문단의 원문은 프로그램이 메일에 옮깁니다. 주소가 본문 문단인지 모델 없이 확인합니다 (`checks.py`)
- 파일을 받는 함수(`FILES_IN`): 메일 함수가 읽을 수 있는 기사와 그 문단 나무(`parts`)를 데이터로 받아 제목, 주소, 근거 문단을 읽습니다
- 같은 주소의 기사를 두 번 저장하지 않기(중복 제거)

## 단계별 따라 하기

PowerShell에서 이 폴더(`ko/tutorial_02_stock_news`)로 이동해 시작합니다.

### 0. 설치: setup.bat 실행

이 폴더의 `setup.bat`을 두 번 클릭하거나, PowerShell에서 `.\setup.bat`을 실행합니다. 처음 한 번 필요한 것을 모두 자동으로 설치합니다.

- Python 3.11~3.13을 찾습니다. 없으면 winget으로 Python 3.12를 설치합니다(설치 뒤 터미널을 새로 열고 `setup.bat`을 다시 실행)
- 이 폴더에 가상 환경 `.venv`를 만들고 `requirements.txt`(nextop 등)를 설치합니다. `setup.bat C:\받은폴더\nextop-0.5.0...whl`처럼 휠 파일 경로를 주면(또는 환경 변수 `NEXTOP_WHEEL`) nextop만 그 파일로 설치합니다. 휠 파일은 파이썬 버전에 맞아야 합니다(`cp311`이면 Python 3.11)
- `.env`가 없으면 `.env.example`을 복사해 만들고, 채워야 할 이름만 보여 줍니다. 키 값은 직접 `.env`에 적습니다
- 마지막에 `Setup OK`와 깔린 nextop 버전이 나옵니다

여러 번 실행해도 됩니다(이미 있는 `.venv`와 `.env`는 그대로 둡니다). 아래 명령은 가상 환경을 켠 뒤 실행합니다.

```powershell
.venv\Scripts\activate
```

직접 설치하려면:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 1. 폴더 구조 보기

```
project.json          프로젝트 설정 (LLM 연결)
stocks.json           회사 네 곳(이름, 종목 코드, 상장 여부, 검색어)과 검색 설정
workers/collector     한결: 뉴스 검색, 기사 고르기, 올리기 (fill.py: 회사마다 저장된 기사와 상태)
workers/analyst       다온: 회사별 방향과 이유 (근거 문단 검사 포함, fill.py: 훑기 결과에 회사마다 상태)
tools/news_search.py  웹 검색 도구 (Tavily). 새 기사만 파일로 저장해서 알려 줌
functions/plan.py     시작 블록: 내일이 며칠인지(주말이면 월요일)와 회사 목록
functions/mail_outlook.py   끝 블록: 메일(글자판 + HTML)을 만들어 보냄
functions/_news.py    설정, 검색, 메일 보내기 (도우미)
file_servers/news     기사 저장소 (7일 보관): file_server.json (누가 무엇을 하는지) + types/articles/type.json
parts/splitter/paragraphs.py   문단 쪼개기 부품 (기사를 제목 아래 문단으로 나눔)
flows/daily_outlook.json    plan -> 한결 -> 다온 -> 메일
```

### 2. 설정 채우기

```powershell
copy .env.example .env
```

(메모장으로 `.env`를 새로 만들 때는 "UTF-8"(BOM 없음)로 저장하세요.) 열어서 아래를 채웁니다. 자세한 내용은 "설정 채우기" 절을 보세요.

### 3. 흐름 검사

```powershell
nextop check
```

`OK: stock news outlook (workers 2, tools 1, flows 1, file servers 1)`이 나옵니다.

### 4. 실행

키가 없으면 첫 모델 호출에서 `API key missing: set LLM_API_KEY in the environment or .env` 메시지와 함께 멈춥니다.

```powershell
nextop run --flow daily_outlook
```

1~2분 뒤 `run <번호>: done`이 나옵니다. 처음에는 `MAIL_TEST_MODE=1`이라 메일이 `OFFICE_EMAIL` 한 곳으로만 갑니다.

### 5. 결과 확인

- `OFFICE_EMAIL`의 메일함: 위 예시 같은 메일(제목은 `[주가 전망·시험]`으로 시작)
- `outlooks/<날짜>.txt`와 `.html`: 같은 내용. 파일 이름은 전망하는 날짜라서, 같은 날짜로 다시 실행하면 덮어씁니다(메일은 실행마다 메일함이나 `outbox/`에 남습니다)
- `file_servers/news/store/`: 저장된 기사(`items/`는 기록과 문단 나무, `files/`는 기사 본문). 올릴 때 회사 이름이 태그로 붙었습니다
- `runs/<실행 번호>/`: 흐름의 기록. 블록마다 `inputs.md`(모델이 받은 것), `calls.jsonl`(모델 호출), `tools.jsonl`(도구 호출과 검사가 돌려보낸 문장)이 있습니다. 검사가 돌려보낸 것은 `tools.jsonl`의 `save_output` 줄에 `refused_by: program`으로 남습니다

한 번 더 실행해 보세요. 이미 저장된 기사 주소는 도구가 알아서 빼고(`skipped_known`), 새 기사만 올라갑니다. 이제 한결의 입력에는 저장된 기사의 카드(제목, 주소, 태그)가 나옵니다. 한결은 그 기사를 다시 올리지 않고(한결의 모델은 `upload`만 받아서 저장된 기사를 열 수 없습니다), 프로그램이 태그를 보고 그 기사를 회사의 기사로 셉니다. 검색은 한 번 실행에 4번(회사마다 1번) 나갑니다. 2026년 12월 7일의 두 번째 실행(기사 6건 저장)에서는 도구가 저장된 기사 5건을 뺐고(`skipped_known` 삼성전자 2, SK하이닉스 1, NVIDIA 2), 한결이 새 기사 5건을 올렸고, 저장된 기사가 모두 그 회사의 기사로 세졌고(삼성전자 3, SK하이닉스 1, NVIDIA 5, SpaceX 2), 같은 기사가 두 번 저장되지 않았어요.

### 6. 직접 바꿔 보기

- `stocks.json`의 회사를 바꾸거나 더하면(이름, 종목 코드, 상장 여부, 검색어) 한결과 다온이 그 회사를 다룹니다. 도구와 직원 설정은 그대로입니다
- 다온의 `mission.md`에서 판단 기준(오름과 보합을 가르는 기준)을 고쳐 보세요

## 어떻게 동작하나

```
plan (프로그램)  오늘 날짜, 내일(주말이면 월요일), 회사 목록
   |
   +--> 한결 (collector)  <-- 도구: news_search (Tavily, 회사마다 1번, 새 기사만 파일로 저장)
   |        진짜 기사만 골라 news 파일 서버에 올림 (태그: 회사 이름)
   |        fill.py (프로그램): 회사마다 태그로 찾은 저장된 기사, 그 개수로 ok / thin / none
   |        v   coverage: 회사마다 한 문장(한결) + 기사 주소 + 상태(프로그램)
   +--> 다온 (analyst)    <-- 한결이 올린 기사(news)의 카드, 도구 query와 get으로 문단을 읽음
   |        1단계 scan: 회사별 뉴스 큰 줄기 (fill.py가 coverage에서 회사마다 상태를 옮김)
   |        2단계 judge (for_each): 회사 하나씩 따로 대화, 입력에는 계획 말고는 그 회사만 나옴 (기사 카드, 훑기 결과 한 줄. coverage는 받지 않음)
   |             방향 + 이유(근거 문단의 주소)
   |             checks.py: 주소가 읽을 수 있는 기사의 본문 문단인가, 이유 개수, 한자
   |        v   outlook
   +--> mail_outlook (프로그램)  기사에서 제목, 날짜, 주소, 근거 문단을 읽어 메일 작성 --> 보냄
```

- 한결은 회사 이름만 도구에 넘깁니다. 검색어는 `stocks.json`에 있고, 한결은 결과를 읽고 고르기만 합니다.
- 기사 파일은 도구가 씁니다(제목, 날짜, 주소, 본문). 한결은 파일을 고치지 않고 그대로 올립니다. 120자가 넘는 제목은 무엇이든(긴 기사 제목도, 본문 전체를 제목으로 주는 페이지도) 낱말 끝에서 잘라 "..."을 붙이고, 제목이 없으면 페이지 주소를 제목으로 씁니다.
- 본문이 200자보다 짧은 페이지는 도구가 뺍니다("Access Denied" 같은 차단·오류 페이지. 근거로 쓸 문단이 없습니다).
- 이미 저장된 주소는 도구가 걸러 냅니다. 도구는 저장소 폴더를 열지 않고 파일 서버 보기(`ctx["file_servers"]["news"].sources()`)로 파일 서버에 물어봅니다. 같은 기사의 주소가 추적용 매개변수(`utm_...`, `fbclid`, `gclid`), `#...` 부분, 끝의 `/`만 다르면 한 주소로 봅니다. 그 밖의 매개변수는 사이트에 따라 다른 페이지를 가리키므로 그대로 두어서, 같은 기사가 다른 매개변수(예: `?eafs_enabled=false`)가 붙은 주소로 오면 한 번 더 저장됩니다.
- 누가 무엇을 하는지는 `file_servers/news/file_server.json`의 접근 표(access)가 정합니다. 한결은 모두 읽고 쓸 수 있지만 `"model": ["upload"]`라서 한결의 모델은 `upload`만 받고, 한결의 도구(손)는 한결의 읽기 권한으로 저장된 주소를 읽습니다. 다온과 `mail_outlook`은 모두 읽습니다. `model` 목록이 없으면 한결의 모델도 `get`을 받고, 두 번째 실행에서 저장된 기사를 열어 자기가 다시 친 사본을 올린 일이 있었어요(영어판, 2026-12-07). 공유 선 `collector -> analyst, mail_outlook`은 흐름의 순서를 위해 남겼고, 접근 표가 있으면 권리를 주지 않습니다.
- 회사마다 저장된 기사 주소와 상태는 프로그램이 수집 결과에 씁니다(`workers/collector/fill.py`, 자동 칸). 태그가 그 회사 이름인 기사를 이번 실행과 앞선 실행에서 모두 찾습니다. 저장소의 사실이라 모델이 옮겨 적거나 고르지 않습니다. 한결이 붙인 태그가 유일한 참조이므로, 이번 실행에서 올린 기사의 태그에 계획의 회사 이름이 없으면 돌려보냅니다.
- 기사는 올릴 때 문단으로 나뉘어 저장됩니다(`types/articles/type.json`의 `"splitter": "paragraphs"`). 기사 `fs://news/003`의 제목 아래 첫 문단이 `#1.1`(날짜와 주소 줄), 그다음 본문 문단이 `#1.2`, `#1.3` …입니다. 다온은 `query`에 기사 주소와 질문을 넣어 문단을 주소와 함께 받거나, `get`으로 기사와 문단을 엽니다.
- 다온은 이유마다 근거 문단의 주소만 씁니다. 문단의 글은 프로그램이 메일에 옮기므로, 모델이 글자를 바꿔 옮길 일이 없습니다. 주소가 본문 문단이 아니면(기사 전체, 제목만 있는 부분, 날짜·주소 줄) 프로그램이 돌려보냅니다. 한 회사의 두 이유가 같은 문단을 써도 됩니다(문단이 이유를 보여 주는지는 모델의 판단이고, 이를 막는 규칙이 있을 때 모델이 이유를 보여 주지 않는 문단을 고른 일이 있었습니다). 그때 메일은 문단을 다시 싣지 않고 앞선 이유를 가리킵니다. 모델이 판단하는 검사는 쓰지 않았습니다.
- 메일의 기사 제목, 날짜, 주소, 근거 문단은 기사에서 프로그램이 읽습니다. 모델이 타자로 옮긴 주소나 문장은 쓰지 않습니다.
- 한 번의 실행에서 모델의 입력에 나오는 것은 회사 하나씩이라(`for_each`) 입력이 작습니다. nextop은 기사 카드 목록(태그로)과 훑기 결과(회사로)를 좁히지만, 선으로 받는 입력은 좁히지 않습니다. 그래서 judge 단계는 `coverage`를 받지 않고(`workers/analyst/worker.json`의 `"inputs": ["brief"]`), 이유 개수에 필요한 상태는 `workers/analyst/fill.py`가 훑기 결과의 회사마다 옮겨 둡니다. 다온의 읽기 도구는 다른 회사의 기사에도 닿습니다(대화마다 읽기 범위를 정하는 기능은 다음 nextop 버전에 들어옵니다).

## 설정 채우기

### LLM (`project.json`, `workers/*/worker.json`, `.env`)

기본값은 OpenAI API입니다. `.env`의 `LLM_BASE_URL`은 `https://api.openai.com/v1`(`project.json`이 `"base_url": "{env:LLM_BASE_URL}"`로 읽습니다), 각 `workers/*/worker.json`의 `"model"`은 `gpt-5.4-mini`입니다. `.env`의 `LLM_API_KEY=` 뒤에 OpenAI API 키를 넣으세요. 다른 OpenAI 호환 API도 됩니다. `.env`의 `LLM_BASE_URL`과 모델 이름을 바꾸세요.

그다음 `nextop check`가 `OK`를 말하면 끝입니다.

### 웹 검색 (Tavily)

`.env`의 `TAVILY_API_KEY=` 뒤에 키를 넣습니다. 한 번 실행에 검색 4번이 나가니, 키의 남은 한도를 가끔 확인하세요. 검색 설정(최근 며칠, 회사당 결과 수, 뺄 사이트)은 `stocks.json`의 `search`에 있습니다.

### 메일 (SMTP)

기본값으로 `SMTP_HOST`가 비어 있으면 메일은 보내지 않고 `outbox/mail_<시각>.eml` 파일(첨부 포함)로 저장됩니다. 메일 프로그램으로 열어 볼 수 있고, 메일 단계는 성공으로 끝나며 저장한 파일 경로가 나옵니다. 실제로 보내려면 `.env`의 `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`를 채웁니다 (`MAIL_MODE=outbox`는 항상 저장, `MAIL_MODE=smtp`는 항상 전송으로 고정합니다). 포트 587은 STARTTLS, 465는 SSL입니다(그 밖의 포트는 암호화 없이 보내므로 내 컴퓨터의 시험 서버에만 쓰세요).

- `MAIL_TEST_MODE=1`(기본): 메일이 `OFFICE_EMAIL` 한 곳으로만 가고 제목이 `[주가 전망·시험]`으로 시작합니다. 처음에는 이대로 두세요.
- 실제 운영: `MAIL_TEST_MODE=0`으로 바꾸고 `MAIL_TO=a@example.com,b@example.com`(쉼표로 여러 명)을 채웁니다. 제목은 `[주가 전망]`으로 시작합니다.

비밀번호와 키는 `.env`에만 쓰고, `.env`는 올리거나 공유하지 마세요(`.gitignore`에 들어 있습니다).

### 회사 (`stocks.json`)

- `listed`: `false`이면 메일이 "비상장 회사라 주가가 없습니다"라고 말하고 방향을 "호재 중심 / 섞임·잠잠 / 악재 중심"으로 씁니다. SpaceX는 2026년 6월 상장해 `listed: true`, `SPCX (NASDAQ)`입니다. 상장하지 않은 회사(예: 다른 비상장 기업)를 넣을 때 `listed: false`를 씁니다.
- `search.exclude_domains`: 뉴스가 아닌 사이트(소셜 미디어 등)는 검색에서 빼고, 검색 도구도 한 번 더 걸러요. Threads는 `threads.net`에서 `threads.com`으로 옮겨서 둘 다 넣었어요. `tavily.com`은 검색이 가끔 돌려주는 회사 소개 페이지(기사가 아님)를 빼려고 넣었어요.
- 내일 날짜는 주말만 건너뜁니다. 공휴일은 모릅니다.

## 다음에 해 볼 것

- 매일 같은 시각에 받기: Windows 작업 스케줄러에 `nextop run --flow daily_outlook`을 매일 장 마감 뒤 시각으로 등록
- 회사를 더 넣기(`stocks.json`): 같은 흐름이 그대로 돌아갑니다
- 어제 전망과 오늘 결과 맞춰 보기: 어제의 전망(`outlooks/`)과 오늘의 실제 등락을 비교하는 별도 흐름
- 기사 본문 전체 읽기: 검색 도구에 본문 가져오기를 더하면 근거로 쓸 문단이 늘어납니다(이용 약관 확인)
- 받는 사람마다 관심 회사만 보내기: 메일 함수가 `MAIL_TO`별로 나누어 보내기
