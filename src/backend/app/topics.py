"""Controlled plot subjects. Editorial assignments are distinct from mood/genre.

Only explicitly reviewed titles are assigned: absence means unclassified, not
that the work cannot contain the subject. Extend these lists after review.
"""
TOPICS = {
    'zombi salgını': ['The Last of Us', 'The Walking Dead', 'Train to Busan', 'Resident Evil 2', 'Resident Evil 4', 'The Last of Us Part I', 'The Last of Us Part II', 'World War Z'],
    'zaman döngüsü': ['Outer Wilds', 'Groundhog Day', 'Edge of Tomorrow', 'Deathloop', 'Returnal', 'Russian Doll'],
    'zamanda yolculuk': ['Dark', '12 Monkeys', 'Back to the Future', 'Steins;Gate', 'Zaman Makinesi', 'Life is Strange', 'BioShock Infinite', 'Harry Potter ve Azkaban Tutsağı'],
    'uzay yolculuğu': ['Interstellar', '2001: A Space Odyssey', 'The Martian', 'Outer Wilds', 'The Expanse', 'Leviathan Uyanıyor', 'Mass Effect', 'Mass Effect 2', 'No Man’s Sky', 'Alien', 'Aliens', 'Otostopçunun Galaksi Rehberi'],
    'dünya dışı yaşamla karşılaşma': ['Arrival', 'Contact', 'Solaris', 'Üç Cisim Problemi', 'Mass Effect', 'Alien', 'Aliens', 'Subnautica'],
    'yapay zekâ ve bilinç': ['Ex Machina', 'Blade Runner', 'Blade Runner 2049', 'Detroit: Become Human', 'Westworld', 'Ben Robot', 'SOMA', 'Her', 'NieR: Automata'],
    'baskıcı toplum ve başkaldırı': ['1984', 'Fahrenheit 451', 'Cesur Yeni Dünya', 'Açlık Oyunları', 'The Matrix', 'Andor', 'V for Vendetta', 'Half-Life 2'],
    'iktidar ve hanedan mücadelesi': ['Dune', 'Çöl Gezegeni Mesihi', 'Game of Thrones', 'House of the Dragon', 'Vakıf', 'Foundation', 'The Crown'],
    'suç soruşturması': ['Sherlock', 'Sherlock Holmes: Kızıl Dosya', 'Disco Elysium', 'True Detective', 'Broadchurch', 'Ejderha Dövmeli Kız', 'Only Murders in the Building', 'Knives Out'],
    'çiftçilik ve kasaba yaşamı': ['Stardew Valley', 'Harvest Moon: Friends of Mineral Town', 'Story of Seasons: Pioneers of Olive Town', 'Coral Island', 'My Time at Portia', 'Animal Crossing: New Horizons'],
    'ıssız ortamda hayatta kalma': ['Robinson Crusoe', 'The Martian', 'Subnautica', 'The Long Dark', 'The Forest', 'Raft'],
    'sanal gerçeklik ve simülasyon': ['The Matrix', 'Ready Player One', 'The Truman Show', 'SOMA'],
    'hafıza ve kimlik': ['Severance', 'Memento', 'Disco Elysium', 'Eternal Sunshine of the Spotless Mind', 'SOMA', 'Blade Runner 2049'],
    'ölüm ve yasla yüzleşme': ['Spiritfarer', 'What Remains of Edith Finch', 'Gris', 'Coco', 'A Monster Calls'],
    'büyücülük eğitimi': ['Harry Potter ve Felsefe Taşı', 'Harry Potter ve Azkaban Tutsağı', 'Yerdeniz Büyücüsü', 'Hogwarts Legacy'],
}


def classify_topics(category, title):
    # Exact catalogue titles avoid accidental substring matches and guessed plots.
    return [topic for topic, titles in TOPICS.items() if title in titles]


def topic_recommend(contents, sources=(), topics=(), categories=(), feedback=None):
    """Explicit topics are AND constraints; inferred source topics use overlap."""
    feedback = feedback or {}
    explicit = set(topics)
    source_topics = set().union(*(set(item.topics or []) for item in sources))
    wanted = explicit or source_topics
    ids = {item.id for item in sources}
    output = {category: [] for category in categories}
    if not wanted:
        return output
    for item in contents:
        if item.category not in output or item.id in ids or feedback.get(item.id) == 'dislike':
            continue
        actual = set(item.topics or [])
        shared = wanted & actual
        if not shared or (explicit and not explicit <= actual):
            continue
        labels = sorted(shared)
        output[item.category].append({'content': item, 'score': len(shared),
            'reason': 'Ortak konu: ' + ', '.join(labels) + '.'})
    for category, rows in output.items():
        output[category] = sorted(rows, key=lambda row: (-row['score'], row['content'].title))[:8]
    return output
