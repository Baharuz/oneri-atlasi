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


def test_query_aliases_negation_and_unknown_words():
    from app.topic_query import resolve_query
    assert resolve_query('zombi olsun yeter')['topics'] == ['zombi salgını']
    parsed = resolve_query('uzay ama zombi olmasın')
    assert parsed['topics'] == ['uzay yolculuğu']
    assert parsed['excluded_topics'] == ['zombi salgını']
    assert parsed['unparsed'] == []
    assert resolve_query('zombi ama çok komik olsun')['unparsed'] == ['cok', 'komik']
    # A compound subject is recognized once, not also as its generic alias.
    assert resolve_query('zombi salgını')['topics'] == ['zombi salgını']
    assert resolve_query('ZAMAN DÖNGÜSÜ')['topics'] == ['zaman döngüsü']
    assert resolve_query('uzaylı')['topics'] == ['dünya dışı yaşamla karşılaşma']


def test_topic_query_api_any_all_and_exclusion():
    c = client()
    assert c.get('/api/topics/resolve', params={'q':'zombi olsun yeter'}).json()['topics'] == ['zombi salgını']
    response = c.post('/api/topics/recommend', json={'query':'uzay ama zombi olmasın', 'limit':24})
    assert response.status_code == 200
    rows = [row for group in response.json().values() for row in group]
    assert rows
    assert all('uzay yolculuğu' in row['content']['topics'] and 'zombi salgını' not in row['content']['topics'] for row in rows)
    response = c.post('/api/topics/recommend', json={'topics':['zombi salgını','büyücülük eğitimi'],'match':'any'})
    assert response.status_code == 200
    assert any(response.json().values())
    for payload in ({'query':'bilmiyorum'}, {'query':'zombi', 'excluded_topics':['zombi salgını']}, {'query':'zombi','limit':25}, {'query':'zombi','match':'random'}, {'query':'x'*301}):
        assert c.post('/api/topics/recommend', json=payload).status_code == 422


def test_topic_ranking_rewards_specific_overlap_and_ignores_duplicates():
    from types import SimpleNamespace
    def work(id, title, topics):
        return SimpleNamespace(id=id, title=title, category='film', topics=topics, themes=[])
    source = work(1,'Kaynak',['uzay yolculuğu','zaman döngüsü'])
    focused = work(2,'Z odaklı',['uzay yolculuğu','zaman döngüsü'])
    broad = work(3,'A geniş',['uzay yolculuğu','zaman döngüsü','organize suç','suç soruşturması'])
    partial = work(4,'B kısmi',['uzay yolculuğu'])
    items=[source,focused,broad,partial]
    rows=topic_recommend(items,[source],categories=['film'])['film']
    assert [row['content'].id for row in rows] == [2,3,4]
    score=rows[0]['score']
    focused.topics *= 3
    rows=topic_recommend(items,[source],categories=['film'])['film']
    assert rows[0]['score'] == score
    assert len(rows[0]['matched_topics']) == 2


def test_expanded_classification_uses_existing_titles_and_preserves_distinctions():
    from app.topics import TOPICS, classify_topics
    with Session() as db:
        titles={item.title for item in db.query(Content).all()}
    assert all(title in titles for values in TOPICS.values() for title in values)
    assert 'zombi salgını' in classify_topics('dizi','All of Us Are Dead')
    assert 'zombi salgını' not in classify_topics('kitap','Veba')
    assert 'zaman döngüsü' not in classify_topics('film','Back to the Future')
    assert 'zamanda yolculuk' in classify_topics('film','Back to the Future')


def test_topic_api_keeps_authenticated_csrf_protection():
    from test_app import csrf_headers
    c=client()
    c.post('/api/auth/register',json={'email':'topics-security@example.com','password':'password123'})
    assert c.post('/api/topics/recommend',json={'query':'zombi'}).status_code == 403
    assert c.post('/api/topics/recommend',json={'query':'zombi'},headers=csrf_headers(c)).status_code == 200
