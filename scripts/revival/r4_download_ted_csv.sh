#!/usr/bin/env bash
# Download official TED contract-award-notice CSV files (EU Open Data Portal, dataset "ted-csv"), 2012-2023.
set -e; D=${TEDCSV_DIR:-tedcsv}; mkdir -p "$D"
for y in $(seq 2012 2023); do curl -sL -o "$D/can_$y.zip" "https://data.europa.eu/api/hub/store/data/ted-contract-award-notices-$y.zip"; done
