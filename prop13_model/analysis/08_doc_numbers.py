# %% [markdown]
# # 08 - Fill the A4 model description in the conclusions from the model's outputs
#
# The A4 description in docs/03_conclusions.md sits between two markers. This step reads the tables the other
# steps write and rewrites the text between them, so the numbers in the document are the run's numbers.
#
#   python analysis/08_doc_numbers.py      (after 04; run by the report target)

# %%
import csv
import sys

from prop13_forecast import config

DOC = config.ROOT / "docs" / "03_conclusions.md"
BEGIN = "<!-- a4-model:begin"
END = "<!-- a4-model:end -->"
T = config.TABLES_DIR


def read(name):
    with open(T / name, newline="") as f:
        return list(csv.DictReader(f))


needed = ["impact_by_year.csv", "impact_summary.csv", "a4_allocation_by_city.csv", "a4_housing_what_if.csv"]
missing = [n for n in needed if not (T / n).exists()]
if missing or not DOC.exists():
    print(f"A4 text not updated: missing {', '.join(missing) or DOC.name}; run analysis/04 first.")
    sys.exit(0)

# %% [markdown]
# ## The numbers (year-10 middle results, and the shares from the shared inputs)

# %%
by = read("impact_by_year.csv")


def yr10(series):
    return float(next(r["p50"] for r in by if r["series"] == series and r["year"] == "10"))


city = yr10("A4_local_revenue")
county = yr10("A4_counties_forgo")
district = yr10("A4_other_districts_forgo")
share_total = county + district
levy = float(next(r["p50"] for r in read("impact_summary.csv") if r["series"] == "A4_new_home_property_tax"))
alloc = read("a4_allocation_by_city.csv")
top10 = sum(float(r["share_of_allocation"]) for r in alloc[:10])
top_city, top_city_share = alloc[0]["jurisdiction"].title(), float(alloc[0]["share_of_allocation"])
what_if = read("a4_housing_what_if.csv")
ratio = float(what_if[-1]["ratio_high"])
homes_2026 = float(what_if[0]["base_p50"])
later = [float(r["base_p50"]) for r in what_if[1:]]
homes_later = sum(later) / len(later)
inputs = {
    r["key"]: r for r in csv.DictReader(open(config.IMPACT_ASSUMPTIONS, newline="", encoding="utf-8-sig"))
}
av = float(inputs["a4_new_unit_av"]["mode"])
extra = float(inputs["a4_extra_share"]["mode"])
years = config.ALLOCATION_YEARS
county_share, other_share = float(inputs["county_share"]["mode"]), float(inputs["other_share"]["mode"])
high_city = city * ratio

# %% [markdown]
# ## The text

# %%
text = f"""**How A4 is put together (final model).** The numbers are the model run's year-10 middle results (`outputs/tables/impact_by_year.csv`, `impact_summary.csv`, `a4_allocation_by_city.csv`, `a4_housing_what_if.csv`).

1. **New homes.** The status-quo housing forecast gives {homes_2026:,.0f} new homes in fiscal 2026 (observed), then about {homes_later:,.0f} a year on average over 2027 to 2035 (forecast).
2. **Value.** Each new home is valued at ${av:,.0f}: the Census median for homes built 2020 or later, in 2026 dollars.
3. **Extra share to cities.** Each home's city receives an extra {extra:.1%} of its value a year for {years} years. Each year's homes add to the total, so the total grows for a decade.
4. **Who pays.** Counties and special districts give up that {extra:.1%} in proportion to their shares of the 1% ({county_share:.1%} and {other_share:.1%}). Schools and the state pay nothing.
5. **Result in year 10.** ${city / 1e6:,.1f}M a year to cities, funded by ${county / 1e6:,.1f}M from counties ({county / share_total:.1%}) and ${district / 1e6:,.1f}M from special districts ({district / share_total:.1%}).
6. **Housing case.** The high case assumes the allocation adds homes, up to {ratio:.2f} times the forecast, which gives ${high_city / 1e9:,.2f}B a year. It is an upper bound, not a prediction.
7. **Who receives it.** Because the {extra:.1%} is the same everywhere, each city's share equals its share of completed homes. The 10 biggest builders receive {top10:.1%} of the total, and {top_city} alone {top_city_share:.1%}.

The new homes' 1% tax is paid whether or not A4 passes, so it is not an A4 gain. Only the split changes (see the known limitations in the methods page, section B6).
"""

# %% [markdown]
# ## Write it between the markers

# %%
src = DOC.read_text(encoding="utf-8")
a = src.index(BEGIN)
a_end = src.index("\n", a) + 1
b = src.index(END)
DOC.write_text(src[:a_end] + text + src[b:], encoding="utf-8")
print(f"Updated the A4 model text in {DOC.relative_to(config.ROOT)}")
