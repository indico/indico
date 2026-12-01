// This file is part of Indico.
// Copyright (C) 2002 - 2026 CERN
//
// Indico is free software; you can redistribute it and/or
// modify it under the terms of the MIT License; see the
// LICENSE file for more details.

import React from 'react';

import {CategoryMaterial} from './types';

export type NativeProps<
  Tag extends keyof React.JSX.IntrinsicElements,
  Omitted extends string = never,
> = Omit<React.ComponentPropsWithoutRef<Tag>, Omitted>;

export function guardDisabledClick<E extends HTMLElement>(
  disabled?: boolean,
  onClick?: (event: React.MouseEvent<E>) => void,
  loading?: boolean
) {
  return (event: React.MouseEvent<E>) => {
    if (disabled || loading) {
      event.preventDefault();
      event.stopPropagation();
      return;
    }
    onClick?.(event);
  };
}

export const sharedClassName = (className?: string) => `indico-ui ${className || ''}`;

const MATERIAL_ICON_GROUPS = {
  calendar: ['text/calendar'],
  'file-word': [
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  ],
  'file-pdf': ['application/pdf'],
  'file-excel': [
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  ],
  'file-powerpoint': [
    'application/vnd.ms-powerpoint',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
  ],
  'file-zipper': [
    'application/x-7z-compressed',
    'application/x-ace-compressed',
    'application/x-bzip2',
    'application/x-rar-compressed',
    'application/x-tar',
    'application/zip',
  ],
  'file-code': [
    'application/json',
    'application/ld+json',
    'application/xml',
    'text/css',
    'text/html',
    'text/n3',
    'text/sgml',
    'text/xml',
  ],
  table: ['text/csv', 'text/tab-separated-values'],
  'file-audio': ['audio/mpeg'],
  'file-image': ['image/png'],
  'file-lines': ['text/plain'],
  'file-video': ['video/mp4'],
  file: ['application/octet-stream'],
} as const;

type MaterialIconName = keyof typeof MATERIAL_ICON_GROUPS | 'link';
export type MaterialIcon = `fas:${MaterialIconName}`;
export type MaterialContentType = {
  [Icon in keyof typeof MATERIAL_ICON_GROUPS]: (typeof MATERIAL_ICON_GROUPS)[Icon][number];
}[keyof typeof MATERIAL_ICON_GROUPS];

export function getMaterialIcon(
  material: Pick<CategoryMaterial, 'type' | 'contentType'>
): MaterialIcon {
  if (material.type === 'link') {
    return 'fas:link';
  }

  const mimeType = material.contentType?.toLowerCase() ?? '';
  const icon = Object.entries(MATERIAL_ICON_GROUPS).find(([, contentTypes]) =>
    contentTypes.some(contentType => contentType === mimeType)
  )?.[0];
  return `fas:${icon ?? 'file'}` as MaterialIcon;
}
