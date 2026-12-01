// This file is part of Indico.
// Copyright (C) 2002 - 2026 CERN
//
// Indico is free software; you can redistribute it and/or
// modify it under the terms of the MIT License; see the
// LICENSE file for more details.

import {CategoryMaterial} from './types';
import {getMaterialIcon, MaterialIcon} from './utils';

describe('getMaterialIcon', () => {
  const testCases: [Parameters<typeof getMaterialIcon>[0], MaterialIcon][] = [
    [{type: 'link', contentType: null}, 'fas:link'],
    [{type: 'file', contentType: 'application/pdf'}, 'fas:file-pdf'],
    [{type: 'file', contentType: 'application/zip'}, 'fas:file-zipper'],
    [{type: 'file', contentType: 'application/x-bzip2'}, 'fas:file-zipper'],
    [{type: 'file', contentType: 'application/ld+json'}, 'fas:file-code'],
    [{type: 'file', contentType: 'audio/mpeg'}, 'fas:file-audio'],
    [{type: 'file', contentType: 'image/png'}, 'fas:file-image'],
    [{type: 'file', contentType: 'video/mp4'}, 'fas:file-video'],
    [{type: 'file', contentType: 'application/octet-stream'}, 'fas:file'],
    [{type: 'file', contentType: null}, 'fas:file'],
  ];

  it.each(testCases)(
    'returns %s for the corresponding material type',
    (material: CategoryMaterial, icon: string) => {
      expect(getMaterialIcon(material)).toBe(icon);
    }
  );
});
