import unittest
from services.updates_engine import _host_allowed,fetch_updates

class UpdateEngineTests(unittest.TestCase):
    def test_host_boundary(self):
        self.assertTrue(_host_allowed("https://www.example.gov.in/circular","https://example.gov.in/"))
        self.assertFalse(_host_allowed("https://example.gov.in.attacker.test/","https://example.gov.in/"))
    def test_empty_category_selection_returns_no_sources(self):
        self.assertEqual(fetch_updates([]),[])

if __name__=="__main__":unittest.main()
