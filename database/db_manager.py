"""SQLite data-access layer. All user values are passed as SQL parameters."""
from __future__ import annotations
import json, sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from config.settings import DB_PATH
SCHEMA_PATH = Path(__file__).with_name("schema.sql")
def connect(path: str | Path | None = None) -> sqlite3.Connection:
    target=Path(path) if path else DB_PATH; target.parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(target,timeout=15); conn.row_factory=sqlite3.Row; conn.execute("PRAGMA foreign_keys=ON"); conn.execute("PRAGMA journal_mode=WAL"); return conn

@contextmanager
def db_session(path=None):
    """Commit or roll back a unit of work and always close the connection."""
    conn=connect(path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def initialize(path=None) -> None:
    with db_session(path) as conn: conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
def ensure_user(username: str,path=None) -> None:
    if not username or not username.strip(): raise ValueError("Username is required")
    initialize(path)
    with db_session(path) as conn: conn.execute("INSERT OR IGNORE INTO users(username) VALUES (?)",(username.strip(),))
def add_watchlist(username: str,name: str,path=None) -> None:
    if not username.strip() or not name.strip(): raise ValueError("Username and investment name are required")
    initialize(path)
    with db_session(path) as conn: conn.execute("INSERT OR IGNORE INTO watchlist(username,investment_name) VALUES (?,?)",(username.strip(),name.strip()))
def get_watchlist(username: str,path=None) -> list[str]:
    initialize(path)
    with db_session(path) as conn: rows=conn.execute("SELECT investment_name FROM watchlist WHERE username=? ORDER BY investment_name",(username,)).fetchall()
    return [r[0] for r in rows]
def remove_watchlist(username: str,name: str,path=None) -> None:
    initialize(path)
    with db_session(path) as conn: conn.execute("DELETE FROM watchlist WHERE username=? AND investment_name=?",(username,name))
def create_portfolio(username: str,name: str,path=None) -> int:
    if not username.strip() or not name.strip(): raise ValueError("Username and portfolio name are required")
    initialize(path)
    with db_session(path) as conn:
        conn.execute("INSERT OR IGNORE INTO portfolios(username,name) VALUES (?,?)",(username.strip(),name.strip()))
        return int(conn.execute("SELECT id FROM portfolios WHERE username=? AND name=?",(username.strip(),name.strip())).fetchone()[0])
def list_portfolios(username: str,path=None) -> list[dict[str,Any]]:
    initialize(path)
    with db_session(path) as conn: rows=conn.execute("SELECT id,name,created_at FROM portfolios WHERE username=? ORDER BY id",(username,)).fetchall()
    return [dict(r) for r in rows]
def add_portfolio_item(pid: int,name: str,amount: float,rate: float,years: float,path=None) -> None:
    if amount<0 or rate<0 or years<=0: raise ValueError("Amounts/rates must be non-negative and years must be positive")
    initialize(path)
    with db_session(path) as conn: conn.execute("INSERT INTO portfolio_items(portfolio_id,investment_name,amount,annual_rate,years) VALUES (?,?,?,?,?) ON CONFLICT(portfolio_id,investment_name) DO UPDATE SET amount=excluded.amount,annual_rate=excluded.annual_rate,years=excluded.years",(int(pid),name.strip(),float(amount),float(rate),float(years)))
def list_portfolio_items(pid: int,path=None) -> list[dict[str,Any]]:
    initialize(path)
    with db_session(path) as conn: rows=conn.execute("SELECT id,investment_name,amount,annual_rate,years FROM portfolio_items WHERE portfolio_id=? ORDER BY investment_name",(int(pid),)).fetchall()
    return [dict(r) for r in rows]
def remove_portfolio_item(item_id: int,path=None) -> None:
    initialize(path)
    with db_session(path) as conn: conn.execute("DELETE FROM portfolio_items WHERE id=?",(int(item_id),))
def save_risk_assessment(username: str,score: int,profile: str,answers: dict,path=None) -> None:
    initialize(path)
    with db_session(path) as conn: conn.execute("INSERT INTO risk_assessments(username,score,profile,answers_json) VALUES (?,?,?,?)",(username,int(score),profile,json.dumps(answers,ensure_ascii=False)))
def save_scan(username: str,kind: str,target: str,score: int|None,result: dict,path=None) -> None:
    initialize(path)
    with db_session(path) as conn: conn.execute("INSERT INTO scan_history(username,scan_type,target,risk_score,result_json) VALUES (?,?,?,?,?)",(username,kind,target,score,json.dumps(result,ensure_ascii=False,default=str)))
def list_scans(username: str,path=None,limit: int=50) -> list[dict[str,Any]]:
    initialize(path)
    with db_session(path) as conn: rows=conn.execute("SELECT * FROM scan_history WHERE username=? ORDER BY id DESC LIMIT ?",(username,int(limit))).fetchall()
    return [dict(r) for r in rows]
def delete_scan(scan_id: int,username: str,path=None) -> None:
    initialize(path)
    with db_session(path) as conn: conn.execute("DELETE FROM scan_history WHERE id=? AND username=?",(int(scan_id),username))
def save_notification(username: str,org: str,title: str,url: str,category: str="",path=None) -> None:
    initialize(path)
    with db_session(path) as conn: conn.execute("INSERT OR IGNORE INTO saved_notifications(username,organization,title,url,category) VALUES (?,?,?,?,?)",(username,org,title,url,category))
def list_saved_notifications(username: str,path=None) -> list[dict[str,Any]]:
    initialize(path)
    with db_session(path) as conn: rows=conn.execute("SELECT * FROM saved_notifications WHERE username=? ORDER BY saved_at DESC",(username,)).fetchall()
    return [dict(r) for r in rows]
def remove_saved_notification(item_id: int,username: str,path=None) -> None:
    initialize(path)
    with db_session(path) as conn: conn.execute("DELETE FROM saved_notifications WHERE id=? AND username=?",(int(item_id),username))
def record_update(source_url: str,item_url: str,title: str,path=None) -> bool:
    initialize(path)
    with db_session(path) as conn:
        cur=conn.execute("INSERT OR IGNORE INTO update_history(source_url,item_url,title) VALUES (?,?,?)",(source_url,item_url,title)); return cur.rowcount==1


def list_update_history(path=None, limit: int=100):
    initialize(path)
    with db_session(path) as conn:
        rows=conn.execute("SELECT source_url,item_url,title,first_discovered_at FROM update_history ORDER BY id DESC LIMIT ?",(int(limit),)).fetchall()
    return [dict(r) for r in rows]
