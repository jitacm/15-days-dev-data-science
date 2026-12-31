import unittest
import hashlib
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis import clean_data, build_tables, FIGURE_INFO, ROOT, COLS
from src.load_data import load_dataset, get_dataset_path

class AquaSenseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=load_dataset()
        cls.df,cls.audit=clean_data(cls.raw)
        cls.tables=build_tables(cls.raw,cls.df,cls.audit)

    def test_dataset_and_ids(self):
        self.assertEqual(self.raw.shape, (5555,15))
        self.assertEqual(len(self.df), 5500)
        self.assertTrue(self.df.sample_id.is_unique)
        self.assertEqual(self.df.district.nunique(),50)
        self.assertEqual(self.df.sampling_location.nunique(),300)
        self.assertEqual(self.df.water_source.nunique(),6)
        self.assertEqual(self.df.state.nunique(),10)

    def test_date_and_missingness(self):
        row=self.df[self.df.collection_date_raw.eq("08/12/2023")].iloc[0]
        self.assertEqual(row.collection_date,pd.Timestamp("2023-12-08"))
        self.assertEqual(self.df[COLS].isna().sum().sum(),634)
        self.assertTrue(self.df.ph.dropna().between(0,14).all())

    def test_conflicting_id_rejected(self):
        row=self.raw.iloc[[0]].copy()
        row["ph"]=9.8
        with self.assertRaises(ValueError):
            clean_data(pd.concat([self.raw,row],ignore_index=True))

    def test_location_mapping(self):
        self.assertTrue(self.df.groupby("sampling_location")[["state","district","water_source"]].nunique().eq(1).all().all())

    def test_statistics(self):
        t=self.tables
        self.assertEqual(t["district_source_coverage"].to_numpy().sum(),5500)
        self.assertEqual(t["station_coverage"].samples.sum(),5500)
        self.assertEqual(t["monthly_coverage"].samples.sum(),5500)
        self.assertEqual(t["correlation_pair_counts"].loc["ph","ph"],5289)
        self.assertAlmostEqual(t["pearson_correlation"].loc["solids_mg_l","conductivity_us_cm"],.982979,places=5)
        self.assertEqual(len(t["outlier_flags"]),631)
        self.assertTrue(set(t["outlier_flags"].sample_id).issubset(set(self.df.sample_id)))

    def test_generated_artifacts(self):
        for key,_,_ in FIGURE_INFO:
            self.assertTrue((ROOT/"reports/figures"/f"{key}.png").stat().st_size>1000)
        for key in self.tables:
            self.assertTrue((ROOT/"data/processed"/f"{key}.csv").exists())
        report=(ROOT/"reports/AquaSense_Report.html").read_text()
        self.assertIn("5,500",report)
        self.assertIn(hashlib.sha256(get_dataset_path().read_bytes()).hexdigest(),report)
        self.assertEqual(report.count('<figure id='),len(FIGURE_INFO))

if __name__=="__main__":
    unittest.main()
