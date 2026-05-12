# chgksuite xlsx answer exporter

Small utility for exporting answers and acceptable answers from a chgksuite `.4s`
file to an `.xlsx` file.

The output workbook follows the format of the reference `ответы.xlsx`:

- sheets `Лист1`, `Лист2`, `Лист3`;
- data on `Лист1`, starting from row 2;
- columns: question number, answer, acceptable answer.

Answer processing is intentionally minimal: remove Unicode stress marks, strip
trailing periods with `.rstrip(".")`, and format list answers from duplets and
blitzes as `1) first, 2) second`.

## CLI

```bash
python -m chgksuite_xlsx_answer_exporter input.4s
python -m chgksuite_xlsx_answer_exporter input.4s output.xlsx
```

## GUI

```bash
python -m chgksuite_xlsx_answer_exporter.gui
```
