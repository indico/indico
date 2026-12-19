# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.


from indico.modules.events.contributions import contribution_settings
from indico.modules.events.models.events import EventType


def test_session_access_deleted(dummy_session, dummy_user):
    assert dummy_session.can_access(dummy_user)
    dummy_session.is_deleted = True
    assert not dummy_session.can_access(dummy_user)


def test_session_access_unpublished(dummy_session, dummy_user):
    assert dummy_session.can_access(dummy_user)
    dummy_session.event.type_ = EventType.conference
    assert dummy_session.can_access(dummy_user)
    contribution_settings.set(dummy_session.event, 'published', False)
    assert not dummy_session.can_access(dummy_user)
