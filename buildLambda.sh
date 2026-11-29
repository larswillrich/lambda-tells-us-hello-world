#!/usr/bin/env bash
# Packages helloworld.py into helloworld/helloworld.zip.
#
# No third-party dependencies are bundled: boto3 is provided by the AWS Lambda
# Python runtime and json is part of the standard library.
set -euo pipefail

cd "$(dirname "$0")"

mkdir -p helloworld
rm -f helloworld/helloworld.zip
zip -j9 helloworld/helloworld.zip helloworld.py
