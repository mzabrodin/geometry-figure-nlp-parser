from pathlib import Path
from typing import List, Tuple

import pandas as pd
import pytest

from app.extracting.extractor import Extractor
from app.parsing.conllu_dataframe import conllu_dataframe
from app.parsing.conllu_parser import conllu_parse
from app.parsing.udpipe_parser import udpipe_parse
from app.preprocessing import clean_text
from app.solving.triangle import Triangle


def get_test_data() -> List[Tuple[str, str]]:
    excel_path = Path("tasks.xlsx")
    if not excel_path.exists():
        pytest.skip(f"Файл {excel_path} не знайдено.")

    df = pd.read_excel(excel_path, dtype=str)

    if "task" not in df.columns or "answer" not in df.columns:
        pytest.fail("У файлі Excel відсутні колонки 'task' або 'answer'")

    test_cases = []
    for _, row in df.iterrows():
        task = str(row["task"]).strip()
        if not task or task.lower() == 'nan':
            continue

        raw_ans = row["answer"]
        if pd.isna(raw_ans) or str(raw_ans).lower() == 'nan':
            expected = "None"
        else:
            expected = str(raw_ans).strip()

        test_cases.append((task, expected))

    return test_cases


test_data = get_test_data()


@pytest.mark.parametrize("task_text, expected_str", test_data)
def test_solve_simple_string_match(task_text, expected_str):
    clean = clean_text(task_text)

    try:
        resp = udpipe_parse(clean)
        conllu_text = resp["result"]
    except Exception as e:
        pytest.fail(f"UDPipe API request failed: {e}")

    sentences = conllu_parse(conllu_text)
    df_conllu = conllu_dataframe(sentences)

    extractor = Extractor(df_conllu)
    extracted_info = extractor.extract()

    figure = Triangle(extracted_info)

    actual_val = figure.get_answer()

    if actual_val is None:
        actual_str = "None"
    else:
        actual_str = str(actual_val).strip()

    assert actual_str == expected_str, \
        f"\nTask: {task_text}\nExpected: '{expected_str}'\nActual:   '{actual_str}'"