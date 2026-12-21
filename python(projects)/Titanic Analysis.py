# Fictional sample for practice
passengers = [
    {"name": "A", "class": 1, "survived": 1},
    {"name": "B", "class": 3, "survived": 0},
    {"name": "C", "class": 2, "survived": 1},
    {"name": "D", "class": 3, "survived": 0},
    {"name": "E", "class": 1, "survived": 1}
]

survived = 0
class_data = {}

for p in passengers:
    survived += p["survived"]
    pclass = p["class"]

    if pclass not in class_data:
        class_data[pclass] = [0, 0]

    class_data[pclass][0] += p["survived"]
    class_data[pclass][1] += 1

print("Total Passengers:", len(passengers))
print("Survived:", survived)
print("Survival Rate:", round(survived / len(passengers) * 100, 2), "%")

for pclass, (count, total) in sorted(class_data.items()):
    print("Class", pclass, "Survival Rate:", round(count / total * 100, 2), "%")