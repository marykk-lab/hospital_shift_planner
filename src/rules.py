"""Planning rules. Every type of rule is one class. Author: Maksym Osetsymskyi"""
from src.errors import ScenarioError


class Rule:
    """Interface that every rule must follow."""

    def allows(self, schedule, shifts):
        """
        Check the newest shift of an unfinished schedule.
        :param schedule: list of groups of doctors, one group for each filled shift
        :param shifts: list of all shifts as (day, shift type)
        :return: True if the newest group does not break the rule
        """
        raise NotImplementedError


class MaximumShiftsPerDay(Rule):
    """No doctor may work more than the given number of shifts in one day."""

    def __init__(self, data):
        """
        :param data: dictionary with the key "maximum"
        """
        maximum = data.get("maximum")
        if type(maximum) is not int or maximum < 1:
            raise ScenarioError("maximum_shifts_per_day needs a whole number maximum, at least 1.")
        self._maximum = maximum

    def allows(self, schedule, shifts):
        """See Rule.allows."""
        newest_day = shifts[len(schedule) - 1][0]
        for doctor in schedule[-1]:
            worked = 0
            for group, (day, _) in zip(schedule, shifts):
                if day == newest_day and doctor in group:
                    worked += 1
            if worked > self._maximum:
                return False
        return True


RULE_CLASSES = {"maximum_shifts_per_day": MaximumShiftsPerDay}


def create_rule(data):
    """
    Create the right rule object for one rule from the scenario file.
    :param data: dictionary with the key "type" and the settings of the rule
    :return: object of a class derived from Rule
    """
    if not isinstance(data, dict) or data.get("type") not in list(RULE_CLASSES):
        raise ScenarioError(f"Unknown rule: {data}. Known types: {', '.join(RULE_CLASSES)}.")
    return RULE_CLASSES[data["type"]](data)
