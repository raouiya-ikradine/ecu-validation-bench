"""Ajoute la colonne « Exigence » au rapport HTML de pytest-html."""
import pytest


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rapport = outcome.get_result()
    marqueur = item.get_closest_marker("exigence")
    rapport.exigence = marqueur.args[0] if marqueur else "-"


def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Exigence</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{getattr(report, 'exigence', '-')}</td>")