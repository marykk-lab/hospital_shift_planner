"""Planning rules. Every type of rule is one class. Author: Maksym Osetsymskyi"""
from datetime import timedelta

from src.checks import check_keys, check_whole_number
from src.errors import ScenarioError

SHIFT_TYPES = ("day", "night")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


class Rule:
    """Interface that every rule must follow."""

    SETTINGS = set()

    def __init__(self, data):
        """
        :param data: dictionary with the keys named in SETTINGS
        """

    def allows(self, schedule, shifts):
        """
        Check the newest shift of an unfinished schedule. Older shifts were checked before.
        :param schedule: list of groups of doctors, one group for each filled shift
        :param shifts: list of all shifts as (date, shift type)
        :return: True if the newest group does not break the rule
        """
        raise NotImplementedError


class MaximumShiftsPerDay(Rule):
    """No doctor may work more than the given number of shifts in one day."""

    SETTINGS = {"maximum"}

    def __init__(self, data):
        """See Rule.__init__."""
        check_whole_number(data["maximum"], 1, "maximum")
        self._maximum = data["maximum"]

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


class UnavailableWeekdays(Rule):
    """The doctor does not work on the given weekdays."""

    SETTINGS = {"doctor", "weekdays"}

    def __init__(self, data):
        """See Rule.__init__."""
        weekdays = data["weekdays"]
        if not isinstance(weekdays, list) or not all(weekday in WEEKDAYS for weekday in weekdays):
            raise ScenarioError(f"weekdays must be a list of: {', '.join(WEEKDAYS)}.")
        self._doctor = data["doctor"]
        self._weekdays = weekdays

    def allows(self, schedule, shifts):
        """See Rule.allows."""
        newest_day = shifts[len(schedule) - 1][0]
        return self._doctor not in schedule[-1] or WEEKDAYS[newest_day.weekday()] not in self._weekdays


class OnlyShiftType(Rule):
    """The doctor works only day shifts or only night shifts."""

    SETTINGS = {"doctor", "shift_type"}

    def __init__(self, data):
        """See Rule.__init__."""
        if data["shift_type"] not in SHIFT_TYPES:
            raise ScenarioError(f"shift_type must be one of: {', '.join(SHIFT_TYPES)}.")
        self._doctor = data["doctor"]
        self._shift_type = data["shift_type"]

    def allows(self, schedule, shifts):
        """See Rule.allows."""
        newest_type = shifts[len(schedule) - 1][1]
        return self._doctor not in schedule[-1] or newest_type == self._shift_type


class MaximumShifts(Rule):
    """The doctor works at most the given number of shifts in the whole period."""

    SETTINGS = {"doctor", "maximum"}

    def __init__(self, data):
        """See Rule.__init__."""
        check_whole_number(data["maximum"], 0, "maximum")
        self._doctor = data["doctor"]
        self._maximum = data["maximum"]

    def allows(self, schedule, shifts):
        """See Rule.allows."""
        return count_shifts(self._doctor, schedule) <= self._maximum


class MinimumShifts(Rule):
    """The doctor works at least the given number of shifts in the whole period."""

    SETTINGS = {"doctor", "minimum"}

    def __init__(self, data):
        """See Rule.__init__."""
        check_whole_number(data["minimum"], 0, "minimum")
        self._doctor = data["doctor"]
        self._minimum = data["minimum"]

    def allows(self, schedule, shifts):
        """Refuse only when even all the remaining shifts would not be enough."""
        remaining = len(shifts) - len(schedule)
        return count_shifts(self._doctor, schedule) + remaining >= self._minimum


class NoDayAfterNight(Rule):
    """Nobody works a day shift right after the night shift of the previous day."""

    def allows(self, schedule, shifts):
        """See Rule.allows."""
        newest_day, newest_type = shifts[len(schedule) - 1]
        if newest_type != "day":
            return True
        previous_night = (newest_day - timedelta(days=1), "night")
        for group, shift in zip(schedule, shifts):
            if shift == previous_night:
                return not any(doctor in group for doctor in schedule[-1])
        return True


RULE_CLASSES = {
    "maximum_shifts_per_day": MaximumShiftsPerDay,
    "unavailable_weekdays": UnavailableWeekdays,
    "only_shift_type": OnlyShiftType,
    "maximum_shifts": MaximumShifts,
    "minimum_shifts": MinimumShifts,
    "no_day_after_night": NoDayAfterNight,
}


def count_shifts(doctor, schedule):
    """
    Count the shifts of one doctor.
    :param doctor: name of the doctor
    :param schedule: list of groups of doctors
    :return: number of groups that contain the doctor
    """
    return sum(1 for group in schedule if doctor in group)


def create_rule(data, doctors):
    """
    Create the right rule object for one rule from the scenario file.
    :param data: dictionary with the key "type" and the settings of the rule
    :param doctors: list of known names, to refuse a rule about somebody else
    :return: object of a class derived from Rule
    """
    if not isinstance(data, dict) or data.get("type") not in list(RULE_CLASSES):
        raise ScenarioError(f"Unknown rule: {data}. Known types: {', '.join(RULE_CLASSES)}.")
    rule_class = RULE_CLASSES[data["type"]]
    check_keys(data, {"type"} | rule_class.SETTINGS, f"The rule {data['type']}")
    if "doctor" in data and data["doctor"] not in doctors:
        raise ScenarioError(f"The rule {data['type']} names an unknown doctor: {data['doctor']}.")
    return rule_class(data)
