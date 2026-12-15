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
            print("TODO: mode 1")
        elif choice == "2":
            print("TODO: mode 2")
        elif choice == "0":
            print("Exiting the program.")
            break
        else:
            print("Please choose 0, 1, or 2.")


if __name__ == "__main__":
    main()