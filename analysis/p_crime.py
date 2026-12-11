"""London Crime 2008-2016: spec for the Chart.js dashboard, built from the BigQuery exports in data/."""
import calendar
import pandas as pd, numpy as np
from helpers import *

from pathlib import Path
D = str(Path(__file__).resolve().parent.parent / "data") + "/"
YEARS = list(range(2008, 2017))
YC = [f"y{y}" for y in YEARS]
NOT_COMPARABLE = ["Sexual Offences", "Fraud or Forgery"]  # only recorded at LSOA level in 2008
SHORT = {"Theft and Handling": "Theft & handling", "Violence Against the Person": "Violence against the person",
         "Burglary": "Burglary", "Criminal Damage": "Criminal damage", "Drugs": "Drugs", "Robbery": "Robbery",
         "Other Notifiable Offences": "Other notifiable"}
TINY = {"Theft and Handling": "Theft", "Violence Against the Person": "Violence", "Burglary": "Burglary",
        "Criminal Damage": "Damage", "Drugs": "Drugs", "Robbery": "Robbery", "Other Notifiable Offences": "Other"}
MIXCOL = {"theft_handling": "Theft and Handling", "violence": "Violence Against the Person", "burglary": "Burglary",
          "criminal_damage": "Criminal Damage", "robbery": "Robbery", "drugs": "Drugs", "other_notifiable": "Other Notifiable Offences"}


def load():
    b = pd.read_csv(D + "01_borough_year.csv").set_index("borough")
    c = pd.read_csv(D + "02_category_year.csv").set_index("major_category")
    m = pd.read_csv(D + "03_month_seasonality.csv").set_index("year")
    mix = pd.read_csv(D + "04_borough_category_mix_2016.csv").set_index("borough").fillna(0)
    mi = pd.read_csv(D + "05_minor_category_change.csv")
    lc = pd.read_csv(D + "06_lsoa_concentration.csv").set_index("year")
    nc = pd.read_csv(D + "07_borough_2008_not_comparable.csv")
    # like-for-like: drop the 2008-only categories from 2008 borough totals
    adj = nc.groupby("borough").crimes_2008.sum()
    b["y2008_lfl"] = b.y2008 - adj.reindex(b.index).fillna(0)
    b["chg_lfl"] = (b.y2016 / b.y2008_lfl - 1) * 100
    # integrity checks between the separate query outputs
    assert (b[YC].sum().values == lc.total.values).all()
    assert (c[YC].sum().values == lc.total.values).all()
    assert (m.sum(axis=1).values == lc.total.values).all()
    assert (mix.sum(axis=1).sort_index() == b.y2016.sort_index()).all()
    return b, c, m, mix, mi, lc


def crime():
    b, c, m, mix, mi, lc = load()
    cc = c.drop(index=NOT_COMPARABLE)               # 7 comparable categories
    lon = cc[YC].sum()                              # like-for-like London total by year
    lon.index = YEARS
    lon_chg = (lon[2016] / lon[2008] - 1) * 100
    low_y = int(lon.idxmin()); rebound = (lon[2016] / lon[low_y] - 1) * 100
    bb = b.drop(index="City of London")             # 32 Met boroughs (City has its own police force)
    bb = bb.assign(rank2016=bb.y2016.rank(ascending=False).astype(int))

    # seasonality: average crimes per day for each calendar month (adjusts for month length and leap years)
    perday = pd.DataFrame({mo: [m.loc[y, f"m{mo:02d}"] / calendar.monthrange(y, mo)[1] for y in YEARS] for mo in range(1, 13)}, index=YEARS)
    season = perday.mean()
    mnames = [calendar.month_abbr[i] for i in range(1, 13)]

    v = cc.loc["Violence Against the Person"]; vchg = (v.y2016 / v.y2008 - 1) * 100
    mix_lon = mix.drop(columns=["sexual_offences", "fraud_forgery"]).rename(columns=MIXCOL)
    lon_share = mix_lon.sum() / mix_lon.values.sum() * 100

    mi_c = mi[~mi.major_category.isin(NOT_COMPARABLE)].copy()
    up = mi_c.nlargest(6, "change"); dn = mi_c.nsmallest(6, "change")
    mv = pd.concat([up, dn.iloc[::-1]]).sort_values("change", ascending=False)

    chg_sorted = bb.chg_lfl.sort_values(ascending=False)
    lsoa = lc.top10pct_share

    def lines_by_cat():
        order = cc.y2016.sort_values(ascending=False).index
        return ch("line", "Recorded crime by category", "Major categories, 2008–2016 (the 7 categories recorded in every year)",
                  YEARS, [S(SHORT[k], cc.loc[k, YC].values, slot=i) for i, k in enumerate(order)], fmt="num", span=2, tall=True)

    mix_pct = mix_lon.div(mix_lon.sum(axis=1), axis=0).mul(100).drop(index="City of London")
    mix_pct = mix_pct.loc[mix_pct["Theft and Handling"].sort_values(ascending=False).index]
    order_cat = list(lon_share.sort_values(ascending=False).index)

    views = {}
    views["All London"] = {
        "kpis": [
            ["Recorded crimes, 2016", n(lon[2016]), f"{lon_chg:+.1f}% vs 2008 (like-for-like)"],
            [f"Rebound since {low_y}", f"{rebound:+.1f}%", f"from the {n(lon[low_y])} low"],
            ["Violence against the person", f"{vchg:+.0f}%", f"{n(v.y2008)} → {n(v.y2016)}, 2008–2016"],
            ["Crime in the busiest 10% of areas", pct(lsoa[2016]), f"of 4,835 LSOAs; {pct(lsoa[2008])} in 2008"],
        ],
        "charts": [
            lines_by_cat(),
            ch("hbar", "Change in recorded crime by borough", "2016 vs 2008, like-for-like (%)", list(chg_sorted.index),
               [S("Change", chg_sorted.values, colors=[7 if x > 0 else 0 for x in chg_sorted.values])], fmt="dec1", suffix="%", zero=True, tall=True),
            ch("hbar", "Biggest movers by offence type", "Change in recorded offences, 2016 vs 2008 (6 largest rises and falls)",
               list(mv.minor_category), [S("Change", mv.change.values, colors=[7 if x > 0 else 0 for x in mv.change.values])], fmt="int", tall=True),
            ch("line", "Seasonality", "Average recorded crimes per day, by calendar month, 2008–2016", mnames,
               [S("Crimes per day", season.values)], fmt="int", yMin=1700, zero=False),
            ch("line", "How concentrated is crime?", "Share of London's recorded crime in the busiest 10% and 1% of LSOAs", YEARS,
               [S("Top 10% of LSOAs", lc.top10pct_share.values, slot=0), S("Top 1% of LSOAs", lc.top1pct_share.values, slot=1)], fmt="pct", yMin=0),
            ch("hbar", "Crime mix by borough, 2016", "Share of each borough's recorded crime by major category (%), sorted by theft share",
               list(mix_pct.index), [S(SHORT[k], mix_pct[k].values, slot=i) for i, k in enumerate(order_cat)], fmt="pct", stacked=True, yMax=100, span=2, tall=True),
            table("Borough league table", "Recorded crimes and rank (1 = most crime); 2008 like-for-like",
                  ["Borough", "2008", "2016", "Change %", "Rank 2008", "Rank 2016", "Share of London 2016 %"],
                  [[i, r.y2008_lfl, r.y2016, r.chg_lfl, r.rank_2008, r.rank_2016, r.share_of_london_2016_pct] for i, r in bb.sort_values("y2016", ascending=False).iterrows()],
                  colfmt=["text", "int", "int", "dec1", "int", "int", "dec2"], span=2),
        ],
    }

    lon_idx = lon / lon[2008] * 100
    lon_yoy = lon.pct_change() * 100
    for bor in sorted(bb.index):
        r = bb.loc[bor]
        ser = pd.Series([r.y2008_lfl] + [r[f"y{y}"] for y in YEARS[1:]], index=YEARS)
        idx = ser / ser[2008] * 100
        yoy = ser.pct_change() * 100
        bmix = mix_lon.loc[bor] / mix_lon.loc[bor].sum() * 100
        top_cat = bmix.idxmax()
        views[bor] = {
            "kpis": [
                ["Recorded crimes, 2016", n(r.y2016), f"{r.yoy_2016_pct:+.1f}% vs 2015"],
                ["Change since 2008", f"{r.chg_lfl:+.1f}%", f"London {lon_chg:+.1f}% (like-for-like)"],
                ["Rank in London, 2016", f"{int(r.rank2016)} of 32", "1 = most recorded crime"],
                ["Largest category", SHORT[top_cat], f"{bmix[top_cat]:.0f}% of the borough's crime"],
            ],
            "charts": [
                ch("line", f"{bor} vs London", "Recorded crime indexed to 2008 = 100 (like-for-like)", YEARS,
                   [S(bor, idx.values, slot=0), S("London", lon_idx.values, color="muted")], fmt="dec1", span=2, yMin=60),
                ch("bar", "Crime mix vs London, 2016", "Share of recorded crime by major category (%)", [TINY[k] for k in order_cat],
                   [S(bor, bmix[order_cat].values, slot=0), S("London", lon_share[order_cat].values, color="muted")], fmt="pct"),
                ch("bar", "Year-on-year change", "Recorded crime, % change on the previous year", YEARS[1:],
                   [S(bor, yoy.values[1:], slot=0), S("London", lon_yoy.values[1:], color="muted")], fmt="dec1", suffix="%", zero=True),
                ch("hbar", "Change by borough, 2008–2016", f"Like-for-like % change; {bor} highlighted", list(chg_sorted.index),
                   [S("Change", chg_sorted.values, colors=[(1 if k == bor else "muted") for k in chg_sorted.index])], fmt="dec1", suffix="%", span=2, tall=True),
            ],
        }

    wm = mix_lon.loc["Westminster"]; wm_theft = wm["Theft and Handling"] / wm.sum() * 100
    hi, lo = chg_sorted.index[0], chg_sorted.index[-1]
    hi2 = chg_sorted.index[1]
    def mc(name):
        return mi_c.set_index("minor_category").loc[name]
    har, ca, gbh = mc("Harassment"), mc("Common Assault"), mc("Wounding/GBH")
    pod, tfmv, bd = mc("Possession Of Drugs"), mc("Theft From Motor Vehicle"), mc("Burglary in a Dwelling")
    peak_m = season.idxmax(); low_m = season.idxmin()
    insights = [
        f"London's recorded crime was almost flat over the period ({lon_chg:+.1f}% like-for-like, {n(lon[2008])} in 2008 vs {n(lon[2016])} in 2016), but not steady: it fell to a low of {n(lon[low_y])} in {low_y} and then rose {rebound:.1f}% in two years.",
        f"The mix changed sharply. Violence against the person rose {vchg:.0f}% (to {n(v.y2016)}), driven by harassment ({har.change_pct:+.0f}%), common assault ({ca.change_pct:+.0f}%) and wounding/GBH ({gbh.change_pct:+.0f}%). Recorded violence is sensitive to recording practice, so part of this rise may reflect better recording rather than more incidents.",
        f"Offences against property and drug possession fell: possession of drugs {pod.change_pct:.0f}%, theft from motor vehicles {tfmv.change_pct:.0f}%, burglary in a dwelling {bd.change_pct:.0f}%, and criminal damage as a whole {(cc.loc['Criminal Damage','y2016']/cc.loc['Criminal Damage','y2008']-1)*100:.0f}%.",
        f"Boroughs moved in different directions: {hi} ({chg_sorted[hi]:+.0f}%) and {hi2} ({chg_sorted[hi2]:+.0f}%) rose most, while {lo} ({chg_sorted[lo]:+.0f}%) fell most. Westminster stays top with {b.loc['Westminster','share_of_london_2016_pct']:.1f}% of London's recorded crime, {wm_theft:.0f}% of it theft and handling.",
        f"Crime is concentrated in a few places: the busiest 10% of LSOAs account for {lsoa[2016]:.1f}% of recorded crime in 2016 (up from {lsoa[2008]:.1f}% in 2008) and the busiest 1% for about {lc.top1pct_share[2016]:.0f}%. Per day, {calendar.month_name[peak_m]} is the busiest month and {calendar.month_name[low_m]} the quietest ({season[peak_m]:,.0f} vs {season[low_m]:,.0f} crimes a day).",
    ]
    method = [
        "Aggregated in BigQuery (13.5m LSOA-month rows) with 7 SQL queries in sql/: CTEs, PIVOT, window functions (RANK, ROW_NUMBER, SUM/COUNT OVER) and SAFE_DIVIDE. About 4 GB scanned in total; each query was dry-run first.",
        "Like-for-like: Sexual Offences and Fraud or Forgery appear at LSOA level only in 2008 (6,598 records), so they are excluded from all trend comparisons and from 2008 borough totals.",
        "City of London is left out of borough comparisons: it has its own police force and only a handful of LSOA-level records (none in 2008–2010).",
        "Seasonality uses crimes per day for each month (adjusting for month length and leap years). Figures are police-recorded crime, not total crime; recording practice changed during the period.",
    ]
    return {
        "slug": "data-studio-dashboard", "title": "London Crime 2008–2016: BigQuery + Data Studio",
        "eyebrow": "Public sector · BigQuery SQL",
        "lede": "Nine years of Metropolitan Police recorded crime for London's 32 boroughs and 4,835 neighbourhoods (LSOAs), aggregated in BigQuery: which crimes rose, which fell, where and when.",
        "source": "Metropolitan Police Service recorded crime by LSOA, via London Datastore; BigQuery public dataset bigquery-public-data.london_crime.crime_by_lsoa (Open Government Licence; queried 11 Dec 2026)",
        "filterLabel": "Borough", "views": views, "insights": insights, "method": method,
        "deck": {"headline": f"Violence against the person up {vchg:.0f}% while total crime was flat"},
    }
