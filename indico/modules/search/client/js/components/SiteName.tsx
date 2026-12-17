// This file is part of Indico.
// Copyright (C) 2002 - 2026 CERN
//
// Indico is free software; you can redistribute it and/or
// modify it under the terms of the MIT License; see the
// LICENSE file for more details.

import React from 'react';

export default function SiteName() {
  const siteName = document.documentElement.dataset.siteName as string;
  return (
    <>
      {siteName}
      {!siteName.includes('Indico') && <span className="site-name-suffix"> (Indico)</span>}
    </>
  );
}
