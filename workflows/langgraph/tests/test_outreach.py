from james_launch import outreach

ROLE = {"company": "Acme Car Rental", "title": "Regional Director of Operations " * 6}
P = {"name": "Pat Lee", "relationship": "peer"}


def test_limits():
    m = outreach.draft_for(P, ROLE)
    assert len(m["note"]) <= 200 and len(m["dm"].split()) <= 120
    assert m["recommendation_ask"]


def test_inmail_null_without_sales_nav():
    assert outreach.sales_nav() is False
    assert outreach.draft_for(P, ROLE)["inmail"] is None


def test_fail_after_two_rewrites():
    calls = []
    r = outreach.gate_message("text", lambda t: calls.append(t) or False, lambda t: t + "!")
    assert r["status"] == "FAIL" and r["rewrites"] == 2 and len(calls) == 3


def test_pass_after_rewrite():
    r = outreach.gate_message("bad", lambda t: t == "good", lambda t: "good")
    assert r["status"] == "PASS" and r["rewrites"] == 1
