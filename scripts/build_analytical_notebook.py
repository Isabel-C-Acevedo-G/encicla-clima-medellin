"""Build notebooks/analytical_report.ipynb for EV09."""
from pathlib import Path

import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(text: str) -> None:
    cells.append(nbf.v4.new_markdown_cell(text))


def code(text: str) -> None:
    cells.append(nbf.v4.new_code_cell(text))


md(
    """# Analytical report — Bike sharing demand and weather (EV09)

**Project:** Capital Bikeshare hourly demand vs weather (Washington D.C., 2011–2012)  
**Student:** Isabel Cristina Acevedo Guirales · **Group:** 3169901  
**Evidence:** GA1-220501094-01-AA1-EV09  

**Analytical question:** How are temperature, humidity and weather conditions related to hourly bike-sharing demand in Washington D.C. (2011–2012), and in which hours and day types (working day vs weekend/holiday) is that relationship strongest?

**Analysis type:** descriptive and diagnostic.

**Subquestions**
1. How is hourly demand distributed?
2. How does the hourly profile change by day type?
3. What is the relationship between temperature and demand?
4. How does demand vary with humidity and weather situation?
5. In which segments is the weather effect most visible?
"""
)

md("## Moment 3 — Load and validate processed data")

code(
    """from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style='whitegrid', context='notebook')
plt.rcParams['figure.figsize'] = (10, 5)

ROOT = Path('..').resolve()
DATA = ROOT / 'data' / 'processed' / 'bike_sharing_hourly.csv'
FIG = ROOT / 'reports' / 'figures'
FIG.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA, parse_dates=['datetime', 'date'])
print('shape:', df.shape)
print(df.dtypes)
df.info()
assert df.shape[0] == 17379
assert df['total_rentals'].isna().sum() == 0
df.head()
"""
)

md(
    """### Data dictionary

| Variable | Description | Pandas dtype | Statistical type | Unit |
| --- | --- | --- | --- | --- |
| datetime | Timestamp | datetime64 | temporal | — |
| hour | Hour of day | int64 | discrete quantitative | 0-23 |
| day_type | Working day or weekend/holiday | object | nominal qualitative | category |
| weather | Weather situation | object | ordinal qualitative | category |
| temp_c | Temperature | float64 | continuous quantitative | °C |
| humidity_pct | Relative humidity | float64 | continuous quantitative | % |
| windspeed | Wind speed | float64 | continuous quantitative | dataset units |
| total_rentals | Rentals in the hour | int64 | discrete quantitative | bikes/hour |
| is_peak_hour | Peak-hour flag (7-9, 16-18) | int64 | nominal binary | 0/1 |
| is_workingday | Working-day flag | int64 | nominal binary | 0/1 |
"""
)

md("## Moment 4 — Univariate analysis")

code(
    """numeric_cols = ['total_rentals', 'temp_c', 'humidity_pct', 'windspeed']
uni = df[numeric_cols].describe().T
display(uni)

print('\\nWeather frequencies:')
display(df['weather'].value_counts())
display(df['weather'].value_counts(normalize=True).mul(100).round(2))

print('\\nDay type frequencies:')
display(df['day_type'].value_counts())
"""
)

md(
    "Interpretation: mean rentals (189.46) exceed the median (142), so demand is right-skewed. Clear weather dominates (65.67%). Working-day hours are the majority (11,865 vs 5,514)."
)

code(
    """fig, ax = plt.subplots()
ax.hist(df['total_rentals'], bins=40, color='#1f77b4', edgecolor='white')
ax.set_title('Distribution of hourly bike rentals')
ax.set_xlabel('Total rentals per hour (bikes)')
ax.set_ylabel('Frequency (hours)')
fig.tight_layout()
fig.savefig(FIG / 'rentals_histogram.png', dpi=150)
plt.show()
"""
)

md("## Moment 5 — Bivariate and segment analysis")

code(
    """corr_temp = df['temp_c'].corr(df['total_rentals'])
corr_hum = df['humidity_pct'].corr(df['total_rentals'])
corr_wind = df['windspeed'].corr(df['total_rentals'])
print(f'corr(temp_c, total_rentals) = {corr_temp:.3f}')
print(f'corr(humidity_pct, total_rentals) = {corr_hum:.3f}')
print(f'corr(windspeed, total_rentals) = {corr_wind:.3f}')

by_weather = (
    df.groupby('weather')['total_rentals']
      .agg(mean='mean', median='median', n='count')
      .sort_values('mean', ascending=False)
)
display(by_weather.round(2))

by_hour_day = df.groupby(['hour', 'day_type'], as_index=False)['total_rentals'].mean()
peak = df[df['is_peak_hour'] == 1]['total_rentals'].mean()
off = df[df['is_peak_hour'] == 0]['total_rentals'].mean()
working_peak = df[(df['is_workingday'] == 1) & (df['is_peak_hour'] == 1)]['total_rentals'].mean()
print(f'peak mean={peak:.2f} | off-peak mean={off:.2f} | working-peak mean={working_peak:.2f}')

top_hours = df.groupby('hour')['total_rentals'].mean().sort_values(ascending=False).head(3)
print('Top hours:')
display(top_hours.round(2))
"""
)

code(
    """fig, ax = plt.subplots()
for label, g in by_hour_day.groupby('day_type'):
    ax.plot(g['hour'], g['total_rentals'], marker='o', label=label)
ax.set_title('Average rentals by hour and day type')
ax.set_xlabel('Hour of day (0-23)')
ax.set_ylabel('Average rentals (bikes/hour)')
ax.set_xticks(range(0, 24, 2))
ax.legend(title='Day type')
fig.tight_layout()
fig.savefig(FIG / 'rentals_by_hour_daytype.png', dpi=150)
plt.show()
"""
)

md(
    "Interpretation: working days show commute peaks; weekends show a midday plateau. This answers subquestions 2 and 5."
)

code(
    """order = ['Clear / Partly cloudy', 'Mist / Cloudy', 'Light rain / snow', 'Heavy rain / snow']
means = df.groupby('weather')['total_rentals'].mean().reindex(order)
fig, ax = plt.subplots()
ax.bar(range(len(means)), means.values, color='#2ca02c')
ax.set_xticks(range(len(means)))
ax.set_xticklabels(['Clear', 'Mist', 'Light rain/snow', 'Heavy rain/snow'])
ax.set_title('Average hourly rentals by weather situation')
ax.set_xlabel('Weather situation')
ax.set_ylabel('Average rentals (bikes/hour)')
fig.tight_layout()
fig.savefig(FIG / 'rentals_by_weather.png', dpi=150)
plt.show()
print(means.round(2))
"""
)

code(
    """sample = df.sample(n=3000, random_state=42)
fig, ax = plt.subplots()
ax.scatter(sample['temp_c'], sample['total_rentals'], alpha=0.25, s=12, c='#ff7f0e')
ax.set_title('Temperature vs hourly rentals (sample of 3,000 hours)')
ax.set_xlabel('Temperature (C)')
ax.set_ylabel('Total rentals (bikes/hour)')
fig.tight_layout()
fig.savefig(FIG / 'temp_vs_rentals_scatter.png', dpi=150)
plt.show()
"""
)

code(
    """plot_df = df.copy()
plot_df['humidity_bin'] = pd.cut(
    plot_df['humidity_pct'],
    bins=[-0.1, 40, 60, 80, 100],
    labels=['Low (<=40%)', 'Medium (40-60%)', 'High (60-80%)', 'Very high (>80%)']
)
fig, ax = plt.subplots()
sns.boxplot(data=plot_df, x='humidity_bin', y='total_rentals', ax=ax, color='#9467bd')
ax.set_title('Hourly rentals by humidity range')
ax.set_xlabel('Humidity range (%)')
ax.set_ylabel('Total rentals (bikes/hour)')
plt.xticks(rotation=15)
fig.tight_layout()
fig.savefig(FIG / 'rentals_by_humidity_boxplot.png', dpi=150)
plt.show()
"""
)

md(
    """## Moment 6 — Findings (summary)

- Temperature is positively associated with demand (corr ≈ 0.405); humidity negatively (≈ -0.323).
- Light rain/snow averages about 45.5% fewer rentals than clear weather.
- Working-day peak hours average ≈ 386.8 bikes/hour vs ≈ 141.7 off-peak.
- Weekend temperature–demand correlation (≈ 0.515) is stronger than working-peak (≈ 0.461), consistent with more discretionary trips.

Full narrative, recommendations and APA references: `../reports/analytical_report.md`. Prompt log: `../prompts.md`.
"""
)

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    },
    "language_info": {"name": "python", "pygments_lexer": "ipython3"},
}

out = Path(__file__).resolve().parents[1] / "notebooks" / "analytical_report.ipynb"
nbf.write(nb, out)
print(f"wrote {out}")
