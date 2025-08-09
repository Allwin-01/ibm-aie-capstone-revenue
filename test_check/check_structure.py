import os

# Expected files and directories
required_items = [
    "app.py",
    "requirements.txt",
    "Dockerfile",
    os.path.join("templates", "index.html"),
    os.path.join("static", "css", "style.css")
]

print("\n📁 File Structure Validation Results:\n")

# Check each required path
for item in required_items:
    full_path = os.path.join(os.getcwd(), item)
    if os.path.exists(full_path):
        print(f"✅ Found: part_3/{item}")
    else:
        print(f"❌ Missing: part_3/{item}")
