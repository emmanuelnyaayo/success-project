"""
Unit tests for all functions in my success module including the
main function. All edge cases are covered in this test suite.
"""

import logging
import pytest
import signal
import types

from datetime import date, timedelta
from unittest.mock import patch

from success import success as success_module


# Parametrized unit test for the leap year function.
@pytest.mark.parametrize("year, expected",[
    # False implies not leap year;True implies a leap year.
    (0, True),
    (1900, False),
    (2000, True),
    (2001, False),
    (2004, True),
])
def test__is_leap_year(year, expected) -> None:
    """Test provided set of years if they are leap or not."""

    assert success_module._is_leap_year(year) == expected, (
        f"{year} did not match the expected {expected} value."
    )


# Parametrized unit test for days to end of the year function.
@pytest.mark.parametrize(
    "mocked_today",
    [
        date(2025, 1, 1),
        date(2025, 12, 31),
        date(2025, 2, 28),
        date(2024, 2, 29), # Leap year case.
        date(2025, 6, 15),
        date(2020, 1, 1),
    ],
)
def test__days_to_end_of_year(mocked_today) -> None:
    """
    Verify that the function correctly evaluates the current year
    and days remaining to the end of the year.
    """
    # Auto-compute expected values based on mocked today.
    expected_year = mocked_today.year
    end_of_year = date(expected_year, 12, 31)
    expected_days_left = max(0, (end_of_year - mocked_today).days)
    print(expected_days_left)

    with patch("success.success.date") as mock_date:
        mock_date.today.return_value = mocked_today
        # Allow date constructor calls.
        mock_date.side_effect = (
            lambda *args, **kwargs : date(*args, **kwargs)
        )

        year, days_left = success_module._days_to_end_of_year()
    
        assert year == expected_year
        assert days_left == expected_days_left


# Parametrized unit test for populating list of years function.
@pytest.mark.parametrize(
    "no_of_years, current_year, expected",
    [
        # Normal cases.
        (5, 2020, [2021, 2022, 2023, 2024, 2025]),
        (3, 2025, [2026, 2027, 2028]),

        # Edge cases: yield empty list.
        (0, 2025, []),
        (-3, 2025, []),
    ]
)
def test__populate_list_of_years(
    no_of_years, current_year, expected,
) -> None:
    """
    Test that the list expected to contain years is populated given the
    current year and the number of years to fill in.
    """
    result = (
        success_module._populate_list_of_years(no_of_years, current_year)
    )

    assert result == expected


# Edge case unit test for populate list of years function.
def test__populate_list_of_years_large() -> None:
    """
    Test that the function to populate list accepts very large
    values as the number of years for performance check.
    """
    result = success_module._populate_list_of_years(1000, 2020)
    assert len(result) == 1000
    assert result[0] == 2021
    assert result[-1] == 3020


# Unit test including edge cases for total hardwork days function.
@pytest.mark.parametrize(
    "days_left, current_age, list_of_years, leap_value, append_value, " 
    "expected_total, expected_age_diff",
    [
        # Assume 6 days in leap year and 5 days in a common year.
        (0, 10, [2026, 2027, 2028], True, 6, 18, 50),
        (199, 30, [2021, 2022, 2023, 2024, 2025], False, 5, 224, 30),
        #Edge cases.
        (100, 60, [2025], True, 6, 106, 0), # current_age = old_age
        (50, 65, [2025, 2026], False, 5, 50, -5), # current_age > old_age
        (200, 20, [], True, 6, 200, 40), # Empty year list.
        (306, 0, [2024, 2028], False, 5, 316, 60), # Leap years.
        (365, -35, [2021, 2022, 2023], True, 6, 383, 95) # Common years.
    ]
)
def test__total_hardwork_days(
    days_left, current_age, list_of_years, leap_value, append_value, 
    expected_total, expected_age_diff,
) -> None:
    """
    Test that total days and age difference tuple is returned correctly
    from total hardwork days function given set of parametrized values.
    """
    with (
        patch("success.success._is_leap_year", return_value = leap_value),
        patch("success.success.DAYS_IN_COMMON_YEAR", append_value),
        patch("success.success.DAYS_IN_LEAP_YEAR", append_value),
    ):
            total_days, age_diff = success_module._total_hardwork_days(
                days_left, current_age, list_of_years
            )
            assert total_days ==  expected_total
            assert age_diff == expected_age_diff


# Unit test including edge cases for measure achieved success function.
@pytest.mark.parametrize(
    "hardwork, expected_success, expected_wealth, expected_happiness",
    [   # Hardwork normal case.
        (1, 1858, 929, 929),
        # Hardwork edge cases.
        (2, 3716, 1858, 1858), # hardwork > 1.
        (0, 0, 0, 0), # Zero hardwork.
        (-1, -1858, -929, -929), # Negative hardwork.
    ]
)
def test_measure_achieved_success(
    hardwork, expected_success, expected_wealth, expected_happiness,
) -> None:
    """
    Verify that the success function return expected values when 
    it's internal helpers are patched to return fixed values.
    """
    with (
        patch("success.success._days_to_end_of_year") as mock_days, 
        patch("success.success._populate_list_of_years") as mock_years, 
        patch("success.success._total_hardwork_days") as mock_total,
    ):

        mock_days.return_value = (2025, 32)
        mock_years.side_effect = lambda *args : None
        mock_total.return_value = (1858, 30)

        (
            (success_result, wealth, happiness),
            (days_left_in_year, old_age_diff),
        ) = success_module.measure_achieved_success(5, hardwork)

        assert success_result == expected_success
        assert wealth == expected_wealth
        assert happiness == expected_happiness
        assert days_left_in_year == 32
        assert old_age_diff == 30


# Unit test including all edge cases for signals handler function.
@pytest.mark.parametrize(
    "signum, frame",
    [
        (2, None), # SIGINT with no frame
        (15, None), # SIGTERM with no frame
        (2, types.SimpleNamespace()), # SIGINT with mock frame
        (15, types.SimpleNamespace()), # SIGTERM with mock frame
    ]
)
def test__handle_program_close(signum, frame) -> None:
    """
    Verify that the signals handler sets the global flag for program
    closure to true.
    """
    # Reset global before each test
    success_module.program_close = False
    
    # Call handler
    success_module._handle_program_close(signum, frame)
    
    assert success_module.program_close is True


# Unit test for testing that main sets logging level.
def test_main_sets_logging_level(monkeypatch) -> None:
    """Verify that main sets logging level to INFO and levels above."""
    called = {}

    def fake_basicConfig(**kwargs):
        called["level"] = kwargs.get("level")

    monkeypatch.setattr(logging, "basicConfig", fake_basicConfig)
    monkeypatch.setattr(success_module, "program_close", True)

    success_module.main()
    assert called["level"] == logging.INFO


# Unit test for main function to verify welcome message is printed.
def test_main_prints_welcome(capfd, monkeypatch) -> None:
    """Test that main function prints welcome message when ran."""
    monkeypatch.setattr(success_module, "program_close", True)

    success_module.main()
    captured = capfd.readouterr().out
    assert (
        "Welcome to a program to measure your expected success"
    ) in captured


# Unit test for main registering program closure signals.
def test_main_signal_handlers(monkeypatch) -> None:
    """"
    Test that signals are registered in main function and have
    program closure helper as the signals handlers.
    """
    registered = {}

    def fake_signal(sig, handler):
        registered[sig] = handler

    monkeypatch.setattr(signal, "signal", fake_signal)
    monkeypatch.setattr(success_module, "program_close", True)

    success_module.main()

    assert registered[signal.SIGINT] is success_module._handle_program_close
    assert registered[signal.SIGTERM] is success_module._handle_program_close


# Unit test that main number of years input is stripped.
def test_main_strips_before_passing_to_measure(monkeypatch) -> None:
    """
    Test that main strips number of years input before parsing it
    into an integer for use in the success function.
    """
    # Set global program closure flag to False.
    success_module.program_close = False
    # Fake input.
    inputs = iter([" 7 ", "n"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    received = {}

    def fake_measure(years):
        received["years"] = years
        return (2, 1, 1), (10, 30)
    monkeypatch.setattr(
        success_module, "measure_achieved_success", fake_measure
    )
    success_module.main()
    # If stripping works; this must be integer 7 not " 7 ".
    assert received["years"] == 7


# Test main logs warning and prints when program closure is initiated.
def test_main_logs_and_prints_on_simulated_closure_signal(
    monkeypatch, caplog, capsys,
) -> None:
    """
    Test that mains logs a warning message and closes the program
    when input function is patched to set program closure flag to True.
    """
    # Set global variable to False
    success_module.program_close = False
    caplog.set_level(logging.WARNING)
    def fake_input(_):
        success_module.program_close = True
        return "0"
    
    monkeypatch.setattr("builtins.input", fake_input)
    success_module.main()
    out = capsys.readouterr().out

    assert "Program interrupted during input. " in caplog.text
    assert "Program closed. Goodbye!" in out


# Unit testing main accepts valid inputs and logs the expected messages.
@pytest.mark.parametrize(
    "input_value, expected_logs",
    [
        (
            "0", 
            [
                "We are remaining with 199 days", 
                "Congratulations!! you will have attained 0 units of "
                "success", 
                " from the success you will have achieved 0 units of "
                "wealth and 0 units of happiness!"
            ],
        ),
        (
            "5", 
            [
                "We are remaining with 199 days", 
                "Congratulations!! you will have attained 10 units of "
                "success", 
                " from the success you will have achieved 5 units of "
                "wealth and 5 units of happiness!"
            ],
        ),
        (
            "50", 
            [
                "You can only measure estimated success over the next "
                "30 years."
            ],
        )
    ]
)
def test_main_valid_numeric_cases(
    monkeypatch, caplog, input_value, expected_logs
) -> None:
    """
    Testing main valid cases; 0, no of years between 1-30 and
    no of years < 30 logs the expected messages.
    """
    caplog.set_level(logging.INFO)
    success_module.program_close = False
    # Fake measure achieved success.
    monkeypatch.setattr(
        success_module, 
        "measure_achieved_success",
        lambda n: ((n *2, n, n), (199, 30)),
    )

    # Fake input loop: first number then "n" to exit.
    inputs = iter([input_value, "n"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    success_module.main()
    messages = caplog.messages

    for log in expected_logs:
        assert any(log in msg for msg in messages)


# Test main logs an error and a warning on invalid input.
def test_main_invalid_input(monkeypatch, caplog) -> None:
    """
    Test that main logs an error and a warning when a user enters
    an invalid input.It also prompts the user to retry entry.
    """
    # Set global program closure flag to False.
    success_module.program_close = False
    caplog.set_level(logging.WARNING)
    # Simulate valid input on retry to prevent an infinite loop.
    inputs = iter(["q", "1", "n"])

    # Patch input to take invalid input.
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    success_module.main()
    err_recs = [
        rec for rec in caplog.records if rec.levelno == logging.ERROR
    ]
    warn_recs = [
        rec for rec in caplog.records if rec.levelno == logging.WARNING
    ]
    assert any(
        "Please enter a valid integer number." in rec.getMessage()
        for rec in err_recs
    )
    assert any(
        "Program only accepts positive integer values." in rec.msg
        for rec in warn_recs
    )


# Testing if main logs a warning when program is interrupted
# during processing.
@pytest.mark.parametrize("inputs", [
    (["2"]), # Valid case: Interrupt in success function.
    (["abc", "2"]), # Invalid case: Interrupt in success function.
]
)
def test_main_interrupt_after_processing(
    monkeypatch, caplog, inputs
) -> None:
    """
    Verify that the expected warning is logged successfully after
    program interruption occurs during processing.
    """
    iterator = iter(inputs)
    # Fake input.
    def fake_input(_):
        return next(iterator)
    
    def fake_measure(years) -> None:
        success_module.program_close = True
        return ((100, 50, 50), (365, 30))

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(
        success_module, "measure_achieved_success", fake_measure
    )
    
    caplog.set_level(logging.WARNING)
    success_module.program_close = False

    success_module.main()

    assert(
        "Program interrupted during processing. Exiting"
    ) in caplog.text


# Test rerrun choice input is stripped and converted to lower case.
def test_rerun_choice_stripped_and_lowered(monkeypatch, caplog) -> None:
    """
    Test that main function strips extra spaces, converts the user
    input to lower case and is only interrupted on rerun.
    """
    inputs = iter(["2", " Y ", "interrupt"])
    
    def fake_input(prompt):
        value = next(inputs)
        if value == "interrupt":
            success_module.program_close = True
            return value
        return value
    
    def fake_measure(years):
        return((10, 5, 5), (10, 30))
    
    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(
        success_module, "measure_achieved_success", fake_measure,
    )

    success_module.program_close = False
    caplog.set_level(logging.WARNING)
    success_module.main()

    # This implies that " Y " resolve to "y" because the program reruns.
    assert any(
        "Program interrupted during input." in msg for msg in
        caplog.messages
    )


# Test main closes program when user chooses not to rerun program.
def test_main_rerun_choice_no(monkeypatch, caplog, capsys) -> None:
    """
    Test that main prints program closure and closes program when
    user chooses not to rerun the program.
    """
    inputs = iter(["1", "n"])
    def fake_success(years):
        return ((10, 5, 5), (10, 30))
    
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    monkeypatch.setattr(
        success_module, "measure_achieved_success", fake_success
    )

    caplog.set_level(logging.WARNING)
    success_module.main()
    out = capsys.readouterr().out

    assert success_module.program_close is True
    assert "Program closed. Goodbye!\n" in out
    assert len(caplog.messages) == 0