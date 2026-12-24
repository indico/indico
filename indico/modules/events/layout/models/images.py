# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

import posixpath

from indico.core.config import config
from indico.core.db import db
from indico.core.storage import StoredFileMixin
from indico.util.fs import secure_filename
from indico.util.locators import locator_property
from indico.util.string import format_repr, strict_str


class ImageFile(StoredFileMixin, db.Model):
    __tablename__ = 'image_files'
    __table_args__ = {'schema': 'events'}

    # Image files are not version-controlled
    version_of = None

    #: The ID of the file
    id = db.Column(
        db.Integer,
        primary_key=True
    )
    #: The event the image belongs to
    event_id = db.Column(
        db.Integer,
        db.ForeignKey('events.events.id'),
        nullable=False,
        index=True
    )
    #: Whether access to the image is restricted
    is_restricted = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    event = db.relationship(
        'Event',
        lazy=False,
        backref=db.backref(
            'layout_images',
            lazy='dynamic'
        )
    )

    # relationship backrefs:
    # - legacy_mapping (LegacyImageMapping.image)

    @locator_property
    def locator(self):
        return dict(self.event.locator, image_id=self.id, filename=self.filename)

    @locator.nofilename
    def locator(self):
        return dict(self.event.locator, image_id=self.id)

    def _build_storage_path(self):
        path_segments = ['event', strict_str(self.event.id), 'images']
        self.assign_id()
        filename = '{}-{}'.format(self.id, secure_filename(self.filename, 'file'))
        path = posixpath.join(*path_segments, filename)
        return config.ATTACHMENT_STORAGE, path

    def __repr__(self):
        return format_repr(self, 'id', 'event_id', is_restricted=False, content_type=None, _text=self.filename)

    def log(self, *args, **kwargs):
        """Log with prefilled metadata for the image."""
        return self.event.log(*args, meta={'image_file_id': self.id}, **kwargs)
