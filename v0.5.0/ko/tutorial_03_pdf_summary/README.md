# 튜토리얼 3. PDF를 올리면 A4 한 장으로 요약해서 메일로 보내 줍니다

PDF 한 개를 올리면 프로그램이 글, 표, 그림으로 나누어 세고, 직원 한 명(하늘)이 내용을 A4 한 장으로 요약하고, 요약 PDF를 첨부해 메일로 보내 줍니다. 요약 쪽에는 **문서의 표와 그림이 그대로 들어갑니다.** 모델이 어느 표와 그림이 중요한지 **고르기만** 하고, 표의 칸과 그림은 프로그램이 파일 서버가 읽어 둔 값으로 그립니다(모델이 다시 쓰지 않습니다). 요약의 모든 요점은 근거가 된 **문단의 주소**와 인용을 붙입니다. 인용은 그 문단이 말하는 내용을 담은 문장 하나로, 원문 그대로여도 하늘의 말이어도 됩니다. 주소, 고른 표와 그림, "정말 한 장인지"는 **프로그램이** 검사하고, 인용이 그 문단과 뜻이 같은지는 이 튜토리얼이 `checks.py`에 직접 코딩한 **모델 호출 한 번**으로 검사합니다(아래 "뜻 검사").

예제 PDF는 논문 **"Attention Is All You Need"** 입니다(영어 논문을 한국어로 요약). 논문 파일은 이 튜토리얼에 들어 있지 않고 `python get_paper.py`가 내려받습니다. 인터넷 없이 해 보려면 이 튜토리얼이 만드는 가짜 보고서(`python make_sample_pdf.py`)를 쓰세요.

> 논문: Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Lukasz Kaiser, Illia Polosukhin, **"Attention Is All You Need"**, 2017. arXiv: <https://arxiv.org/abs/1706.03762> (PDF: <https://arxiv.org/pdf/1706.03762>)
>
> 논문 첫 쪽에는 이런 안내가 있습니다. "Provided proper attribution is provided, Google hereby grants permission to reproduce the tables and figures in this paper solely for use in journalistic or scholarly works." 즉 출처를 밝히면 표와 그림을 언론 보도나 학술 저작에 옮겨 쓸 수 있습니다. 이 튜토리얼은 논문 PDF를 올리거나 나눠 주지 않고(`input/*.pdf`는 `.gitignore`에 있습니다), 내려받은 PDF에서 요약한 쪽만 예로 보여 줍니다. 요약한 쪽을 홍보 같은 다른 목적으로 쓰기 전에는 이 허락의 범위(언론·학술용)를 확인하세요.

## 완성하면 이렇게 됩니다

PDF 파일을 흐름에 넘기면 네 단계가 차례로 돕니다.

1. **올리기(intake, 프로그램)**: PDF를 파일 서버(`pdf`)에 올립니다. 파일 서버가 글자층을 읽어 PDF 한 개를 한 건으로 두고, 그 안의 글, 표, 그림을 **문서 순서와 쪽을 지켜** 부분으로 나눕니다. 글 부분은 다시 문단으로 나뉘어 문단마다 주소(`fs://pdf/001#3.1`)가 생깁니다.
2. **분류(classify, 프로그램)**: 부분을 글, 표, 그림으로 세어 분류 결과를 만듭니다. 글 부분마다 그 안의 문단 주소, 표의 칸과 그림 파일 위치도 이 결과에 담깁니다. 모델은 쓰지 않습니다.
3. **요약(하늘, 모델)**: 정해진 틀(제목, 핵심 요점 3~5개, 요약 쪽에 실을 표 0~2개와 그림 0~2개, 결론)로 씁니다. 요점마다 문단 주소와 그 문단이 말하는 내용을 담은 인용을 붙이고, 표와 그림은 **주소로 고릅니다**(표가 크면 보여 줄 행 번호도).
4. **전달(deliver, 프로그램)**: 요약을 A4 PDF로 그립니다. 고른 표는 칸 그대로 표로, 고른 그림은 그림 그대로 넣고 캡션을 붙입니다. 정확히 한 쪽인지 세어 본 뒤, 분류 결과를 본문에 넣어 PDF를 첨부해 메일로 보냅니다.

표는 칸이 많으면 글자를 줄여 그리고, 행이 14개를 넘으면 하늘이 고른 행만 그리면서 "표 일부: 전체 N행 중 M행"이라고 적습니다. 열이 10개를 넘는 표는 그릴 수 없다고 돌려보냅니다. 한 장에 안 들어가면 프로그램이 넘친 양을 알려 주고, 하늘이 표와 그림을 덜 고르거나 문장을 줄여 다시 씁니다. 프로그램이 몰래 자르지 않습니다.

### 실제 실행 예 (논문 Attention Is All You Need)

모델: OpenAI API의 gpt-5.4-mini, 2026-12-07 실행, nextop 0.5.0(새 `.venv`에 `setup.bat`으로 설치). 입력은 `python get_paper.py`로 받은 논문(15쪽). 모델에 따라 매번 문장이 달라집니다.

제목: `[PDF 요약·시험] attention_is_all_you_need.pdf A4 요약 (글 43 · 표 4 · 그림 2)` (앞의 `[PDF 요약·시험]`은 시험 모드(`MAIL_TEST_MODE=1`)일 때만 붙습니다.) 첨부: `요약_attention_is_all_you_need.pdf`. 같은 두 파일이 `summaries/`에도 남습니다.

**메일 본문 = 프로그램이 만든 분류 결과** (파일: [`example_output/attention_is_all_you_need_report.txt`](example_output/attention_is_all_you_need_report.txt). 아래는 긴 줄만 `…`로 줄였고, 글 목록은 앞 8개만 보입니다.)

```
PDF 분류 결과: attention_is_all_you_need.pdf (15쪽)
글 43개 · 표 4개 · 그림 2개

[글] 43개
  1. Provided proper attribution is provided, Google hereby (쪽 1) · 173자
  2. Attention Is All You Need (쪽 1) · 397자
  3. Abstract (쪽 1) · 2214자
  4. 1 Introduction (쪽 2) · 1904자
  5. 2 Background (쪽 2) · 1811자
  6. 3 Model Architecture (쪽 2) · 512자
  7. 3 Model Architecture (쪽 3) · 260자
  8. 3.1 Encoder and Decoder Stacks (쪽 3) · 1316자
  …

[표] 4개
  1. Table 1: Maximum path lengths, per-layer complexity and minimum number of sequential operations for different layer typ… (쪽 6) · 6행 × 4열 · 열: Layer Type | Complexity per Layer | Sequential | Maximum Path Length
  2. Table 2: The Transformer achieves better BLEU scores than previous state-of-the-art models on the English-to-German and … (쪽 8) · 13행 × 5열 · 열: col 1 | BLEU | col 3 | Training Cost (FLOPs) | col 5
  3. Table 3: Variations on the Transformer architecture. Unlisted values are identical to those of the base model. All metr… (쪽 9) · 26행 × 13열 · 열: col 1 | col 2 | …
  4. Table 4: The Transformer generalizes well to English constituency parsing (Results are on Section 23 of WSJ) (쪽 10) · 13행 × 3열 · 열: Parser | Training | WSJ 23 F1

[그림] 2개
  1. Figure 1: The Transformer - model architecture. (쪽 3) · 911×1343 픽셀
  2. Figure 2: (left) Scaled Dot-Product Attention. (right) Multi-Head Attention consists of several attention layers running in parallel. (쪽 4) · 1216×769 픽셀
```

읽는 부품이 이 논문을 이렇게 읽었습니다. 글 부분의 제목은 `1 Introduction`, `3.1 Encoder and Decoder Stacks`처럼 논문의 진짜 절 제목이고, 세로선이 없는 논문의 표 1~4가 캡션과 함께 표 부분이 되었고, 그림 1과 2는 그림 자체의 해상도로 잘린 그림 부분 하나씩이며 캡션이 끝까지 붙습니다. 첫 부분(1쪽의 Google 허락 안내)은 첫 낱말이 제목입니다. 머리 행이 두 줄로 그려진 표는 열 이름을 다 찾지 못합니다. 표 2와 표 3에는 `col 1`, `col 3` 같은 열 이름이 붙고, 표 1은 머리 행의 둘째 줄("Operations")이 따로 한 행이 됩니다. 논문의 그림 3~5는 선으로 그린 그림이라 그림 부분이 아닙니다(여기서 그림은 이미지입니다). 남은 한계는 [`PLATFORM_ISSUES.md`](PLATFORM_ISSUES.md)에 있습니다.

**첨부된 A4 한 장 요약** (그린 그대로: [`example_output/attention_is_all_you_need_summary.pdf`](example_output/attention_is_all_you_need_summary.pdf))

![A4 요약: Attention Is All You Need](example_output/attention_is_all_you_need_summary.png)

하늘은 표 1(전체 6행 중 5행)과 그림 1(트랜스포머 구조)을 골랐습니다. 하늘이 쓴 것은 표 주소 `fs://pdf/001#21`과 행 번호 `[1, 3, 4, 5, 6]`, 그림 주소 `fs://pdf/001#7`뿐이고(제목 행 1은 늘 나옵니다), 표의 칸은 파싱된 표와 같습니다. 하늘이 고른 행에서 빠진 2행이 바로 머리 행 둘째 줄("Operations")이 따로 읽힌 행이라, 요약 쪽의 표에는 그 빈 행이 없습니다. 요점 3개는 문단 하나씩(`fs://pdf/001#3.1`, `#4.4`, `#43.2`)을 근거로 하고, 인용은 그 문단이 하는 말을 한국어로 옮긴 문장입니다. 요약 쪽의 "근거: 쪽 1 · Abstract"는 모델이 아니라 부분 정보에서 프로그램이 적습니다. 요약 쪽을 논문과 맞춰 보았습니다. 인용은 모두 그 문단이 하는 말이고(초록의 어텐션만 쓰는 구조, 서론의 P100 GPU 여덟 개로 열두 시간, 결론의 WMT 2014 두 번역 과제), 표의 칸은 표 1의 것이고, 그림은 그림 1입니다. 한자는 없고, 요약은 정확히 A4 한 쪽입니다.

**프로그램이 검사하는 모습**

이번 실행에서 하늘의 첫 저장은 한 장을 넘어서 돌려보내졌고, 두 번째 저장에서 통과했습니다.

```
The summary does not fit one A4 page: it runs to 2 pages and about 362 characters of text spill past page 1. Make it smaller by at least that much: choose fewer tables or figures, show fewer rows of a table, or shorten the sentences (key points, lines, conclusion).
```

뜻 검사는 다른 인용의 필드를 짚고 이유와 함께 돌려보냅니다(이유는 모델이 씁니다). 같은 날 앞선 실행에서는 결론 문단(`#43.2`)의 인용에 그 문단에 없는 "영어 구문 분석에도 잘 일반화된다"는 말이 들어가 돌려보내졌습니다.

```
summary.key_points[4].quote does not say what its paragraph fs://pdf/001#43.2 says: The paragraph only says new state of the art on two translation tasks and does not mention English parsing/generalization. Write it again so it says what that paragraph says.
```

한자가 섞이면 이렇게 돌려보내고(예전 실행의 예), 하늘은 고쳐서 다시 저장합니다.

```
key_points[1].point "분기별 방문자와 대출이 모두前年보다 증가했으며, 그중 3분기 대출 증가 ..." has Chinese characters (前年); write it again in Korean only
```

표를 고를 때의 검사 문장도 이런 식으로 나옵니다.

```
summary.tables[0] (fs://pdf/001#3) has 39 columns, more than 10: it cannot be drawn on the page. Choose another table or none.
summary.tables[0] (fs://pdf/001#2) has 20 rows. Give the numbers of the rows to show (rows, 1 is the header; at most 14 including it), or choose another table.
```

**하늘이 논문을 읽은 방법** (실행 기록의 `tools.jsonl`): 글 부분 주소(`fs://pdf/001#2`, `#3`, `#4`, `#43` …)로 `get`을 15번 불렀고, `list`, `query`, `grep`은 쓰지 않았습니다. 문단을 합쳐 8,000자 이하인 글 부분은 `parts`, 곧 `{"address": "fs://pdf/001#3.1", "text": ...}`의 목록(문단과 주소가 함께)으로 오고, 하위 부분이 없는 글 부분은 제목, 쪽, `format`과 함께 글 하나로 옵니다. 앞선 실행에서는 표 부분 4개를 `list`로도 읽었습니다(표의 행을 읽는 도구입니다).

**걸린 시간과 비용** (OpenAI API의 gpt-5.4-mini, 2026-12-07, nextop 0.5.0. 모델과 인터넷에 따라 달라집니다.)

| 일 | 결과 |
|---|---|
| 하늘: 모델 호출 3번 (한도 20번. 글 부분 15개 열기, 저장 2번: 한 장 초과, 통과) | 45,216 토큰 |
| 뜻 검사: 별도 호출 1번 (플랫폼이 세지 않습니다. 아래 참고) | - |
| 전체 | 19.2초 |

같은 날 앞선 실행: 모델 호출 5번, 85,287 토큰, 25.9초, 저장 3번(한 장 초과, 인용 하나, 통과).

### 실제 실행 예 (가짜 보고서: 표를 그대로 넣는 모습)

논문 요약에도 표가 들어가지만, 선이 있는 표가 있는 시험용 보고서(`python make_sample_pdf.py`, 2쪽, 표 2개, 그림 1개)로 같은 흐름을 돌리면 표와 그림이 함께 들어가는 모습을 볼 수 있습니다(`nextop run --flow pdf_summary --input input.sample.json`). 2026-12-07, nextop 0.5.0과 gpt-5.4-mini로 돌렸습니다. 하늘은 글 부분 7개를 주소로 열고, 표 2개(모든 행)와 그림 1을 골라 첫 저장에서 통과했습니다. 모델 호출 2번, 10,549 토큰, 8.4초. 요약 쪽의 숫자(방문자 12,400명, 분기별 표와 프로그램 표, 월별 그래프)는 모두 보고서의 것입니다. 요점 3("분기별 방문자와 대출은 3분기에 가장 크게 늘었다")은 문단보다 넓게 말합니다(문단은 방문자는 가을에 가장 많았고 대출이 3분기에 가장 크게 늘었다고 합니다). 뜻 검사는 인용만 문단과 맞춰 보고 요점 문장은 보지 않으므로, 이런 차이는 사람이 읽어서 찾아야 합니다. 분류 결과는 [`example_output/sample_report_report.txt`](example_output/sample_report_report.txt), A4 요약은 [`example_output/sample_report_summary.pdf`](example_output/sample_report_summary.pdf).

![A4 요약: 가짜 보고서](example_output/sample_report_summary.png)

요약에 나오는 **쪽 번호와 부분 이름은 프로그램이** 파일 서버의 부분 정보에서 읽어 넣습니다(모델이 쓴 숫자가 아닙니다). 표의 칸, 그림 파일, 표와 그림의 이름(캡션), 행과 열 수, 그림의 크기, 쪽 수는 파일 서버가 함수에 건네 주는 부분 나무(`parts`의 표 `columns`·`rows`, 그림 `image`·`width`·`height`, `caption`, `pages`, 그리고 `doc.pages`)를 그대로 씁니다. 그림은 아직 모델이 눈으로 보지 못합니다. 그래서 그림 줄은 그림 아래 설명 글(캡션)에 있는 내용만 씁니다.

## 만드는 데 걸리는 시간과 준비물

약 1시간. 이미 만들어진 프로젝트를 읽고 설정을 채워 돌려 보는 튜토리얼입니다.

- Python 3.11~3.13과 nextop 0.5.0(PDF 읽는 도구 포함): 아래 0단계의 `setup.bat`이 모두 설치합니다(직접 하려면 `pip install -r requirements.txt`). 이 튜토리얼은 nextop 0.5.0의 파일 서버(유형 폴더, 공통 도구, 문단 주소)로 쓰였습니다. `requirements.txt`가 nextop 0.5.0을 고정하고 `project.json`의 `"nextop": ">=0.5,<0.6"`가 이 프로젝트에 필요한 버전을 알립니다(다른 버전이면 `nextop check`가 어떻게 고치는지 알려 줍니다). 이미 다른 nextop이 깔려 있으면 `setup.bat`이 0.5.0으로 맞추고, 끝에 깔린 버전을 보여 줍니다.
- PDF 읽기와 A4 그리기 도구: `nextop[pdf]`와 `reportlab` (`requirements.txt`에 들어 있습니다)
- 예제 논문을 내려받을 인터넷(`python get_paper.py`, 약 2MB). 인터넷이 없으면 가짜 보고서를 씁니다
- 한글 글꼴 하나(TrueType): Windows는 맑은 고딕이 이미 있어서 아무것도 안 해도 됩니다. 다른 컴퓨터는 나눔고딕 같은 글꼴을 설치하거나 `.env`의 `KOREAN_FONT=`에 `.ttf` 파일 경로를 적습니다(아래 "설정 채우기"). 글꼴 파일은 이 튜토리얼에 들어 있지 않습니다. 만든 PDF에는 쓴 글자만 담깁니다.
- OpenAI API 키 (기본값입니다. 다른 OpenAI 호환 API도 됩니다. 아래 설정 참고)
- 메일 보내는 계정의 SMTP 정보 (선택. 비워 두면 메일이 `outbox/`에 `.eml` 파일로 저장됩니다)

OpenAI API 키만 채우면 돌아갑니다. 키가 없으면 프로그램이 돌지 않는 것이 정상입니다.

## 이 튜토리얼로 배우는 nextop 기능

- **유형 폴더로 정의한 파일 서버**: `file_servers/pdf/types/pages/type.json`(pdf, 공식 읽는 부품 `pdf_text`, 문단 쪼개기 `paragraphs`, 그림 부분은 `figures` 유형으로 보냄)과 `types/figures/type.json`(그림). PDF 한 개가 한 건(`fs://pdf/001`)이 되고, 글, 표, 그림이 순서와 쪽을 지키는 부분(`#1`, `#2` …)으로, 글 부분은 다시 문단(`#3.1`, `#3.2` …)으로 나뉩니다. 모델이 아니라 프로그램이 읽습니다.
- **문단 쪼개기 부품**(`parts/splitter/paragraphs.py`, nextop 예시 부품을 복사한 것): 빈 줄로 문단을 나눕니다. 문단이 하나인 부분은 그 부분이 곧 문단입니다.
- 시작 함수가 파일을 올리기(`FILES_OUT`, `_uploads`)와 파일을 받는 함수(`FILES_IN`): 올리기 함수가 PDF를 올리고, 분류 함수가 PDF의 부분 나무를 데이터(`parts`)로 받아 셉니다
- 직원 한 명과 프로그램 블록(`intake`, `classify`, `deliver`)이 섞인 흐름. 모델은 요약 하나에만 씁니다
- 프로그램 검사: 요점의 주소가 분류 결과의 문단(또는 표)인지 모델 없이 확인합니다 (`checks.py`)
- 직접 코딩하는 검사: `checks.py`의 뜻 검사(도우미 `functions/_meaning.py`)가 인용한 문단을 `sources.text(address)`(`check`의 세 번째 인자)로 읽고, 한 번 저장할 때 모든 인용을 모델 호출 한 번으로 판정합니다. 플랫폼은 `checks.py` 자리만 주고, 검사는 이 튜토리얼의 코드입니다
- 검사에서 "고른 표와 그림을 그릴 수 있는지"(열 10개 이하, 큰 표는 행 번호)와 "A4 한 장인지"까지 프로그램이 재서 알려 주기: 넘치면 글을 몰래 자르지 않고, 넘친 양을 직원에게 알려 다시 쓰게 합니다. 같은 그리기 코드를 검사와 메일 블록이 함께 씁니다(`functions/_pdf.py`)
- 직원 출력 틀(스키마): 요점 3~5개(`minItems`, `maxItems`), 표 0~2개와 그림 0~2개(주소로 고름), 큰 표는 행 번호
- 함수가 받는 문서 값(PDF 행의 `parts`: 표의 `columns`와 `rows`, 그림의 `image`, `caption`): 모델이 아니라 프로그램이 표와 그림을 요약 쪽에 그림
- 메일에 PDF 첨부(한글 파일 이름)와 시험 모드

## 단계별 따라 하기

PowerShell에서 이 폴더(`ko/tutorial_03_pdf_summary`)로 이동해 시작합니다.

### 0. 설치: setup.bat 실행

이 폴더의 `setup.bat`을 두 번 클릭하거나, PowerShell에서 `.\setup.bat`을 실행합니다. 처음 한 번 필요한 것을 모두 자동으로 설치합니다.

- Python 3.11~3.13을 찾습니다. 없으면 winget으로 Python 3.12를 설치합니다(설치 뒤 터미널을 새로 열고 `setup.bat`을 다시 실행)
- 이 폴더에 가상 환경 `.venv`를 만들고 `requirements.txt`(nextop[pdf], reportlab 등)를 설치합니다. `setup.bat C:\받은폴더\nextop-0.5.0...whl`처럼 휠 파일 경로를 주면(또는 환경 변수 `NEXTOP_WHEEL`) nextop만 그 파일로 설치합니다. 휠 파일은 파이썬 버전에 맞아야 합니다(`cp311`이면 Python 3.11)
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
project.json              프로젝트 설정 (LLM 연결)
get_paper.py              예제 논문(Attention Is All You Need)을 input/에 내려받는 프로그램
make_sample_pdf.py        시험용 PDF를 만드는 프로그램 (지어낸 도서관 보고서, 2쪽, 인터넷 없이 쓸 때)
input.json                실행에 넘기는 값: {"pdf_path": "input/attention_is_all_you_need.pdf"}
input.sample.json         같은 값, 가짜 보고서용: {"pdf_path": "samples/sample_report.pdf"}
workers/summarizer        하늘: A4 요약 (mission.md, worker.json의 출력 틀, checks.py의 검사)
functions/intake.py       시작 블록: PDF를 파일 서버에 올림
functions/classify.py     글, 표, 그림 분류 (모델 없음)
functions/deliver.py      A4 PDF 그리기(고른 표와 그림 넣기), 한 장 확인, 메일 보내기
functions/_pdf.py         도우미: 글꼴, 분류 결과, A4 그리기(표와 그림)와 쪽 수 세기, 메일
file_servers/pdf          PDF 저장소 (실행마다 새로): file_server.json + types/pages(pdf) + types/figures(그림)
parts/splitter/paragraphs.py   문단 쪼개기 부품 (글 부분을 문단으로 나눔)
flows/pdf_summary.json    intake -> classify -> 하늘 -> deliver
example_output/           위 "실제 실행 예"의 분류 결과, 요약 PDF와 그림
PLATFORM_ISSUES.md        이 튜토리얼을 만들며 찾은 nextop 쪽 문제(재현 방법 포함)
```

### 2. 설정 채우기

```powershell
copy .env.example .env
```

(메모장으로 `.env`를 새로 만들 때는 "UTF-8"(BOM 없음)로 저장하세요.) 열어서 아래를 채웁니다. 자세한 내용은 "설정 채우기" 절을 보세요.

### 3. 예제 PDF 준비하기

```powershell
python get_paper.py
```

논문 "Attention Is All You Need"를 `input/attention_is_all_you_need.pdf`로 내려받습니다(논문 출처와 이용 안내는 이 문서 맨 위에 있습니다). 이 PDF는 올리거나 나누지 마세요(`.gitignore`에 들어 있습니다).

인터넷 없이 해 보려면 가짜 보고서를 만들고, 5단계에서 `input.json` 대신 `input.sample.json`을 쓰세요.

```powershell
python make_sample_pdf.py
```

`samples/sample_report.pdf`가 생깁니다(열어 보세요: 제목, 문단, 표 2개, 막대그래프 그림 1개). 직접 가진 PDF로 바꾸는 방법은 7단계에 있습니다.

### 4. 흐름 검사

```powershell
nextop check
```

`OK: pdf summary (workers 1, tools 0, flows 1, file servers 1)`이 나옵니다. PDF 읽는 도구를 설치하지 않았다면 이 단계에서 `pip install "nextop[pdf]"`를 하라고 알려 줍니다.

### 5. 실행

키가 없으면 첫 모델 호출에서 `API key missing: set LLM_API_KEY in the environment or .env` 메시지와 함께 멈춥니다.

```powershell
nextop run --flow pdf_summary --input input.json
```

논문은 30초쯤, 가짜 보고서는 15초쯤 뒤(모델에 따라 다릅니다) `run <번호>: done`이 나옵니다. 가짜 보고서는 `--input input.sample.json`으로 돌립니다. 처음에는 `MAIL_TEST_MODE=1`이라 메일이 `OFFICE_EMAIL` 한 곳으로만 갑니다.

### 6. 결과 확인

- `OFFICE_EMAIL`의 메일함: 위 예시 같은 메일(제목은 `[PDF 요약·시험]`으로 시작, 첨부는 요약 PDF)
- `summaries/attention_is_all_you_need_summary.pdf`와 `..._report.txt`: 같은 내용
- `runs/<실행 번호>/`: 흐름의 기록. 하늘의 `blocks/summarizer/attempt-1/`에 모델 호출(`calls.jsonl`)과 도구 호출(`tools.jsonl`)이 있습니다. 하늘이 연 부분과 문단(`get`)과 검사가 돌려보낸 문장(`save_output` 줄의 `refused_by: program`)이 보입니다. `file_servers/pdf/`에는 이 실행에서 읽힌 부분들이 있습니다

### 7. 내 PDF로 해 보기

PDF 파일을 아무 곳에나 두고 `input.json`의 `pdf_path`에 경로를 적습니다(이 폴더 기준 상대 경로나 전체 경로).

```json
{"pdf_path": "C:/문서/내_보고서.pdf"}
```

다시 `nextop run --flow pdf_summary --input input.json`. 글자층이 있는 PDF(스캔한 그림이 아닌 PDF)만 읽힙니다. 아주 긴 PDF는 하늘이 부분을 하나씩 열어 보므로 시간이 더 걸립니다. 표를 그림으로 넣은 PDF는 표가 아니라 그림으로 분류됩니다. 세로선이 없는 표도 "Table N:" 캡션이 표 위에 있으면 찾습니다. 캡션이 없는 표, 선으로 그린 그림, 두 단 편집은 아직 약합니다(`PLATFORM_ISSUES.md` 6번).

## 어떻게 동작하나

```
intake (프로그램)  PDF 경로 -> pdf 파일 서버에 올림 (쪽 수는 여기서 셈)
   |                      파일 서버가 읽는 부품(pdf_text)으로 PDF 한 개를 한 건으로 두고
   |                      글, 표, 그림 부분을 순서와 쪽을 지켜 저장 (fs://pdf/001 = 원본, #1 #2 ... = 부분)
   |                      글 부분은 문단으로 다시 나눔 (#3.1 #3.2 ... = 문단, paragraphs 부품)
   |
   +--> classify (프로그램)  부분을 글 / 표 / 그림으로 세어 분류 결과(report), 글 부분마다 문단 주소
   |        표: 설명 글, 쪽, 행 x 열, 칸의 글   그림: 설명 글, 쪽, 크기, 그림 파일
   |
   +--> 하늘 (summarizer)  <-- 분류 결과 + pdf 파일 서버(get으로 부분과 문단을 열어 읽음)
   |        요약: 제목 / 핵심 요점 3~5 / 고른 표 0~2(+행 번호) / 고른 그림 0~2 / 결론
   |        checks.py: 주소가 문단(또는 표)인가, 고른 표와 그림을 그릴 수 있나,
   |                   한자 섞임, 그리면 A4 한 장인가 (넘치면 넘친 양을 알려 주고 다시 고르거나 쓰게 함),
   |                   그다음 모델 호출 한 번: 인용이 그 문단과 뜻이 같은가 (튜토리얼이 직접 코딩한 뜻 검사)
   |        v   summary
   +--> deliver (프로그램)  요약을 A4 PDF로 그림(고른 표의 칸과 그림을 report에서 가져와 넣음) -> 한 쪽인지 다시 확인 -> 분류 결과를 본문에, PDF를 첨부해 메일
                         (뜻 검사가 판정하지 못한 인용이 있으면 그 요점 번호도 적음)
```

- **PDF를 넣는 방법을 둘 중 골랐습니다.** 하나는 파일 서버의 `documents/` 폴더에 PDF를 넣고 `nextop index --file-server pdf`로 가져오는 방법인데, 오래 남는 저장소를 쓰고 가져오기 단계가 따로 있습니다. 이 튜토리얼은 다른 하나, "실행할 때 경로를 넘기면 시작 함수(`intake`)가 올리는" 방법을 씁니다. 한 번에 한 PDF만 다루고, 실행마다 저장소가 새로 시작해서 지난 PDF가 섞이지 않고, 명령도 하나입니다. 같은 PDF를 계속 모아 두고 묻고 싶을 때는 `documents/`를 씁니다(다음에 해 볼 것).
- 파일 서버의 읽는 부품이 PDF의 글자층을 **프로그램으로** 읽습니다. 글자 크기가 본문의 1.2배 이상인 짧은 줄을 제목으로, 선으로 그려진 칸을 표로, 이미지를 그림으로 봅니다. 모델은 이 단계에 없습니다.
- 분류 함수는 올리기 함수가 올린 PDF의 부분 나무를 받아(`FILES_IN`의 `parts`) 센 것뿐입니다. 표와 그림의 설명 글(`caption`)은 파일 서버가 읽는 부품에서 받습니다.
- 하늘은 글 부분과 문단, 표를 `get`으로 직접 열어 읽고, 요약 쪽에 실을 표와 그림을 주소로 고릅니다(표의 숫자를 다시 쓰지 않으므로 틀리게 옮길 수 없습니다). 요점마다 문단 주소(`source`, 분류 결과의 `paragraphs`에서)와 그 문단이 말하는 내용을 담은 문장 하나(`quote`, 원문 그대로여도 자기 말이어도 됨)를 씁니다. 글 부분을 `get`으로 열면 그 안의 문단이 문단마다 주소와 글을 함께 가지고 차례대로 와요(`parts`). 글이 아주 긴 부분(약 8,000자 넘음)만 글 없이 문단 카드로 오니, 그때는 필요한 문단을 주소로 엽니다. 하늘은 `intake`에서 오는 공유선으로 PDF를 받으므로, 하늘의 모델에는 공통 읽기 도구 `get`, `list`, `query`, `grep`이 주어집니다. 미션은 부분을 `get`으로 열라고 합니다.
- A4 한 장 검사: 검사(`checks.py`)가 요약을 표와 그림까지 실제로 그려 쪽 수를 셉니다. 넘치면 "몇 쪽이고 몇 글자 넘쳤다"를 하늘에게 알려, 표와 그림을 덜 고르거나 문장을 줄여 다시 쓰게 합니다. 메일 블록(`deliver`)도 같은 그리기 코드로 한 번 더 확인하고, 한 쪽이 아니면 메일을 보내지 않습니다.
- **뜻 검사** (`checks.py`, 도우미 `functions/_meaning.py`. 이 튜토리얼의 코드이고, 플랫폼은 `checks.py` 자리만 줍니다): 프로그램 검사가 모두 통과하면 `checks.py`가 인용한 문단을 `sources.text(address)`로 읽고, 그 저장의 모든 인용을 chat-completions 호출 **한 번**으로 판정합니다(모델은 `worker.json`의 직원 모델, `LLM_BASE_URL`과 `LLM_API_KEY`는 `.env`에서, 온도 0). 모델은 (인용, 문단) 쌍마다, 쌍의 순서대로, 먼저 이유를 쓰고 그다음에 판정을 씁니다. 판정은 셋입니다: 같음(`same`, 인용이 그 문단과 같은 뜻. 표현이 아니라 뜻이고, 문단의 한 가지만 말해도 같음), 다름(`differs`), 판단 불가(`unreadable`, 인용이 기대는 문단의 부분이 PDF를 읽을 때 깨져서, 예를 들어 수식이 깨져서, 글만으로는 인용이 맞는지 알 수 없음). JSON `{"pairs": [{"reason": "...", "verdict": "same"}, ...]}`입니다. 판단 불가인지는 모델이 글을 보고 정합니다. 프로그램은 기호 목록을 두지 않습니다. 다름인 인용마다 그 필드(`summary.key_points[2].quote`)와 이유를 한 문장으로 하늘에게 돌려보냅니다. 판단 불가인 인용은 거절하지 않고 "판정하지 않음"으로 기록합니다(`meaning_checks/`에 주소와 인용마다 작은 파일 하나, 가장 새 판정이 남음). 전달(`deliver`)은 그 요점 번호를 콘솔과 메일 본문에 적습니다("요점 2: PDF에서 읽은 원문 문단의 글이 깨져 있어, 뜻 검사가 그 인용을 판정하지 않았습니다."). 호출이 실패하면(키 없음, HTTP 오류, 요청한 JSON이 아니거나 쌍마다 세 판정 중 하나를 주지 않는 답) 한 줄 이유와 함께 오류를 냅니다. 판정하지 못한 인용을 통과시키지 않습니다. 플랫폼은 이 호출을 보지 못하므로 그 토큰은 실행 기록과 모델 호출 수에 들어가지 않습니다. 튜토리얼 5도 같은 검사를 씁니다.
- 요약 쪽에서 인용은 따옴표 없이 "문단 요지:"(표를 근거로 하면 "표 요지:") 뒤에 나옵니다. 논문의 원문 그대로가 아닐 수 있는, 하늘이 쓴 문장이기 때문입니다. 그래서 인용은 "이 문단은 ...라고 말한다" 같은 문단에 관한 문장이 아니라 그 말 자체로 씁니다(출력 틀과 `mission.md`에 그렇게 적혀 있습니다).
- 쪽 번호와 부분 이름은 분류 결과에서 프로그램이 읽어 요약에 적습니다. 모델이 옮겨 적은 쪽 번호는 쓰지 않습니다.

## 설정 채우기

### LLM (`project.json`, `workers/summarizer/worker.json`, `.env`)

기본값은 OpenAI API입니다. `.env`의 `LLM_BASE_URL`은 `https://api.openai.com/v1`(`project.json`이 `"base_url": "{env:LLM_BASE_URL}"`로 읽습니다), 각 `workers/*/worker.json`의 `"model"`은 `gpt-5.4-mini`입니다. `.env`의 `LLM_API_KEY=` 뒤에 OpenAI API 키를 넣으세요. 다른 OpenAI 호환 API도 됩니다. `.env`의 `LLM_BASE_URL`과 모델 이름을 바꾸세요.

그다음 `nextop check`가 `OK`를 말하면 끝입니다.

### 메일 (SMTP)

기본값으로 `SMTP_HOST`가 비어 있으면 메일은 보내지 않고 `outbox/mail_<시각>.eml` 파일(첨부 포함)로 저장됩니다. 메일 프로그램으로 열어 볼 수 있고, 메일 단계는 성공으로 끝나며, 전달(`deliver`)의 결과(출력 `mail`의 `note`, 실행 기록의 `console.log`에도 있음)에 "SMTP 가 설정되지 않아 메일을 outbox/mail_<시각>.eml 에 저장했습니다"처럼 저장한 파일 경로가 나옵니다. 실제로 보냈을 때는 "sent"입니다. 실제로 보내려면 `.env`의 `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`를 채웁니다 (`MAIL_MODE=outbox`는 항상 저장, `MAIL_MODE=smtp`는 항상 전송으로 고정합니다). 포트 587은 STARTTLS, 465는 SSL입니다(그 밖의 포트는 암호화 없이 보내므로 내 컴퓨터의 시험 서버에만 쓰세요).

- `MAIL_TEST_MODE=1`(기본): 메일이 `OFFICE_EMAIL` 한 곳으로만 가고 제목이 `[PDF 요약·시험]`으로 시작합니다. 처음에는 이대로 두세요.
- 실제 운영: `MAIL_TEST_MODE=0`으로 바꾸고 `MAIL_TO=a@example.com,b@example.com`(쉼표로 여러 명)을 채웁니다. 제목은 `[PDF 요약]`으로 시작합니다.

비밀번호와 키는 `.env`에만 쓰고, `.env`는 올리거나 공유하지 마세요(`.gitignore`에 들어 있습니다).

### 한글 글꼴 (`.env`의 `KOREAN_FONT`)

요약 PDF와 시험용 PDF는 한글 글꼴로 그립니다. 프로그램은 이 순서로 찾습니다. `.env`의 `KOREAN_FONT`(그리고 굵은 글꼴 `KOREAN_FONT_BOLD`), Windows의 맑은 고딕, Linux의 나눔고딕(`/usr/share/fonts/truetype/nanum/`). 어느 것도 없으면 `no Korean TrueType font found ...`라고 알려 줍니다. 그때는 글꼴(.ttf)을 설치하고 그 파일 경로를 `KOREAN_FONT=`에 적으세요. 글꼴은 사용 허락을 확인한 것만 쓰세요(이 튜토리얼은 글꼴 파일을 나눠 주지 않습니다).

## 다음에 해 볼 것

- 쌓아 두고 묻기: `file_servers/pdf/file_server.json`을 `"lifetime": "project"`로 바꾸고 PDF를 `documents/`에 넣어 `nextop index --file-server pdf`로 가져오면, 여러 PDF가 저장소에 남습니다. 이때는 올리기 함수 대신 `{"from": "documents", ...}` 공유선을 씁니다
- 요약 틀 바꾸기: `worker.json`의 출력 틀과 `mission.md`를 고치면(예: "위험 요소" 항목 추가) 같은 방식의 검사가 그대로 돕니다. 한 장에 맞는지와 표와 그림을 어떻게 그리는지는 `functions/_pdf.py`의 `render_summary`가 정합니다
- 한 번에 여러 PDF: 폴더의 PDF마다 흐름을 한 번씩 돌리는 짧은 스크립트 (`nextop run`을 PDF마다 호출)
- 받는 사람마다 다른 요약: 메일 함수가 `MAIL_TO`별로 나누어 보내기
- 스캔한 PDF: 글자층이 없는 쪽은 아직 읽히지 않습니다. 글자를 읽는 부품(`ocr` 자리)이 생기면 같은 흐름이 그대로 쓸 수 있습니다
