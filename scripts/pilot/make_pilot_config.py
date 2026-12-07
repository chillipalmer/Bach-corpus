"""Generate pilot/pilot.yaml and the pilot catalogue entries (catalogue/*.jsonl).

The selection is explicit and fixed (no randomness at run time). The 20 chorales were chosen from
the fingerprint crosswalk as settings present in all four chorale sources: 13 where all sources agree
exactly on soprano+bass, and 7 where they differ slightly (to exercise cross-verification).
"""

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]

SOURCES = {
    "sapp370": dict(url="https://github.com/craigsapp/bach-370-chorales",
                    commit="5010adee06e7ca977f25d1ab48d61e76e5065d29", licence="CC BY-NC-SA 4.0",
                    tier="restricted_local"),
    "cc389": dict(url="https://github.com/johentsch/389_chorale_settings",
                  commit="6e2e8a244f9e65b5282d9442b771d04c8cdb97ac", licence="CC BY-NC-SA 4.0",
                  tier="restricted_local"),
    "dcml_chorales": dict(url="https://github.com/DCMLab/bach_chorales",
                          commit="b8169ca06d9e183c59f317cce3b3b1e369f70d78", licence="CC0-1.0",
                          tier="open_core"),
    "music21": dict(url="https://github.com/cuthbertLab/music21",
                    commit="40e95ae567fe8b8e35317447dc74d5cdbb2fb83d",
                    licence="music21 corpus terms (corpus/license.txt; some items non-commercial)",
                    tier="restricted_local"),
    "kern_inventions": dict(url="https://github.com/humdrum-tools/inventions",
                            commit="93183f6fdb9ab7aa1fa601e3aa200b40763469cf",
                            licence="Copyright 1994 David Huron; derivative rights reserved", tier="restricted_local"),
    "kern_wtc": dict(url="https://github.com/humdrum-tools/bach-wtc",
                     commit="0b4f4d84b90b254615e7ac09730ec473c9611cb6",
                     licence="Copyright CCARH / David Huron; derivative rights reserved", tier="restricted_local"),
    "sapp_aof": dict(url="https://github.com/craigsapp/art-of-the-fugue",
                     commit="c970eb9e723a81832dc049986a05a1c7421dba1e", licence="No licence stated",
                     tier="restricted_local"),
    "mutopia": dict(url="https://github.com/MutopiaProject/MutopiaProject",
                    commit="2144afd6f52d56c5b6995b8b589ef1268b3139f0", licence="per-item:mutopia-header",
                    tier="open_core"),
    "dcml_solo": dict(url="https://github.com/DCMLab/bach_solo",
                      commit="b8cc9b8922e93f6b81cdf816c5945fcfbaa36f16", licence="CC BY-NC-SA 4.0",
                      tier="restricted_local"),
}

# Breitkopf no., BWV (Sapp header), title, music21 key, Chorale Corpus key, DCML file
CHORALES = [
    (21, "153/5", "Herzlich tut mich verlangen", "bwv153.5", "B160", "021 Herzlich tut mich verlangen.mscx"),
    (22, "180/7", "Schmücke dich, o liebe Seele", "bwv180.7", "B304", "022 Schmücke dich, o liebe Seele.mscx"),
    (32, "386", "Nun danket alle Gott", "bwv386", "B257", "032 Nun danket alle Gott.mscx"),
    (38, "115/6", "Straf mich nicht in deinem Zorn", "bwv115.6", "B312", "038 Straf mich nicht in deinem Zorn.mscx"),
    (40, "255", "Ach Gott und Herr", "bwv255", "B003", "040 Ach Gott und Herr.mscx"),
    (68, "431", "Wenn wir in höchsten Nöten sein", "bwv431", "B358", "068 Wenn wir in höchsten Nöten sein.mscx"),
    (101, "164/6", "Herr Christ, der einge Gottes Sohn", "bwv164.6", "B127",
     "101 Herr Christ, der ein'ge Gottes Sohn.mscx"),
    (119, "176/6", "Christ, unser Herr, zum Jordan kam", "bwv176.6", "B045",
     "119 Christ unser Herr zum Jordan kam.mscx"),
    (124, "268", "Auf, auf, mein Herz", "bwv268", "B024", "124 Auf, auf mein Herz, und du mein ganzer Sinn.mscx"),
    (192, "321", "Gottlob, es geht nunmehr zu Ende", "bwv321", "B118", "192 Gottlob, es geht nunmehr zu Ende.mscx"),
    (221, "338", "Herr, straf mich nicht in deinem Zorn", "bwv338", "B149",
     "221 Herr, straf mich nicht in deinem Zorn.mscx"),
    (233, "154/3", "Werde munter, mein Gemüte", "bwv154.3", "B365", "233 Werde munter, mein Gemüte.mscx"),
    (264, "361", "Jesu, meines Herzens Freud", "bwv361", "B202", "264 Jesu, meines Herzens Freud.mscx"),
    (277, "340", "Herzlich lieb hab ich dich, o Herr", "bwv340", "B152", "277 Herzlieb lieb hab ich dich, o Herr.mscx"),
    (283, "227/7", "Jesu, meine Freude", "bwv227.7", "B199", "283 Jesu, meine Freude.mscx"),
    (311, "287", "Dank sei Gott in der Höhe", "bwv287", "B054", "310 Dank sei Gott in der Höhe.mscx"),
    (317, "156/6", "Herr, wie du willt, so schicks mit mir", "bwv156.6", "B150",
     "316 Herr, wie du willst, so schicks mit mir.mscx"),
    (322, "428", "Wenn mein Stündlein vorhanden ist", "bwv428", "B353", "321 Wenn mein Stündlein vorhanden ist.mscx"),
    (335, "155/5", "Es ist das Heil uns kommen her", "bwv155.5", "B088", "334 Es ist das Heil uns kommen her.mscx"),
    (369, "354", "Jesu, der du meine Seele", "bwv354", "B187", "368 Jesu, der du meine Seele.mscx"),
]

INV_KEYS = ["C", "c", "D", "d", "E-", "E", "e", "F", "f", "G", "g", "A", "a", "B-", "b"]

# WTC fugues: (BWV, book, no., voices, kern file, mutopia dir, mutopia file)
FUGUES = [
    (846, 1, 1, 4, "wtc1f01.krn", "BWV846/wtk1-fugue1", "wtk1-fugue1.ly"),
    (847, 1, 2, 3, "wtc1f02.krn", "BWV847/fuga2", "fuga2.ly"),
    (848, 1, 3, 3, "wtc1f03.krn", "BWV848/bwv848b", "bwv848b.ly"),
    (849, 1, 4, 5, "wtc1f04.krn", "BWV849/bwv849b", "bwv849b.ly"),
    (850, 1, 5, 4, "wtc1f05.krn", "BWV850/bwv850b", "bwv850b-lys/bwv850b.ly"),
    (851, 1, 6, 3, "wtc1f06.krn", "BWV851/bwv851_fugue06", "bwv851_fugue06.ly"),
    (856, 1, 11, 3, "wtc1f11.krn", "BWV856/BWV856_Fugue11", "BWV856_Fugue11.ly"),
    (870, 2, 1, 3, "wtc2f01.krn", "BWV870/wtk2fuga1", "wtk2fuga1.ly"),
]
AOF = [(1, "I", "contrapunctusI-lys/contrapunctusI.ly"), (2, "II", "contrapunctusII.ly"),
       (3, "III", "contrapunctusIII.ly"), (4, "IV", "contrapunctusIV.ly")]


def main():
    works, versions, movements, cfg_mv = [], [], [], []
    tid = 0
    wid = 0

    def next_t():
        nonlocal tid
        tid += 1
        return f"T{tid:06d}"

    def work(**kw):
        nonlocal wid
        wid += 1
        w = {"id": f"W{wid:05d}", "authenticity": "authentic", "completeness": "complete", **kw}
        works.append(w)
        versions.append({"id": f"{w['id']}.V1", "work_id": w["id"], "label": None})
        return w["id"]

    def movement(wid_, order, title, voices, transcriptions, bwv, **kw):
        mid = f"{wid_}.V1.M{order:02d}"
        movements.append({"id": mid, "version_id": f"{wid_}.V1", "order": order, "title": title,
                          "nominal_voices": voices, **kw})
        cfg_mv.append({"id": mid, "bwv": bwv, "title": title, "nominal_voices": voices,
                       "transcriptions": transcriptions})

    # Chorales: freestanding (BWV 253-438) -> own work; cantata/motet movements -> parent work
    parents: dict[str, str] = {}
    for n, bwv, title, m21, cc, dcml in CHORALES:
        trs = [
            {"id": next_t(), "source": "sapp370", "item": f"kern/chor{n:03d}.krn", "format": "kern"},
            {"id": next_t(), "source": "cc389", "item": f"vocal_parts_only/MS3/{cc}.mscx", "format": "mscx"},
            {"id": next_t(), "source": "dcml_chorales", "item": f"MS3/{dcml}", "format": "mscx"},
            {"id": next_t(), "source": "music21", "item": f"music21/corpus/bach/{m21}.mxl", "format": "mxl"},
        ]
        other = {"breitkopf371": str(n), "chorale_corpus": cc, "music21": m21}
        if "/" in bwv:
            cant, mvt = bwv.split("/")
            if cant not in parents:
                parents[cant] = work(bwv=cant, title=f"BWV {cant}", genre="cantata" if cant != "227" else "motet",
                                     notes="Pilot stub: only the chorale movement is catalogued so far")
            movement(parents[cant], int(mvt), f"Chorale: {title}", 4, trs, bwv.replace("/", "."),
                     other_ids=other)
        else:
            w = work(bwv=bwv, title=title, genre="chorale", subgenre="four-part chorale")
            movement(w, 1, title, 4, trs, bwv, other_ids=other)

    coll = work(bwv="772-801", title="Inventionen und Sinfonien", is_collection=True, genre="keyboard")
    for i in range(30):
        bwv = 772 + i
        n = i % 15 + 1
        kind = "Invention" if i < 15 else "Sinfonia"
        w = work(bwv=str(bwv), title=f"{kind} {n} in {INV_KEYS[n - 1]}", parent_work=coll, genre="keyboard",
                 subgenre=kind.lower())
        mdir = f"BWV{bwv}/bach-invention-{n:02d}" if i < 15 else f"BWV{bwv}/bwv{bwv}"
        mfile = f"bach-invention-{n:02d}.ly" if i < 15 else f"bwv{bwv}.ly"
        kfile = f"kern/{'inven' if i < 15 else 'sinfo'}{n:02d}.krn"
        movement(w, 1, f"{kind} {n}", 2 if i < 15 else 3, [
            {"id": next_t(), "source": "kern_inventions", "item": kfile, "format": "kern"},
            {"id": next_t(), "source": "mutopia", "item": f"ftp/BachJS/{mdir}", "file": mfile, "format": "lilypond"},
        ], str(bwv))

    wtc = {1: work(bwv="846-869", title="Das Wohltemperierte Klavier I", is_collection=True, genre="keyboard"),
           2: work(bwv="870-893", title="Das Wohltemperierte Klavier II", is_collection=True, genre="keyboard")}
    for bwv, book, no, voices, kfile, mdir, mfile in FUGUES:
        w = work(bwv=str(bwv), title=f"Prelude and Fugue {no} (WTC {book})", parent_work=wtc[book],
                 genre="keyboard", subgenre="prelude and fugue")
        movement(w, 2, f"Fugue {no} a {voices} (WTC {book})", voices, [
            {"id": next_t(), "source": "kern_wtc", "item": f"kern/{kfile}", "format": "kern"},
            {"id": next_t(), "source": "mutopia", "item": f"ftp/BachJS/{mdir}", "file": mfile, "format": "lilypond"},
        ], f"{bwv}/2", other_ids={"kern_sct": f"{bwv}b"})

    aof = work(bwv="1080", title="Die Kunst der Fuge", is_collection=True, genre="keyboard",
               notes="Version modelled: 1751 print order (BGA 25.1). Early autograph version is a separate version.")
    for n, roman, mfile in AOF:
        mut = {"id": next_t(), "source": "mutopia", "item": f"ftp/BachJS/BWV1080/contrapunctus{roman}",
               "file": mfile, "format": "lilypond"}
        if n == 1:
            # this file engraves the music twice: a keyboard reduction (staves "upper"/"lower") and an
            # open score with one staff per voice. Only the open score is read.
            mut["exclude_staves"] = ["upper", "lower"]
        movement(aof, n, f"Contrapunctus {n}", 4, [
            {"id": next_t(), "source": "sapp_aof", "item": f"kern/artfugue-{n:03d}.krn", "format": "kern"},
            mut,
        ], "1080")

    org = work(bwv="599", title="Nun komm, der Heiden Heiland (Orgelbüchlein)", genre="organ",
               subgenre="chorale prelude")
    movement(org, 1, "Nun komm, der Heiden Heiland", 4, [
        {"id": next_t(), "source": "mutopia", "item": "ftp/BachJS/BWV599/bwv599", "file": "bwv599.ly",
         "format": "lilypond"}], "599")
    pas = work(bwv="582", title="Passacaglia in C minor", genre="organ")
    movement(pas, 1, "Passacaglia and Fugue", None, [
        {"id": next_t(), "source": "mutopia", "item": "ftp/BachJS/BWV582/bwv582", "file": "bwv582.ly",
         "format": "lilypond"}], "582")
    vn = work(bwv="1001", title="Sonata No. 1 in G minor for solo violin", genre="solo violin")
    movement(vn, 2, "Fuga", None, [
        {"id": next_t(), "source": "mutopia", "item": "ftp/BachJS/BWV1001/bwv-1001_2", "file": "bwv-1001_2.ly",
         "format": "lilypond"},
        {"id": next_t(), "source": "dcml_solo", "item": "MS3/BWV1001_02_Fuga.mscx", "format": "mscx"},
    ], "1001/2")

    cfg = {"version": 1, "description": "Phase 1 pilot corpus (brief step 6)", "sources": SOURCES,
           "movements": cfg_mv}
    (ROOT / "pilot").mkdir(exist_ok=True)
    (ROOT / "pilot" / "pilot.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    cat = ROOT / "catalogue"
    for name, rows in (("works", works), ("versions", versions), ("movements", movements)):
        with open(cat / f"{name}.jsonl", "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(len(works), "works", len(movements), "movements", tid, "transcriptions")


if __name__ == "__main__":
    main()
