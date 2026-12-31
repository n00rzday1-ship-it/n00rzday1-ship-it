"""Offline checks. Run from the repository root with python3 -m unittest discover -s ninja."""
import unittest
import xml.etree.ElementTree as ET
from datetime import date, timedelta

import calendar_data as data
import render


def year(active, length=369):
    start = date(2025,12,28)
    return {start+timedelta(i): (i%4+1 if i in active else 0) for i in range(length)}


class CalendarTests(unittest.TestCase):
    def test_public_calendar(self):
        days = year({0,1,192,368})
        page = data.PublicCalendar()
        page.feed('<h2 id="js-contribution-activity-description">1,200 contributions in the last year</h2>')
        for d, l in days.items():
            page.feed(f'<td data-date="{d}" data-level="{l}"></td>')
        self.assertEqual(page.result(), (1200, days))

    def test_api(self):
        days = year({27,34,311})
        entries = [dict(date=str(d), contributionLevel=data.LEVELS[l], contributionCount=int(l>0))
                   for d,l in days.items()]
        cal = dict(totalContributions=3, weeks=[dict(contributionDays=entries)])
        payload = dict(data=dict(user=dict(contributionsCollection=dict(contributionCalendar=cal))))
        self.assertEqual(data.from_graphql(payload), (3,days))
        cal['totalContributions'] = 18
        self.assertRaises(ValueError, data.from_graphql, payload)

    def test_incomplete_data(self):
        days = year({2})
        del days[min(days)+timedelta(7)]
        self.assertRaises(ValueError, data.validate, 1, days)
        self.assertRaises(ValueError, data.validate, 1, year(set()))

    def test_gitninja_logo(self):
        svg, _ = render.render(1, year({351}))
        root = ET.fromstring(svg)
        marks = root.findall('.//*[@id="gitninja-logo"]')
        self.assertEqual(len(marks), 1)
        self.assertEqual(marks[0].get("aria-label"), "GitNinja")
        self.assertTrue(marks[0].findall(".//{*}path"))
        self.assertNotIn(marks[0], root.findall('.//*[@class="motion"]//*'))
        self.assertNotIn(marks[0], root.findall('.//{*}defs//*'))

    def test_trajectory_and_loop(self):
        for active in (set(), {368}, {0,153}, set(range(346,369)), set(range(369))):
            days = year(active)
            svg, duration = render.render(len(active),days)
            tree = ET.fromstring(svg)
            cells = {c.get('data-date'):c for c in tree.findall('.//*[@data-date]')}
            targets = tree.findall('.//*[@data-target]')
            self.assertEqual(set(cells), {str(d) for d in days})
            self.assertCountEqual([t.get('data-target') for t in targets],
                                  [str(d) for d,l in days.items() if l])
            for target in targets:
                cell = cells[target.get('data-target')]
                x, y = float(cell.get('x'))+7.5, float(cell.get('y'))+7.5
                self.assertEqual(target[0].get('transform'), f'translate({round(x,2)} {int(y)})')
            for tag in tree.findall('.//*[@keyTimes]'):
                times = list(map(float,tag.get('keyTimes').split(';')))
                self.assertEqual(len(times),len(tag.get('values').split(';')))
                self.assertEqual((times[0],times[-1]),(0,1))
                self.assertEqual(times, sorted(set(times)))
                self.assertEqual(tag.get('dur'), f'{duration}s')
            self.assertNotIn('<script',svg)
            self.assertIn('prefers-reduced-motion',svg)


if __name__ == '__main__':
    unittest.main()
