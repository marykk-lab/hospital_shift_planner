"""Loads a scenario from a JSON file and checks it. Author: Maksym Osetsymskyi"""
import json
from datetime import date, timedelta

from src.checks import check_keys, check_whole_number
from src.errors import ScenarioError
from src.rules import SHIFT_TYPES, create_rule

REQUIRED_KEYS = {"name", "first_day", "number_of_days", "doctors", "doctors_per_shift", "rules"}


class Scenario:
    """Everything the search needs to know about one hospital."""

    def __init__(self, data):
        """
        Check the data and store it.
        :param data: dictionary read from the JSON file
        """
        check_keys(data, REQUIRED_KEYS, "The scenario")
        check_keys(data["doctors_per_shift"], set(SHIFT_TYPES), "doctors_per_shift")
        for shift_type in SHIFT_TYPES:
            check_whole_number(data["doctors_per_shift"][shift_type], 0, shift_type)
        if not isinstance(data["rules"], list):
            raise ScenarioError("rules must be a list.")

        self.name = data["name"]
        self.doctors = read_doctor_names(data["doctors"])
        self.doctors_per_shift = data["doctors_per_shift"]
        self.shifts = create_shifts(data["first_day"], data["number_of_days"])
        self.rules = [create_rule(rule, self.doctors) for rule in data["rules"]]


def create_shifts(first_day, number_of_days):
    """
    List all shifts of the period in the order in which they happen.
    :param first_day: text such as "2027-01-04"
    :param number_of_days: length of the period
    :return: list of (date, shift type)
    """
    check_whole_number(number_of_days, 1, "number_of_days")
    try:
        first_date = date.fromisoformat(first_day)
        shifts = []
        for day_number in range(number_of_days):
            for shift_type in SHIFT_TYPES:
                shifts.append((first_date + timedelta(days=day_number), shift_type))
    except (TypeError, ValueError):
        raise ScenarioError("first_day must be a real date written like 2027-01-04.")
    except OverflowError:
        raise ScenarioError("number_of_days is too large.")
    return shifts


def read_doctor_names(doctors):
    """
    Check the doctors and return their names.
    :param doctors: list of dictionaries with the key "name"
    :return: list of names
    """
    if not isinstance(doctors, list):
        raise ScenarioError("doctors must be a list.")
    names = []
    for doctor in doctors:
        check_keys(doctor, {"name"}, "Each doctor")
        name = doctor["name"]
        if not isinstance(name, str) or not name.strip():
            raise ScenarioError("A doctor's name must be text and must not be empty.")
        if name in names:
            raise ScenarioError(f"Doctor {name} is listed twice.")
        names.append(name)
    return names


def load_scenario(path):
    """
    Read a scenario file.
    :param path: path to the JSON file
    :return: checked Scenario
    """
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except OSError as error:
        raise ScenarioError(f"The file {path} cannot be opened: {error.strerror}.")
    except ValueError as error:
        raise ScenarioError(f"The file {path} is not valid JSON: {error}.")
    return Scenario(data)
