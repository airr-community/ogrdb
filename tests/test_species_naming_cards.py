"""E2E tests for the two-card naming split on /germline_sets/<species>.

Seed data lives in fixtures/salmon_germline_sets.json and is loaded by the
session-scoped `dual_named_salmon_sets` conftest fixture.
"""
import re
from urllib.parse import quote

from playwright.sync_api import expect


def _card(page, heading_re):
    """Return the naming card whose heading matches `heading_re`."""
    return page.locator(".data-card").filter(
        has=page.get_by_role("heading", level=2, name=heading_re)
    ).first


class TestDualNamingCards:
    """Salmo salar seeds: asda-seed supports IUIS naming; control does not."""

    def test_two_cards_render(self, page, dual_named_salmon_sets, live_server):
        page.goto(f"{live_server}/germline_sets/{quote(dual_named_salmon_sets['species'])}")
        expect(_card(page, re.compile(r"IUIS Naming"))).to_be_visible()
        expect(_card(page, re.compile(r"IMGT-style Naming"))).to_be_visible()

    def test_iuis_card_only_lists_dual_eligible_set(self, page, dual_named_salmon_sets, live_server):
        page.goto(f"{live_server}/germline_sets/{quote(dual_named_salmon_sets['species'])}")
        card = _card(page, re.compile(r"IUIS Naming"))
        expect(card.get_by_role("link", name=dual_named_salmon_sets["dual_set_name"])).to_be_visible()
        expect(card.get_by_role("link", name=dual_named_salmon_sets["control_set_name"])).to_have_count(0)

    def test_imgt_card_lists_all_sets(self, page, dual_named_salmon_sets, live_server):
        page.goto(f"{live_server}/germline_sets/{quote(dual_named_salmon_sets['species'])}")
        card = _card(page, re.compile(r"IMGT-style Naming"))
        # Dual-eligible sets appear on both cards; non-dual sets only here.
        expect(card.get_by_role("link", name=dual_named_salmon_sets["dual_set_name"])).to_be_visible()
        expect(card.get_by_role("link", name=dual_named_salmon_sets["control_set_name"])).to_be_visible()


class TestSingleCard:
    """Homo sapiens fixture has one published set with non-IUIS names."""

    def test_only_single_card_renders(self, page, live_server, published_records):
        page.goto(f"{live_server}/germline_sets/{quote(published_records['species'])}")
        expect(
            page.get_by_role("heading", level=2, name=re.compile(r"^\W*Published Sets"))
        ).to_have_count(1)
        expect(page.get_by_role("heading", name=re.compile(r"IUIS Naming"))).to_have_count(0)
        expect(page.get_by_role("heading", name=re.compile(r"IMGT-style Naming"))).to_have_count(0)

    def test_published_set_is_listed(self, page, live_server, published_records):
        page.goto(f"{live_server}/germline_sets/{quote(published_records['species'])}")
        expect(
            page.get_by_role("link", name=re.compile(re.escape(published_records["germline_set_name"])))
        ).to_be_visible()