# Sri Lanka Rainfall Explorer

Which month typically had the most rain in Colombo, Jaffna, and Trincomalee? This small Python project compares monthly rainfall averages from three Sri Lankan weather stations. It reshapes a source table, checks the measurements, and generates a chart and two CSVs.

![A line chart showing Colombo peaking in May, Jaffna in November, and Trincomalee in December.](preview/rainfall-by-station.svg)

## Findings

| Station | Wettest month in the 1961–1990 averages | Average rainfall |
| --- | --- | ---: |
| Colombo | May | 392.4 mm |
| Jaffna | November | 336.1 mm |
| Trincomalee | December | 364.5 mm |

Colombo peaked earlier in the year. In May it averaged 392.4 mm, while Jaffna averaged 46.7 mm and Trincomalee averaged 50.2 mm. The values describe the 1961–1990 baseline at the three stations. They show historical seasonality rather than current weather or a national average.

## Run locally

Use Python 3.10 or newer.

```sh
python -m pip install -r requirements.txt
python explore.py
```

The script creates `results/rainfall-by-station.svg`, `results/monthly-rainfall.csv` and `results/station-summary.csv`. To compare just two stations, run:

```sh
python explore.py --stations Colombo Jaffna --output-dir results/west-and-north
```

The script uses pandas to turn one row per month into one row per station and month. It verifies that all twelve months are present and that rainfall values are finite and nonnegative, then uses ReportLab to draw the chart. Open the monthly CSV to compare the raw numbers with the chart.

## Data source

`data/monthly-normals.csv` is a 36-measurement extract transcribed from the 1961–1990 average column for Colombo, Jaffna, and Trincomalee. Each measurement is in millimetres. The statistical abstract credits Sri Lanka’s Department of Meteorology. [Department of Census and Statistics, Statistical Abstract 2024, Table 1.6](https://www.statistics.gov.lk/abstract2024/CHAP1/1.6.pdf)
