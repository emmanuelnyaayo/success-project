"""
Module with a function to measure success achieved by an individual
over time.
The success returned by the function yields wealth and happiness.
"""

import logging
import signal

from datetime import date

DAYS_IN_COMMON_YEAR: int = 365
DAYS_IN_LEAP_YEAR: int = 366

# Helper to determine if a year is leap or not.
def _is_leap_year(year: int) -> bool:
    """Return True if a year is a leap year otherwise return False."""

    return (year % 4 == 0) and (year % 100 != 0 or year % 400 == 0)


# Helper to calculate the number of days to the end of the current year.
def _days_to_end_of_year() -> tuple[int, int]:
    """
    Determine the current year and number of days remaining for the
    year to end.
    """
    today: date = date.today()
    current_year: int = today.year
    end_of_year = date(current_year, 12, 31)
    # Ensure days left in a year is always a positive integer.
    days_left_in_year: int = max(0, (end_of_year - today).days)
    
    return current_year, days_left_in_year


# Helper to populate a list with years to the set number of years.
def _populate_list_of_years(
    no_of_years: int,
    current_year: int,
) -> list[int]:
    """
    Add all the years from next year to the set number of years
    into our list of years. Eg, 2025, 2026 etc.
    """

    list_of_years: list[int] = []
    for y in range(1, no_of_years + 1):
        year = current_year + y
        list_of_years.append(year)
    return list_of_years


# Helper to calculate total days from a list of days in each each year.
def _total_hardwork_days(
        days_left_in_year: int,
        current_age: int,
        list_of_years: list[int],
) -> tuple[int, int]:
    """
    Return the total number of days from current year to the set
    number of years assuming the individual did not die or reach
    old age.
    """

    # Initialize the list with number of days remaining in the
    # current year.
    list_of_days: list[int] = [days_left_in_year]
    individual_died: bool = False
    old_age: int = 60

    if not individual_died and current_age <= old_age:
            for year in list_of_years:
                leap_year = _is_leap_year(year)
                if leap_year:
                    list_of_days.append(DAYS_IN_LEAP_YEAR)
                    continue
                list_of_days.append(DAYS_IN_COMMON_YEAR)

    # Total days of hardwork input by an individual.
    total_days: int = sum(list_of_days)
    old_age_diff: int = old_age - current_age
    return total_days, old_age_diff


# Main function to measure success achieved over time.
def measure_achieved_success(
    no_of_years: int,
    hardwork: int = 1,
    current_age: int = 30,
) -> tuple[tuple[int], tuple[int]]:
    """
    Success achieved is measured by taking the total number of days that
    an individual puts in the hardwork consistently, assuming one unit
    of hardwork every day.
    """

    # Current year and days to the end of the current year.
    current_year, days_left_in_year = _days_to_end_of_year()

    list_of_years: list[int] = _populate_list_of_years(
        no_of_years,
        current_year,
    )

    total_days, old_age_diff = _total_hardwork_days(
        days_left_in_year,
        current_age,
        list_of_years,
    )

    # A unit of hardwork result to a unit of success.
    success: int = hardwork * total_days

    # Wealth is about 50% of success; and so is happiness.
    wealth: int = (success + 1) // 2
    happiness: int = success - wealth

    return (
        (success, wealth, happiness),
        (days_left_in_year, old_age_diff),
    )


program_close: bool = False
# Handler for the signals registered in the main function.
def _handle_program_close(_signum: int, _frame: object | None) -> None:
    """
    Sets the global boolean variable for program closure to True
    to allow the program to exit.
    """
    global program_close
    program_close = True


# Main entry point for the success program.
def main() -> None:
    """
    Main program entry ensuring the user enters a valid number of
    years to measure the expected sucess for.
    """
    
    global program_close
    # Logger accepts info or higher logging level messages.
    logging.basicConfig(level=logging.INFO)

    print(
        "Welcome to a program to measure your expected success "
        "achievement over time..."
    )

    # Register program closure signals.
    signal.signal(signal.SIGINT, _handle_program_close)
    signal.signal(signal.SIGTERM, _handle_program_close)

    while not program_close:
        
        warning_logged = False
        while not program_close:
            value: str = input(
                "Enter the number of years for success estimation "
                "(1-30 years): "
            ).strip()

            if program_close:
                logging.warning(
                    "Program interrupted during input. "
                    "Exiting...\n"
                )
                warning_logged = True
                break
            
            # Accept only positive integers.
            if value.isdigit():
                no_of_years: int = int(value)
                
                # Unpacking returns of the success function.
                (
                    (success, wealth, happiness),
                    (days_left_in_year, old_age_diff),
                ) = (
                    measure_achieved_success(
                    no_of_years
                    )
                )
                
                break
                
            logging.error("Please enter a valid integer number.")
            logging.warning(
                "Program only accepts positive integer values.\n"
            )

        if program_close:
            if not warning_logged:
                logging.warning(
                    "Program interrupted during processing. Exiting "
                    "...\n"
                )
            break

        if  0 < no_of_years <= old_age_diff:
        
            logging.info(
                f" We are remaining with {days_left_in_year} days to "
                "the end of this year.\n"
            )

            logging.info(
                f" Congratulations!! you will have attained {success} "
                f"units of success after {no_of_years} year(s)."
            )

            logging.info(
                " Congrats again, from the success you will have " 
                "achieved %d units of wealth and %d units of happiness!"
                % (wealth, happiness)
            )

        elif no_of_years == 0:
            logging.info(
                f" We are remaining with {days_left_in_year} days to "
                "the end of this year.\n"
            )

            logging.info(
                f" Congratulations!! you will have attained {success} "
                f"units of success by the end of this year."
            )

            logging.info(
                " Congrats again, from the success you will have " 
                "achieved %d units of wealth and %d units of happiness!"
                % (wealth, happiness)
            )

        else:
            logging.warning(
                f"You can only measure estimated success over the next "
                "30 years."
            )

        rerun_choice = input(
            "\nDo you want to run again? (y/n): "
        ).strip().lower()

        if rerun_choice != "y":
            program_close = True

    print("Program closed. Goodbye!")

if __name__ == "__main__":
    main() # pragma: no cover