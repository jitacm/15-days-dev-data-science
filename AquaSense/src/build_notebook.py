"""Build the reproducible notebook with verified precomputed outputs."""
import base64
import json
from pathlib import Path
import pandas as pd
try:
    from .analysis import ROOT, FIGURES, FIGURE_INFO, METRICS, findings, clean_data, build_tables
    from .load_data import load_dataset
except ImportError:
    from analysis import ROOT, FIGURES, FIGURE_INFO, METRICS, findings, clean_data, build_tables
    from load_data import load_dataset

cells=[]
def md(s):
    cells.append({"cell_type":"markdown","metadata":{},"source":s.splitlines(keepends=True)})
def code(s,outputs=()):
    cells.append({"cell_type":"code","metadata":{},"source":s.splitlines(keepends=True),"execution_count":sum(c["cell_type"]=="code" for c in cells)+1,"outputs":list(outputs)})
def text(s):
    return {"output_type":"stream","name":"stdout","text":s.splitlines(keepends=True)}
def table(df):
    return {"output_type":"display_data","metadata":{},"data":{"text/html":df.to_html(index=False,float_format=lambda x:f"{x:.3f}"),"text/plain":df.to_string(index=False)}}
def img(key):
    return {"output_type":"display_data","metadata":{},"data":{"image/png":base64.b64encode((FIGURES/f"{key}.png").read_bytes()).decode(),"text/plain":key}}
raw=load_dataset()
df,audit=clean_data(raw)
t=build_tables(raw,df,audit)
notes=findings(df,t)
md("# AquaSense | Water quality exploratory analysis\n\n![AquaSense banner](../assets/banner.png)\n\n**JIT ACM 15 Days Dev Challenge 2026 · Data Science**\n\nExplore the synthetic observations, validate the sample keys, compare water sources and understand seasonality and statistical relationships. This study is descriptive, not a drinking-water safety assessment. The original CSV is preserved. [Data dictionary](../data/DATASET.md) · [HTML report](../reports/AquaSense_Report.html) · [Project guide](../README.md).")
md("## 1. Set up and load\nThe raw dataset contains 15 fields. The reusable loader resolves paths relative to its own module, so the notebook can start in the project root or notebooks folder.")
code("""from pathlib import Path
import sys
import pandas as pd
from IPython.display import display, Image
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'src/analysis.py').exists())
sys.path.insert(0, str(root))
from src.load_data import load_dataset
from src.analysis import clean_data, build_tables, save_tables, make_figures, write_report, METRICS, findings, FIGURE_INFO
raw = load_dataset()
print(f'Raw shape: {raw.shape}')
display(raw.head())""",[text(f"Raw shape: {raw.shape}\n"),table(raw.head())])
md("## 2. Inspect raw records\nA row represents a sample, not a unique station. Inspect types, missingness and raw category variations before modifying anything.")
code("""profile = pd.DataFrame({'field': raw.columns, 'dtype': raw.dtypes.astype(str).values, 'missing': raw.isna().sum().values, 'distinct': raw.nunique().values})
display(profile)
print('Exact duplicates:', raw.duplicated().sum())
print('Source label variants:', raw.water_source.nunique())""",[table(pd.DataFrame({"field":raw.columns,"dtype":raw.dtypes.astype(str).values,"missing":raw.isna().sum().values,"distinct":raw.nunique().values})),text(f"Exact duplicates: {raw.duplicated().sum()}\nSource label variants: {raw.water_source.nunique()}\n")])
md("## 3. Clean and validate\nRemove exact copies, preserve original labels, normalize whitespace/case, parse ISO and day-first dates using explicit formats, and validate IDs, measurement domains and station mappings. Keep missing readings as unknown and leave extremes intact. Derive year, month and season for time comparisons.")
code("""df, audit = clean_data(raw)
display(audit)
print(f'Clean data: {len(df):,} samples; {df.sampling_location.nunique()} stations; {df.district.nunique()} districts; {df.state.nunique()} states')""",[table(audit),text(f"Clean data: {len(df):,} samples; {df.sampling_location.nunique()} stations; {df.district.nunique()} districts; {df.state.nunique()} states\n")])
md("## 4. Prepare the analytical assets\nGenerate the processed tables, all charts and report using the same reusable source module. These outputs are shared by the notebook, README and report. The generated files are saved relative to the project folder.")
code("""tables = build_tables(raw, df, audit)
save_tables(tables)
make_figures(df, tables)
write_report(raw, df, tables)
def show_chart(key):
    display(Image(filename=str(root / 'reports' / 'figures' / f'{key}.png')))
print(f'{len(tables)} CSV tables and {len(FIGURE_INFO)} charts generated.')""",[text(f"{len(t)} CSV tables and {len(FIGURE_INFO)} charts generated.\n")])
sections=[
("5. Missingness and sampling coverage",["01_data_quality","12_missingness_by_source","02_sampling_coverage"],notes[4][1],"missingness"),
("6. Measurement distributions and source profiles",["03_distributions","04_source_comparison"],notes[0][1]+" "+notes[3][1],"descriptive_statistics"),
("7. Statistical relationships",["05_correlation","06_relationships"],notes[1][1],"correlation_pair_counts"),
("8. Temporal and seasonal patterns",["07_seasonality","08_time_trends"],notes[2][1],None),
("9. District and station coverage",["09_district_coverage","10_district_conductivity"],notes[5][1],None),
("10. Review unusual observations",["11_extremes"],notes[6][1],"outlier_flags"),
]
for title,keys,interpretation,tab in sections:
    md("## "+title+"\n\n"+interpretation)
    if tab:
        if tab=="correlation_pair_counts":
            code("display(tables['correlation_pair_counts'].reset_index())",[table(t[tab].reset_index())])
        elif tab=="outlier_flags":
            code("display(tables['outlier_flags'].head(10))",[table(t[tab].head(10))])
        else:
            code(f"display(tables['{tab}'])",[table(t[tab])])
    for key in keys:
        _,label,caption=next(x for x in FIGURE_INFO if x[0]==key)
        md("### "+label+"\n"+caption)
        code(f"show_chart('{key}')",[img(key)])
md("## 11. Source comparison: median and spread\nThe median and IQR are robust summaries, while the mean can be more sensitive to extreme values. Inspect available sample counts per metric.")
s=t["source_statistics"].query("metric == 'conductivity_us_cm'")[["water_source","n","mean","median","q1","q3","iqr"]]
code("""conductivity = tables['source_statistics'].query("metric == 'conductivity_us_cm'")[['water_source','n','mean','median','q1','q3','iqr']]
display(conductivity)""",[table(s)])
md("## 12. Interactive investigation\nChange these variables and rerun the cell to explore districts and sources for a specific measurement. For browser-based filters, open the [offline interactive report](../reports/AquaSense_Report.html).")
filter_code="""selected_state = 'Maharashtra'
selected_source = 'Groundwater'
selected_metric = 'conductivity_us_cm'
subset = df.loc[(df.state == selected_state) & (df.water_source == selected_source)]
comparison = subset.groupby('district')[selected_metric].agg(n='count', median='median', q1=lambda x: x.quantile(.25), q3=lambda x: x.quantile(.75)).reset_index()
display(comparison)"""
subset=df[(df.state=="Maharashtra")&(df.water_source=="Groundwater")]
comparison=subset.groupby("district")["conductivity_us_cm"].agg(n="count",median="median",q1=lambda x:x.quantile(.25),q3=lambda x:x.quantile(.75)).reset_index()
code(filter_code,[table(comparison)])
md("## 13. Conclusion and limitations\n\n" + "\n\n".join(f"**{a}.** {b}" for a,b in notes) + "\n\n**Next steps:** review measurement gaps and extreme observations, compare matched sources and repeated stations, and use actual laboratory and environmental measurements before drawing real-world conclusions. No ground-truth potability labels or safety thresholds exist in this dataset.\n\n[Full report](../reports/AquaSense_Report.html) · [Markdown report](../reports/AquaSense_Report.md) · [Processed data](../data/processed/) · [Figures](../reports/figures/) · [Reusable analysis](../src/analysis.py).")
for i,c in enumerate(cells): c["id"]=f"aqua-{i:03d}"
notebook={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python","version":"3.10+"}},"nbformat":4,"nbformat_minor":5}
(ROOT/"notebooks/AquaSense.ipynb").write_text(json.dumps(notebook,ensure_ascii=False,indent=1),encoding="utf-8")
print(f"Notebook: {len(cells)} cells, generated outputs.")
