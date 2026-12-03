# Stanford CS329Z · AI 에이전트 엔지니어링 14주 학습 노트

Stanford Online의 **Engineering AI Agents 1–14강**을 한 강의씩 공부할 수 있도록 만든 한국어 학습 자료입니다. 정규 강의 14편과 보충 특강 3편(총 22시간 00분 13초)의 영어 자막 전 구간을 확인하고, 공식 슬라이드가 있는 수업은 PDF와 대조했습니다. 개념 설명, 시연에서 강사가 내린 선택, 학생 질문과 답을 영상 시점에 연결했습니다. 학습용 예제와 실습은 별도로 구성했습니다. [Stanford 강의 일정](https://cs329z.stanford.edu/) · [Stanford Online 재생목록](https://www.youtube.com/playlist?list=PLPRcF5HR02_U)

이 저장소의 `week-01`부터 `week-14`까지는 **유튜브 1–14강을 기준으로 한 자율학습 주차**입니다. Stanford는 한 주에 여러 강의를 진행하기 때문에, 유튜브 14강은 학기 일정상 9주차 수업입니다. 보충 특강 3편은 함께 공부하기 좋은 주차에 넣었습니다. [영상·슬라이드 출처표](SOURCES.md)

각 강의 노트의 시간순 보강 절에서 추가한 사례·실험 조건·질의응답을 읽을 수 있습니다. 이전 대조표의 발언 번호로 해당 문단을 찾으려면 [발언별 보강 색인](COVERAGE.md)을 여세요.

## 공부 순서

1. 처음이라면 [1주차 강의 노트](week-01/README.md)를 엽니다. 각 개념 옆의 시간 링크에서 강사의 설명을 듣습니다. 본문에 인용한 원본 도표는 바로 아래의 읽는 법과 함께 보고, 축이나 범례가 작으면 출처 링크로 해당 PDF 페이지를 엽니다.
2. [실습 실행 방법](#실습-실행)에 따라 기본 예제를 실행합니다. 그다음 주차 노트의 실습 안내에서 입력 하나를 골라, 바꾸기 전 예상한 결과와 실제 출력을 비교합니다.
3. **복습 문제**는 답을 접은 상태에서 풉니다. 틀린 문제는 연결된 개념이나 영상 구간을 다시 확인합니다.

## 주차별 강의와 복습

| 강의 노트 | 복습과 실습 |
| --- | --- |
| [01 · 에이전트의 구성과 역사](week-01/README.md) | [워크플로와 에이전트의 제어 차이](week-01/review.md)<br>[실습 코드](week-01/lab.py) |
| [02 · 에이전트 개발자를 위한 LLM](week-02/README.md) | [디코딩, 문맥, 구조화된 출력](week-02/review.md)<br>[실습 코드](week-02/lab.py) |
| [03 · 검색 증강 생성과 Agentic RAG](week-03/README.md) | [BM25·임베딩, 검색과 생성 평가](week-03/review.md)<br>[실습 코드](week-03/lab.py) |
| [04 · 도구 호출과 MCP](week-04/README.md) | [스키마, 권한, 실행 책임](week-04/review.md)<br>[실습 코드](week-04/lab.py) |
| [05 · 프레임워크와 오케스트레이션](week-05/README.md) | [DSPy와 LangGraph의 역할](week-05/review.md)<br>[실습 코드](week-05/lab.py) |
| [06 · 에이전트 설계 패턴과 스캐폴드](week-06/README.md) | [ReAct, 계획, 검증과 종료](week-06/review.md)<br>[실습 코드](week-06/lab.py) |
| [07 · 에이전트 메모리](week-07/README.md) | [기억의 종류와 읽기·쓰기 정책](week-07/review.md)<br>[실습 코드](week-07/lab.py) |
| [08 · 멀티에이전트 시스템](week-08/README.md) | [병렬화, 조율 비용, 오류 상관](week-08/review.md)<br>[실습 코드](week-08/lab.py) |
| [09 · 에이전트 최적화](week-09/README.md) | [GEPA, SFT, GRPO와 평가 분리](week-09/review.md)<br>[실습 코드](week-09/lab.py) |
| [10 · 에이전트 학습 데이터](week-10/README.md) | [데이터 단위, 합성 환경, 궤적](week-10/review.md)<br>[실습 코드](week-10/lab.py) |
| [11 · 데이터 선별과 품질](week-11/README.md) | [중복 제거, 난이도, 대표성](week-11/review.md)<br>[실습 코드](week-11/lab.py) |
| [12 · 평가 기초와 벤치마크 설계](week-12/README.md) | [평가 대상, 상태 검증, 예산 통제](week-12/review.md)<br>[실습 코드](week-12/lab.py) |
| [13 · LLM 심사와 평가 인프라](week-13/README.md) | [편향, 인간 교정, 재현성](week-13/review.md)<br>[실습 코드](week-13/lab.py) |
| [14 · 에이전트 안전과 가드레일](week-14/README.md) | [위협 모델, 권한 분리, 방어 평가](week-14/review.md)<br>[실습 코드](week-14/lab.py) |

## 보충 특강

- 실행 환경과 검증기를 어떻게 만드는지 살펴봅니다. [Terminal-Bench](week-10/terminal-bench.md)
- 에이전트 설계와 실제 도입 경험을 연결합니다. [Andrew Ng 대담](week-13/andrew-ng.md)
- 기존 코드베이스를 다루는 과제와 평가 환경이 어떻게 만들어졌는지 살펴봅니다. [SWE-bench 제작 과정](week-14/guest-swe-bench.md)

## 실습 실행

이 비공개 저장소에 접근할 수 있는 GitHub 계정으로 로그인한 뒤 내려받습니다. 아래 명령은 로그인된 GitHub CLI를 사용합니다. 이미 내려받았다면 터미널에서 저장소 폴더로 이동해 두 번째 코드 블록부터 실행합니다. [GitHub CLI 인증 안내](https://cli.github.com/manual/gh_auth_login)

```bash
gh repo clone hyscodebase/cs329z-study
cd cs329z-study
```

저장소 폴더에서 아래 예시로 1주차를 실행합니다. 다른 주차는 명령 두 줄의 `week-01`을 해당 폴더명으로 바꿉니다. 마지막 명령은 예제가 내는 결과를 미리 정한 기댓값과 비교합니다.

```bash
python3 --version
python3 week-01/lab.py
python3 week-01/lab.py --check
```

`python3 --version`이 3.10 이상인지 확인하세요. 주차별 명령은 저장소 루트에서 실행합니다. 실습은 Python 표준 라이브러리와 학습용 데이터로 동작합니다. 강의의 모델이나 프레임워크 동작을 단순화한 실습은 각 노트에서 그 범위를 표시합니다.

## 공식 과제로 이어서 공부하기

- **하네스 만들기**는 3–6주차를 복습할 때 함께 보면 좋습니다. 검색, 도구 호출, 실행 루프를 어떤 경계로 나눌지 먼저 적고 구현을 읽습니다. [Stanford 과제 1](https://github.com/cs329z/assignment1-harness)
- **평가 과제 만들기**는 10–13주차에 연결됩니다. 초기 상태, 정답 판정, 실행 비용, 실패 사례를 같은 기록으로 남기면 실험을 비교할 수 있습니다. [Stanford 과제 2](https://github.com/cs329z/assignment2-evals)
- **논문 발표**는 관심 주차의 논문 하나를 골라 문제 정의, 기준선, 주장에 필요한 증거, 남은 한계까지 설명하는 연습에 활용할 수 있습니다. [Stanford 논문 발표 안내](https://web.stanford.edu/class/cs329z/assignments/paper_video.pdf)
