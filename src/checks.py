"""Checks shared by everything that reads the scenario file. Author: Maksym Osetsymskyi"""
from src.errors import ScenarioError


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
