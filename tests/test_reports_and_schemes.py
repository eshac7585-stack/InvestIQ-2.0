import unittest
from services.report_engine import build_pdf_report
from data.rbi_schemes import RBI_SCHEMES

class ReportAndSchemeTests(unittest.TestCase):
    def test_pdf_generation(self):
        data=build_pdf_report("Test",[("Summary","Test report")],[("Rows",[["Name","Value"],["A","1"]])])
        self.assertTrue(data.startswith(b"%PDF"))
    def test_rbi_retail_direct_distinction(self):
        retail=next(x for x in RBI_SCHEMES if x["name"]=="RBI Retail Direct")
        ppf=next(x for x in RBI_SCHEMES if x["name"]=="Public Provident Fund (PPF)")
        self.assertIn("platform",retail["type"].casefold()); self.assertIn("small-savings",ppf["type"].casefold())
    def test_scheme_official_links(self):
        self.assertTrue(all(x.get("official","").startswith("https://") for x in RBI_SCHEMES))

if __name__=="__main__":unittest.main()
