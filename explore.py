import argparse
from calendar import month_abbr, month_name
from math import ceil
from pathlib import Path

import pandas as pd
from reportlab.graphics import renderSVG
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Circle, Drawing, Line, Rect, String
from reportlab.lib.colors import HexColor


DATA = Path(__file__).resolve().parent / "data" / "monthly-normals.csv"
MONTHS = tuple(month_name[1:])
COLORS = {"Colombo": "#67e7f4", "Jaffna": "#c2a3ff", "Trincomalee": "#f5bd72"}
STATIONS = tuple(COLORS)
DASHES = {"Colombo": None, "Jaffna": (8, 3), "Trincomalee": (2, 3)}


def read_rainfall(path: Path) -> pd.DataFrame:
    """Check the source table and convert it to one row per station and month."""
    wide = pd.read_csv(path)
    expected_columns = {"month", *STATIONS}
    if set(wide.columns) != expected_columns:
        raise ValueError("The rainfall file must contain a month column and all three stations.")

    wide["month"] = wide["month"].str.strip()
    if len(wide) != len(MONTHS) or set(wide["month"]) != set(MONTHS):
        raise ValueError("The rainfall file must contain each month exactly once.")

    tidy = wide.melt(id_vars="month", var_name="station", value_name="rainfall_mm")
    tidy["rainfall_mm"] = pd.to_numeric(tidy["rainfall_mm"], errors="coerce")
    if not tidy["rainfall_mm"].between(0, float("inf"), inclusive="left").all():
        raise ValueError("All monthly rainfall values must be finite, non-negative numbers.")

    tidy["month_number"] = tidy["month"].map({name: number for number, name in enumerate(MONTHS, 1)})
    return tidy.sort_values(["station", "month_number"], ignore_index=True)


def summarize(rainfall: pd.DataFrame) -> pd.DataFrame:
    """Find the wettest month and its average rainfall at each station."""
    peak_rows = rainfall.groupby("station", sort=False)["rainfall_mm"].idxmax()
    peaks = rainfall.loc[peak_rows, ["station", "month", "rainfall_mm"]]
    return peaks.rename(columns={"month": "wettest_month", "rainfall_mm": "wettest_month_mm"})


def draw_chart(rainfall: pd.DataFrame, peaks: pd.DataFrame, path: Path) -> None:
    background = HexColor("#101821")
    text = HexColor("#eaf2fa")
    muted = HexColor("#b0bfcd")
    grid = HexColor("#344350")

    drawing = Drawing(800, 435)
    drawing.add(Rect(0, 0, 800, 435, fillColor=background, strokeColor=None))
    drawing.add(String(
        45, 378, "When does the rain peak?", fontName="Helvetica-Bold", fontSize=30, fillColor=text,
    ))
    drawing.add(String(
        45, 351, "Sri Lankan weather stations · Monthly averages for 1961–1990",
        fontSize=14, fillColor=muted,
    ))
    drawing.add(String(45, 286, "Average monthly rainfall (mm)", fontSize=12, fillColor=muted))

    stations = list(rainfall.groupby("station", sort=False))
    plot = LinePlot()
    plot.x, plot.y, plot.width, plot.height = 85, 82, 650, 176
    plot.data = [list(zip(values["month_number"], values["rainfall_mm"])) for _, values in stations]
    plot.xValueAxis.valueMin, plot.xValueAxis.valueMax = 1, 12
    plot.xValueAxis.visible = False

    y_max = ceil((rainfall["rainfall_mm"].max() + 15) / 100) * 100
    plot.yValueAxis.valueMin, plot.yValueAxis.valueMax = 0, y_max
    plot.yValueAxis.valueStep = 100
    plot.yValueAxis.visibleAxis = False
    plot.yValueAxis.visibleTicks = False
    plot.yValueAxis.visibleGrid = True
    plot.yValueAxis.gridStrokeColor = grid
    plot.yValueAxis.gridStrokeWidth = 0.75
    plot.yValueAxis.labels.fontSize = 11
    plot.yValueAxis.labels.fillColor = muted
    plot.yValueAxis.labels.dx = -6

    for index, (station, _) in enumerate(stations):
        color = HexColor(COLORS[station])
        dashes = DASHES[station]
        plot.lines[index].strokeColor = color
        plot.lines[index].strokeWidth = 2.8
        plot.lines[index].strokeDashArray = dashes
        legend_x = 45 + index * 163
        drawing.add(Line(
            legend_x, 321, legend_x + 26, 321, strokeWidth=2.8, strokeColor=color, strokeDashArray=dashes,
        ))
        drawing.add(String(legend_x + 34, 317, station, fontSize=13, fillColor=text))

    drawing.add(plot)
    for number, abbreviation in enumerate(month_abbr[1:]):
        x = plot.x + number * plot.width / 11
        drawing.add(String(x, 60, abbreviation, fontSize=11, textAnchor="middle", fillColor=muted))

    for peak in peaks.itertuples(index=False):
        x = plot.x + MONTHS.index(peak.wettest_month) * plot.width / 11
        y = plot.y + peak.wettest_month_mm * plot.height / y_max
        drawing.add(Circle(
            x, y, 4.8, fillColor=background, strokeColor=HexColor(COLORS[peak.station]), strokeWidth=2,
        ))

    drawing.add(String(
        45, 24, "Source: Sri Lanka Department of Census and Statistics, Statistical Abstract 2024, Table 1.6.",
        fontSize=9.5, fillColor=muted,
    ))
    svg = renderSVG.drawToString(drawing, fontHacks={
        "Helvetica-Bold": {"family": "Arial, sans-serif", "weight": "700"},
        "Times-Roman": {"family": "Arial, sans-serif"},
    })
    svg = svg.replace("<title>...</title>", "<title>When does the rain peak?</title>")
    svg = svg.replace(
        "<desc>...</desc>",
        "<desc>A line chart comparing historical monthly rainfall at Sri Lankan weather stations.</desc>",
    )
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare historical rainfall at Sri Lankan weather stations.")
    parser.add_argument("--stations", nargs="+", choices=STATIONS, default=STATIONS)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()

    rainfall = read_rainfall(DATA)
    rainfall = rainfall[rainfall["station"].isin(args.stations)]
    peaks = summarize(rainfall)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rainfall.to_csv(args.output_dir / "monthly-rainfall.csv", index=False)
    peaks.to_csv(args.output_dir / "station-summary.csv", index=False)
    draw_chart(rainfall, peaks, args.output_dir / "rainfall-by-station.svg")

    print(peaks.to_string(index=False))
    print(f"\nChart and CSV files saved in {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
