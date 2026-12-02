from types import SimpleNamespace

from app.recommend import recommend


def work(id, title, themes, moods=(), genres=()):
    return SimpleNamespace(id=id, title=title, category='kitap', themes=list(themes),
                           moods=list(moods), genres=list(genres), pace=None, audience=None)


def test_distinctive_overlap_outranks_common_overlap():
    source = work(1, 'Kaynak', ['dostluk', 'zaman döngüsü'])
    common = work(2, 'A yaygın', ['dostluk'])
    rare = work(3, 'Z ayırt edici', ['zaman döngüsü'])
    fillers = [work(i, str(i), ['dostluk']) for i in range(4, 24)]
    rows = recommend([source, common, rare, *fillers], [source], {'categories': ['kitap']})['kitap']
    assert rows[0]['content'].id == rare.id
    assert 'zaman döngüsü' in rows[0]['reason']


def test_unrelated_extra_tags_do_not_improve_rank():
    source = work(1, 'Kaynak', ['keşif', 'doğa'])
    focused = work(2, 'Z odaklı', ['keşif', 'doğa'])
    broad = work(3, 'A çok etiketli', ['keşif', 'doğa', *[f'ek-{i}' for i in range(12)]])
    rows = recommend([source, focused, broad], [source], {'categories': ['kitap']})['kitap']
    assert rows[0]['content'].id == focused.id
    assert rows[0]['score'] > rows[1]['score']


def test_duplicate_tags_and_reason_labels_do_not_inflate_scores():
    source = work(1, 'Kaynak', ['gizem'], moods=['gizem'])
    candidate = work(2, 'Aday', ['gizem'], moods=['gizem'])
    first = recommend([source, candidate], [source], {'categories': ['kitap']})['kitap'][0]
    candidate.themes *= 3
    second = recommend([source, candidate], [source], {'categories': ['kitap']})['kitap'][0]
    assert first['score'] == second['score']
    assert second['reason'].count('gizem') == 1


def test_no_overlap_is_not_rescued_by_novelty_or_like():
    source = work(1, 'Kaynak', ['keşif'])
    candidate = work(2, 'İlgisiz', ['romantizm'])
    for mode in ('close', 'discover', 'surprise'):
        assert recommend([source, candidate], [source], {'categories': ['kitap'], 'mode': mode},
                         feedback={2: 'like'})['kitap'] == []
