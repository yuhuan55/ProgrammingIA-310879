import os
import pandas as pd

USERS_FILE = "users.csv"
RECORDS_FILE = "tax_records.csv"
YEAR_OF_ASSESSMENT = 2026
REBATE_AMOUNT = 400.00
REBATE_LIMIT = 35000.00

TAX_BANDS = [
    (5000, 0.00),
    (20000, 0.01),
    (35000, 0.03),
    (50000, 0.06),
    (70000, 0.11),
    (100000, 0.19),
    (400000, 0.25),
    (600000, 0.26),
    (2000000, 0.28),
    (float("inf"), 0.30),
]

USER_COLUMNS = ["User ID", "IC Number"]
RECORD_COLUMNS = ["User ID", "Test Case ID", "Year of Assessment", "Annual Income",
                  "Total Tax Relief", "Chargeable Income", "Tax Before Rebate",
                  "Tax Rebate", "Final Tax Payable"]

def validate_user_id(user_id):
    return 3 <= len(user_id) <= 20 and user_id.replace("_", "").isalnum()


def validate_ic(ic_number):
    return len(ic_number) == 12 and ic_number.isdigit()


def get_positive_float(prompt):
    while True:
        try:
            value = float(input(prompt).replace(",", "").strip())
            if value < 0:
                print("  Error: value cannot be negative.")
                continue
            return value
        except ValueError:
            print("  Error: please enter a valid number (e.g. 50000).")

def load_users():
    if not os.path.exists(USERS_FILE):
        return pd.DataFrame(columns=USER_COLUMNS)
    try:
        return pd.read_csv(USERS_FILE, dtype=str)
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return pd.DataFrame(columns=USER_COLUMNS)


def register_user(user_id, ic_number):
    if not validate_user_id(user_id):
        return False, "User ID must be 3-20 letters/digits/underscore."
    if not validate_ic(ic_number):
        return False, "IC number must be exactly 12 digits."
    users = load_users()
    if user_id in users["User ID"].values:
        return False, "User ID already exists."
    new_user = {"User ID": user_id, "IC Number": ic_number}
    users = pd.concat([users, pd.DataFrame([new_user])], ignore_index=True)
    users.to_csv(USERS_FILE, index=False)
    return True, "Registration successful."


def authenticate_user(user_id, password):
    users = load_users()
    match = users[users["User ID"] == user_id]
    if match.empty:
        return False
    return str(match.iloc[0]["IC Number"])[-4:] == password

def calculate_chargeable_income(annual_income, total_relief):
    return max(annual_income - total_relief, 0.0)


def calculate_tax_before_rebate(chargeable_income):
    tax = 0.0
    lower = 0.0
    for upper, rate in TAX_BANDS:
        if chargeable_income > lower:
            taxable_in_band = min(chargeable_income, upper) - lower
            tax += taxable_in_band * rate
        lower = upper
    return round(tax, 2)


def calculate_rebate(chargeable_income):
    return REBATE_AMOUNT if chargeable_income <= REBATE_LIMIT else 0.0


def calculate_tax(annual_income, total_relief):
    chargeable = calculate_chargeable_income(annual_income, total_relief)
    tax_before = calculate_tax_before_rebate(chargeable)
    rebate = calculate_rebate(chargeable)
    final_tax = max(tax_before - rebate, 0.0)
    return [annual_income, total_relief, round(chargeable, 2),
            tax_before, rebate, round(final_tax, 2)]

def build_record(user_id, test_case_id, results):
    values = [user_id, test_case_id, YEAR_OF_ASSESSMENT] + results
    return dict(zip(RECORD_COLUMNS, values))


def save_records(record_list):
    new_df = pd.DataFrame(record_list, columns=RECORD_COLUMNS)
    try:
        if os.path.exists(RECORDS_FILE):
            old_df = pd.read_csv(RECORDS_FILE, dtype={"Test Case ID": str})
            new_df = pd.concat([old_df, new_df], ignore_index=True)
        new_df.to_csv(RECORDS_FILE, index=False)
        return True
    except (PermissionError, pd.errors.ParserError) as error:
        print(f"  Error saving records: {error}")
        return False


def load_records(user_id=None):
    if not os.path.exists(RECORDS_FILE):
        print("  No records file found yet.")
        return None
    try:
        df = pd.read_csv(RECORDS_FILE, dtype={"Test Case ID": str})
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        print("  Records file is empty or corrupted.")
        return None
    if user_id is not None:
        df = df[df["User ID"] == user_id]
    return df


def display_records(df):
    if df is None or df.empty:
        print("  No records to display.")
        return
    money_cols = RECORD_COLUMNS[3:]
    out = df.copy()
    for col in money_cols:
        out[col] = out[col].map(lambda x: f"{x:,.2f}")
    out["Test Case ID"] = out["Test Case ID"].fillna("-")
    print(out.to_string(index=False))


def display_result(results):
    labels = RECORD_COLUMNS[3:]
    print("\n----- Tax Calculation Result (YA 2026) -----")
    for label, value in zip(labels, results):
        print(f"{label:<20}: RM {value:>12,.2f}")
    print("--------------------------------------------")

TEST_CASES = [("T01", 9000, 9000), ("T02", 40000, 9000), ("T03", 65000, 14000),
              ("T04", 120000, 18000), ("T05", 83000, 12000)]


def run_test_cases(user_id="TESTCASE"):
    existing = load_records() if os.path.exists(RECORDS_FILE) else None
    done = set(existing["Test Case ID"].dropna()) if existing is not None else set()
    records = []
    for case_id, income, relief in TEST_CASES:
        if case_id in done:
            continue
        records.append(build_record(user_id, case_id, calculate_tax(income, relief)))
    if records:
        save_records(records)
    return load_records()


