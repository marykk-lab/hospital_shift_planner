"""Loads a scenario from a JSON file and checks it. Author: Maksym Osetsymskyi"""
import json

from src.rules import create_rule
from src.errors import ScenarioError

SHIFT_TYPES = ("day", "night")
REQUIRED_KEYS = {"name", "number_of_days", "doctors", "doctors_per_shift", "rules"}


class Scenario:
    """Everything the search needs to know about one hospital."""

    def __init__(self, data):
        """
        Check the data and store it.
        :param data: dictionary read from the JSON file
        """
        check_keys(data, REQUIRED_KEYS, "The scenario")
        check_keys(data["doctors_per_shift"], set(SHIFT_TYPES), "doctors_per_shift")
        check_whole_number(data["number_of_days"], 1, "number_of_days")
        for shift_type in SHIFT_TYPES:
            check_whole_number(data["doctors_per_shift"][shift_type], 0, shift_type)

        self.name = data["name"]
        self.doctors = read_doctor_names(data["doctors"])
        self.doctors_per_shift = data["doctors_per_shift"]
        self.shifts = []
        for day in range(1, data["number_of_days"] + 1):
            for shift_type in SHIFT_TYPES:
                self.shifts.append((day, shift_type))
        if not isinstance(data["rules"], list):
            raise ScenarioError("rules must be a list.")
        self.rules = [create_rule(rule) for rule in data["rules"]]


def check_keys(data, expected_keys, description):
    """
    Refuse data with missing or unknown keys, for example a typing mistake.
    :param data: value that should be a dictionary
    :param expected_keys: set of the only allowed keys
    :param description: name of the checked part, used in the message
    """
    if not isinstance(data, dict) or set(data) != expected_keys:
        raise ScenarioError(f"{description} must contain exactly: {', '.join(sorted(expected_keys))}.")


def check_whole_number(value, minimum, description):
    """
    Refuse anything except a whole number that is large enough.
    :param value: value to check
    :param minimum: smallest allowed number
    :param description: name of the checked part, used in the message
    """
    if type(value) is not int or value < minimum:
        raise ScenarioError(f"{description} must be a whole number, at least {minimum}.")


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
