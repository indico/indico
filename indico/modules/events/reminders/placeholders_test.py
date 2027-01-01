# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

from types import SimpleNamespace

import pytest

from indico.util.placeholders import replace_placeholders


@pytest.mark.parametrize(('venue', 'room', 'expected'), (
    ('', '', ' / '),
    ('Home', '', 'Home / '),
    ('', 'Bed', ' / Bed'),
    ('R&D', '<Bed>', 'R&amp;D / &lt;Bed&gt;'),
))
def test_event_reminder_location_placeholders(venue, room, expected):
    event = SimpleNamespace(venue_name=venue, room_name=room)
    text = replace_placeholders('event-reminder-email', '{event_venue} / {event_room}', event=event,
                                recipient=None)
    assert text == expected
