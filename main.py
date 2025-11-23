from pathlib import Path

import click
import pandas as pd

from app.extracting.extractor import Extractor
from app.parsing.conllu_dataframe import conllu_dataframe
from app.parsing.conllu_parser import conllu_parse
from app.parsing.udpipe_parser import udpipe_parse
from app.preprocessing import clean_text
from app.solving.triangle import Triangle
from app.triangle_visualizer import TriangleVisualizer


def process_task(task_text: str, task_number: int, should_draw: bool, should_details):
    print(f"\n{'=' * 60}")
    print(f"Task {task_number}: {task_text}")
    print(f"{'=' * 60}")

    clean = clean_text(task_text)

    try:
        resp = udpipe_parse(clean)
        conllu_text = resp["result"]
    except Exception as e:
        print(f"{e}")
        return

    sentences = conllu_parse(conllu_text)
    df_conllu = conllu_dataframe(sentences)
    extractor = Extractor(df_conllu)
    extracted_info = extractor.extract()
    figure = Triangle(extracted_info)

    if should_details:
        print(figure)

    print(f"Result: {figure.get_answer()}")

    if should_draw:
        viz = TriangleVisualizer(figure, task_text)
        viz.draw()


@click.command()
@click.option('--id', 'task_id', type=int, default=None,
              help="Excel task number (for example, 1). If not specified, all tasks will be solved")
@click.option('--draw/--no-draw', default=False,
              help="Enable or disable visualization (drawing). Disabled by default")
@click.option('--details/--no-details', default=False, help="Enable or disable triangle details. Disabled by default")
def main(task_id: int, draw: bool, details: bool):
    """CLI for solving geometric problems from the tasks.xlsx file"""

    excel_path = Path("tasks.xlsx")
    if not excel_path.exists():
        click.secho(f"File {excel_path} not found!", fg="red")
        return

    try:
        df_tasks = pd.read_excel(excel_path, dtype=str)
    except Exception as e:
        click.secho(f"Unable to read Excel file: {e}", fg="red")
        return

    if "task" not in df_tasks.columns:
        click.secho("The ‘task’ column is missing from the Excel file", fg="red")
        return

    all_tasks = []
    for idx, row in df_tasks.iterrows():
        raw_text = str(row["task"])
        if raw_text.lower() != 'nan' and raw_text.strip():
            split_tasks = [t.strip() for t in raw_text.split("\n") if t.strip()]
            for t in split_tasks:
                all_tasks.append(t)

    total_tasks = len(all_tasks)

    if task_id is not None:
        if 1 <= task_id <= total_tasks:
            task_text = all_tasks[task_id - 1]
            process_task(task_text, task_id, draw, details)
        else:
            click.secho(f"Error: Task with ID {task_id} does not exist. Available: 1-{total_tasks}", fg="red")
    else:
        click.secho(f"{total_tasks} tasks found. Starting processing...", fg="green")
        for i, task_text in enumerate(all_tasks, start=1):
            process_task(task_text, i, draw, details)


if __name__ == "__main__":
    main() # use python main.py --help