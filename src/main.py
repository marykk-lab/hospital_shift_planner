"""Starts the program. Author: Maksym Osetsymskyi"""
import sys

from src.errors import ScenarioError
from src.scenario import load_scenario
from src.search import find_schedules


def main():
    """Load the scenario given on the command line and print its schedules."""
    if len(sys.argv) != 2:
        print("Usage: python -m src.main config/vo1.json")
        return
    try:
        scenario = load_scenario(sys.argv[1])
    except ScenarioError as error:
        print(error)
        return
    count = 0
    for schedule in find_schedules(scenario, []):
        count += 1
        print(f"Schedule {count}")
        for (day, shift_type), group in zip(scenario.shifts, schedule):
            print(f"  Day {day}, {shift_type}: {', '.join(group)}")
    print(f"{scenario.name}: {count} valid schedules")


if __name__ == "__main__":
    main()
