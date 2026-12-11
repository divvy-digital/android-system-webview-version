import json
import os
import sys
from jinja2 import Environment, PackageLoader
from glob import glob

FIXED_FILE_SORT = {
    "stable.json": 0,
    "None.json": 1,
    "canva.json": 2,
    "alpha.json": 3,
}

env = Environment(loader=PackageLoader("version_table"))


def list_json_files_sorted():
    items = glob("*.json")

    def key_func(item):
        if item in FIXED_FILE_SORT:
            return str(FIXED_FILE_SORT[item])

        return item

    return sorted(items, key=key_func)

def version_file_description(version_filename):
    try:
        with open(version_filename, 'r') as f:
            contents = json.load(f)
    except FileNotFoundError as e:
        print("Invalid file name", version_filename, file=sys.stderr)
        return None
    else:
        basename = os.path.basename(version_filename)
        contents['filename'] = basename
        contents['channel'] = os.path.splitext(basename)[0]

        return contents

if __name__ == "__main__":
    filenames = list_json_files_sorted()

    version_file_descriptions = [ x for x in (
        version_file_description(version_filename) for version_filename in filenames
    ) if x is not None]

    print(
        env.get_template('version_table.md.jinja').render(version_files=version_file_descriptions)
    )
