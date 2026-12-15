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
            print(parse_row(input("Row 1: ")))
        elif choice == "2":
            print("TODO: mode 2")
        elif choice == "0":
            print("Exiting the program.")
            break
        else:
            print("Please choose 0, 1, or 2.")


if __name__ == "__main__":
    main()