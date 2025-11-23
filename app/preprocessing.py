import re


def clean_text(raw_text: str) -> str:
    text = raw_text.lower()

    text = text.replace("дорівнює", " ")
    text = text.replace("дорівнюють", " ")
    text = text.replace("становить", " ")

    text = text.replace("сантиметрів", "см")
    text = text.replace("градусів", "градус")

    text = text.replace("катети", "катет")
    text = text.replace("кути", "кут")

    text = re.sub(r"[.,:;!?\-()]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text
