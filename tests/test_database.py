import tempfile,unittest
from pathlib import Path
from database.db_manager import add_watchlist,get_watchlist,remove_watchlist,create_portfolio,add_portfolio_item,list_portfolio_items,remove_portfolio_item,save_scan,list_scans,save_notification,list_saved_notifications,remove_saved_notification,record_update,list_update_history

class DatabaseTests(unittest.TestCase):
    def setUp(self): self.temp=tempfile.TemporaryDirectory(); self.path=Path(self.temp.name)/"test.sqlite3"
    def tearDown(self): self.temp.cleanup()
    def test_watchlist_crud_and_duplicate(self):
        add_watchlist("tester","PPF",self.path); add_watchlist("tester","PPF",self.path)
        self.assertEqual(get_watchlist("tester",self.path),["PPF"]); remove_watchlist("tester","PPF",self.path); self.assertEqual(get_watchlist("tester",self.path),[])
    def test_portfolio_crud(self):
        pid=create_portfolio("tester","Core",self.path); add_portfolio_item(pid,"PPF",1000,7,5,self.path)
        self.assertEqual(list_portfolio_items(pid,self.path)[0]["amount"],1000); remove_portfolio_item(1,self.path); self.assertEqual(list_portfolio_items(pid,self.path),[])
    def test_scan_and_notification_history(self):
        save_scan("tester","URL","example.test",20,{"risk_score":20},self.path); self.assertEqual(len(list_scans("tester",self.path)),1)
        save_notification("tester","RBI","Notice","https://rbi.org.in/n","Banking",self.path); self.assertEqual(len(list_saved_notifications("tester",self.path)),1)
        remove_saved_notification(1,"tester",self.path); self.assertEqual(list_saved_notifications("tester",self.path),[])
        self.assertTrue(record_update("source","item","title",self.path)); self.assertFalse(record_update("source","item","title",self.path)); self.assertEqual(len(list_update_history(self.path)),1)

if __name__=="__main__":unittest.main()
