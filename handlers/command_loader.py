import os
import importlib

def load_commands(tree):
    print("📂 Scanning commands folder...")

    loaded = 0

    for filename in os.listdir("./commands"):
        if filename.endswith(".py"):
            module_name = filename[:-3]

            print(f"📄 Found: {module_name}.py")

            module = importlib.import_module(f"commands.{module_name}")

            if hasattr(module, "setup"):
                print(f"✅ Loading command: {module_name}")
                module.setup(tree)
                loaded += 1
            else:
                print(f"⚠️ Skipped {module_name} (no setup() function)")

    print(f"🎉 Finished loading {loaded} command module(s).")