from exercise_data import ROOT, load_exercises, filter_by_category, filter_by_body_part

def test_catalog():
    rows = load_exercises()
    assert len(rows) == 5
    assert len({e['id'] for e in rows}) == 5
    assert all(e['name'] and e['description'] and e['instructions'] and e['body_part'] for e in rows)
    assert all((ROOT / e['image']).is_file() for e in rows)

def test_filter_by_category_stretching():
    results = filter_by_category(category='rozciąganie')
    assert len(results) > 0
    assert all(ex['category'] == 'rozciąganie' for ex in results)
    assert all(len(ex['description']) > 0 for ex in results)

def test_body_part():
    assert [e['id'] for e in filter_by_body_part('Barki')] == ['shoulder_mobility']

def test_unknown():
    assert filter_by_category('nieznana') == []

def test_no_unverified_analysis():
    assert all(not e['analysis_supported'] for e in load_exercises())
