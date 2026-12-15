# Mini NPU Simulator

[English](README.md) | **한국어** | [Bahasa Indonesia](README.id.md)

0과 1로 이루어진 3×3 배열이 **X** 모양인지 **+** 모양인지 MAC(Multiply–Accumulate) 연산으로 판별하는 Python CLI 프로그램입니다.

주요 기능은 다음과 같습니다.

- 키보드로 3×3 배열을 한 행씩 입력받고, 잘못 입력한 행만 다시 묻습니다.
- X 템플릿과 + 템플릿에 대한 MAC 점수를 계산해 결과를 판별합니다.
- 기존 배열을 지우지 않고 새 배열을 `data.json`에 추가합니다.
- `data.json`의 모든 배열을 한 번에 분석해 결과를 `result.json`에 저장합니다.

## 목차

1. [실행 방법](#실행-방법)
2. [실행 예시](#실행-예시)
3. [판별 원리](#판별-원리)
4. [모든 칸이 1이면 왜 UNKNOWN인가요?](#모든-칸이-1이면-왜-unknown인가요)
5. [JSON 파일 형식](#json-파일-형식)
6. [오류 처리](#오류-처리)
7. [코드 구조](#코드-구조)

## 실행 방법

**필요 환경:** Python 3.10 이상. 표준 라이브러리인 `json`과 `os`만 사용하므로 따로 설치할 패키지가 없습니다.

1. 프로젝트 폴더에서 터미널을 엽니다.
2. 다음 명령을 실행합니다.

   ```
   python npu_sim.py
   ```

3. 원하는 메뉴 번호를 입력하고 Enter를 누릅니다.

| 선택 | 기능 |
|---|---|
| `1` | 3×3 배열을 입력해 점수와 결과를 확인하고, 원하면 저장합니다 |
| `2` | `data.json`의 모든 배열을 분석하고 결과를 `result.json`에 저장합니다 |
| `0` | 프로그램을 종료합니다 |

`0`을 선택할 때까지 메뉴가 반복해서 표시됩니다.

`data.json`과 `result.json`은 터미널의 현재 폴더에서 읽고 쓰므로, 반드시 프로젝트 폴더에서 실행하세요.

### 파일 구성

| 파일 | 내용 |
|---|---|
| `npu_sim.py` | 프로그램 코드 |
| `data.json` | 배열 모음: 예제 배열 6개(`p1`–`p6`)와 메뉴 1로 저장한 배열 2개(`my_x`, `my_plus`) |
| `result.json` | 메뉴 2로 `data.json`을 분석한 결과 |
| `README.md`, `README.ko.md`, `README.id.md` | 이 문서의 영어, 한국어, 인도네시아어 버전 |

## 실행 예시

### 메뉴 1: 배열 입력과 저장

한 행에 숫자 3개를 공백으로 구분해 입력합니다. 아래 예시에서는 Row 2를 잘못 입력해 그 행만 다시 묻습니다. `data.json`이 아직 없는 상태에서 실행한 결과입니다.

```
=== Mini NPU Simulator ===

[Select Mode]
1. User input (3x3)
2. Analyze data.json
0. Exit
Select: 1

Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)
Row 1: 1 0 1
Row 2: 0 1
  Invalid input: Enter exactly 3 numbers. Please try again.
Row 2: 0 1 0
Row 3: 1 0 1

[MAC score] X=5, +=1
[Result] X
Save to data.json? (y/n): y
Name to save (id): my_x
Saved to data.json. (1 total)
```

### 메뉴 2: data.json 분석

이 폴더에 있는 `data.json`을 분석한 결과입니다.

```
Select: 2

[Analyze data.json] 8 arrays
p1: X (X=5, +=1)
p2: + (X=1, +=5)
p3: X (X=4, +=1)
p4: + (X=2, +=5)
p5: UNKNOWN (X=5, +=5)
p6: INVALID (Not a 3x3 array)
my_x: X (X=5, +=1)
my_plus: + (X=1, +=5)
Results saved to result.json.
```

`p6`은 2×2 배열이므로 `INVALID`로 표시됩니다. 그 뒤의 배열은 계속 처리됩니다.

## 판별 원리

### 템플릿

입력 배열을 두 템플릿과 비교합니다. 1은 채워진 칸, 0은 빈칸입니다.

```
X 템플릿        + 템플릿
1 0 1           0 1 0
0 1 0           1 1 1
1 0 1           0 1 0
```

### MAC 연산

MAC은 두 수를 곱한 값을 누적해서 더하는 연산입니다. 프로그램은 같은 위치에 있는 칸끼리 이 연산을 수행합니다.

```
점수 = input[i][j] × template[i][j]의 합 (i, j는 0부터 2까지)
```

두 칸이 모두 1일 때만 곱이 1이 됩니다. 따라서 점수는 입력과 템플릿에서 **채워진 칸이 몇 개나 겹치는지**를 나타냅니다.

예를 들어 X 모양 입력을 + 템플릿과 비교하면 다음과 같습니다.

```
입력 X        + 템플릿        곱
1 0 1         0 1 0           0 0 0
0 1 0    ×    1 1 1     =     0 1 0     → 점수 = 1
1 0 1         0 1 0           0 0 0
```

같은 입력의 X 템플릿 점수는 5입니다. 5 > 1이므로 결과는 X입니다.

배열 하나를 템플릿 하나와 비교하는 데 MAC 연산이 9번 필요하므로, 두 템플릿과 비교하려면 18번이 필요합니다. 계산은 `sum()`이나 NumPy 없이 중첩 `for` 문으로 구현했습니다.

### 판별 규칙

| 조건 | 결과 |
|---|---|
| X 점수가 + 점수보다 높음 | `X` |
| + 점수가 X 점수보다 높음 | `+` |
| 두 점수가 같음 | `UNKNOWN` |

### 기준 배열의 결과

| 입력 | X 점수 | + 점수 | 결과 |
|---|---|---|---|
| 완전한 X | 5 | 1 | X |
| 완전한 + | 1 | 5 | + |
| 오른쪽 아래 칸이 빠진 X | 4 | 1 | X |
| 오른쪽 아래 칸이 추가된 + | 2 | 5 | + |
| 9칸이 모두 1 | 5 | 5 | UNKNOWN |

## 모든 칸이 1이면 왜 UNKNOWN인가요?

X 템플릿과 + 템플릿에는 값이 1인 칸이 각각 5개 있습니다. 입력의 모든 칸이 1이면 두 템플릿의 5칸이 모두 겹치므로 점수가 똑같이 5가 됩니다. 동점이어서 어느 한쪽을 고를 근거가 없으므로 결과는 `UNKNOWN`입니다.

템플릿의 빈칸은 값이 0이므로, 입력에 불필요한 칸이 채워져 있어도 점수가 깎이지 않습니다. 점수가 같은 다른 배열도 `UNKNOWN`이 됩니다. 예를 들어 모든 칸이 0이면 두 점수가 모두 0입니다.

## JSON 파일 형식

### data.json

배열 목록은 `patterns` 키에 저장됩니다. 각 항목에는 `id`(이름)와 `grid`(배열)가 있습니다.

```json
{
  "patterns": [
    {"id": "p1", "grid": [[1,0,1],[0,1,0],[1,0,1]]},
    {"id": "p6", "grid": [[1,0],[0,1]]}
  ]
}
```

### result.json

결과는 `results` 키에 저장됩니다. 올바른 배열에는 `scores`가, 잘못된 배열에는 `error`가 기록됩니다.

```json
{
  "results": [
    {"id": "p1", "label": "X", "scores": {"X": 5, "+": 1}},
    {"id": "p6", "label": "INVALID", "error": "Not a 3x3 array"}
  ]
}
```

위 두 예시는 일부만 줄여서 나타낸 것입니다. 프로그램이 저장하는 파일은 들여쓰기가 2칸이며 숫자가 한 줄에 하나씩 기록됩니다. 한글 같은 비 ASCII 문자가 깨지지 않도록 UTF-8과 `ensure_ascii=False`로 저장합니다.

`result.json`은 메뉴 2를 실행할 때마다 새로 작성됩니다. 배열을 추가한 뒤에는 메뉴 2를 다시 실행해야 결과에 반영됩니다.

## 오류 처리

| 상황 | 프로그램의 동작 |
|---|---|
| 메뉴에서 0, 1, 2 이외의 값을 입력 | `Please choose 0, 1, or 2.`를 출력하고 메뉴로 돌아갑니다 |
| 한 행의 숫자가 3개가 아님 | `Enter exactly 3 numbers`를 출력하고 그 행을 다시 묻습니다 |
| 0 또는 1이 아닌 값이 있음 | `Enter only 0 or 1`을 출력하고 그 행을 다시 묻습니다 |
| 메뉴 2를 선택했는데 `data.json`이 없음 | `data.json not found.`를 출력하고 메뉴로 돌아갑니다 |
| 배열을 저장할 때 `data.json`이 없음 | 파일을 새로 만듭니다 |
| `data.json`의 형식이 잘못됨 | 오류 메시지를 출력하고 메뉴로 돌아갑니다. 파일은 덮어쓰지 않습니다 |
| `data.json`의 배열이 3×3이 아님 | `Not a 3x3 array`라는 이유와 함께 `INVALID`로 기록하고 다음 배열을 처리합니다 |
| `data.json`의 배열에 0 또는 1이 아닌 값이 있음 | `Only 0 or 1 allowed`라는 이유와 함께 `INVALID`로 기록하고 다음 배열을 처리합니다 |
| 사용자가 Ctrl+C를 누름 | `Exiting the program.`을 출력하고 Traceback 없이 종료합니다 |

## 코드 구조

| 함수 | 역할 |
|---|---|
| `parse_row(text)` | 한 줄의 텍스트를 숫자 3개의 리스트로 변환합니다 |
| `input_grid()` | 3개 행을 입력받아 3×3 리스트를 반환합니다 |
| `validate_grid(grid)` | 파일에서 읽은 배열의 크기와 값을 검사합니다 |
| `mac_score(grid, template)` | 중첩 반복문으로 MAC 점수를 계산합니다 |
| `classify(grid)` | 점수를 비교해 결과와 점수를 반환합니다 |
| `load_patterns(path)` | JSON 파일에서 배열 목록을 읽습니다 |
| `save_json(path, data)` | 데이터를 JSON 파일로 저장합니다 |
| `save_pattern(grid)` | 이름을 입력받아 배열을 `data.json`에 추가합니다 |
| `mode_user_input()` | 메뉴 1을 실행합니다 |
| `mode_analyze()` | 메뉴 2를 실행합니다 |
| `main()` | 메뉴를 표시하고 사용자가 선택한 기능을 실행합니다 |
