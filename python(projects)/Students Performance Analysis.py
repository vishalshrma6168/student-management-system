students = [
    {"name": "A", "marks": 85, "attendance": 95},
    {"name": "B", "marks": 72, "attendance": 85},
    {"name": "C", "marks": 45, "attendance": 65},
    {"name": "D", "marks": 90, "attendance": 98},
    {"name": "E", "marks": 38, "attendance": 55}
]

total_marks = 0
passed = 0

for student in students:
    total_marks += student["marks"]

    if student["marks"] >= 40:
        result = "Pass"
        passed += 1
    else:
        result = "Fail"

    print(student["name"], student["marks"], result)

print("\nAverage Marks:", round(total_marks / len(students), 2))
print("Passed:", passed)
print("Failed:", len(students) - passed)
print("Top Student:", max(students, key=lambda s: s["marks"])["name"])
print("Pass Percentage:", passed / len(students) * 100, "%")