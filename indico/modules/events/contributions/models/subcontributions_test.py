# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.


from indico.modules.events.contributions import contribution_settings
from indico.modules.events.contributions.models.persons import SubContributionPersonLink
from indico.modules.events.models.events import EventType


def test_subcontrib_access_deleted(dummy_subcontribution, dummy_user):
    assert dummy_subcontribution.can_access(dummy_user)
    dummy_subcontribution.is_deleted = True
    assert not dummy_subcontribution.can_access(dummy_user)


def test_subcontrib_access_unpublished(dummy_subcontribution, dummy_user, dummy_event_person):
    assert dummy_subcontribution.can_access(dummy_user)
    dummy_subcontribution.event.type_ = EventType.conference
    assert dummy_subcontribution.can_access(dummy_user)
    contribution_settings.set(dummy_subcontribution.event, 'published', False)
    assert not dummy_subcontribution.can_access(dummy_user)
    link = SubContributionPersonLink(is_speaker=True, person=dummy_event_person)
    dummy_subcontribution.person_links = [link]
    assert dummy_subcontribution.can_access(dummy_user)
