#!/bin/sh
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
# Build report.pdf from report.md. Needs pandoc and tectonic (brew install pandoc tectonic).
cd "$(dirname "$0")"
pandoc report.md --citeproc --lua-filter=keep-tables.lua --pdf-engine=tectonic \
  -V mainfont="Palatino" -V sansfont="Helvetica Neue" -V colorlinks=true -o report.pdf
