# This file is part of Indico.
# Copyright (C) 2002 - 2026 CERN
#
# Indico is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see the
# LICENSE file for more details.

import warnings
from collections import defaultdict

from indico.core.db.sqlalchemy.util.models import get_all_models
from indico.core.plugins import plugin_engine


def check_plugin_models(core_models, *, debug: bool):
    """Ensure that plugins only define models in their own schema."""
    plugins_by_pkg = defaultdict(set)
    for name, instance in plugin_engine.get_active_plugins().items():
        plugins_by_pkg[type(instance).__module__.split('.')[0]].add(name)

    for model in get_all_models() - core_models:
        schema = model.__table__.schema
        # Allow models with non-plugin schema if they specify `polymorphic_identity` without a dedicated table
        if 'polymorphic_identity' in getattr(model, '__mapper_args__', ()) and '__tablename__' not in model.__dict__:
            continue
        model_pkg = model.__module__.split('.')[0]
        if not any(schema == f'plugin_{x}' for x in plugins_by_pkg[model_pkg]):
            msg = f'Plugin {model_pkg} added model {model.__name__} outside its own schema: {schema}'
            if debug:
                raise Exception(msg)
            else:
                warnings.warn(msg, stacklevel=2)
