
import json

# Dataset folder
folder = "data"

files = [
    "restaurants.json",
    "dishes.json",
    "intents.json"
]

for file in files:

    print("\n" + "=" * 50)
    print("FILE:", file)
    print("=" * 50)

    path = folder + "/" + file

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("Data type:", type(data).__name__)

    if isinstance(data, list):
        print("Total records:", len(data))

        if len(data) > 0:
            print("First record:")
            print(json.dumps(data[0], indent=4, ensure_ascii=False))

    elif isinstance(data, dict):
        print("Top-level keys:", list(data.keys()))

        for key, value in data.items():
            if isinstance(value, list):
                print(key, "count:", len(value))

                if value:
                    print("First record:")
                    print(json.dumps(value[0], indent=4, ensure_ascii=False))
                break

# Display dataset documentation
print("\n" + "=" * 50)
print("DATASET README")
print("=" * 50)

with open("data/README.md", "r", encoding="utf-8") as f:
    print(f.read())
