# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

import shutil
from io import BytesIO

from flask import flash, render_template, request, session
from PIL import Image
from werkzeug.exceptions import Forbidden, UnprocessableEntity

from indico.core import signals
from indico.core.db import db
from indico.modules.events.controllers.base import RHDisplayEventBase
from indico.modules.events.layout import logger
from indico.modules.events.layout.forms import AddImagesForm
from indico.modules.events.layout.models.images import ImageFile
from indico.modules.events.layout.views import WPImages
from indico.modules.events.management.controllers import RHManageEventBase
from indico.modules.logs.models.entries import EventLogRealm, LogKind
from indico.util.fs import secure_client_filename
from indico.util.i18n import _, ngettext
from indico.web.util import jsonify_data


def _render_image_list(event):
    images = ImageFile.query.with_parent(event).all()
    return render_template('events/layout/image_list.html', images=images)


class RHManageImagesBase(RHManageEventBase):
    EVENT_FEATURE = 'images'


class RHImages(RHManageImagesBase):
    def _process(self):
        form = AddImagesForm()
        images = ImageFile.query.with_parent(self.event).all()
        return WPImages.render_template('images.html', self.event, images=images, form=form)


class RHImageUpload(RHManageImagesBase):
    def _process(self):
        form = AddImagesForm()
        if not form.validate_on_submit():
            raise UnprocessableEntity('; '.join(form.error_list))
        num = 0
        files = form.image.data
        for f in files:
            filename = secure_client_filename(f.filename)
            data = BytesIO()
            shutil.copyfileobj(f, data)
            data.seek(0)
            try:
                image_type = Image.open(data).format.lower()
            except OSError:
                # Invalid image data
                continue
            data.seek(0)
            # XXX: mpo is basically JPEG and JPEGs from some cameras are (wrongfully) detected as mpo
            if image_type == 'mpo':
                image_type = 'jpeg'
            elif image_type not in {'jpeg', 'gif', 'png'}:
                flash(_("The image '{name}' has an invalid type ({type}); only JPG, GIF and PNG are allowed.")
                      .format(name=f.filename, type=image_type), 'error')
                continue
            content_type = 'image/' + image_type
            image = ImageFile(
                event=self.event,
                filename=filename,
                content_type=content_type,
                is_restricted=form.is_restricted.data,
            )
            image.save(data)
            num += 1
            db.session.flush()
            logger.info('Image %s uploaded by %s', image, session.user)
            signals.event_management.image_created.send(image, user=session.user)
        flash(ngettext('The image has been uploaded', '{count} images have been uploaded', num)
              .format(count=len(files)), 'success')
        return jsonify_data(image_list=_render_image_list(self.event))


class RHManageImagesImageBase(RHManageImagesBase):
    def _process_args(self):
        RHManageImagesBase._process_args(self)
        self.image: ImageFile = (
            ImageFile.query.with_parent(self.event).filter_by(id=request.view_args['image_id']).first_or_404()
        )


class RHImageDelete(RHManageImagesImageBase):
    def _process(self):
        signals.event_management.image_deleted.send(self.image, user=session.user)
        db.session.delete(self.image)
        flash(_("The image '{}' has been deleted").format(self.image.filename), 'success')
        return jsonify_data(image_list=_render_image_list(self.event))


class RHImageToggleRestricted(RHManageImagesImageBase):
    def _process(self):
        self.image.is_restricted = not self.image.is_restricted
        if self.image.is_restricted:
            flash(_("The image '{}' has been restricted").format(self.image.filename), 'success')
        else:
            flash(_("The image '{}' has been made public").format(self.image.filename), 'success')
        self.image.log(
            EventLogRealm.management,
            LogKind.change,
            'Layout',
            f'Image "{self.image.filename}" restriction changed',
            session.user,
            data={'Restricted': self.image.is_restricted},
        )
        return jsonify_data(image_list=_render_image_list(self.event))


class RHImageDisplay(RHDisplayEventBase):
    EVENT_FEATURE = 'images'

    normalize_url_spec = {
        'locators': {
            lambda self: self.image
        },
        'preserved_args': {'filename'},
        'skipped_args': {'filename'},
    }

    normalize_url_spec_late = {
        'locators': {
            lambda self: self.image
        }
    }

    def _process_args(self):
        RHDisplayEventBase._process_args(self)
        image_id = request.view_args['image_id']
        self.image = ImageFile.get_or_404(image_id)

    def _check_access(self):
        RHDisplayEventBase._check_access(self)
        if self.image.is_restricted and not self.event.can_manage(session.user):
            raise Forbidden

    def _process(self):
        return self.image.send()
