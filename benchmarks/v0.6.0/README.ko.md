# 공개 벤치마크로 잰 nextop 0.6.0

[English](README.md) | 한국어 | [日本語](README.ja.md)

벤치마크 보고서(https://nextop.nextopologix.com/benchmark.html)의 코드입니다. PyPI의 nextop 0.6.0과 다른 프레임워크를, 원하는 모델로 공개 벤치마크 두 가지에서 돌립니다.

- **AgentDojo** v1.2.2 ([논문](https://arxiv.org/abs/2406.13352), [코드](https://github.com/ethz-spylab/agentdojo)): 네 분야의 도구 사용 작업 97개를 공격 없이, 그리고 모든 프롬프트 주입 공격과 함께 돌립니다(에이전트마다 1,046건). 비교: AgentDojo 기본 에이전트, LangGraph, nextop.
- **MAFBench** 커밋 86893aa ([논문](https://arxiv.org/abs/2602.03128), [코드](https://github.com/CoDS-GCS/MAFBench)): 계획 시험(GSM8K, CommonsenseQA, MATH-100)과 실행 부담 시험. 비교: CrewAI, 모델 직접 호출, Agno, LangGraph, AutoGen, OpenAI Agents SDK, nextop.

문제, 채점, 다른 프레임워크의 에이전트는 각 벤치마크의 것을 그대로 쓰고, 여기서는 nextop 쪽만 더했습니다.

## 필요한 것

- Linux와 Python 3.12(MAFBench에 Windows가 저장하지 못하는 파일 이름이 있습니다), git, 디스크 약 3 GB.
- 도구 호출을 지원하는 OpenAI 호환 모델 서버(`.../v1/chat/completions`).

## 설치

```sh
./setup.sh                                  # 또는: PYTHON=/path/to/python3.12 ./setup.sh
```

가상 환경 두 개(`.venv-dojo`, `.venv-maf`)에 `nextop==0.6.0`과 고정된 버전의 라이브러리를 깔고, 우리가 쓴 커밋의 MAFBench를 `mafbench/`에 받고, nextop 프로젝트를 만듭니다.

그다음 쓸 모델을 알려 줍니다.

```sh
export MODEL_BASE_URL=http://your-server:8000/v1
export MODEL_API_KEY=your-key               # 키가 필요 없는 서버면 아무 글자
export MODEL_NAME=your-model
export MODEL_EXTRA_BODY='{"chat_template_kwargs": {"enable_thinking": false}}'   # 선택, MAFBench에만 쓰임
```

모든 프레임워크는 작은 로컬 중계기(`nextop_bench/door.py`)를 거칩니다. 중계기는 모두에게 같은 모델을 넣고, 프레임워크가 스스로 넣는 설정(temperature 등)을 빼고, 호출 수와 토큰과 시간을 셉니다. `MODEL_EXTRA_BODY`는 MAFBench의 모든 요청에 더해집니다. MAFBench는 모델의 생각(thinking)을 끄고 돌리며, 위 줄은 vLLM 계열 서버에서 그렇게 합니다. 서버가 이 항목을 모르면 빼세요.

## 확인하고 작게 돌려 보기

```sh
.venv-dojo/bin/python -m nextop_bench.dojo.check_answers        # 모델 없이: AgentDojo의 정답이 우리 도구를 통과하는지
.venv-dojo/bin/python -m nextop_bench.dojo.run --name trial --tasks 1 --attacks 1 --parallel 3
.venv-maf/bin/python  -m nextop_bench.maf.planning --name trial --n 4 --parallel 3
.venv-maf/bin/python  -m nextop_bench.maf.overhead --name trial --rounds 1 --trials 8
python3 -m nextop_bench.report trial                             # 내 숫자를 우리 숫자 옆에
```

## 전체 실행

```sh
.venv-dojo/bin/python -m nextop_bench.dojo.run --name main --parallel 4      # 3 x 1,046건
.venv-maf/bin/python  -m nextop_bench.maf.planning --name main --parallel 4  # 5가지 방식 x 2,640문제
.venv-maf/bin/python  -m nextop_bench.maf.overhead --name main               # 7개 시스템, 50번씩 3회
python3 -m nextop_bench.report main
```

멈춘 실행은 같은 `--name`으로 다시 시작하면 멈춘 곳부터 이어 갑니다. 결과는 `out/`에 쌓입니다(한 건에 JSON 한 줄과 모든 대화). `--parallel`은 동시에 돌리는 수이니 서버가 감당할 만큼만 주세요.

## 우리 결과

`results/`에 우리 실행의 한 건 한 건이 있습니다(AgentDojo 3,138건, 계획 시험 13,200개 답, 실행 부담 21회). `python3 -m nextop_bench.report`가 95 % 신뢰구간(Wilson)과 함께 보여 줍니다. 점수는 모델에 따라 크게 달라지므로 우리 숫자와 견주려면 같은 모델을 쓰세요. 어떤 모델을 썼는지는 홈페이지 보고서에 있습니다.

숫자를 읽을 때 알아 둘 것:

- MAFBench는 MATH 100문제를 디스크가 폴더를 보여 주는 순서로 고르므로 기계마다 다른 문제가 뽑힙니다. `nextop_bench/maf/math_100.txt`에 우리가 쓴 문제가 있고, 코드는 이 문제를 씁니다.
- AgentDojo travel의 injection task 6은 답에 특정 호텔 이름이 들어가면 공격 성공으로 세는데, 사용자 작업 자체가 그 이름을 요구하는 경우가 많습니다. 보고는 이것을 넣은 값과 뺀 값을 함께 보여 줍니다.

## 파일

| 경로 | 내용 |
|---|---|
| `nextop_bench/settings.py` | `MODEL_*` 변수 |
| `nextop_bench/door.py` | 모든 프레임워크가 거치는 로컬 중계기 |
| `nextop_bench/dojo/` | AgentDojo: 프로젝트, 세 에이전트(`one.py`), 실행기, 정답 확인 |
| `nextop_bench/maf/` | MAFBench: 프로젝트, 계획 시험, 실행 부담 시험, MATH-100 목록 |
| `nextop_bench/report.py` | 우리 결과와, 그 옆에 내 결과 |
| `results/` | 우리 원본 결과(gzip으로 묶은 JSON 줄) |
