import argparse
import re
from pathlib import Path

ASM_DIR = Path("build/R6ME5Z/asm")
CONFIG_FILE = Path("configure.py")

parser = argparse.ArgumentParser()
parser.add_argument(
    "--write",
    action="store_true",
    help="write generated objects into configure.py",
)
args = parser.parse_args()

config_text = CONFIG_FILE.read_text()

# Locate the Game library's object list.
game_start = config_text.index('"lib": "Game"')
objects_start = config_text.index('"objects": [', game_start)

content_start = config_text.index("\n", objects_start) + 1
content_end = config_text.index("        ],", content_start)

existing_objects = config_text[content_start:content_end]

# Recover existing classifications.
pattern = r'Object\((Matching|NonMatching|Equivalent),\s*"([^"]+)"'

statuses = {
    name: status
    for status, name in re.findall(pattern, existing_objects)
}

# Generate declarations from assembly files.
generated = []

for asm_file in sorted(ASM_DIR.glob("auto_*.s")):
    name = asm_file.stem
    status = statuses.get(name, "NonMatching")

    generated.append(
        f'            Object({status}, "{name}", '
        f'source="{name}.c"),'
    )

new_objects = "\n".join(generated) + "\n"

print(f"Discovered {len(generated)} Game objects.")
print(f"Preserved {sum(s == 'Matching' for s in statuses.values())} matching classifications.")

if args.write:
    updated_config = (
        config_text[:content_start]
        + new_objects
        + config_text[content_end:]
    )

    CONFIG_FILE.write_text(updated_config)
    print("Updated configure.py.")
else:
    print("Dry run: configure.py was not modified.")
    print("Run with --write to apply changes.")
