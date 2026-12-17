# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

import re

from flask import request
from werkzeug.exceptions import Forbidden, UnprocessableEntity

from indico.web.http_api.metadata.json import JSONSerializer


class JSONPSerializer(JSONSerializer):
    """Add prefix."""

    _mime = 'application/javascript'

    def _execute(self, results):
        func = self._query_params.get('jsonp', 'read')
        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', func):
            raise UnprocessableEntity('Invalid JSONP callback')
        if request.headers.get('Sec-Fetch-Site') == 'same-origin':
            raise Forbidden('JSONP is not allowed on same-origin requests')
        res = super()._execute(results)
        return f'// fetched from Indico\n{func}({res});'
