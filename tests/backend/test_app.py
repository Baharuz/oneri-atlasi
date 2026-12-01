import os
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["FRONTEND_ORIGIN"] = "http://localhost:5173"
from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db import Base, get_db
from app.catalog import DESCRIPTIONS, seed
from app.main import app
from app.models import Content
from app.recommend import recommend

engine = create_engine("sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
with Session() as db: seed(db)
def override_db():
    with Session() as db: yield db
app.dependency_overrides[get_db] = override_db

def client(): return TestClient(app, headers={"Origin":"http://localhost:5173"})
def csrf_headers(c): return {"X-CSRF-Token":c.cookies.get("csrf","")}

def test_catalog_and_cross_category():
    c=client()
    source=next(x for x in c.get('/api/contents').json() if x['title']=='Dune')
    result=c.post('/api/recommend',json={'source_ids':[source['id']],'answers':{'categories':['film','oyun']}}).json()
    assert result['film'] and result['oyun']
    assert all(x['content']['id']!=source['id'] for rows in result.values() for x in rows)
    assert all(x['reason'] for rows in result.values() for x in rows)
    assert any(x['content']['title']=='Blade Runner 2049' for x in result['film'][:8])

def test_cross_category_recommendation_quality():
    expectations = {
        ('Dune', 'film'): {'Blade Runner', '2001: A Space Odyssey'},
        ('Arrival', 'oyun'): {'Firewatch', 'Outer Wilds'},
        ('Stardew Valley', 'dizi'): {'Parks and Recreation', 'Ted Lasso'},
        ('Dark', 'kitap'): {'Solaris', 'Üç Cisim Problemi'},
    }
    with Session() as db:
        contents=db.query(Content).all()
        for (title, category), expected in expectations.items():
            source=next(item for item in contents if item.title==title)
            rows=recommend(contents,[source],{'categories':[category]})[category]
            assert expected.intersection(row['content'].title for row in rows[:5])
            assert all(row['content'].category==category for row in rows)

def test_feature_changes_ranking():
    with Session() as db:
        contents=db.query(Content).all()
        source=next(x for x in contents if x.title=='Küçük Prens')
        friendship=recommend(contents,[source],{'features':['dostluk'],'categories':['oyun']})['oyun']
        exploration=recommend(contents,[source],{'features':['keşif'],'categories':['oyun']})['oyun']
        assert [x['content'].id for x in friendship] != [x['content'].id for x in exploration]


def test_recommendation_quality_across_categories():
    expectations = {
        'Stardew Valley': ('Animal Crossing: New Horizons', 'Harvest Moon: Friends of Mineral Town'),
        'Dune': ('Vakıf', 'Hyperion'),
        'Arrival': ('Contact', 'Blade Runner'),
        'Dark': ('Fringe', '12 Monkeys'),
        'Outer Wilds': ('Subnautica', 'Tunic'),
        'Karanlığın Sol Eli': ('Mülksüzler', 'Solaris'),
        'The Lighthouse': ('The Wailing', 'Shutter Island'),
        'Severance': ('The OA', 'Counterpart'),
    }
    with Session() as db:
        contents = db.query(Content).all()
        for title, expected in expectations.items():
            source = next(item for item in contents if item.title == title)
            rows = recommend(contents, [source], {'categories': [source.category]})[source.category]
            titles = [row['content'].title for row in rows]
            assert all(row['content'].category == source.category for row in rows)
            assert all(value in titles for value in expected), (title, titles)
            assert all(row['score'] > 0 and row['reason'] for row in rows)

def test_seed_expands_existing_catalog_idempotently():
    from app.models import ContentTag
    isolated_engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(isolated_engine)
    with sessionmaker(bind=isolated_engine)() as db:
        original = Content(category="kitap", title="Dune", description="Elle düzenlenmiş açıklama", genres=["bilimkurgu"], themes=["siyasi entrika"], moods=["destansı"], source="local", source_id="kitap-1")
        pattern = Content(category="kitap", title="Yüzüklerin Efendisi", description="Yüzüklerin Efendisi: dostluk temalarını destansı bir atmosferle buluşturan bir kitap.", genres=["fantastik"], themes=["dostluk"], moods=["destansı"], source="local", source_id="kitap-2")
        db.add_all([original, pattern])
        db.commit()
        original_id = original.id
        seed(db)
        assert db.query(Content).count() == 500
        assert db.get(Content, original_id).description == "Elle düzenlenmiş açıklama"
        assert db.query(Content).filter_by(source_id="kitap-2").one().description == DESCRIPTIONS[("kitap", "Yüzüklerin Efendisi")]
        assert db.query(ContentTag).count() > 0
        new_book = db.query(Content).filter_by(source="local", source_id="kitap-16").one()
        assert new_book.title == "Fahrenheit 451"
        assert "temalarını" not in new_book.description
        links = db.query(ContentTag).count()
        seed(db)
        assert db.query(Content).count() == 500
        assert db.query(ContentTag).count() == links

def test_user_isolation_persistence_and_ephemeral_answers():
    a,b=client(),client()
    assert a.post('/api/auth/register',json={'email':'a@example.com','password':'password123'}).status_code==200
    assert b.post('/api/auth/register',json={'email':'b@example.com','password':'password123'}).status_code==200
    source=next(x for x in a.get('/api/contents').json() if x['title']=='Dune')
    assert a.put(f"/api/me/contents/{source['id']}/favorite",headers=csrf_headers(a)).status_code==200
    assert a.put('/api/me/preferences',json={'features':['siyasi entrika'],'categories':['film'],'source_ids':[source['id']]},headers=csrf_headers(a)).status_code==200
    assert a.post('/api/recommend',json={'source_ids':[source['id']],'answers':{'features':['ayrıntılı evren'],'categories':['film']}},headers=csrf_headers(a)).status_code==200
    assert a.get('/api/me').json()['preferences']['features']==['siyasi entrika']
    assert a.get('/api/me').json()['preferences']['source_ids']==[source['id']]
    assert b.get('/api/me').json()['favorites']==[]
    assert b.get('/api/me/history').json()==[]
    assert a.post('/api/auth/logout',headers=csrf_headers(a)).status_code==200
    assert a.post('/api/auth/login',json={'email':'a@example.com','password':'password123'}).status_code==200
    assert source['id'] in a.get('/api/me').json()['favorites']
    assert a.get('/api/me/history').json()
    assert a.put(f"/api/me/contents/{source['id']}/like",headers=csrf_headers(a)).status_code==200
    assert a.put(f"/api/me/contents/{source['id']}/dislike",headers=csrf_headers(a)).status_code==200
    assert a.get('/api/me').json()['feedback'][str(source['id'])]=='dislike'
    assert a.put(f"/api/me/contents/{source['id']}/favorite").status_code==403

def test_single_source_recommendations():
    c=client()
    items=c.get('/api/contents').json()
    for category in ('kitap','oyun'):
        source=next(x for x in items if x['category']==category and x['themes'])
        r=c.get(f"/api/contents/{source['id']}/recommendations")
        assert r.status_code==200
        data=r.json()
        assert data['source']['id']==source['id']
        assert data['results'] and all(x['content']['category']==category and x['content']['id']!=source['id'] for x in data['results'])
        assert all(x['reason'] and x['score']>0 for x in data['results'])
    assert c.get('/api/contents/999999/recommendations').status_code==404

def test_guest_search_and_single_source_recommendation():
    c=client()
    found=c.get('/api/contents',params={'q':'disco'}).json()
    assert found and all('disco' in x['title'].lower() for x in found)
    source=found[0]
    data=c.get(f"/api/contents/{source['id']}/recommendations").json()
    assert data['source']['id']==source['id']
    assert data['results']
    assert all(x['content']['category']==source['category'] and x['content']['id']!=source['id'] for x in data['results'])

def test_saved_persistence_and_isolation():
    a,b=client(),client()
    assert a.post('/api/auth/register',json={'email':'s1@example.com','password':'password123'}).status_code==200
    assert b.post('/api/auth/register',json={'email':'s2@example.com','password':'password123'}).status_code==200
    first=a.get('/api/contents').json()[0]
    assert a.get('/api/me/saved').json()==[]
    assert a.put(f"/api/me/contents/{first['id']}/favorite",headers=csrf_headers(a)).status_code==200
    saved=a.get('/api/me/saved').json()
    assert [x['id'] for x in saved]==[first['id']]
    assert saved[0]['title']==first['title'] and saved[0]['themes']==first['themes']
    assert b.get('/api/me/saved').json()==[]
    assert a.post('/api/auth/logout',headers=csrf_headers(a)).status_code==200
    assert a.get('/api/me/saved').status_code==401
    assert a.post('/api/auth/login',json={'email':'s1@example.com','password':'password123'}).status_code==200
    assert [x['id'] for x in a.get('/api/me/saved').json()]==[first['id']]
    assert a.delete(f"/api/me/contents/{first['id']}/favorite",headers=csrf_headers(a)).status_code==200
    assert a.get('/api/me/saved').json()==[]

def test_catalog_filtering_four_categories():
    c=client()
    items=c.get('/api/contents').json()
    assert len(items)==500 and {x['category'] for x in items}=={'kitap','film','dizi','oyun'}
    for category in ('kitap','film','dizi','oyun'):
        rows=c.get('/api/contents',params={'category':category}).json()
        assert len(rows)==125 and all(x['category']==category for x in rows)
    assert c.get('/api/contents',params={'category':'gecersiz'}).status_code==422
    assert c.get('/api/contents',params={'q':'siyasi entrika'}).json()==[]

def test_quality_report_flags_missing():
    from app.catalog import quality_issues
    blank=Content(category='kitap',title='Boş Açıklamalı Deneme',description='   ',genres=[],themes=[],moods=[],source='local',source_id='test-blank')
    pattern=Content(category='kitap',title='Kalıp Deneme',description='Kalıp Deneme: dostluk temalarını sakin bir atmosferle buluşturan bir kitap.',genres=[],themes=[],moods=[],source='local',source_id='test-pattern')
    with Session() as db:
        db.add_all([blank,pattern]); db.commit()
        try:
            issues=quality_issues(db)
            blank_issues=[x for x in issues if x['id']==blank.id]
            assert blank_issues and set(blank_issues[0]['issues'])>={'description','image_url','image_credit','image_source_url'}
            assert 'pattern_description' in next(x for x in issues if x['id']==pattern.id)['issues']
        finally:
            db.delete(blank); db.delete(pattern); db.commit()
    assert issues
    assert {x['category'] for x in issues}<={'kitap','film','dizi','oyun'}
    assert any('image_url' in x['issues'] for x in issues)
    assert any('description' in x['issues'] for x in issues)
    assert any('image_credit' in x['issues'] for x in issues)
    assert any('image_source_url' in x['issues'] for x in issues)
    assert all(x['id'] and x['title'] for x in issues)


def test_feedback_filters_recommendations_and_can_be_undone():
    c = client()
    assert c.post('/api/auth/register', json={'email': 'feedback-flow@example.com', 'password': 'password123'}).status_code == 200
    items = c.get('/api/contents').json()
    source = next(item for item in items if item['title'] == 'Dune')
    body = {'source_ids': [source['id']], 'answers': {'categories': ['film']}}
    def results():
        response = c.post('/api/recommend', json=body, headers=csrf_headers(c))
        assert response.status_code == 200
        return response.json()['film']
    initial = results()
    candidate = initial[0]['content']['id']
    path = f'/api/me/contents/{candidate}'
    assert c.put(path + '/favorite', headers=csrf_headers(c)).status_code == 200
    assert c.put(path + '/like', headers=csrf_headers(c)).status_code == 200
    assert c.get('/api/me').json()['feedback'][str(candidate)] == 'like'
    assert c.put(path + '/dislike', headers=csrf_headers(c)).status_code == 200
    assert c.get('/api/me').json()['feedback'][str(candidate)] == 'dislike'
    assert candidate not in [row['content']['id'] for row in results()]
    assert candidate in [item['id'] for item in c.get('/api/me/saved').json()]
    # Undo restores the previous like; deleting that like clears feedback entirely.
    assert c.put(path + '/like', headers=csrf_headers(c)).status_code == 200
    assert candidate in [row['content']['id'] for row in results()]
    assert c.delete(path + '/like', headers=csrf_headers(c)).status_code == 200
    assert str(candidate) not in c.get('/api/me').json()['feedback']


def test_account_saved_memory_persists_and_is_isolated():
    a, b = client(), client()
    for c, email in [(a, 'memory-a@example.com'), (b, 'memory-b@example.com')]:
        assert c.post('/api/auth/register', json={'email': email, 'password': 'password123'}).status_code == 200
    items = a.get('/api/contents').json()
    source = next(item for item in items if item['title'] == 'Dune')
    url = f"/api/contents/{source['id']}/recommendations"
    baseline = a.get(url).json()['results']
    candidate = baseline[0]['content']['id']
    def score(rows):
        return next(row['score'] for row in rows if row['content']['id'] == candidate)
    path = f'/api/me/contents/{candidate}'
    assert a.put(path + '/favorite', headers=csrf_headers(a)).status_code == 200
    boosted = a.get(url).json()['results']
    assert score(boosted) > score(baseline)
    assert b.get(url).json()['results'] == baseline
    assert a.post('/api/auth/logout', headers=csrf_headers(a)).status_code == 200
    assert a.get(url).json()['results'] == baseline
    assert a.post('/api/auth/login', json={'email': 'memory-a@example.com', 'password': 'password123'}).status_code == 200
    assert a.get(url).json()['results'] == boosted
    assert a.delete(path + '/favorite', headers=csrf_headers(a)).status_code == 200
    assert a.get(url).json()['results'] == baseline


def test_profile_edit_persistence_and_request_history_are_separate():
    from app.main import account_memory
    from app.models import User
    c = client()
    assert c.post('/api/auth/register', json={'email': 'profile-memory@example.com', 'password': 'password123'}).status_code == 200
    user_id = c.get('/api/me').json()['id']
    items = c.get('/api/contents').json()
    source = next(item for item in items if item['title'] == 'Stardew Valley')
    prefs = {'features': ['gizem'], 'moods': ['karanlık']}
    assert c.put('/api/me/preferences', json=prefs, headers=csrf_headers(c)).status_code == 200
    assert c.post('/api/recommend', json={'source_ids': [source['id']], 'answers': {'features': ['dostluk'], 'moods': ['neşeli']}}, headers=csrf_headers(c)).status_code == 200
    assert c.get('/api/me').json()['preferences']['features'] == ['gizem']
    assert c.post('/api/auth/logout', headers=csrf_headers(c)).status_code == 200
    assert c.post('/api/auth/login', json={'email': 'profile-memory@example.com', 'password': 'password123'}).status_code == 200
    assert c.get('/api/me').json()['preferences']['moods'] == ['karanlık']
    with Session() as db:
        contents = db.query(Content).all()
        feedback, remembered, past = account_memory(db.get(User, user_id), db, contents)
        assert remembered == [] and len(past) == 1
        assert 'dostluk' in past[0]['features'] and 'neşeli' in past[0]['moods']
        assert account_memory(None, db, contents) == ({}, [], [])
    assert c.put('/api/me/preferences', json={'features': [], 'moods': []}, headers=csrf_headers(c)).status_code == 200
    assert c.get('/api/me').json()['preferences']['features'] == []


def test_memory_is_bounded_and_dislikes_override_saved_items():
    from types import SimpleNamespace
    def item(id, themes):
        return SimpleNamespace(id=id, title=str(id), category='kitap', themes=themes, moods=[], genres=[], pace=None, audience=None)
    source, candidate, saved = item(1, ['gizem']), item(2, ['gizem', 'dostluk']), item(3, ['dostluk'])
    base = recommend([source, candidate], [source], {'categories': ['kitap']})['kitap'][0]['score']
    one = recommend([source, candidate], [source], {'categories': ['kitap']}, remembered=[saved])['kitap'][0]['score']
    many = recommend([source, candidate], [source], {'categories': ['kitap']}, remembered=[saved]*100)['kitap'][0]['score']
    assert one > base and many == one
    historical = recommend([source, candidate], [source], {'categories': ['kitap']}, past_answers=[{'features':['dostluk']}])['kitap'][0]['score']
    assert historical > base

    disliked_memory = recommend([source, candidate], [source], {'categories': ['kitap']}, feedback={3:'dislike'}, remembered=[saved])['kitap'][0]['score']
    assert disliked_memory == base
    assert recommend([source, candidate], [source], {'categories': ['kitap']}, feedback={2:'dislike'})['kitap'] == []


def test_history_open_preserves_stored_order_and_is_account_scoped():
    from app.models import RecommendationRun
    a,b=client(),client()
    for c,email in [(a,'history-owner@example.com'),(b,'history-other@example.com')]:
        assert c.post('/api/auth/register',json={'email':email,'password':'password123'}).status_code==200
    items=a.get('/api/contents').json()
    sources=[next(item for item in items if item['title']==title) for title in ['Dune','Arrival']]
    response=a.post('/api/recommend',json={'source_ids':[item['id'] for item in sources],'answers':{'categories':['oyun'],'mode':'surprise'}},headers=csrf_headers(a))
    assert response.status_code==200
    original=response.json()
    listing=a.get('/api/me/history').json()
    run_id=listing[0]['id']
    assert [source['title'] for source in listing[0]['sources']]==['Dune','Arrival']
    assert listing[0]['count']==len(original['oyun'])
    detail=a.get(f'/api/me/history/{run_id}').json()
    assert detail['results']==original
    assert len(a.get('/api/me/history').json())==1
    assert b.get(f'/api/me/history/{run_id}').status_code==404
    assert client().get(f'/api/me/history/{run_id}').status_code==401
    # Existing ID-only records remain readable and do not invent historic reasons.
    with Session() as db:
        run=db.get(RecommendationRun,run_id)
        run.results={'oyun':[original['oyun'][0]['content']['id'],999999]}
        db.commit()
    old=a.get(f'/api/me/history/{run_id}').json()
    assert old['legacy'] and old['missing_count']==1
    assert old['results']['oyun'][0]['score'] is None
    assert 'saklanmamış' in old['results']['oyun'][0]['reason']


def test_genre_feature_changes_score_for_same_and_cross_categories():
    from types import SimpleNamespace as Item
    source=Item(id=1,title='Kaynak',category='kitap',themes=[],moods=[],genres=['bilimkurgu'],pace=None,audience=None)
    for category in ['kitap','film']:
        candidate=Item(id=2,title='Aday',category=category,themes=[],moods=[],genres=['bilimkurgu'],pace=None,audience=None)
        base=recommend([candidate],[source],{'categories':[category]})[category][0]['score']
        preferred=recommend([candidate],[source],{'categories':[category],'features':['bilimkurgu']})[category][0]['score']
        assert preferred==base+5


def test_multiple_source_validation():
    c=client()
    ids=[item['id'] for item in c.get('/api/contents').json()[:6]]
    assert c.post('/api/recommend',json={'source_ids':ids[:5]}).status_code==200
    assert c.post('/api/recommend',json={'source_ids':ids}).status_code==422
    assert c.post('/api/recommend',json={'source_ids':[ids[0],ids[0]]}).status_code==422


def test_source_backed_catalog_details_preserve_manual_edits():
    from app.catalog_details import coverage
    isolated=create_engine('sqlite+pysqlite:///:memory:')
    Base.metadata.create_all(isolated)
    with sessionmaker(bind=isolated)() as db:
        seed(db)
        report=coverage(db)
        assert report['total']==500 and report['with_year']==500 and report['with_creators']==500 and report['missing']==[]
        assert report['with_imdb']>=340 and report['with_trailer']>=370 and report['with_seasons']==125 and report['with_real_cover']==500
        dune=db.query(Content).filter_by(category='kitap',title='Dune').one()
        assert dune.year==1965 and dune.creators==['Frank Herbert']
        dune.year=1966;dune.creators=['Elle düzenlenmiş'];db.commit()
        seed(db)
        assert dune.year==1966 and dune.creators==['Elle düzenlenmiş']

def test_verified_details_serialized_with_episodes_only_on_detail():
    c=client()
    with Session() as db:
        item=Content(category='dizi',title='Detay Serisi',description='Doğrulanmış ayrıntıları olan bir dizi.',genres=['bilimkurgu'],themes=['zaman'],moods=['karanlık'],year=2015,creators=['Travis Fickett'],imdb_rating=7.7,imdb_rating_source='https://www.imdb.com/title/tt3148266/',imdb_rating_captured_on=date(2026,12,1),first_air_date=date(2015,1,16),last_air_date=date(2018,7,6),season_count=1,episode_count=2,runtime_status='final',main_cast=['Aaron Stanford'],episodes=[{'season':1,'number':1,'title':'Pilot','airdate':'2015-01-16'},{'season':1,'number':2,'title':'Final','airdate':'2018-07-06'}],episodes_source_url='https://api.tvmaze.com/shows/614/episodes',trailer_url='https://www.youtube.com/watch?v=wZNcVYqnCFw',external_links=[{'label':'JustWatch Türkiye','url':'https://www.justwatch.com/tr/tv-sovu/12-maymun'}],source='local',source_id='test-dizi-1')
        db.add(item);db.commit();content_id=item.id
    try:
        detail=c.get(f'/api/contents/{content_id}').json()
        assert detail['imdb_rating']==7.7 and detail['imdb_rating_captured_on']=='2026-12-01'
        assert detail['imdb_rating_source']=='https://www.imdb.com/title/tt3148266/'
        assert detail['first_air_date']=='2015-01-16' and detail['last_air_date']=='2018-07-06'
        assert (detail['season_count'],detail['episode_count'],detail['runtime_status'])==(1,2,'final')
        assert detail['main_cast']==['Aaron Stanford'] and detail['episodes'][0]['title']=='Pilot'
        assert detail['trailer_url']=='https://www.youtube.com/watch?v=wZNcVYqnCFw'
        assert detail['external_links']==[{'label':'JustWatch Türkiye','url':'https://www.justwatch.com/tr/tv-sovu/12-maymun'}]
        listed=next(row for row in c.get('/api/contents').json() if row['id']==content_id)
        assert listed['episodes']==[] and listed['imdb_rating']==7.7
        assert listed['trailer_url']=='https://www.youtube.com/watch?v=wZNcVYqnCFw'
        assert next(row for row in c.get('/api/contents').json() if row['id']!=content_id and row['category']=='kitap')['imdb_rating'] is None
    finally:
        with Session() as db:
            db.delete(db.get(Content,content_id));db.commit()


def test_health_endpoints():
    c = client()
    for path in ("/health", "/api/health"):
        response = c.get(path)
        assert response.status_code == 200
        body = response.json()
        assert body["ok"] is True and body["status"] == "ok" and body["database"] == "ok"


def test_auth_conflict_wrong_password_and_csrf_protection():
    c = client()
    first = c.post("/api/auth/register", json={"email": "conflict@example.com", "password": "password123"})
    assert first.status_code == 200
    duplicate = c.post("/api/auth/register", json={"email": "CONFLICT@example.com", "password": "password123"})
    assert duplicate.status_code == 409
    bad_login = c.post("/api/auth/login", json={"email": "conflict@example.com", "password": "wrongpassword"})
    assert bad_login.status_code == 401
    missing_csrf = c.post("/api/auth/logout")
    assert missing_csrf.status_code == 403
    ok_logout = c.post("/api/auth/logout", headers=csrf_headers(c))
    assert ok_logout.status_code == 200


def test_normalize_database_url_supports_cloud_postgres_schemes():
    from app.db import normalize_database_url

    assert normalize_database_url("postgres://u:p@host:5432/db") == "postgresql+psycopg://u:p@host:5432/db"
    assert normalize_database_url("postgresql://u:p@host:5432/db") == "postgresql+psycopg://u:p@host:5432/db"
    assert normalize_database_url("postgresql+psycopg://u:p@host/db") == "postgresql+psycopg://u:p@host/db"
    assert normalize_database_url("sqlite+pysqlite:///:memory:") == "sqlite+pysqlite:///:memory:"
