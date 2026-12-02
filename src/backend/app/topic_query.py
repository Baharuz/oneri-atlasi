"""Small, explicit Turkish subject vocabulary; this is not arbitrary NLP."""
import re
import unicodedata
from .topics import TOPICS


def normalize(text):
    text = text.casefold().replace('ı', 'i')
    return ''.join(c for c in unicodedata.normalize('NFKD', text) if not unicodedata.combining(c))


ALIASES = {
    'zombi salgını': ['zombi', 'zombiler', 'zombie'],
    'zaman döngüsü': ['zaman dongulu', 'time loop', 'ayni gunu tekrar'],
    'zamanda yolculuk': ['zaman yolculugu', 'zamanda yolculuk', 'time travel'],
    'uzay yolculuğu': ['uzay', 'uzayda', 'space'],
    'dünya dışı yaşamla karşılaşma': ['uzayli', 'uzaylilar', 'alien'],
    'yapay zekâ ve bilinç': ['yapay zeka', 'robot', 'robotlar'],
    'suç soruşturması': ['dedektif', 'cinayet sorusturmasi', 'polisiye'],
    'çiftçilik ve kasaba yaşamı': ['ciftcilik', 'ciftlik'],
    'vampirler': ['vampir', 'vampire'],
    'paralel dünyalar': ['paralel evren', 'paralel evrenler', 'multiverse'],
    'casusluk ve gizli operasyonlar': ['casus', 'casusluk', 'ajan'],
    'organize suç': ['mafya', 'kartel'],
    'intikam arayışı': ['intikam'],
    'salgın ve toplumun çöküşü': ['salgin', 'pandemi'],
    'ıssız ortamda hayatta kalma': ['hayatta kalma'],
    'şehir ve koloni kurma': ['sehir kurma', 'koloni kurma'],
}


def resolve_query(query):
    text = normalize(query)
    candidates = [(normalize(alias), topic) for topic in TOPICS for alias in [topic, *ALIASES.get(topic, [])]]
    included, excluded, covered = set(), set(), set()
    for alias, topic in sorted(set(candidates), key=lambda pair: -len(pair[0])):
        for match in re.finditer(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', text):
            positions = set(range(match.start(), match.end()))
            if positions & covered:
                continue
            after = text[match.end():]
            negative = re.match(r'\s+(?:olmasin|istemiyorum|istemem|olmadan|olmayan|haric|yok)(?!\w)', after)
            if negative:
                excluded.add(topic)
                covered.update(range(match.end(), match.end() + negative.end()))
            else:
                included.add(topic)
            covered.update(positions)
    rest = ''.join(' ' if index in covered else char for index, char in enumerate(text))
    fillers = {'olsun', 'yeter', 'bir', 'sey', 'istiyorum', 've', 'veya', 'ama', 'sadece', 'konulu', 'temali', 'oner', 'bana', 'ile', 'ilgili', 'lutfen'}
    unparsed = [word for word in re.findall(r'\w+', rest) if word not in fillers]
    return {'topics': sorted(included), 'excluded_topics': sorted(excluded), 'unparsed': unparsed}
