# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

import pytest
from werkzeug.exceptions import Forbidden

from indico.core.db.sqlalchemy.descriptions import RenderMode
from indico.modules.events.contributions import contribution_settings
from indico.modules.events.models.events import EventType
from indico.modules.events.notes.models.notes import EventNote


@pytest.mark.usefixtures('request_context')
@pytest.mark.parametrize('cause', ('event_deleted', 'contrib_deleted', 'unpublished'))
def test_view_access(dummy_event, dummy_contribution, dummy_user, cause):
    from indico.modules.events.notes.controllers import RHViewNote

    note = EventNote(object=dummy_contribution)
    note.create_revision(RenderMode.markdown, 'revision', dummy_user)

    rh = RHViewNote()
    rh.object = dummy_contribution
    rh._check_access()
    if cause == 'event_deleted':
        dummy_event.is_deleted = True
    elif cause == 'contrib_deleted':
        dummy_contribution.is_deleted = True
    elif cause == 'unpublished':
        dummy_event.type_ = EventType.conference
        contribution_settings.set(dummy_event, 'published', False)
    with pytest.raises(Forbidden):
        rh._check_access()
