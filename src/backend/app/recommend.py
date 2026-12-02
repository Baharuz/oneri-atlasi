from collections import Counter, defaultdict
from math import log, sqrt

LABELS = {"siyasi entrika":"siyasi entrika", "ayrıntılı evren":"ayrıntılı evren"}

def recommend(contents, sources, answers, profile=None, feedback=None, remembered=None, past_answers=None):
    """Weighted tag overlap with bounded novelty. Scores are ranking signals, not probabilities."""
    # Materialize once: callers may provide generators. Count each typed tag once
    # per work; mood and genre labels must not share document frequencies.
    contents = list(contents)
    frequencies = Counter(
        (kind, tag)
        for item in contents
        for kind, tags in (("theme", item.themes), ("mood", item.moods), ("genre", item.genres))
        for tag in set(tags)
    )
    def relevance(kind, tag):
        # Bounded IDF: distinctive overlap matters more, but a rare typo cannot
        # overwhelm explicit preferences or the rest of the source evidence.
        return min(2.5, 1 + log((len(contents) + 1) / (frequencies[(kind, tag)] + 1)) / 3)

    profile = profile or {}
    feedback = feedback or {}
    weights = defaultdict(float)
    source_ids = {item.id for item in sources}
    source_paces = {(item.category, item.pace) for item in sources if item.pace}
    source_audiences = {(item.category, item.audience) for item in sources if item.audience}
    for item in sources:
        for tag in set(item.themes): weights[("theme", tag)] += 2
        for tag in set(item.moods): weights[("mood", tag)] += 1
        for tag in set(item.genres):
            weights[("genre", item.category, tag)] += 3
            weights[("cross_genre", tag)] += 2.5
    # Account signals are averaged so a large library cannot overwhelm this request.
    remembered = [item for item in (remembered or []) if feedback.get(item.id) != "dislike"]
    for item in remembered:
        for tag in set(item.themes): weights[("theme", tag)] += 1.25 / len(remembered)
        for tag in set(item.moods): weights[("mood", tag)] += 0.75 / len(remembered)
    past_answers = past_answers or []
    for previous in past_answers:
        for tag in set(previous.get("features", [])): weights[("theme", tag)] += 0.5 / len(past_answers)
        for tag in set(previous.get("moods", [])): weights[("mood", tag)] += 0.25 / len(past_answers)
    for tag in profile.get("features", []): weights[("theme", tag)] += 1.5
    for tag in profile.get("moods", []): weights[("mood", tag)] += 1
    for tag in set(answers.get("features", [])):
        # Legacy features can contain themes, genres or moods; retain their kinds.
        if any(tag in item.themes for item in sources): weights[("theme", tag)] += 5
        if any(tag in item.genres for item in sources):
            weights[("cross_genre", tag)] += 5
            for category in {item.category for item in sources if tag in item.genres}:
                weights[("genre", category, tag)] += 5
        if any(tag in item.moods for item in sources): weights[("mood", tag)] += 5
    for tag in answers.get("moods", []): weights[("mood", tag)] += 3
    mode = answers.get("mode", "close")
    target = answers.get("categories") or ["kitap", "film", "dizi", "oyun"]
    by_category = {}
    for category in target:
        scored = []
        for item in contents:
            if item.category != category or item.id in source_ids or feedback.get(item.id) == "dislike": continue
            matches = []
            score = 0.0
            for tag in set(item.themes):
                value = weights[("theme", tag)] * relevance("theme", tag)
                if value: score += value; matches.append((value, tag))
            for tag in set(item.moods):
                value = weights[("mood", tag)] * relevance("mood", tag)
                if value: score += value; matches.append((value, tag))
            for tag in set(item.genres):
                value = (weights[("genre", category, tag)] or weights[("cross_genre", tag)]) * relevance("genre", tag)
                if value: score += value; matches.append((value, tag))
            if not matches: continue
            # Gentle length normalization prevents broadly tagged candidates from
            # winning merely by accumulating tags. Extra matches still help.
            tag_count = sum(len(set(tags)) for tags in (item.themes, item.moods, item.genres))
            score /= sqrt(max(1, tag_count / 5))
            if (category, item.pace) in source_paces: score += 0.5
            if (category, item.audience) in source_audiences: score += 0.25
            if feedback.get(item.id) == "like": score += 2
            if mode == "surprise": score += min(2, len(set(item.themes) - set(answers.get("features", []))))
            elif mode == "discover": score += min(1, len(set(item.themes) - set(answers.get("features", []))))
            matches.sort(reverse=True)
            strongest = list(dict.fromkeys(tag for _, tag in matches))[:2]
            reason = " ve ".join(strongest) + " tercihlerinle örtüştüğü için önerildi."
            scored.append((score, item, reason))
        scored.sort(key=lambda row: (-row[0], row[1].title))
        if mode in ("discover", "surprise"):
            selected, used = [], set()
            while scored and len(selected) < 8:
                best = max(scored, key=lambda row: row[0] - (1.5 if mode == "discover" else 3) * len(used.intersection(row[1].themes + row[1].moods)))
                selected.append(best); used.update(best[1].themes + best[1].moods); scored.remove(best)
            scored = selected
        by_category[category] = [{"content": item, "score": round(score, 2), "reason": reason} for score, item, reason in scored[:8]]
    return by_category
