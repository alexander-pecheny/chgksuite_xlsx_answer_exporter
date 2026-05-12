from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from openpyxl import Workbook
from openpyxl.cell.cell import TYPE_STRING
from openpyxl.styles import Alignment, Font

from chgksuite.common import DummyLogger
from chgksuite.composer.chgksuite_parser import parse_4s
from chgksuite.composer.composer_common import ext_to_game


STRESS_MARKS = ("\u0301", "\u0300", "\u0341")
TEXT_FONT = Font(name="Calibri", size=12, color="FF000000")
NUMBER_FONT = Font(name="Calibri", size=11, color="FF000000")
CELL_ALIGNMENT = Alignment(horizontal="general", vertical="bottom", wrap_text=False)
LIST_ITEM_TRAILING_PUNCTUATION = ".;"


def stringify_field(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        if (
            len(value) == 2
            and isinstance(value[0], str)
            and isinstance(value[1], list)
        ):
            parts = [value[0], *value[1]]
        else:
            parts = value
        return "\n".join(str(part) for part in parts if part is not None)
    return str(value)


def remove_stress_marks(text: str) -> str:
    for mark in STRESS_MARKS:
        text = text.replace(mark, "")
    return text


def normalize_list_item(value: Any) -> Optional[str]:
    text = stringify_field(value)
    if text is None:
        return None
    text = remove_stress_marks(text)
    return text.rstrip(LIST_ITEM_TRAILING_PUNCTUATION)


def normalize_answer_list(value: list[Any]) -> str:
    preamble = None
    items = value
    if len(value) == 2 and isinstance(value[0], str) and isinstance(value[1], list):
        preamble = normalize_list_item(value[0])
        items = value[1]

    normalized_items = [
        item for item in (normalize_list_item(item) for item in items) if item
    ]
    numbered_items = ", ".join(
        f"{index}) {item}" for index, item in enumerate(normalized_items, start=1)
    )

    if preamble and numbered_items:
        return f"{preamble} {numbered_items}"
    if preamble:
        return preamble
    return numbered_items


def normalize_answer(value: Any) -> Optional[str]:
    if isinstance(value, list):
        return normalize_answer_list(value)

    text = stringify_field(value)
    if text is None:
        return None
    text = remove_stress_marks(text)
    return text.rstrip(".")


def normalize_number(value: Any, fallback: int) -> Any:
    if value is None:
        return fallback
    if isinstance(value, int):
        return value
    text = str(value)
    return int(text) if text.isdigit() else value


def iter_questions(input_path: Path):
    text = input_path.read_text(encoding="utf-8")
    structure = parse_4s(
        text,
        logger=DummyLogger(),
        game=ext_to_game(input_path.name),
    )
    for element_type, element_value in structure:
        if element_type == "Question":
            yield element_value


def set_text_cell(cell, value: Optional[str]) -> None:
    cell.font = TEXT_FONT
    cell.alignment = CELL_ALIGNMENT
    if value is not None:
        cell.value = value
        cell.data_type = TYPE_STRING


def create_workbook(input_path: Path) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = "Лист1"
    wb.create_sheet("Лист2")
    wb.create_sheet("Лист3")

    for sheet in wb.worksheets:
        sheet.sheet_format.defaultColWidth = 8.96484375
        sheet.sheet_format.defaultRowHeight = 15

    ws.column_dimensions["B"].width = 46.42

    for index, question in enumerate(iter_questions(input_path), start=1):
        row = index + 1
        ws.row_dimensions[row].height = 15.75

        number_cell = ws.cell(row=row, column=1)
        number_cell.value = normalize_number(question.get("number"), index)
        number_cell.font = NUMBER_FONT
        number_cell.alignment = CELL_ALIGNMENT

        set_text_cell(ws.cell(row=row, column=2), normalize_answer(question["answer"]))
        set_text_cell(ws.cell(row=row, column=3), normalize_answer(question.get("zachet")))

    return wb


def export_answers(input_path: Path, output_path: Optional[Path] = None) -> Path:
    input_path = input_path.expanduser()
    output_path = (
        output_path.expanduser() if output_path else input_path.with_suffix(".xlsx")
    )
    wb = create_workbook(input_path)
    wb.save(output_path)
    return output_path
