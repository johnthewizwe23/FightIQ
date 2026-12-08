"""Scraper parsing, tested on small synthetic pages shaped like ufcstats.com markup."""
from datetime import datetime

from fightiq import card

UPCOMING = """
<table><tbody>
<tr class="b-statistics__table-row"><td class="b-statistics__table-col">
  <i class="b-statistics__table-content">
    <a href="http://ufcstats.com/event-details/bbb" class="b-link b-link_style_black">UFC 334: Later</a>
    <span class="b-statistics__date">November 14, 2026</span></i></td></tr>
<tr class="b-statistics__table-row"><td class="b-statistics__table-col">
  <i class="b-statistics__table-content">
    <a href="http://ufcstats.com/event-details/aaa" class="b-link b-link_style_black">UFC Fight Night: Sooner</a>
    <span class="b-statistics__date">October 17, 2026</span></i></td></tr>
</tbody></table>
"""

EVENT = """
<h2 class="b-content__title"><span class="b-content__title-highlight">UFC Fight Night: Sooner</span></h2>
<ul><li class="b-list__box-list-item"><i class="b-list__box-item-title">Date:</i> October 17, 2026</li></ul>
<table><tbody>
<tr class="b-fight-details__table-row b-fight-details__table-row__hover js-fight-details-click"
    data-link="http://ufcstats.com/fight-details/f1">
  <td class="b-fight-details__table-col"></td>
  <td class="b-fight-details__table-col l-page_align_left">
    <p><a href="http://ufcstats.com/fighter-details/111aaa" class="b-link b-link_style_black">Fighter One</a></p>
    <p><a href="http://ufcstats.com/fighter-details/222bbb" class="b-link b-link_style_black">Fighter Two</a></p></td>
  <td class="b-fight-details__table-col l-page_align_left"><p>Lightweight</p></td>
</tr>
</tbody></table>
"""


def test_parse_upcoming_events_sorted_soonest_first():
    events = card.parse_upcoming_events(UPCOMING)
    assert [e["name"] for e in events] == ["UFC Fight Night: Sooner", "UFC 334: Later"]
    assert events[0]["date"] == datetime(2026, 10, 17)


def test_parse_event():
    ev = card.parse_event(EVENT)
    assert ev["date"] == datetime(2026, 10, 17)
    assert ev["bouts"] == [{
        "fighter_a": "Fighter One", "url_a": "http://ufcstats.com/fighter-details/111aaa",
        "fighter_b": "Fighter Two", "url_b": "http://ufcstats.com/fighter-details/222bbb",
        "weight_class": "Lightweight",
    }]


def test_read_card_csv(tmp_path):
    p = tmp_path / "card.csv"
    p.write_text("Fighter 1,Fighter 2,Odds 1,Odds 2\nA Person,B Person,-150,+130\nC Person,D Person,,\n")
    c = card.read_card_csv(p)
    assert list(c["fighter_a"]) == ["A Person", "C Person"]
    assert round(c.at[0, "odds_a"], 4) == round(1 + 100 / 150, 4) and c.at[0, "odds_b"] == 2.3
    assert c["odds_a"].isna().iloc[1]


def _events_page(*events):
    """Event-list page with (name, date) rows, shaped like ufcstats markup."""
    rows = "".join(
        f'<tr class="b-statistics__table-row"><td class="b-statistics__table-col"><i>'
        f'<a href="http://ufcstats.com/event-details/{i:04x}" class="b-link b-link_style_black">{name}</a>'
        f'<span class="b-statistics__date">{d:%B %d, %Y}</span></i></td></tr>'
        for i, (name, d) in enumerate(events))
    return f"<table><tbody>{rows}</tbody></table>"


def test_list_upcoming_falls_back_to_completed_page(monkeypatch, tmp_path):
    from datetime import date, timedelta
    today = date.today()
    completed = _events_page(("Next Event", today + timedelta(days=7)), ("Last Week", today - timedelta(days=7)))
    pages = {card.EVENT_LIST_URLS[0]: "<html>nothing here</html>", card.EVENT_LIST_URLS[1]: completed}
    monkeypatch.setattr(card, "fetch", lambda url, headers=None: pages[url])
    monkeypatch.setattr(card, "DEBUG_HTML", tmp_path / "debug.html")
    events = card.list_upcoming()
    assert [e["name"] for e in events] == ["Next Event"]


def test_list_upcoming_saves_page_when_nothing_found(monkeypatch, tmp_path):
    import pytest
    monkeypatch.setattr(card, "fetch", lambda url, headers=None: "<html>blocked</html>")
    monkeypatch.setattr(card, "DEBUG_HTML", tmp_path / "debug.html")
    with pytest.raises(card.ScrapeError):
        card.list_upcoming()
    assert "blocked" in (tmp_path / "debug.html").read_text()


def test_tries_plain_request_then_browser_headers(monkeypatch, tmp_path):
    from datetime import date, timedelta
    good = _events_page(("Next Event", date.today() + timedelta(days=3)))
    seen = []

    def fake_fetch(url, headers=None):
        seen.append(headers)
        return good if headers else "<html><title>Checking your browser</title></html>"

    monkeypatch.setattr(card, "fetch", fake_fetch)
    assert [e["name"] for e in card.list_upcoming()] == ["Next Event"]
    assert seen == [None, card.BROWSER_HEADERS]


def test_card_from_saved_page(tmp_path):
    p = tmp_path / "event.html"
    p.write_text(EVENT)
    c, name, when = card.card_from_saved_page(p)
    assert name == "UFC Fight Night: Sooner" and list(c["fighter_b"]) == ["Fighter Two"]


CHALLENGE = "<html><head><title>Loading…</title></head><body>Checking your browser… This site requires JavaScript.</body></html>"


def test_challenge_page_falls_back_to_browser(monkeypatch, tmp_path):
    from datetime import date, timedelta
    good = _events_page(("Next Event", date.today() + timedelta(days=3)))
    monkeypatch.setattr(card, "fetch", lambda url, headers=None: CHALLENGE)
    monkeypatch.setattr(card, "browser_get", lambda url, ok: good)
    assert [e["name"] for e in card.list_upcoming()] == ["Next Event"]


def test_challenge_without_browser_explains_how_to_install(monkeypatch):
    import pytest

    def no_browser(url, ok):
        raise card.ScrapeError(card.PLAYWRIGHT_HELP)

    monkeypatch.setattr(card, "fetch", lambda url, headers=None: CHALLENGE)
    monkeypatch.setattr(card, "browser_get", no_browser)
    with pytest.raises(card.ScrapeError, match="pip3 install playwright"):
        card.list_upcoming()


def _result_row(flags, a, b):
    marks = "".join(f'<p><a class="b-flag"><i class="b-flag__inner"><i class="b-flag__text">{f}</i></i></a></p>'
                    for f in flags)
    return (f'<tr class="b-fight-details__table-row"><td>{marks}</td><td>'
            f'<p><a href="/fighter-details/{len(a):x}a">{a}</a></p><p><a href="/fighter-details/{len(b):x}b">{b}</a></p>'
            f'</td></tr>')


def test_parse_results_reads_winner_draw_and_no_contest_with_relative_links():
    """Dec 2026: ufcstats.com moved to https://www.ufcstats.com and links with relative URLs."""
    page = "<table>" + "".join([_result_row(["Win"], "Roman", "Israel"), _result_row(["Draw", "Draw"], "Ann", "Bea"),
                                _result_row(["NC", "NC"], "Cal", "Dan")]) + "</table>"
    res = card.parse_results(page)
    assert [(r["fighter_a"], r["fighter_b"]) for r in res] == [("Roman", "Israel"), ("Ann", "Bea"), ("Cal", "Dan")]
    assert res[0]["result_a"] == 1.0 and res[1]["result_a"] == 0.5 and res[2]["result_a"] != res[2]["result_a"]
    assert res[0]["url_a"] == "http://ufcstats.com/fighter-details/5a"
    # an event still in progress (a bout without a result) gives nothing, so no bout is wrongly marked cancelled
    assert card.parse_results(page.replace("</table>", _result_row([], "Eve", "Fay") + "</table>")) == []
    relative = UPCOMING.replace("http://ufcstats.com/event-details/", "/event-details/")
    assert card.parse_upcoming_events(relative)[0]["url"] == "https://www.ufcstats.com/event-details/aaa"
