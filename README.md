# Mini NPU Simulator

**English** | [한국어](README.ko.md) | [Bahasa Indonesia](README.id.md)

A Python CLI program that uses MAC (Multiply–Accumulate) operations to decide whether a 3×3 array of 0s and 1s forms an **X** or a **+**.

The program can:

- read a 3×3 array from the keyboard one row at a time, asking again only for invalid rows;
- calculate MAC scores against the X and + templates and classify the array;
- save arrays to `data.json` without deleting the existing ones;
- analyze every array in `data.json` at once and save the results to `result.json`.

## Contents

1. [How to run](#how-to-run)
2. [Sample runs](#sample-runs)
3. [How classification works](#how-classification-works)
4. [Why is the result UNKNOWN when all 9 cells are 1?](#why-is-the-result-unknown-when-all-9-cells-are-1)
5. [JSON file format](#json-file-format)
6. [Error handling](#error-handling)
7. [Code structure](#code-structure)

## How to run

**Requirements:** Python 3.10 or later. There is nothing to install, because the program uses only `json` and `os` from the standard library.

1. Open a terminal in the project folder.
2. Run:

   ```
   python npu_sim.py
   ```

3. Type a menu number and press Enter:

| Choice | Function |
|---|---|
| `1` | Enter a 3×3 array, see its scores and result, and save it if you want |
| `2` | Analyze every array in `data.json` and save the results to `result.json` |
| `0` | Exit the program |

The menu appears again after each choice until you select `0`.

Run the program from the project folder, because `data.json` and `result.json` are read and written in the terminal's current folder.

### Files

| File | Contents |
|---|---|
| `npu_sim.py` | Program code |
| `data.json` | The arrays: 6 examples (`p1`–`p6`) and 2 saved with menu 1 (`my_x`, `my_plus`) |
| `result.json` | The result of analyzing `data.json` with menu 2 |
| `README.md`, `README.ko.md`, `README.id.md` | This document in English, Korean, and Indonesian |

## Sample runs

### Menu 1: enter and save an array

Type 3 numbers per row, separated by spaces. Here Row 2 is entered incorrectly, so only that row is asked for again. This run was made when `data.json` did not yet exist.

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

### Menu 2: analyze data.json

This run uses the `data.json` in this folder.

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

`p6` is a 2×2 array, so it is marked `INVALID`. The arrays after it are still processed.

## How classification works

### Templates

Each array is compared with two templates. 1 is a filled cell and 0 is an empty cell.

```
X template      + template
1 0 1           0 1 0
0 1 0           1 1 1
1 0 1           0 1 0
```

### The MAC operation

MAC multiplies two numbers and adds the product to a running total. The program does this for each pair of cells at the same position:

```
score = sum of input[i][j] × template[i][j], for i and j from 0 to 2
```

A product is 1 only when both cells are 1. The score is therefore **the number of filled cells that overlap** between the input and the template.

For example, comparing an X input with the + template:

```
Input X       + template      Products
1 0 1         0 1 0           0 0 0
0 1 0    ×    1 1 1     =     0 1 0     → score = 1
1 0 1         0 1 0           0 0 0
```

The same input scores 5 against the X template. Because 5 > 1, the result is X.

Comparing one array with one template takes 9 MAC operations, so comparing it with both templates takes 18. The calculation uses nested `for` loops, without `sum()` or NumPy.

### Decision rules

| Condition | Result |
|---|---|
| X score is higher than + score | `X` |
| + score is higher than X score | `+` |
| The two scores are equal | `UNKNOWN` |

### Results for the reference inputs

| Input | X score | + score | Result |
|---|---|---|---|
| Complete X | 5 | 1 | X |
| Complete + | 1 | 5 | + |
| X with the bottom-right cell missing | 4 | 1 | X |
| + with an extra bottom-right cell | 2 | 5 | + |
| All 9 cells are 1 | 5 | 5 | UNKNOWN |

## Why is the result UNKNOWN when all 9 cells are 1?

The X template and the + template each have 5 cells with the value 1. When every input cell is 1, all 5 of those cells overlap in both templates, so both scores are 5. The scores are tied, which gives the program no basis for choosing either shape, so the result is `UNKNOWN`.

Empty template cells have the value 0, so extra filled cells in the input do not lower the score. Other arrays with tied scores are also `UNKNOWN`. For example, an array of all 0s scores 0 against both templates.

## JSON file format

### data.json

The arrays are listed under the `patterns` key. Each one has an `id` (its name) and a `grid` (its values).

```json
{
  "patterns": [
    {"id": "p1", "grid": [[1,0,1],[0,1,0],[1,0,1]]},
    {"id": "p6", "grid": [[1,0],[0,1]]}
  ]
}
```

### result.json

The results are listed under the `results` key. A valid array has `scores`, and an invalid array has `error` instead.

```json
{
  "results": [
    {"id": "p1", "label": "X", "scores": {"X": 5, "+": 1}},
    {"id": "p6", "label": "INVALID", "error": "Not a 3x3 array"}
  ]
}
```

Both examples are shortened. Files written by the program use an indent of 2 spaces, which puts each number on its own line. They are saved as UTF-8 with `ensure_ascii=False`, so non-ASCII names stay readable.

`result.json` is rewritten each time menu 2 runs. After adding an array, run menu 2 again to include it in the results.

## Error handling

| Situation | What the program does |
|---|---|
| Menu choice other than 0, 1, or 2 | Prints `Please choose 0, 1, or 2.` and returns to the menu |
| A row does not have exactly 3 numbers | Prints `Enter exactly 3 numbers` and asks for that row again |
| A row has a value other than 0 or 1 | Prints `Enter only 0 or 1` and asks for that row again |
| `data.json` is missing when menu 2 is selected | Prints `data.json not found.` and returns to the menu |
| `data.json` is missing when saving an array | Creates the file |
| `data.json` has a broken format | Prints an error message and returns to the menu without overwriting the file |
| An array in `data.json` is not 3×3 | Records it as `INVALID` with the reason `Not a 3x3 array` and continues with the next one |
| An array in `data.json` has a value other than 0 or 1 | Records it as `INVALID` with the reason `Only 0 or 1 allowed` and continues with the next one |
| The user presses Ctrl+C | Prints `Exiting the program.` and ends without a Traceback |

## Code structure

| Function | Purpose |
|---|---|
| `parse_row(text)` | Converts one line of text to a list of 3 numbers |
| `input_grid()` | Asks for 3 rows and returns a 3×3 list |
| `validate_grid(grid)` | Checks the size and values of an array read from a file |
| `mac_score(grid, template)` | Calculates the MAC score with nested loops |
| `classify(grid)` | Compares the scores and returns the result and the scores |
| `load_patterns(path)` | Reads the list of arrays from a JSON file |
| `save_json(path, data)` | Writes data to a JSON file |
| `save_pattern(grid)` | Asks for a name and appends the array to `data.json` |
| `mode_user_input()` | Runs menu 1 |
| `mode_analyze()` | Runs menu 2 |
| `main()` | Shows the menu and runs the user's choice |
