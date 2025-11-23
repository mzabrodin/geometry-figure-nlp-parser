from typing import List, Dict

import pandas as pd

COLUMNS = [
    "ID",
    "FORM",
    "LEMMA",
    "UPOS",
    "XPOS",
    "FEATS",
    "HEAD",
    "DEPREL",
    "DEPS",
    "MISC",
    "SENT_ID",
]


def conllu_dataframe(sentences: List[List[Dict]]) -> pd.DataFrame:
    rows = []

    for sent_id, sentence in enumerate(sentences, start=1):
        for token in sentence:
            rows.append(
                {
                    "ID": token["id"],
                    "FORM": token["form"],
                    "LEMMA": token["lemma"],
                    "UPOS": token["upos"],
                    "XPOS": token["xpos"],
                    "FEATS": token["feats"],
                    "HEAD": token["head"],
                    "DEPREL": token["deprel"],
                    "DEPS": token["deps"],
                    "MISC": token["misc"],
                    "SENT_ID": sent_id,
                }
            )

    if not rows:
        return pd.DataFrame(columns=COLUMNS)

    conllu_df = pd.DataFrame(rows)
    conllu_df["ID"] = pd.to_numeric(conllu_df["ID"], errors="coerce")
    conllu_df["HEAD"] = pd.to_numeric(conllu_df["HEAD"], errors="coerce")
    conllu_df = conllu_df.dropna(subset=["ID", "HEAD"]).astype({"ID": int, "HEAD": int})

    conllu_df["FEATS"] = conllu_df["FEATS"].apply(feat_parse)
    conllu_df["MISC"] = conllu_df["MISC"].apply(feat_parse)

    return conllu_df[COLUMNS]


def feat_parse(feat: str) -> Dict[str, str]:
    if not feat or feat == "_":
        return dict()

    feats = dict()
    for item in feat.split("|"):
        if "=" in item:
            key, val = item.split("=", 1)
            feats[key] = val

    return feats
