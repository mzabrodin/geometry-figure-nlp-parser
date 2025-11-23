from typing import Dict, Any

import requests

URL = "https://lindat.mff.cuni.cz/services/udpipe/api/process"
MODEL = "ukrainian-iu-ud-2.12-230717"


class UDPipeError(Exception):
    pass


def udpipe_parse(
    text: str,
    model: str = MODEL,
    tokenize: bool = True,
    tag: bool = True,
    parse: bool = True,
) -> Dict[str, Any]:

    payload = {
        "data": text,
        "model": model,
    }

    if tokenize:
        payload["tokenizer"] = ""
    if tag:
        payload["tagger"] = ""
    if parse:
        payload["parser"] = ""

    response = requests.post(URL, data=payload, timeout=10)

    if response.status_code != 200:
        raise UDPipeError(f"HTTP {response.status_code}: {response.text}")

    data = response.json()

    if "result" not in data:
        raise UDPipeError("UDPipe returned no 'result' field. Response: " + str(data))

    return data
