"""Step 2 - Extract typed entities and relations from each transcript chunk."""
import re

from . import llm
from .paths import write_json
from .schema import ExtractedGraph

CHUNK_WORDS = 1500
# Supporter thank-yous name private individuals and carry no history: never sent, never stored.
PROMO = re.compile(r"patreon|my patrons|historyofthegermans\.com/support|one-time donation|"
                   r"have (?:already )?signed up|special thanks to", re.I)

PROMPT = """Extract a knowledge graph from one section of a podcast transcript on {subject}.

Podcast: History of the Germans, season {season} ({season_title}), episode {episode}: {title}
Each paragraph starts with its number, like [12].

<section>
{text}
</section>

Entities
- Types: PERSON (named individuals), ORGANIZATION (dynasties, orders, offices acting as bodies such as the prince-electors, city councils, leagues, companies), LOCATION (places, territories, castles, rivers, realms), EVENT (battles, elections, coronations, councils, treaties being concluded, plagues, sieges, marriages with political weight), ARTIFACT (documents, chronicles, books, buildings as works, regalia, coins, artworks, laws and bulls as texts).
- Extract every named entity that takes part in the narrative. Skip things named only as a passing comparison, the podcast itself, its host, listeners and modern media references.
- name: the full unambiguous form, using the podcast's own spelling with regnal number and house or territory where identifiable, e.g. "Albrecht I von Habsburg", "Pope Boniface VIII", "Battle of Göllheim (1298)", "Duchy of Austria". When the text says only "Albrecht" or "the king", work out who is meant and use the full name. Never create an entity from a bare first name you cannot identify, or from a generic noun ("the pope", "the army").
- If an officeholder is never named, use the institution as an ORGANIZATION ("Archbishopric of Trier", "Kingdom of France" as LOCATION) instead of a nameless PERSON.
- Keep a dynasty (ORGANIZATION), its territory (LOCATION) and its members (PERSON) apart.
- aliases: other forms used in this section, exactly as written. Leave out pronouns and bare titles.
- description: one sentence grounded in this section, specific enough to tell namesakes apart.
- dates: only years the section states or directly implies (e.g. "six years later" after a stated year). Use birth and death for persons only when the text gives them; reign_or_office for a period in power; activity for other dated actions; event for when an event took place; founded and ended for organizations, places and works. For a single year set start_year and end_year to the same value. Return an empty list if the section gives no date. Do not add dates from your own knowledge.

Relations
- source and target must exactly match names in your entity list.
- predicate: a short past-tense verb phrase that reads correctly from source to target ("was father of", "defeated", "was elected king at", "took place in", "issued"). It must not name a third entity: write "won" -> battle, not "defeated Adolf at" -> battle, and add a separate relation for the defeat.
- Give one relation per distinct fact and do not also give its inverse. Prefer parent to child, victor to loser, person to event, event to location.
- Connect each event to its participants and its place when the section names them.
- start_year/end_year: only if the section dates the fact, else null.
- paragraph: number of the paragraph supporting the fact.
- evidence: a verbatim excerpt of at most 20 words copied from that paragraph.
- Record what the narrator presents as fact. For legends, rumours or fiction, say so in the predicate ("was rumoured to have poisoned")."""


def chunks(doc):
    """Split on paragraph borders into sections of about CHUNK_WORDS."""
    paras = [(i, p) for i, p in enumerate(doc["paragraphs"]) if not PROMO.search(p)]
    total = sum(len(p.split()) for _, p in paras)
    size = total / max(1, round(total / CHUNK_WORDS))
    out, cur, seen = [], [], 0
    for i, p in paras:
        cur.append((i, p))
        seen += len(p.split())
        if seen >= size * (len(out) + 1) - 1:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return ["\n\n".join(f"[{i}] {p}" for i, p in c) for c in out]


def jobs_for(docs, subject):
    return [(f"ep{d['episode']}-{n}", PROMPT.format(text=c, subject=subject, **{k: d[k] for k in
             ("season", "season_title", "episode", "title")}))
            for d in docs for n, c in enumerate(chunks(d))]


def run(season, episodes=None, model=None, redo=False):
    docs = [d for d in season.load_corpus() if not episodes or d["episode"] in episodes]
    if not docs:
        raise SystemExit("No transcripts stored yet. Run the corpus step first.")
    if not redo:  # stored results are kept, so only new episodes cost model calls
        docs = [d for d in docs if not (season.extractions / f"ep{d['episode']:03d}.json").exists()]
    model = model or llm.EXTRACTION_MODEL
    res = llm.run_jobs("extract", jobs_for(docs, season.config.get("subject", "German history")), model,
                       ExtractedGraph, season.logs)
    for d in docs:
        parts = [res[f"ep{d['episode']}-{n}"].model_dump() for n in range(len(chunks(d)))]
        write_json(season.extractions / f"ep{d['episode']:03d}.json", {
            **{k: d[k] for k in ("season", "season_title", "episode", "episode_to", "title", "url", "published") if k in d},
            "model": model, "chunks": parts})
        print(f"#{d['episode']}: {sum(len(p['entities']) for p in parts)} entities, "
              f"{sum(len(p['relations']) for p in parts)} relations")
