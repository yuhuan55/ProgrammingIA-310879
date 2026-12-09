import functions as fn


def register_menu():
    print("\n=== Register New User ===")
    user_id = input("Choose a User ID: ").strip()
    ic_number = input("Enter 12-digit IC number (no dashes): ").strip()
    ok, message = fn.register_user(user_id, ic_number)
    print(" ", message)


def login_menu():
    print("\n=== Login ===")
    for attempt in range(3):
        user_id = input("User ID: ").strip()
        password = input("Password (last 4 digits of IC): ").strip()
        if fn.authenticate_user(user_id, password):
            print(f"  Login successful. Welcome, {user_id}!")
            return user_id
        print(f"  Invalid credentials. Attempts left: {2 - attempt}")
    return None


def tax_calculator(user_id):
    print("\n=== Tax Calculation ===")
    income = fn.get_positive_float("Annual income (RM): ")
    relief = fn.get_positive_float("Total eligible tax relief (RM): ")
    results = fn.calculate_tax(income, relief)
    fn.display_result(results)
    if input("Save this record? (yes/no): ").strip().lower() == "yes":
        record = fn.build_record(user_id, None, results)
        print("  Record as dictionary:", record)
        if fn.save_records([record]):
            print("  Record saved to tax_records.csv")

def tax_menu(user_id):
    while True:
        print(f"\n--- Tax Menu (user: {user_id}) ---")
        print("1. Calculate income tax")
        print("2. View my saved records")
        print("3. View all records (incl. test cases)")
        print("4. Run & save 5 test cases (T01-T05)")
        print("5. Logout")
        choice = input("Select option: ").strip()
        if choice == "1":
            tax_calculator(user_id)
        elif choice == "2":
            fn.display_records(fn.load_records(user_id))
        elif choice == "3":
            fn.display_records(fn.load_records())
        elif choice == "4":
            fn.display_records(fn.run_test_cases())
        elif choice == "5":
            print("  Logged out.")
            break
        else:
            print("  Invalid option, please choose 1-5.")


def main():
    while True:
        print("\n===== Malaysian Tax Input Program =====")
        print("1. Register\n2. Login\n3. Exit")
        choice = input("Select option: ").strip()
        if choice == "1":
            register_menu()
        elif choice == "2":
            user_id = login_menu()
            if user_id:
                tax_menu(user_id)
            else:
                print("  Too many failed attempts.")
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("  Invalid option, please choose 1-3.")


if __name__ == "__main__":
    main()
