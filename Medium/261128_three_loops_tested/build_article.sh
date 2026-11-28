#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
pandoc article.md --standalone --embed-resources --css=article.css --metadata pagetitle='The Three Loops, Tested' -o article.html
