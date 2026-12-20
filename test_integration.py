import pytest
from pathlib import Path
import database as db

@pytest.fixture
def accounts(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path/'test.db'))
    monkeypatch.setattr(db, 'UPLOAD_DIR', str(tmp_path/'uploads'))
    db.init_db()
    assert db.register_user('a@example.test','passwordA')
    assert db.register_user('b@example.test','passwordB')
    return db.login_user('a@example.test','passwordA')[0], db.login_user('b@example.test','passwordB')[0]

def test_identity(accounts):
    a,b=accounts
    assert a != b
    assert db.login_user('a@example.test','passwordA')[0] == a
    assert db.login_user('a@example.test','wrong') is None
    assert not db.register_user('a@example.test','other')
    with db.connect() as c:
        assert c.execute('SELECT password_hash FROM users WHERE id=?',(a,)).fetchone()[0].startswith('pbkdf2_sha256$')

def test_video_isolation(accounts):
    a,b=accounts
    first=db.store_video(a,'Przysiad','same.mp4',b'fixture','80/100',2)
    second=db.store_video(a,'Przysiad','same.mp4',b'fixture2','90/100',3)
    third=db.store_video(b,'Przysiad','same.mp4',b'fixture3','70/100',1)
    assert len({first,second,third})==3
    assert {r[1] for r in db.get_user_videos(a)}=={first,second}
    assert {r[1] for r in db.get_user_videos(b)}=={third}
    assert (Path(db.UPLOAD_DIR)/first).read_bytes()==b'fixture'
    with pytest.raises(Exception):
        db.store_video(999,'Przysiad','same.mp4',b'x','0',0)
    assert len(list(Path(db.UPLOAD_DIR).iterdir()))==3

def test_reminder_isolation_and_persistence(accounts):
    a,b=accounts
    settings={'enabled':True,'time':'10:30','days':[0,2]}
    db.save_reminder(a,settings)
    db.save_reminder(b,dict(settings,time='15:00'))
    db.init_db()
    assert db.load_reminder(a)==settings
    assert db.load_reminder(b)['time']=='15:00'
    with pytest.raises(ValueError):
        db.save_reminder(a,dict(settings,time='10:03'))
    assert db.load_reminder(a)==settings
