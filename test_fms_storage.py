import json
import database as db


def test_fms_analysis_is_owned_by_user(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path / 'test.db'))
    monkeypatch.setattr(db, 'UPLOAD_DIR', str(tmp_path / 'uploads'))
    db.init_db()
    assert db.register_user('owner@example.test', 'password123')
    assert db.register_user('other@example.test', 'password123')
    owner = db.login_user('owner@example.test', 'password123')[0]
    other = db.login_user('other@example.test', 'password123')[0]
    aid = db.save_fms_analysis(owner, 'Przysiad', 'sag.mp4', 'front.mp4', {'rep_count': {'sagittal': 2}}, {'status': 'offline', 'text': 'No key'})
    assert len(db.get_user_fms_analyses(owner)) == 1
    assert db.get_user_fms_analyses(other) == []
    row = db.get_user_fms_analyses(owner)[0]
    assert row[0] == aid
    assert json.loads(row[4])['rep_count']['sagittal'] == 2
