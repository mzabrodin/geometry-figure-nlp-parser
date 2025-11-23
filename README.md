# Geometry Figure NLP Parser

This project implements a parser for the automated solving of planimetric problems formulated in natural Ukrainian
language. The system accepts "raw" text input containing open-form problem conditions related to the properties and
metrics of triangles.

## Overview

The system utilizes the UDPipe REST API for morphological and syntactic text analysis.

The output from UDPipe is normalized and used to identify input data and the specific target value or property to be
calculated.

A dedicated Triangle class utilizes mathematical formulas to calculate all possible metrics based on the extracted input
data.

The results are displayed in the console, and the triangle is visualized via a GUI.

The project includes a bank of geometry tasks, a convenient CLI and the ability to verify tasks using unit tests.

## Usage

To see a short note on how to use the CLI and view available commands

```shell
python main.py --help
```

To run the tests, enter the following command in your console

```shell
pytest
```

## Example

```shell
python main.py --id 8 --draw --details
```

```text
============================================================
Task 8: Дано трикутник зі сторонами 15, 18 та 20 см. Яким є периметр такого трикутника?
============================================================
Чи існує?: Так
Тип: Різносторонній, Гострокутний
Сторони: A=15.00, B=18.00, C=20.00
Кути: A=46.13, B=59.89, C=73.98
Периметр=53.00, Площа=129.76
Висота: h_a=17.30, h_b=14.42, h_c=12.98
Медіани: m_a=17.49, m_b=15.22, m_c=13.21
Бісектриси: l_a=17.43, l_b=14.85, l_c=13.07

Result: 53.00
```

![img.png](img.png)