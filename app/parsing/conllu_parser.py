from typing import Dict, List


def conllu_parse(conllu_text: str) -> List[List[Dict]]:
    sentences = []
    tokens = []

    for line in conllu_text.split("\n"):
        line = line.strip()

        if not line:
            if tokens:
                sentences.append(tokens)
                tokens = []
            continue

        if line.startswith("#"):
            continue

        parts = line.split("\t")
        if len(parts) != 10:
            continue

        token = {
            "id": int(parts[0]),
            "form": parts[1],
            "lemma": parts[2],
            "upos": parts[3],
            "xpos": parts[4],
            "feats": parts[5],
            "head": int(parts[6]),
            "deprel": parts[7],
            "deps": parts[8],
            "misc": parts[9],
        }

        tokens.append(token)

    if tokens:
        sentences.append(tokens)

    return sentences
