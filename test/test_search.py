"""Tests of the scenario format and the search. Author: Maksym Osetsymskyi"""
import json
import unittest

from src.errors import ScenarioError
from src.scenario import Scenario, load_scenario
from src.search import choose_groups, find_schedules


class SearchTest(unittest.TestCase):
    """VO1 is small enough to check by hand."""

    def setUp(self):
        """Read fresh VO1 data before every test, so tests can change it."""
        with open("config/vo1.json", encoding="utf-8") as file:
            self.data = json.load(file)

    def test_vo1_finds_exactly_the_expected_schedules(self):
        adam_first = [["Adam"], ["Barbora"]]
        barbora_first = [["Barbora"], ["Adam"]]
        expected = [adam_first + adam_first, adam_first + barbora_first,
                    barbora_first + adam_first, barbora_first + barbora_first]
        found = list(find_schedules(load_scenario("config/vo1.json"), []))
        self.assertEqual(sorted(found), sorted(expected))

    def test_without_rules_every_combination_is_valid(self):
        self.data["rules"] = []
        self.assertEqual(len(list(find_schedules(Scenario(self.data), []))), 16)

    def test_not_enough_doctors_means_no_schedule(self):
        self.data["doctors_per_shift"]["day"] = 2
        self.assertEqual(list(find_schedules(Scenario(self.data), [])), [])

    def test_search_continues_from_a_beginning(self):
        found = list(find_schedules(Scenario(self.data), [["Adam"], ["Barbora"]]))
        self.assertEqual(len(found), 2)

    def test_groups_do_not_repeat_in_another_order(self):
        self.assertEqual(list(choose_groups(["A", "B", "C"], 2)), [["A", "B"], ["A", "C"], ["B", "C"]])


class ScenarioTest(unittest.TestCase):
    """Mistakes in a scenario must be refused."""

    def assert_refused(self, key, value):
        """
        Check that VO1 with one changed value is refused.
        :param key: key to change
        :param value: wrong value
        """
        with open("config/vo1.json", encoding="utf-8") as file:
            data = json.load(file)
        data[key] = value
        with self.assertRaises(ScenarioError):
            Scenario(data)

    def test_wrong_values_are_refused(self):
        wrong_values = [
            ("number_of_days", 0), ("number_of_days", "two"), ("number_of_days", True),
            ("doctors", "Adam"), ("doctors", [{"name": "Adam"}, {"name": "Adam"}]), ("doctors", [{"name": " "}]),
            ("doctors_per_shift", {"day": 1}), ("doctors_per_shift", {"day": 1, "night": -1}),
            ("rules", None), ("rules", [{"type": "unknown"}]), ("rules", [{"type": []}]),
            ("rules", [{"type": "maximum_shifts_per_day"}]), ("unknown_key", 1),
        ]
        for key, value in wrong_values:
            with self.subTest(key=key, value=value):
                self.assert_refused(key, value)

    def test_missing_and_broken_files_are_refused(self):
        for path in ("config/missing.json", "src/main.py"):
            with self.subTest(path=path), self.assertRaises(ScenarioError):
                load_scenario(path)


if __name__ == "__main__":
    unittest.main()
