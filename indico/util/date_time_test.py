# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

from datetime import date, datetime, timedelta

import pytest
from flask import session
from freezegun import freeze_time
from pytz import timezone

from indico.util.date_time import (_adjust_skeleton, as_utc, convert_py_weekdays_to_js, format_human_date,
                                   format_human_timedelta, format_interval, format_skeleton, iterdays,
                                   strftime_all_years)


@pytest.mark.parametrize(('delta', 'granularity', 'expected'), (
    (timedelta(days=0, hours=0,  minutes=0,  seconds=0), 'seconds', '0 seconds'),
    (timedelta(days=0, hours=0,  minutes=0,  seconds=0), 'minutes', '0 minutes'),
    (timedelta(days=0, hours=0,  minutes=0,  seconds=0), 'hours',   '0 hours'),
    (timedelta(days=0, hours=0,  minutes=0,  seconds=0), 'days',    '0 days'),
    (timedelta(days=0, hours=0,  minutes=0,  seconds=5), 'seconds', '5 seconds'),
    (timedelta(days=0, hours=0,  minutes=0,  seconds=5), 'minutes', '5 seconds'),
    (timedelta(days=0, hours=0,  minutes=1,  seconds=5), 'seconds', '1m 5s'),
    (timedelta(days=0, hours=0,  minutes=1,  seconds=5), 'minutes', '1 minute'),
    (timedelta(days=0, hours=0,  minutes=1,  seconds=5), 'hours',   '1 minute'),
    (timedelta(days=0, hours=1,  minutes=10, seconds=0), 'hours',   '1 hour'),
    (timedelta(days=0, hours=1,  minutes=30, seconds=0), 'minutes', '1h 30m'),
    (timedelta(days=1, hours=1,  minutes=0,  seconds=0), 'minutes', '1d 1h'),
    (timedelta(days=1, hours=1,  minutes=10, seconds=0), 'minutes', '1d 1h 10m'),
    (timedelta(days=1, hours=1,  minutes=10, seconds=0), 'hours',   '1d 1h'),
    (timedelta(days=1, hours=1,  minutes=0,  seconds=0), 'days',    '1 day'),
    (timedelta(days=1, hours=12, minutes=0,  seconds=0), 'days',    '1 day'),
    (timedelta(days=2, hours=0,  minutes=0,  seconds=0), 'days',    '2 days'),
    (timedelta(days=7, hours=0,  minutes=0,  seconds=0), 'days',    '7 days'),
    (timedelta(days=9, hours=0,  minutes=0,  seconds=0), 'days',    '9 days'),
))
def test_format_human_timedelta(delta, granularity, expected):
    assert format_human_timedelta(delta, granularity) == expected


@pytest.mark.parametrize(('delta', 'granularity', 'expected'), (
    (timedelta(days=2, hours=0,  minutes=0,  seconds=0),  'days',    '2 days'),
    (timedelta(days=7, hours=0,  minutes=0,  seconds=0),  'days',    '1 week'),
    (timedelta(days=9, hours=0,  minutes=0,  seconds=0),  'days',    '1w 2d'),
    (timedelta(days=9, hours=0,  minutes=0,  seconds=0),  'weeks',   '1 week'),
    (timedelta(days=14, hours=0,  minutes=0,  seconds=0), 'weeks',   '2 weeks'),
    (timedelta(days=20, hours=0,  minutes=0,  seconds=0), 'weeks',   '2 weeks'),
))
def test_format_human_timedelta_weeks(delta, granularity, expected):
    assert format_human_timedelta(delta, granularity, weeks=True) == expected


@freeze_time(datetime(2026, 11, 30, 23, 30))  # Dec 1st in Europe/Zurich
@pytest.mark.parametrize(('dt', 'tz', 'expected'), (
    # dates and naive datetimes are compared with today in UTC unless a timezone is given
    (date(2026, 11, 29), None, 'yesterday'),
    (date(2026, 11, 30), None, 'today'),
    (date(2026, 12, 1), None, 'tomorrow'),
    (date(2026, 12, 2), None, '2 Dec 2026'),
    (date(2026, 11, 30), 'Europe/Zurich', 'yesterday'),
    (datetime(2026, 11, 30, 10, 0), None, 'today'),
    (datetime(2026, 11, 30, 10, 0), 'Europe/Zurich', 'yesterday'),
    # aware datetimes are converted to the given timezone first
    (as_utc(datetime(2026, 11, 30, 10, 0)), 'UTC', 'today'),
    (as_utc(datetime(2026, 11, 30, 10, 0)), 'Europe/Zurich', 'yesterday'),
    (as_utc(datetime(2026, 11, 30, 23, 30)), 'Europe/Zurich', 'today'),
    (as_utc(datetime(2026, 12, 2, 10, 0)), 'UTC', '2 Dec 2026'),
    (as_utc(datetime(2026, 12, 2, 10, 0)), 'Europe/Zurich', 'tomorrow'),
    (as_utc(datetime(2026, 12, 2, 23, 30)), 'Europe/Zurich', '3 Dec 2026'),
))
def test_format_human_date(dt, tz, expected):
    assert format_human_date(dt, locale='en_GB', timezone=tz) == expected


@freeze_time(datetime(2026, 11, 30, 12, 0))  # Dec 1st in Europe/Zurich
@pytest.mark.usefixtures('request_context')
def test_format_human_date_session_tzinfo():
    session.timezone = 'Europe/Zurich'
    assert format_human_date(as_utc(datetime(2026, 11, 30, 23, 30)), locale='en_GB') == 'tomorrow'


@pytest.mark.parametrize(('dt', 'fmt', 'expected'), (
    (datetime(2015, 11, 12, 17, 30), '%Y-%m-%d', '2015-11-12'),
    (datetime(1015, 11, 12, 17, 30), '%Y-%m-%d %H:%M', '1015-11-12 17:30'),
))
def test_strftime_all_years(dt, fmt, expected):
    assert strftime_all_years(dt, fmt) == expected


dt = datetime
tz = timezone('Europe/Zurich')
iterdays_test_data = (
    (dt(2015, 1, 1, 10, 30).date(), dt(2015, 1, 1, 12, 30), True, None, None, 1),
    (dt(2015, 1, 1, 10, 30), dt(2014, 1, 1, 12, 30), True, None, None, 0),
    (dt(2015, 1, 1, 10, 30), dt(2015, 1, 1, 12, 30), True, None, None, 1),
    (dt(2017, 10, 13), dt(2017, 10, 19), True, None, None, 5),
    (dt(2017, 10, 13), dt(2017, 10, 19), False, None, None, 7),
    (dt(2017, 10, 13), dt(2017, 10, 19), True, [dt(2017, 10, 17).date()], None, 1),
    (dt(2017, 10, 13), dt(2017, 10, 19), True, [dt(2017, 10, 14).date()], None, 0),
    (dt(2017, 10, 13), dt(2017, 10, 19), False, [dt(2017, 10, 14).date()], None, 1),
    (dt(2017, 10, 13), dt(2017, 10, 19), False, None, [dt(2017, 10, 14).date(), dt(2017, 10, 16).date()], 5),
    (dt(2017, 10, 13), dt(2017, 10, 19), False, [dt(2017, 10, 15).date()], [dt(2017, 10, 14).date()], 1),
    (dt(2017, 10, 28, 10, 30), dt(2017, 10, 31, 12, 30), True, None, [dt(2017, 10, 28, 10, 30)], 2),
    (as_utc(dt(2017, 10, 28)).astimezone(tz), as_utc(dt(2017, 10, 31)).astimezone(tz), True, None, None, 2),
    (as_utc(dt(2017, 3, 26)).astimezone(tz), as_utc(dt(2017, 3, 28)).astimezone(tz), True, None, None, 2),
)


@pytest.mark.parametrize(('from_', 'to', 'skip_weekends', 'day_whitelist', 'day_blacklist', 'expected'),
                         iterdays_test_data)
def test_iterdays(from_, to, skip_weekends, day_whitelist, day_blacklist, expected):
    assert len(list(iterdays(from_, to, skip_weekends, day_whitelist, day_blacklist))) == expected


@pytest.mark.parametrize(('skeleton', 'format', 'expected'), (
    ('MMM', 'M', 'M'),  # Cannot expand numeric fields to alphabetic ones
    ('ss', 's', 's'),  # Hours, minutes and seconds should never be expanded
    ('MMdd', 'Md', 'MMdd'),  # Expand numeric fields
    ('MMMMdddd', 'MMMddd', 'MMMMdddd'),  # Expand alphabetic fields
    ('ddMMM', "d 'de' MMM", "dd 'de 'MMM"),  # Cannot expand string literals
    ('ddMMM', 'M月d日', 'M月dd日'),
    ('EEEEdMMMM', "E, d 'de' MMM", "E, d 'de 'MMMM"),
))
def test__adjust_skeleton_skeleton(skeleton, format, expected):
    assert _adjust_skeleton(format, skeleton) == expected


@pytest.mark.parametrize(('skeleton', 'expected'), (
    ('EEEEdMMMM', 'Monday 8 February'),
    ('EEEdMMM', 'Mon 8 Feb'),
))
def test_format_skeleton(skeleton, expected):
    dt = as_utc(datetime(2021, 2, 8)).astimezone(timezone('Europe/Zurich'))
    assert format_skeleton(dt, skeleton, 'en_GB', 'Europe/Zurich') == expected


@pytest.mark.parametrize(('py_weekdays', 'expected_js_weekdays'), (
    ([0], [1]),
    ([6], [0]),
    ([0, 1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6, 0]),
    ([5, 6], [6, 0]),
    ([], []),
))
def test_convert_py_weekdays_to_js(py_weekdays, expected_js_weekdays):
    assert convert_py_weekdays_to_js(py_weekdays) == expected_js_weekdays


@pytest.mark.parametrize(('skeleton', 'expected'), (
    ('HHmm', '13:30–14:30'),  # noqa: RUF001
    ('short', '13:30–14:30'),  # noqa: RUF001
))
def test_format_interval(skeleton, expected):
    start_dt = as_utc(datetime(2021, 2, 8, 12, 30)).astimezone(timezone('Europe/Zurich'))
    end_dt = as_utc(datetime(2021, 2, 8, 13, 30)).astimezone(timezone('Europe/Zurich'))
    assert format_interval(start_dt, end_dt, skeleton, locale='en_GB') == expected
