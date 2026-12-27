"""Search for valid schedules by backtracking. Author: Maksym Osetsymskyi"""


def choose_groups(doctors, size):
    """
    Generate every group of the given size. The order inside a group does not matter.
    :param doctors: list of names to choose from
    :param size: number of doctors in a group
    :return: generator of lists of names
    """
    if size == 0:
        yield []
        return
    for position, doctor in enumerate(doctors):
        for rest in choose_groups(doctors[position + 1:], size - 1):
            yield [doctor] + rest


def find_schedules(scenario, schedule):
    """
    Generate every valid schedule that starts with the given beginning.
    :param scenario: Scenario with shifts, doctors and rules
    :param schedule: list of groups for the shifts that are already filled
    :return: generator of complete schedules
    """
    if len(schedule) == len(scenario.shifts):
        yield schedule
        return
    shift_type = scenario.shifts[len(schedule)][1]
    for group in choose_groups(scenario.doctors, scenario.doctors_per_shift[shift_type]):
        extended = schedule + [group]
        if all(rule.allows(extended, scenario.shifts) for rule in scenario.rules):
            yield from find_schedules(scenario, extended)
