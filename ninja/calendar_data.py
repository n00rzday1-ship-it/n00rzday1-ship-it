"""Load only the owner's contribution counts, without querying any repository names."""
import json
import os
import re
import sys
from datetime import date
from html.parser import HTMLParser
from urllib.request import Request, urlopen

OWNER = "n00rzday1-ship-it"
LEVELS = ("NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE")


def validate(total, days):
    dates = sorted(days)
    if not 365 <= len(days) <= 372 or (dates[-1] - dates[0]).days != len(days) - 1:
        raise ValueError("Missing or incomplete calendar")
    if total < 0 or any(level not in range(5) for level in days.values()):
        raise ValueError("Invalid calendar values")
    if bool(total) != any(days.values()) or sum(bool(l) for l in days.values()) > total:
        raise ValueError("Contribution total and day levels disagree")
    return total, dict(sorted(days.items()))


class PublicCalendar(HTMLParser):
    """Read the same public graph that appears on the profile, including partial weeks."""
    def __init__(self):
        super().__init__()
        self.days = {}
        self.heading = False
        self.title = ''

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id') == 'js-contribution-activity-description':
            self.heading = True
        if tag in ('td', 'rect') and 'data-level' in a and 'data-date' in a:
            self.days[date.fromisoformat(a['data-date'])] = int(a['data-level'])

    def handle_data(self, data):
        if self.heading:
            self.title += data

    def handle_endtag(self, tag):
        if tag in ('h2','h3'):
            self.heading = False

    def result(self):
        match = re.search(r'([0-9,]+)\s+contributions?\b', self.title, re.I)
        if not match:
            raise ValueError("GitHub calendar heading missing")
        return validate(int(match[1].replace(',', '')), self.days)


def from_graphql(payload):
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    entries = [d for w in calendar['weeks'] for d in w['contributionDays']]
    if payload.get('errors') or sum(d['contributionCount'] for d in entries) != calendar['totalContributions']:
        raise ValueError("Incomplete GraphQL results")
    return validate(calendar["totalContributions"], {
        date.fromisoformat(d['date']): LEVELS.index(d['contributionLevel']) for d in entries
    })


def fetch():
    headers = {'User-Agent': 'GitHub-profile-calendar', 'Accept-Language': 'en-US'}
    try:
        req = Request(f'https://github.com/users/{OWNER}/contributions', headers=headers)
        with urlopen(req, timeout=25) as response:
            page = PublicCalendar()
            page.feed(response.read().decode())
            page.close()
        return page.result()
    except (OSError, ValueError) as err:
        if not os.getenv("GH_TOKEN"):
            raise
        print("Public calendar unavailable, using GitHub GraphQL:", type(err).__name__, file=sys.stderr)
    query = """query Calendar($login: String!) {
      user(login: $login) { contributionsCollection {
        contributionCalendar { totalContributions weeks {
          contributionDays { date contributionLevel contributionCount }
        } }
      } }
    }"""
    body = json.dumps(dict(query=query, variables=dict(login=OWNER))).encode()
    headers.update({'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Content-Type': 'application/json'})
    with urlopen(Request('https://api.github.com/graphql', body, headers), timeout=25) as response:
        return from_graphql(json.load(response))
