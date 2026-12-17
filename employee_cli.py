from database import (
    DB_FILE,
    db_get_employee,
    db_get_all_employees,
    db_create_employee,
    db_update_employee,
    db_delete_employee,
)

def get_valid_emp_id(prompt="Enter Employee ID (integer, e.g., 103): "):
    #Collect and validate an integer Employee ID.#
    while True:
        try:
            emp_id = int(input(prompt).strip())
            if emp_id <= 0:
                print("Error: Employee ID must be a positive integer.")
                continue
            return emp_id
        except ValueError:
            print("Invalid input! Please enter a numeric integer ID.")

def get_valid_date():
    #Collect and validate date inputs, returning an immutable tuple.#
    while True:
        try:
            year = int(input("Enter Joining Year (e.g., 2026): "))
            month = int(input("Enter Joining Month (1-12): "))
            day = int(input("Enter Joining Day (1-31): "))

            if not (1950 <= year <= 2100):
                print("Error: Please enter a valid year between 1950 and 2100.")
                continue
            if not (1 <= month <= 12):
                print("Error: Month must be between 1 and 12.")
                continue
            if not (1 <= day <= 31):
                print("Error: Day must be between 1 and 31.")
                continue

            return (year, month, day)  # Immutable tuple
        except ValueError:
            print("Invalid input! Please enter numeric values for Year, Month, and Day.")

def create_employee():
    #CREATE: Add a new employee record via the SQLite backend.#
    print("\n--- Add New Employee ---")
    emp_id = get_valid_emp_id()

    if db_get_employee(emp_id):
        print(f"Error: Employee ID '{emp_id}' already exists!")
        return

    name = input("Enter Full Name: ").strip()
    department = input("Enter Department: ").strip()

    while True:
        try:
            salary = float(input("Enter Annual Salary: "))
            if salary < 0:
                print("Error: Salary cannot be negative.")
                continue
            break
        except ValueError:
            print("Invalid input! Please enter a valid number for salary.")

    joining_date = get_valid_date()

    if db_create_employee(emp_id, name, department, salary, joining_date):
        print(f"Success: Employee '{name}' ({emp_id}) saved to {DB_FILE}!")
    else:
        print(f"Error: Could not insert employee ID '{emp_id}'.")

def read_all_employees():
    #READ: Display all employee records.#
    print("\n--- All Employee Records ---")
    records = db_get_all_employees()
    if not records:
        print("No records found in the directory.")
        return

    print(f"{'ID':<10} {'Name':<20} {'Department':<18} {'Salary':<12} {'Joining Date'}")
    print("-" * 75)
    for details in records:
        y, m, d = details["joining_date"]
        formatted_date = f"{y:04d}-{m:02d}-{d:02d}"
        print(f"{details['emp_id']:<10} {details['name']:<20} {details['department']:<18} ₹{details['salary']:<11,.2f} {formatted_date}")

def search_employee():
    #READ: Search and display a specific employee by ID.#
    print("\n--- Search Employee ---")
    emp_id = get_valid_emp_id("Enter Employee ID to search: ")
    details = db_get_employee(emp_id)

    if details:
        y, m, d = details["joining_date"]
        print(f"\nRecord Found for {emp_id}:")
        print(f"  Name         : {details['name']}")
        print(f"  Department   : {details['department']}")
        print(f"  Salary       : ₹{details['salary']:,.2f}")
        print(f"  Joining Date : {y:04d}-{m:02d}-{d:02d} (Type: {type(details['joining_date']).__name__})")
    else:
        print(f"Error: No employee found with ID '{emp_id}'.")

def update_employee():
    #UPDATE: Modify mutable fields and save changes to SQLite.#
    print("\n--- Update Employee Record ---")
    emp_id = get_valid_emp_id("Enter Employee ID to update: ")
    details = db_get_employee(emp_id)

    if not details:
        print(f"Error: Employee ID '{emp_id}' not found.")
        return

    print(f"Updating {details['name']} (Joining date tuple is immutable and locked).")
    print("1. Update Name")
    print("2. Update Department")
    print("3. Update Salary")
    print("4. Cancel")

    choice = input("Select field to update (1-4): ").strip()

    if choice == "1":
        new_name = input("Enter new Name: ").strip()
        db_update_employee(emp_id, "name", new_name)
        print("Name updated and saved!")
    elif choice == "2":
        new_dept = input("Enter new Department: ").strip()
        db_update_employee(emp_id, "department", new_dept)
        print("Department updated and saved!")
    elif choice == "3":
        try:
            new_salary = float(input("Enter new Salary: "))
            if new_salary >= 0:
                db_update_employee(emp_id, "salary", new_salary)
                print("Salary updated and saved!")
            else:
                print("Error: Salary cannot be negative.")
        except ValueError:
            print("Invalid input! Update cancelled.")
    elif choice == "4":
        print("Update cancelled.")
    else:
        print("Invalid choice.")

def delete_employee():
    #DELETE: Remove an employee record from SQLite.#
    print("\n--- Delete Employee Record ---")
    emp_id = get_valid_emp_id("Enter Employee ID to delete: ")
    details = db_get_employee(emp_id)

    if details:
        confirm = input(f"Are you sure you want to delete {details['name']} ({emp_id})? (yes/no): ").strip().lower()
        if confirm == "yes":
            db_delete_employee(emp_id)
            print(f"Success: Record for '{details['name']}' deleted from database.")
        else:
            print("Deletion cancelled.")
    else:
        print(f"Error: Employee ID '{emp_id}' not found.")

def main():
    while True:
        print("\n==========================================")
        print("      11 EMPLOYEE DIRECTORY MANAGER       ")
        print("==========================================")
        print("1. Add New Employee (Create)")
        print("2. View All Employees (Read)")
        print("3. Search Employee by ID (Read)")
        print("4. Update Employee Details (Update)")
        print("5. Delete Employee Record (Delete)")
        print("6. Exit")
        print("==========================================")

        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            create_employee()
        elif choice == "2":
            read_all_employees()
        elif choice == "3":
            search_employee()
        elif choice == "4":
            update_employee()
        elif choice == "5":
            delete_employee()
        elif choice == "6":
            print(f"All changes saved to {DB_FILE}. Goodbye!")
            break
        else:
            print("Invalid selection. Please choose a number from 1 to 6.")

if __name__ == "__main__":
    main()
