import os

root_dir = '.'  # You can replace this with the full path if needed
json_files = []

for dirpath, dirnames, filenames in os.walk(root_dir):
    for file in filenames:
        if file.endswith('.json'):
            full_path = os.path.join(dirpath, file)
            json_files.append(full_path)

if json_files:
    print("Found JSON files:")
    for file in json_files:
        print(file)
else:
    print("No JSON files found.")
