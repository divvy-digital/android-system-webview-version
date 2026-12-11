#!/usr/bin/env python3
"""
Prepare a webview apk file for use by the Launcher.

Usage:

    python lib/process_file.py <apk filename>

Example output:

    input = com.google.android.webview_160.0.8195.35-819503513_minAPI32_arm64-v8a_armeabi-v7a.apk
    output = com.google.android.webview_160.0.8195.35-819503513_minAPI32_arm64-v8a_armeabi-v7a.apk
    version = 160.0.8195.35
    ----
    {
    "revision": "160.0.8195.35",
    "hash": "094c3ad342caed629d3eb98e99073599",
    "apk_file": "https://android-system-webview-apk.s3.us-west-2.amazonaws.com/com.google.android.webview_160.0.8195.35-819503513_minAPI32_arm64-v8a_armeabi-v7a.apk",
    "size": 263051039
    }
    ----
    Uploading file to s3...
    Done.

Description

Given the name of input apk file downloaded from APKMirror, this script renames the file to avoid characters that prevent installation by the launcher,
prepares the required metadata as a JSON document, and uploads the apk file to the s3 bucket (``BUCKET_NAME``).
"""

import json
import re
import sys
import os
import hashlib
from urllib.parse import urljoin
from upload import upload_file

APK_FILE_BASE_URL = "https://android-system-webview-apk.s3.us-west-2.amazonaws.com"
BUCKET_NAME = "android-system-webview-apk"
RENAME_PATTERN = r"[(),_]+"
REPLACEMENT = "_"

VERSION_PATTERN = r"(\d+\.\d+\.\d+\.\d+)"

def process_filename(filename: str) -> str:
    filename = re.sub(RENAME_PATTERN, REPLACEMENT, filename)
    filename = filename.replace("_apkmirror.com", "")
    filename = filename.replace("_nodpi", "")

    return filename


def version_string(filename):
    match = re.search(VERSION_PATTERN, filename)

    if not match:
        print("Unable to extract version string", file=sys.stderr)
        sys.exit(2)

    return match.group(0)


def main():
    sys.argv.pop(0)

    if len(sys.argv) == 0:
        print("Missing file argument", file=sys.stderr)
        sys.exit(1)

    filepath = sys.argv.pop()

    if not os.path.isfile(filepath):
        print("File does not exist or is not regular file", file=sys.stderr)
        sys.exit(1)

    dirname = os.path.dirname(filepath)
    filename = os.path.basename(filepath)

    version = version_string(filename)

    renamed_basename = process_filename(filename)
    renamed = os.path.join(dirname, renamed_basename)

    if renamed != filepath:
        os.rename(filepath, renamed)

    with open(renamed, "rb") as f:
        md5_hash = hashlib.file_digest(f, "md5").hexdigest()

    print("input =", filepath)
    print("output =", renamed)
    print("version =", version)
    print("----")

    print(
        json.dumps(
            {
                "revision": version,
                "hash": md5_hash,
                "apk_file": urljoin(APK_FILE_BASE_URL, renamed_basename),
                "size": os.stat(renamed).st_size,
            },
            indent=2,
        )
    )

    print("----")
    print("Uploading file to s3...")
    try:
        upload_file(bucket=BUCKET_NAME, file_name=renamed, object_name=renamed_basename)
    except Exception as e:
        print(f"Error uploading file: {e}", file=sys.stderr)
        sys.exit(3)
    else:
        print("Done.")



if __name__ == "__main__":
    main()
