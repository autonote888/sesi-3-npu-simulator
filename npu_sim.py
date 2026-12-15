import json
import os

DATA_FILE = "data.json"
RESULT_FILE = "result.json"

TEMPLATES = {
    "X": [[1, 0, 1],
          [0, 1, 0],
          [1, 0, 1]],
    "+": [[0, 1, 0],
          [1, 1, 1],
          [0, 1, 0]],
}


def parse_row(text):
    parts = text.split()
    if len(parts) != 3:
        raise ValueError("Enter exactly 3 numbers")
    row = []
    for part in parts:
        if part not in ("0", "1"):
            raise ValueError("Enter only 0 or 1")
        row.append(int(part))
    return row


def input_grid():
    print()
    print("Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)")
    grid = []
    while len(grid) < 3:
        text = input(f"Row {len(grid) + 1}: ")
        try:
            grid.append(parse_row(text))
        except ValueError as e:
            print(f"  Invalid input: {e}. Please try again.")
    return grid


def validate_grid(grid):
    if not isinstance(grid, list) or len(grid) != 3:
        raise ValueError("Not a 3x3 array")
    for row in grid:
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError("Not a 3x3 array")
        for value in row:
            if type(value) is not int or value not in (0, 1):
                raise ValueError("Only 0 or 1 allowed")


def mac_score(grid, template):
    total = 0
    for i in range(3):
        for j in range(3):
            total += grid[i][j] * template[i][j]
    return total


def classify(grid):
    scores = {}
    for name in TEMPLATES:
        scores[name] = mac_score(grid, TEMPLATES[name])

    if scores["X"] > scores["+"]:
        result = "X"
    elif scores["+"] > scores["X"]:
        result = "+"
    else:
        result = "UNKNOWN"
    return result, scores


def load_patterns(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("patterns"), list):
        raise ValueError("patterns list not found")
    return data["patterns"]


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_pattern(grid):
    name = input("Name to save (id): ").strip()
    try:
        if os.path.exists(DATA_FILE):
            patterns = load_patterns(DATA_FILE)
        else:
            patterns = []
        patterns.append({"id": name, "grid": grid})
        save_json(DATA_FILE, {"patterns": patterns})
        print(f"Saved to {DATA_FILE}. ({len(patterns)} total)")
    except (OSError, ValueError) as e:
        print(f"Could not save to {DATA_FILE}: {e}")


def mode_user_input():
    grid = input_grid()
    result, scores = classify(grid)
    print()
    print(f"[MAC score] X={scores['X']}, +={scores['+']}")
    print(f"[Result] {result}")

    answer = input("Save to data.json? (y/n): ").strip().lower()
    if answer == "y":
        save_pattern(grid)


def mode_analyze():
    try:
        patterns = load_patterns(DATA_FILE)
    except FileNotFoundError:
        print(f"{DATA_FILE} not found.")
        return
    except (OSError, ValueError) as e:
        print(f"Could not read {DATA_FILE}: {e}")
        return

    print()
    print(f"[Analyze {DATA_FILE}] {len(patterns)} arrays")
    results = []
    for item in patterns:
        if not isinstance(item, dict):
            item = {}
        name = item.get("id", "(no id)")
        try:
            grid = item.get("grid")
            validate_grid(grid)
            label, scores = classify(grid)
            print(f"{name}: {label} (X={scores['X']}, +={scores['+']})")
            results.append({"id": name, "label": label, "scores": scores})
        except ValueError as e:
            print(f"{name}: INVALID ({e})")
            results.append({"id": name, "label": "INVALID", "error": str(e)})

    try:
        save_json(RESULT_FILE, {"results": results})
        print(f"Results saved to {RESULT_FILE}.")
    except OSError as e:
        print(f"Could not save {RESULT_FILE}: {e}")


def main():
    print("=== Mini NPU Simulator ===")

    while True:
        print()
        print("[Select Mode]")
        print("1. User input (3x3)")
        print("2. Analyze data.json")
        print("0. Exit")
        choice = input("Select: ").strip()

        if choice == "1":
            mode_user_input()
        elif choice == "2":
            mode_analyze()
        elif choice == "0":
            print("Exiting the program.")
            break
        else:
            print("Please choose 0, 1, or 2.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
        print("Exiting the program.")