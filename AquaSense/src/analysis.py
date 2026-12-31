"""AquaSense reproducible EDA pipeline. Run from any working directory."""
from pathlib import Path
import json
import hashlib
import base64
import html
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import seaborn as sns

try:
    from .load_data import load_dataset, get_dataset_path
except ImportError:
    from load_data import load_dataset, get_dataset_path

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data/processed"
FIGURES = ROOT / "reports/figures"
REPORTS = ROOT / "reports"
METRICS = {
    "ph": "pH",
    "hardness_mg_l": "Hardness (mg/L)",
    "solids_mg_l": "Dissolved solids (mg/L)",
    "chloramines_mg_l": "Chloramines (mg/L)",
    "sulphate_mg_l": "Sulphate (mg/L)",
    "conductivity_us_cm": "Conductivity (µS/cm)",
    "organic_carbon_mg_l": "Organic carbon (mg/L)",
    "turbidity_ntu": "Turbidity (NTU)",
    "temperature_celsius": "Temperature (°C)",
}
COLS = list(METRICS)
SOURCES = ["Groundwater", "Well", "River", "Lake", "Reservoir", "Municipal supply"]
SURFACE = ["River", "Lake", "Reservoir"]
PALETTE = dict(zip(SOURCES, ["#155E75", "#0D9488", "#2563EB", "#7C3AED", "#D97706", "#64748B"]))
FIGURE_INFO = [
 ("01_data_quality", "Data completeness", "Missing measurements before and after removing exact copies. Rates use the corresponding total rows."),
 ("02_sampling_coverage", "Sampling coverage", "Counts represent retained observations, not population prevalence or water safety."),
 ("03_distributions", "Measurement distributions", "Histograms show available readings; dashed lines mark medians. Missing readings are not replaced."),
 ("04_source_comparison", "Source-level distributions", "Boxes show the median and middle 50%; whiskers use 1.5×IQR. Individual points outside whiskers are retained."),
 ("05_correlation", "Measurement relationships", "Pearson coefficients use pairwise complete observations; see pair counts in the tables. Correlation is not causation."),
 ("06_relationships", "Hardness, solids and conductivity", "Individual samples colored by source; strong associations are expected from the synthetic generator."),
 ("07_seasonality", "Monthly seasonal patterns", "Calendar-month medians pool 2021–2025; shaded bands show the 25th–75th percentiles, not confidence intervals."),
 ("08_time_trends", "Year-by-year monitoring", "Annual medians and sample counts; variation can reflect changes in the mix of stations or sources."),
 ("09_district_coverage", "District coverage by source", "Each cell counts retained samples. District comparisons must consider sample coverage and source mix."),
 ("10_district_conductivity", "District conductivity", "Median and interquartile range for every district; descriptive ordering, not a safety ranking."),
 ("11_extremes", "Unusual readings", "Within-source 1.5×IQR flags are exploratory, not errors or regulatory exceedances."),
 ("12_missingness_by_source", "Missingness by source", "Percentage of missing readings per source; suggests where measurement coverage differs."),
]

def clean_data(raw):
    """Remove exact repeats; fail explicitly on unresolved conflicting IDs or validation failures."""
    required = ["sample_id", "collection_date", "state", "district", "sampling_location", "water_source"] + COLS
    missing = set(required) - set(raw.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    df = raw.drop_duplicates().copy()
    if df.sample_id.isna().any() or df.sample_id.duplicated().any():
        raise ValueError("Missing or conflicting sample IDs require manual review")
    for field in ["district", "water_source", "collection_date"]:
        df[field + "_raw"] = df[field]
    df["district"] = df.district.str.strip().str.title()
    mapping = {s.casefold(): s for s in SOURCES}
    df["water_source"] = df.water_source.str.strip().str.casefold().map(mapping)
    if df[["district", "state", "sampling_location", "water_source"]].isna().any().any():
        raise ValueError("Unresolved categorical values")
    iso = df.collection_date.str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False)
    slash = df.collection_date.str.fullmatch(r"\d{2}/\d{2}/\d{4}", na=False)
    dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    dates.loc[iso] = pd.to_datetime(df.loc[iso,"collection_date"], format="%Y-%m-%d", errors="coerce")
    dates.loc[slash] = pd.to_datetime(df.loc[slash,"collection_date"], format="%d/%m/%Y", errors="coerce")
    if dates.isna().any():
        raise ValueError("Unrecognized collection dates")
    df["collection_date"] = dates
    for c in COLS:
        orig = df[c]
        df[c] = pd.to_numeric(orig, errors="coerce")
        if (orig.notna() & df[c].isna()).any() or np.isinf(df[c]).any():
            raise ValueError(f"Invalid numeric readings in {c}")
    if (~df.ph.dropna().between(0,14)).any() or (df[[c for c in COLS if c not in ["ph","temperature_celsius"]]] < 0).any().any():
        raise ValueError("Invalid pH or negative concentration/conductivity/turbidity")
    station = df.groupby("sampling_location")[["district","state","water_source"]].nunique()
    if station.gt(1).any().any():
        raise ValueError("Inconsistent station mapping")
    df["year"] = dates.dt.year
    df["month"] = dates.dt.month
    df["year_month"] = dates.dt.to_period("M").astype(str)
    df["season"] = pd.cut(df.month, bins=[0,2,5,9,12], labels=["Jan–Feb","Mar–May","Jun–Sep","Oct–Dec"]).astype(str)
    audit = pd.DataFrame([
        ("Raw observations", len(raw)),
        ("Exact duplicate rows removed", len(raw)-len(df)),
        ("Retained unique sample IDs", len(df)),
        ("District labels standardized", int((df.district != df.district_raw).sum())),
        ("Source labels standardized", int((df.water_source != df.water_source_raw).sum())),
        ("DD/MM/YYYY dates parsed", int(slash.sum())),
        ("Invalid dates / conflicting IDs / station mappings", 0),
        ("Readings imputed or statistical outliers deleted", 0),
    ], columns=["check","count"])
    return df.sort_values(["collection_date","sample_id"]).reset_index(drop=True), audit

def describe_groups(df, keys):
    parts = []
    for metric in COLS:
        g = df.groupby(keys, observed=True)[metric]
        t = g.agg(n="count", mean="mean", median="median", std="std", min="min", max="max")
        t["q1"] = g.quantile(.25)
        t["q3"] = g.quantile(.75)
        t["iqr"] = t.q3 - t.q1
        t["total_samples"] = df.groupby(keys, observed=True).size()
        t["missing"] = t.total_samples - t.n
        t["metric"] = metric
        parts.append(t.reset_index())
    return pd.concat(parts, ignore_index=True)

def build_tables(raw, df, audit):
    quality = pd.DataFrame({"metric":COLS, "raw_missing":raw[COLS].isna().sum().values,
        "clean_missing":df[COLS].isna().sum().values})
    quality["raw_missing_pct"] = quality.raw_missing / len(raw) * 100
    quality["clean_missing_pct"] = quality.clean_missing / len(df) * 100
    overall = df[COLS].describe().T.rename_axis("metric").reset_index()
    overall["missing"] = len(df)-overall["count"]
    overall["iqr"] = overall["75%"]-overall["25%"]
    source = describe_groups(df, ["water_source"])
    district = describe_groups(df, ["state","district"])
    month = describe_groups(df, ["month","water_source"])
    annual = describe_groups(df, ["year","water_source"])
    coverage = pd.crosstab([df.state,df.district],df.water_source).reindex(columns=SOURCES, fill_value=0)
    missing_source = df.groupby("water_source")[COLS].agg(lambda x: x.isna().mean()*100).reindex(SOURCES)
    pairs = df[COLS].notna().astype(int).T.dot(df[COLS].notna().astype(int))
    corr = df[COLS].corr()
    flags = []
    for s in SOURCES:
        subset = df[df.water_source.eq(s)]
        for c in COLS:
            q1,q3 = subset[c].quantile([.25,.75])
            lower,upper = q1-1.5*(q3-q1), q3+1.5*(q3-q1)
            mask = subset[c].lt(lower) | subset[c].gt(upper)
            f = subset.loc[mask,["sample_id","collection_date","state","district","sampling_location","water_source",c]].rename(columns={c:"value"})
            f = f.assign(metric=c,lower_fence=lower,upper_fence=upper)
            flags.append(f)
    flags = pd.concat(flags, ignore_index=True)
    flag_summary = flags.groupby(["water_source","metric"]).size().rename("flagged").reset_index()
    flag_summary = source[["water_source","metric","n"]].merge(flag_summary,on=["water_source","metric"],how="left").fillna({"flagged":0})
    flag_summary["flagged"] = flag_summary.flagged.astype(int)
    flag_summary["flagged_pct"] = flag_summary.flagged / flag_summary.n * 100
    return {"cleaned_water_quality":df,"cleaning_audit":audit,"missingness":quality,"descriptive_statistics":overall,
        "source_statistics":source,"district_statistics":district,"monthly_statistics":month,
        "annual_statistics":annual,"district_source_coverage":coverage,"source_missingness_pct":missing_source,
        "pearson_correlation":corr,"correlation_pair_counts":pairs,"outlier_flags":flags,"outlier_summary":flag_summary,
        "station_coverage":df.groupby(["state","district","sampling_location","water_source"]).agg(samples=("sample_id","size"),first_date=("collection_date","min"),last_date=("collection_date","max")).reset_index(),
        "monthly_coverage":df.groupby(["year_month","water_source"]).size().rename("samples").reset_index()}

def save_tables(tables):
    PROCESSED.mkdir(parents=True,exist_ok=True)
    for name, t in tables.items():
        t.to_csv(PROCESSED / f"{name}.csv", index=name in {"district_source_coverage","source_missingness_pct","pearson_correlation","correlation_pair_counts"}, float_format="%.6f")

def make_figures(df,t):
    FIGURES.mkdir(parents=True,exist_ok=True)
    sns.set_theme(style="whitegrid",font_scale=.95,rc={"axes.spines.top":False,"axes.spines.right":False,"font.family":"DejaVu Sans","axes.labelcolor":"#334155","text.color":"#172B4D","axes.titleweight":"bold","grid.color":"#e2e8f0"})
    def finish(fig, key, title):
        fig.suptitle(title,fontsize=17,fontweight="bold",x=.02,ha="left",color="#123A50")
        fig.tight_layout(rect=[0,0,1,.95])
        fig.savefig(FIGURES / f"{key}.png", dpi=145,bbox_inches="tight",facecolor="white")
        plt.close(fig)
    def style_source(ax):
        ax.tick_params(axis="x",labelrotation=25)
        for label in ax.get_xticklabels(): label.set_ha("right")
    # 01
    q=t["missingness"]
    fig,ax=plt.subplots(figsize=(11,4.5))
    x=np.arange(len(q)); ax.bar(x-.18,q.raw_missing_pct,.36,label="Raw",color="#94a3b8"); ax.bar(x+.18,q.clean_missing_pct,.36,label="Clean",color="#0d9488")
    ax.set_xticks(x,[METRICS[c].split(" (")[0] for c in q.metric],rotation=25,ha="right"); ax.set_ylabel("Missing readings (%)"); ax.legend(); ax.set_ylim(0,max(q.raw_missing_pct.max(),q.clean_missing_pct.max())*1.25)
    for i,r in q.iterrows():
        if r.clean_missing: ax.text(i+.18,r.clean_missing_pct+.08,f"{r.clean_missing_pct:.1f}%",ha="center",fontsize=9)
    finish(fig,"01_data_quality","Missing data is concentrated in three measurements")
    # 02
    fig,axs=plt.subplots(1,2,figsize=(13,5))
    for ax,c in zip(axs,["water_source","state"]):
        counts=df[c].value_counts().sort_values()
        bars=ax.barh(counts.index,counts.values,color=[PALETTE.get(v,"#155e75") for v in counts.index])
        ax.bar_label(bars,padding=3,fontsize=9); ax.set_xlabel("Retained samples"); ax.set_title("By source" if c=="water_source" else "By state"); ax.set_xlim(0,max(counts)*1.18)
    finish(fig,"02_sampling_coverage","Where and what was sampled?")
    # 03
    fig,axs=plt.subplots(3,3,figsize=(14,10))
    for ax,c in zip(axs.flat,COLS):
        x=df[c].dropna(); ax.hist(x,bins=32,color="#168a99",alpha=.85,edgecolor="white",linewidth=.3); ax.axvline(x.median(),ls="--",color="#b45309",lw=1.6,label=f"Median {x.median():.2f}")
        ax.set_title(METRICS[c]); ax.set_ylabel("Samples"); ax.legend(fontsize=8,frameon=False,loc="best")
    finish(fig,"03_distributions","Nine measurements, nine different distributions")
    # 04
    fig,axs=plt.subplots(2,3,figsize=(16,9))
    for ax,c in zip(axs.flat,["ph","hardness_mg_l","conductivity_us_cm","solids_mg_l","turbidity_ntu","chloramines_mg_l"]):
        arrays=[df.loc[df.water_source.eq(s),c].dropna() for s in SOURCES]
        box=ax.boxplot(arrays,patch_artist=True,tick_labels=[f"{s} (n={len(a)})" for s,a in zip(SOURCES,arrays)],orientation="horizontal",medianprops={"color":"#172b4d","linewidth":1.5},flierprops={"markersize":2,"alpha":.25})
        for patch,s in zip(box["boxes"],SOURCES): patch.set_facecolor(PALETTE[s]); patch.set_alpha(.7)
        ax.set_xlabel(METRICS[c]); ax.tick_params(axis="y",labelsize=8); ax.invert_yaxis()
    finish(fig,"04_source_comparison","Water sources show distinct chemical profiles")
    # 05
    fig,ax=plt.subplots(figsize=(10,8))
    names=[METRICS[c].split(" (")[0] for c in COLS]
    sns.heatmap(t["pearson_correlation"],vmin=-1,vmax=1,cmap="vlag",center=0,annot=True,fmt=".2f",square=True,xticklabels=names,yticklabels=names,ax=ax,cbar_kws={"label":"Pearson r"})
    ax.tick_params(axis="x",rotation=35); ax.tick_params(axis="y",rotation=0)
    finish(fig,"05_correlation","Which measurements move together?")
    # 06
    fig,axs=plt.subplots(1,2,figsize=(13,5.5))
    for ax,x,y in [(axs[0],"hardness_mg_l","solids_mg_l"),(axs[1],"solids_mg_l","conductivity_us_cm")]:
        for s in SOURCES:
            g=df[df.water_source.eq(s)]; ax.scatter(g[x],g[y],s=10,alpha=.32,color=PALETTE[s],label=s,linewidths=0)
        ax.set_xlabel(METRICS[x]);ax.set_ylabel(METRICS[y]);ax.set_title(f"r = {df[x].corr(df[y]):.3f}")
    axs[1].legend(fontsize=8,loc="upper left",frameon=True)
    finish(fig,"06_relationships","Dissolved solids link hardness and conductivity")
    # 07
    fig,axs=plt.subplots(1,2,figsize=(13,5))
    for ax,metric,groups in [(axs[0],"turbidity_ntu",["River","Lake","Reservoir"]),(axs[1],"temperature_celsius",["Groundwater","River","Municipal supply"])]:
        for s in groups:
            g=t["monthly_statistics"].query("metric == @metric and water_source == @s").sort_values("month")
            x=g.month.to_numpy(); ax.plot(x,g["median"],marker="o",ms=3,color=PALETTE[s],label=s); ax.fill_between(x,g.q1.to_numpy(),g.q3.to_numpy(),color=PALETTE[s],alpha=.11)
        ax.set_xticks(range(1,13),["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],rotation=35); ax.set_ylabel(METRICS[metric]); ax.legend(fontsize=9,frameon=False)
    axs[0].axvspan(5.5,9.5,color="#dbeafe",alpha=.45,zorder=0); axs[0].set_title("Surface water turbidity (Jun–Sep shaded)")
    axs[1].set_title("Temperature across selected sources")
    finish(fig,"07_seasonality","Seasonality appears in cloudiness and temperature")
    # 08
    fig,axs=plt.subplots(1,2,figsize=(13,5))
    counts=pd.crosstab(df.year,df.water_source).reindex(columns=SOURCES)
    counts.plot.bar(stacked=True,color=[PALETTE[s] for s in SOURCES],ax=axs[0],width=.7); axs[0].set_ylabel("Samples"); axs[0].set_xlabel("Year"); axs[0].legend(fontsize=7,frameon=False,ncol=2); axs[0].tick_params(axis="x",rotation=0)
    for s in SOURCES:
        g=t["annual_statistics"].query("metric == 'conductivity_us_cm' and water_source == @s").sort_values("year")
        axs[1].plot(g.year,g["median"],marker="o",label=s,color=PALETTE[s])
    axs[1].xaxis.set_major_locator(MaxNLocator(integer=True)); axs[1].set_ylabel("Median conductivity (µS/cm)"); axs[1].set_xlabel("Year"); axs[1].legend(fontsize=7,ncol=2,frameon=False)
    finish(fig,"08_time_trends","Annual sampling and conductivity by source")
    # 09
    fig,ax=plt.subplots(figsize=(10,15)); cov=t["district_source_coverage"]
    labels=[f"{state} · {dist}" for state,dist in cov.index]
    sns.heatmap(cov,annot=True,fmt="d",cmap="Blues",linewidths=.3,yticklabels=labels,ax=ax,cbar_kws={"label":"Samples"}); ax.set_xlabel("Source"); ax.set_ylabel(""); ax.tick_params(axis="x",rotation=25); ax.tick_params(axis="y",labelsize=8)
    finish(fig,"09_district_coverage","District × source sample coverage")
    # 10
    g=t["district_statistics"].query("metric == 'conductivity_us_cm'").sort_values("median")
    fig,ax=plt.subplots(figsize=(10,15)); yy=np.arange(len(g)); ax.errorbar(g["median"],yy,xerr=np.vstack([g["median"]-g.q1,g.q3-g["median"]]),fmt="o",ms=4,color="#0e7490",ecolor="#94a3b8",capsize=2)
    ax.set_yticks(yy,[f"{d} (n={n})" for d,n in zip(g.district,g.n)],fontsize=8); ax.set_xlabel("Conductivity (µS/cm): median and IQR")
    finish(fig,"10_district_conductivity","District conductivity varies with source mix")
    # 11
    fig,ax=plt.subplots(figsize=(12,5))
    fp=t["outlier_summary"].pivot(index="water_source",columns="metric",values="flagged_pct").reindex(index=SOURCES,columns=COLS)
    sns.heatmap(fp,annot=True,fmt=".1f",cmap="YlOrBr",xticklabels=[METRICS[c].split(" (")[0] for c in COLS],ax=ax,cbar_kws={"label":"Flagged available readings (%)"});ax.set_xlabel("");ax.set_ylabel("");ax.tick_params(axis="x",rotation=30);ax.tick_params(axis="y",rotation=0)
    finish(fig,"11_extremes","Exploratory outlier flags by source and metric")
    # 12
    fig,ax=plt.subplots(figsize=(9,4.7)); ms=t["source_missingness_pct"]
    sns.heatmap(ms[["ph","sulphate_mg_l","temperature_celsius"]],annot=True,fmt=".1f",cmap="Blues",xticklabels=["pH","Sulphate","Temperature"],ax=ax,cbar_kws={"label":"Missing (%)"});ax.set_xlabel("");ax.set_ylabel("");ax.tick_params(axis="y",rotation=0)
    finish(fig,"12_missingness_by_source","Does missingness differ by source?")

def findings(df,t):
    s=t["source_statistics"]
    def med(source,metric):
        return float(s.loc[(s.water_source==source)&(s.metric==metric),"median"].iloc[0])
    surf=df[df.water_source.isin(SURFACE)]
    monsoon=surf.month.between(6,9)
    p=t["pearson_correlation"]
    q=t["missingness"].set_index("metric")
    d=t["district_statistics"].query("metric == 'conductivity_us_cm'").sort_values("median")
    return [
       ("Hardness and conductivity separate source types", f"Groundwater median hardness is {med('Groundwater','hardness_mg_l'):.1f} mg/L versus {med('Municipal supply','hardness_mg_l'):.1f} mg/L for municipal supply. Median conductivity is {med('Groundwater','conductivity_us_cm'):.1f} versus {med('Municipal supply','conductivity_us_cm'):.1f} µS/cm, respectively. These are descriptive source profiles, not safety categories."),
       ("Dissolved solids are closely associated with conductivity", f"Pearson r = {p.loc['solids_mg_l','conductivity_us_cm']:.3f} across {int(t['correlation_pair_counts'].loc['solids_mg_l','conductivity_us_cm']):,} paired readings; hardness and solids r = {p.loc['hardness_mg_l','solids_mg_l']:.3f}. The simulator intentionally links these variables, so this does not establish an independent real-world discovery."),
       ("Surface turbidity varies by calendar period", f"River, lake and reservoir samples have median turbidity {surf.loc[monsoon,'turbidity_ntu'].median():.2f} NTU in Jun–Sep (n={monsoon.sum():,}) versus {surf.loc[~monsoon,'turbidity_ntu'].median():.2f} NTU in other months (n={(~monsoon).sum():,}). These month groups are illustrative; no observed rainfall data exists."),
       ("Municipal chloramines have a distinct profile", f"Median municipal-supply chloramines are {med('Municipal supply','chloramines_mg_l'):.2f} mg/L versus {med('River','chloramines_mg_l'):.2f} mg/L in river samples. The distribution reflects simulation assumptions, not treatment effectiveness."),
       ("Missingness matters", f"After exact deduplication, {int(q.loc['ph','clean_missing'])} pH, {int(q.loc['sulphate_mg_l','clean_missing'])} sulphate and {int(q.loc['temperature_celsius','clean_missing'])} temperature readings remain unknown. Each metric uses its own available sample count; correlations use pairwise complete records."),
       ("Districts are not directly interchangeable", f"District median conductivity spans {d.iloc[0]['median']:.1f}–{d.iloc[-1]['median']:.1f} µS/cm ({d.iloc[0].district} and {d.iloc[-1].district}). Source and station mix can explain some of the difference; compare matched sources before drawing geographic conclusions."),
       ("Unusual readings require review, not automatic deletion", f"{len(t['outlier_flags']):,} measurement-level flags across {t['outlier_flags'].sample_id.nunique():,} samples fall outside their source-specific 1.5×IQR fences. These values remain in all summaries. The flags are not regulatory thresholds."),
    ]

def write_report(raw,df,t):
    notes=findings(df,t)
    cards=[("Retained samples",f"{len(df):,}"),("States",df.state.nunique()),("Districts",df.district.nunique()),("Stations",df.sampling_location.nunique()),("Water sources",df.water_source.nunique()),("Years",f"{df.year.min()}–{df.year.max()}")]
    def table(frame):
        return frame.to_html(index=False, float_format=lambda v:f"{v:,.2f}",classes="data",border=0,escape=True)
    def fig(key):
        name,title,caption=next(x for x in FIGURE_INFO if x[0]==key)
        enc=base64.b64encode((FIGURES/f"{name}.png").read_bytes()).decode()
        return f'<figure id="{name}"><img src="data:image/png;base64,{enc}" alt="{html.escape(title)}"><figcaption><strong>{html.escape(title)}.</strong> {html.escape(caption)}</figcaption></figure>'
    s=t["source_statistics"].query("metric == 'conductivity_us_cm'")[["water_source","n","median","q1","q3","mean"]].rename(columns={"water_source":"Source","n":"Available n","median":"Median (µS/cm)","q1":"Q1","q3":"Q3","mean":"Mean"})
    available=t["descriptive_statistics"][["metric","count","missing","mean","50%","25%","75%","min","max"]].copy()
    available["metric"]=available.metric.map(METRICS)
    quality=t["missingness"].copy(); quality.metric=quality.metric.map(METRICS)
    # The filterable table uses actual aggregated source × district readings, not invented dashboard data.
    cross=describe_groups(df,["state","district","water_source"])
    cross=cross[["state","district","water_source","metric","total_samples","n","median","q1","q3"]]
    explorer=cross.to_json(orient="records",double_precision=5)
    opts="".join(f'<option value="{k}">{v}</option>' for k,v in METRICS.items())
    banner=base64.b64encode((ROOT/"assets/banner.png").read_bytes()).decode() if (ROOT/"assets/banner.png").exists() else ""
    content=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AquaSense | Water quality analysis</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f3f7f9;color:#183343;font:16px/1.65 system-ui,sans-serif}}main{{max-width:1120px;margin:auto;padding:24px}}header{{background:#103e50;color:white;padding:30px;border-radius:20px}}header h1{{font-size:clamp(30px,5vw,48px);line-height:1.1;margin:12px 0}}header img{{width:100%;max-height:170px;object-fit:contain;object-position:left center;border-radius:10px}}header p{{max-width:780px;color:#d7e9ed}}nav{{display:flex;gap:12px;flex-wrap:wrap;margin:22px 0}}a{{color:#096b82}}nav a{{text-decoration:none;background:white;border:1px solid #d3e2e7;padding:7px 12px;border-radius:8px;font-size:14px}}section{{background:white;border:1px solid #dbe6e9;border-radius:16px;margin:22px 0;padding:26px}}h2{{margin:0 0 12px;color:#123e50;font-size:26px}}h3{{color:#135c70;margin:22px 0 5px}}.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin-top:18px}}.kpi{{background:#e9f5f5;border-radius:12px;padding:15px}}.kpi b{{display:block;font-size:26px;color:#0f616e}}.kpi span{{font-size:13px;color:#3d6470}}.warning{{border-left:4px solid #c68a34;background:#fff6e5;padding:15px;border-radius:5px}}figure{{margin:24px 0}}figure img{{max-width:100%;display:block;margin:auto}}figcaption{{font-size:14px;color:#47616e;border-top:1px solid #e1eaed;padding:10px 0}}.wide{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap}}td,th{{padding:9px 11px;text-align:left;border-bottom:1px solid #dce7eb}}th{{background:#e6f1f3;color:#124b59}}tr:nth-child(even){{background:#f8fbfc}}.controls{{display:flex;flex-wrap:wrap;gap:12px;margin:15px 0}}label{{display:flex;flex-direction:column;font-size:13px;font-weight:650}}select{{padding:9px;border:1px solid #b5cbd1;border-radius:6px;background:white;color:#183343;font-size:15px}}footer{{color:#526b74;font-size:13px}}@media print{{body{{background:white}}main{{max-width:none;padding:0}}section{{border:0;padding:10px}}figure{{break-inside:avoid}}nav,.controls{{display:none}}header{{background:white;color:#103e50}}header p{{color:#183343}}}} </style></head><body><main>
    <header>{f'<img src="data:image/png;base64,{banner}" alt="AquaSense project banner">' if banner else ''}<p>EXPLORATORY DATA ANALYSIS · SYNTHETIC TEACHING DATA</p><h1>Understanding water quality</h1><p>Five years of simulated measurements, examined by source, geography, time and measurement relationships.</p></header>
    <nav><a href="#overview">Overview</a><a href="#quality">Cleaning</a><a href="#sources">Source analysis</a><a href="#time">Seasonality</a><a href="#district">Geography</a><a href="#explorer">Explore data</a><a href="#conclusion">Conclusion</a></nav>
    <section id="overview"><h2>Executive summary</h2><div class="kpis">{''.join(f'<div class="kpi"><b>{v}</b><span>{k}</span></div>' for k,v in cards)}</div><p>Original CSV: {len(raw):,} rows, {raw.shape[1]} fields. The analysis retains one row per unique sample ID and covers {df.collection_date.min():%d %b %Y} to {df.collection_date.max():%d %b %Y}.</p><div class="warning"><strong>Interpretation boundary:</strong> These are synthetic records, not laboratory results. No potability label or regulatory limits are provided. Do not use this analysis to certify drinking-water safety.</div>{''.join(f'<h3>{html.escape(a)}</h3><p>{html.escape(b)}</p>' for a,b in notes)}</section>
    <section id="quality"><h2>1. Cleaning and validation</h2><p>Exact duplicates were removed before trimming and normalizing labels. ISO and day-first dates were parsed separately. Original text labels and dates are preserved in the cleaned CSV. Missing values were not imputed and extreme values were retained. IDs, pH range, nonnegative concentration-like readings and station mappings were validated.</p><div class="wide">{table(t['cleaning_audit'])}</div>{fig('01_data_quality')}{fig('12_missingness_by_source')}<div class="wide">{table(quality)}</div></section>
    <section id="sources"><h2>2. Sampling and source profiles</h2>{fig('02_sampling_coverage')}{fig('03_distributions')}<h3>Descriptive statistics</h3><div class="wide">{table(available)}</div>{fig('04_source_comparison')}<h3>Conductivity by source</h3><div class="wide">{table(s)}</div>{fig('05_correlation')}{fig('06_relationships')}<p>Use the pair-count CSV to interpret correlations involving incomplete fields. Box plots use available observations, not imputed values.</p></section>
    <section id="time"><h2>3. Temporal patterns</h2>{fig('07_seasonality')}{fig('08_time_trends')}<p>Calendar-month summaries combine five years and are not individual station trends. Annual profiles may change when stations or sample counts change. No causal rainfall inference is supported.</p></section>
    <section id="district"><h2>4. Geographic coverage and variation</h2>{fig('09_district_coverage')}{fig('10_district_conductivity')}<p>District medians pool water sources; differences should not be treated as geographic safety rankings. Station-level coverage is recorded in the processed tables.</p></section>
    <section id="explorer"><h2>5. Interactive district comparison</h2><p>Choose a measurement, state and source. The table recomputes the displayed subset from embedded, precomputed district × source summaries. All counts and units are shown; no internet connection is needed.</p><div class="controls"><label>Measurement<select id="metric">{opts}</select></label><label>State<select id="state"><option value="">All states</option></select></label><label>Source<select id="source"><option value="">All sources</option></select></label></div><p id="result-count" aria-live="polite"></p><div class="wide"><table><thead><tr><th>State</th><th>District</th><th>Source</th><th>Total</th><th>Available n</th><th>Median</th><th>Q1</th><th>Q3</th></tr></thead><tbody id="results"></tbody></table></div><script>const rows={explorer};const metric=document.getElementById('metric'),state=document.getElementById('state'),source=document.getElementById('source');metric.value='conductivity_us_cm';for(const [el,k] of [[state,'state'],[source,'water_source']]){{for(const v of [...new Set(rows.map(r=>r[k]))].sort())el.add(new Option(v,v));}}state.value='Maharashtra';function redraw(){{const subset=rows.filter(r=>r.metric===metric.value&&(!state.value||r.state===state.value)&&(!source.value||r.water_source===source.value)).sort((a,b)=>a.state.localeCompare(b.state)||a.district.localeCompare(b.district)||a.water_source.localeCompare(b.water_source));document.getElementById('result-count').textContent=subset.length+' groups · '+metric.options[metric.selectedIndex].text;const body=document.getElementById('results');body.replaceChildren();for(const r of subset){{const tr=document.createElement('tr');for(const key of ['state','district','water_source','total_samples','n','median','q1','q3']){{const td=document.createElement('td');const v=r[key];td.textContent=v===null?'—':typeof v==='number'&&!['n','total_samples'].includes(key)?v.toFixed(2):v;tr.append(td)}}body.append(tr)}}}}for(const el of [metric,state,source])el.addEventListener('change',redraw);redraw();</script></section>
    <section><h2>6. Extreme observations</h2>{fig('11_extremes')}<p>Flags identify unusual measurements relative to other samples of the same source. Multiple flags may refer to a single sample. Review measurement conditions and station history before excluding observations.</p></section>
    <section id="conclusion"><h2>7. Conclusion and next steps</h2><p>The strongest descriptive differences are associated with the water source, with seasonal variation in surface-water turbidity and strong simulated relationships among hardness, solids and conductivity.</p><ul><li>Compare like sources within districts and use the station coverage table to plan follow-up sampling.</li><li>Review missing temperature, pH and sulphate readings by station and time before modeling.</li><li>Investigate flagged records and collect measured rainfall or other context before interpreting seasonal drivers.</li><li>For real monitoring, obtain validated lab results, relevant standards and microbial measures; use a sampling design that accounts for repeated stations and coverage bias.</li></ul><h3>Reproducibility and assets</h3><p>Within the extracted project, the raw CSV feeds <code>src/analysis.py</code>, which produces cleaned records, CSV tables, 12 figures and this report. The notebook calls the same pipeline. The original banner and dataset guide remain unchanged. See README for file paths and commands.</p><p>Source: AquaSense bundled synthetic water_quality.csv (seed 310). SHA-256: <code style="overflow-wrap:anywhere">{hashlib.sha256(get_dataset_path().read_bytes()).hexdigest()}</code></p></section><footer>AquaSense · Generated from the bundled synthetic dataset · Offline report</footer></main></body></html>"""
    (REPORTS/"AquaSense_Report.html").write_text(content,encoding="utf-8")
    md=["# AquaSense — Analytical report","**Synthetic teaching data; not a drinking-water safety assessment.**",f"Retained {len(df):,} of {len(raw):,} rows; {df.state.nunique()} states, {df.district.nunique()} districts, {df.sampling_location.nunique()} stations, {df.water_source.nunique()} sources. Dates {df.collection_date.min().date()} to {df.collection_date.max().date()}.","## Findings"]
    for a,b in notes: md.extend([f"### {a}",b])
    md.extend(["## Visual evidence"]+[f"### {title}\n![{title}](figures/{key}.png)\n{caption}" for key,title,caption in FIGURE_INFO])
    md.extend(["## Data and methods","[Cleaning audit](../data/processed/cleaning_audit.csv) · [Source statistics](../data/processed/source_statistics.csv) · [District statistics](../data/processed/district_statistics.csv) · [Pair counts](../data/processed/correlation_pair_counts.csv) · [Outlier flags](../data/processed/outlier_flags.csv)","[Interactive report](AquaSense_Report.html) · [Notebook](../notebooks/AquaSense.ipynb) · [Project guide](../README.md)"])
    (REPORTS/"AquaSense_Report.md").write_text("\n\n".join(md),encoding="utf-8")

def run_analysis():
    raw=load_dataset()
    df,audit=clean_data(raw)
    tables=build_tables(raw,df,audit)
    save_tables(tables)
    make_figures(df,tables)
    write_report(raw,df,tables)
    print(f"AquaSense: {len(raw):,} raw → {len(df):,} clean records; {len(tables)} tables, {len(FIGURE_INFO)} charts.")
    return raw,df,tables

if __name__=="__main__":
    run_analysis()
