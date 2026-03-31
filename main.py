import os
from datetime import datetime

def create_attendance_file():
    today = datetime.now().strftime("%d-%m-%Y")
    folder = "attendance"
    file_path = os.path.join(folder, f"attendance_{today}.csv")

    if not os.path.exists(file_path):
        with open(file_path, "w") as f:
            f.write("StudentID,Name,Department,Date,Time\n")

    return file_path, today

def get_student_details(student_id):
    try:
        with open("students.csv", "r") as f:
            lines = f.readlines()

            for line in lines[1:]:
                line = line.strip()
                if not line:
                    continue

                parts = line.split(",")

                if len(parts) >= 3:
                    file_id = parts[0].strip()
                    name = parts[1].strip()
                    dept = parts[2].strip()

                    if student_id.strip() == file_id:
                        return name, dept

    except FileNotFoundError:
        print("❌ students.csv not found!")

    return None, None

def is_already_marked(student_id, file_path):
    if not os.path.exists(file_path):
        return False

    with open(file_path, "r") as f:
        records = f.readlines()[1:]

        for record in records:
            record = record.strip()
            if not record:
                continue

            parts = record.split(",")

            if student_id.strip() == parts[0].strip():
                return True

    return False

def mark_attendance(file_path, student_id, name, dept, today):
    current_time = datetime.now().strftime("%H:%M:%S")

    with open(file_path, "a") as f:
        f.write(f"{student_id},{name},{dept},{today},{current_time}\n")

def view_attendance(file_path):
    if not os.path.exists(file_path):
        print("❌ No attendance file found for today.")
        return

    with open(file_path, "r") as f:
        lines = f.readlines()

    if len(lines) <= 1:
        print("ℹ No attendance has been marked yet.")
        return

    print("\nToday's Attendance:")
    print("-" * 50)
    for line in lines:
        print(line.strip())
    print("-" * 50)

# MAIN PROGRAM
file_path, today = create_attendance_file()

while True:
    print("\n===== SMART ATTENDANCE SYSTEM =====")
    print("1. Mark Attendance")
    print("2. View Today's Attendance")
    print("3. Exit")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        student_id = input("Enter Student ID: ").strip()

        name, dept = get_student_details(student_id)

        if name is None:
            print("❌ Student ID not found!")
            continue

        print("\nStudent Found:")
        print("Name:", name)
        print("Department:", dept)

        if is_already_marked(student_id, file_path):
            print("⚠ Attendance already marked for", name)
        else:
            confirm = input("Mark attendance? (yes/no): ").strip().lower()

            if confirm == "yes":
                mark_attendance(file_path, student_id, name, dept, today)
                print("✅ Attendance marked for", name)
            else:
                print("ℹ Attendance not marked.")

    elif choice == "2":
        view_attendance(file_path)

    elif choice == "3":
        print("Attendance session ended.")
        break

    else:
        print("❌ Invalid choice! Please enter 1, 2, or 3.")