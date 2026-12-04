#!/bin/bash
cd /home/user/zdata/us
for y in 2012 2013 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025; do
  f=FY${y}_All_Contracts_Full_20261106.zip
  until grep -q "$f" raw/dl.log; do sleep 5; done
  python3 -I /tmp/claude-0/s/850753382021/scratchpad/us_scripts/extract.py raw/$f parquet tmpcsv && rm raw/$f && echo "EXTRACTED $y" || echo "FAILED $y"
done
echo ALLDONE
