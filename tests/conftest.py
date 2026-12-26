import pytest
from pathlib import Path
import duckdb
from src.pipeline import run, ROOT
@pytest.fixture(scope="session")
def full_db(tmp_path_factory):
    base=tmp_path_factory.mktemp("g2")
    db=base/"g2.duckdb"
    run(ROOT/"raw",db,base/"evidence")
    return db,base/"evidence"
@pytest.fixture
def con(full_db):
    db,_=full_db
    c=duckdb.connect(str(db),read_only=True)
    yield c
    c.close()
