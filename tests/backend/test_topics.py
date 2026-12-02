from app.models import Content
from app.topics import topic_recommend
from test_app import client, Session


def test_zombie_only_request_and_validation():
    c = client()
    assert any(row['name'] == 'zombi salgını' and row['count'] > 0 for row in c.get('/api/topics').json())
    response = c.post('/api/topics/recommend', json={'topics':['zombi salgını'], 'categories':['film', 'dizi', 'oyun']})
    assert response.status_code == 200
    groups = response.json()
    assert any(row['content']['title'] == 'Train to Busan' for row in groups['film'])
    assert any(row['content']['title'] == 'The Last of Us' for row in groups['dizi'])
    assert all('zombi salgını' in row['content']['topics'] for rows in groups.values() for row in rows)
    for data in ({}, {'topics':['uydurma']}, {'topics':['zombi salgını'], 'categories':['müzik']}, {'source_ids':[99999]}):
        assert c.post('/api/topics/recommend', json=data).status_code == 422
    assert c.post('/api/topics/recommend', json={'topics':['zombi salgını', 'büyücülük eğitimi'], 'categories':['film']}).json() == {'film': []}


def test_outer_wilds_subject_overlap_and_exclusions():
    with Session() as db:
        items = db.query(Content).all()
        source = next(item for item in items if item.title == 'Outer Wilds')
        rows = topic_recommend(items, [source], categories=['kitap'])['kitap']
        assert rows
        assert all(set(row['content'].topics) & set(source.topics) for row in rows)
        assert 'Simyacı' not in [row['content'].title for row in rows]
        excluded = rows[0]['content'].id
        rows = topic_recommend(items, [source], categories=['kitap', 'oyun'], feedback={excluded:'dislike'})
        assert all(row['content'].id not in {source.id, excluded} for group in rows.values() for row in group)


def test_seed_preserves_editorial_topic_additions():
    from app.catalog import seed
    with Session() as db:
        item = db.query(Content).filter_by(title='Outer Wilds').one()
        original = list(item.topics)
        item.topics = [*original, 'insan incelemesi']
        db.commit()
        seed(db)
        assert 'insan incelemesi' in item.topics
        item.topics = original
        db.commit()
