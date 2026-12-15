// This file is part of Indico.
// Copyright (C) 2002 - 2026 CERN
//
// Indico is free software; you can redistribute it and/or
// modify it under the terms of the MIT License; see the
// LICENSE file for more details.

import $ from 'jquery';
import setupJQueryForm from 'jquery-form';
import tinymce from 'tinymce/tinymce';

import {getConfig} from '../tinymce';

jest.mock('tinymce/skins/content/default/content.css', () => '');
jest.mock('tinymce/skins/ui/oxide/content.css', () => '');

document.body.dataset.tinymceContentCss = '[]';

describe('getConfig', () => {
  it('appends extra style formats to the default ones', () => {
    const boxes = {title: 'Boxes', items: [{title: 'Box', block: 'div', wrapper: true}]};
    const {style_formats: defaultFormats} = getConfig(undefined);
    const {style_formats: formats} = getConfig(undefined, {extraStyleFormats: [boxes]});
    expect(formats).toEqual([...defaultFormats, boxes]);
  });
});

describe('legacy field', () => {
  beforeAll(() => {
    global.$ = $;
    setupJQueryForm(window, $);
  });

  it('emits a single change event when leaving the editor', async () => {
    const field = document.createElement('textarea');
    document.body.appendChild(field);
    const [editor] = await tinymce.init(getConfig(field));
    // let the save triggered by the initial content run before listening
    await new Promise(resolve => setTimeout(resolve, 300));
    const onFieldChange = jest.fn();
    field.addEventListener('change', onFieldChange);

    editor.getBody().innerHTML = '<p>new</p>';
    editor.dispatch('input');
    editor.dispatch('focusout');
    editor.dispatch('blur');
    await new Promise(resolve => setTimeout(resolve, 300));

    expect(onFieldChange).toHaveBeenCalledTimes(1);
    expect(field.value).toBe('<p>new</p>');
  });

  it('includes an edit made right before submitting an ajax form', async () => {
    const form = document.createElement('form');
    form.innerHTML = '<textarea name="text"></textarea><button type="submit">Save</button>';
    document.body.appendChild(form);
    const beforeSubmit = jest.fn(() => false);
    // the form is ajaxified before the editor is created, so its submit handler runs first
    $(form).ajaxForm({beforeSubmit});
    const [editor] = await tinymce.init(getConfig(form.elements.text));

    editor.getBody().innerHTML = '<p>new</p>';
    editor.dispatch('input');
    form.querySelector('[type=submit]').click();

    const [data] = beforeSubmit.mock.calls[0];
    expect(data).toContainEqual(expect.objectContaining({name: 'text', value: '<p>new</p>'}));
  });
});
