# Success Project

A Python project that models how an individual’s success grows over time assuming consistent daily hard work. It includes a success package with all computation logic and a comprehensive tests suite covering all edge cases. The project follows PEP 8/20 style guidelines and uses a production-ready structure.

## Overview

The project estimates how much success a person can achieve within a chosen number of years.
Success is calculated as:

success = total_days × hardwork_per_day

The result is then split into:

50% wealth

50% happiness

Total days are computed based on the current date, remaining days in the current year, leap years, and limits such as life expectancy.

## Key Features

Accurate calculation of success, wealth, and happiness

Leap year detection

Remaining-year calculations

Age-based constraints (max projected age: 60 years)

Graceful program exit using signal handlers

Strong input validation and logging

Fully tested with pytest

100% coverage supported via pytest-cov

## Success Model Assumptions

Each day contributes 1 unit of hard work by default.

Success increases proportionally with total days of consistent effort.

Wealth and happiness each represent approximately half of total success.

Calculations assume:

current average age = 30 years

maximum projected age = 60 years

success measured only if within the remaining allowable years.

## Project Structure
success_project/
│
├── success/
│   ├── __init__.py
│   └── success.py      # Main implementation
│
├── tests/
│   └── test_success.py # Full test suite covering all edge cases
│
├── venv/               # Virtual environment (excluded from Git)
├── requirements.txt
└── README.md

## Installation

Clone the repository:

git clone https://github.com/emmanuelnyaayo/success-project
cd success-project

Create and activate the virtual environment:

python -m venv venv
venv\Scripts\activate      # Windows
venv\Scripts\Activate.ps1     # Windows Powershell
# or
source venv/bin/activate   # Mac/Linux

Install dependencies:

pip install -r requirements.txt

## Running the Program

Execute the main script:

python -m success.success

The program will:

Display a welcome message

Ask for a number of years (0–30)

Compute success, wealth, and happiness

Allow repeated runs

## Running Tests

To run the full unit test suite:

pytest -v tests/test_success.py

To run with coverage:

pytest --cov=success --cov-report=term-missing

## Example

If the user inputs 5 years, and the total days calculated are 1858, the program outputs:

Congratulations!! you will have attained 1858 units of success.
From this you will achieve 929 units of wealth and 929 units of happiness.

## License

This project is provided for learning and experimentation. You may reuse or modify it freely.