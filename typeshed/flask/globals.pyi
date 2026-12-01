# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

import typing as t

from flask.ctx import AppContext, _AppCtxGlobals

from indico.web.flask.session import IndicoSession
from indico.web.flask.wrappers import IndicoFlask, IndicoRequest

T_co = t.TypeVar('T_co', covariant=True)

class ProxyMixin(t.Protocol[T_co]):
    def _get_current_object(self) -> T_co: ...

# These subclasses inform type checkers that the proxy objects look like the
# proxied type along with the _get_current_object method.
class FlaskProxy(ProxyMixin[IndicoFlask], IndicoFlask): ...
class AppContextProxy(ProxyMixin[AppContext], AppContext): ...
class _AppCtxGlobalsProxy(ProxyMixin[_AppCtxGlobals], _AppCtxGlobals): ...
class RequestProxy(ProxyMixin[IndicoRequest], IndicoRequest): ...
class SessionProxy(ProxyMixin[IndicoSession], IndicoSession): ...

app_ctx: AppContextProxy
current_app: FlaskProxy
g: _AppCtxGlobalsProxy
request: RequestProxy
session: SessionProxy
