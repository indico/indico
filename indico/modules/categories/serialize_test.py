# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

from sqlalchemy import true

from indico.modules.categories.serialize import serialize_category_atom


def test_serialize_category_atom_absolute_links(dummy_event):
    dummy_event.description = '<p><img src="/event/0/attachments/1/2/test.png"></p>'
    feed = serialize_category_atom(dummy_event.category, 'http://localhost/feed', None, true()).getvalue().decode()
    assert 'src="http://localhost/event/0/attachments/1/2/test.png"' in feed
