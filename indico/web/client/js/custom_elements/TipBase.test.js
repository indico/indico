// This file is part of Indico.
// Copyright (C) 2002 - 2026 CERN
//
// Indico is free software; you can redistribute it and/or
// modify it under the terms of the MIT License; see the
// LICENSE file for more details.

import {TipBase} from './TipBase';

class TestTip extends TipBase {
  updatePosition = jest.fn();

  show() {
    this.shown = true;
  }

  hide() {
    this.shown = false;
  }
}

customElements.define('test-tip', TestTip);

test('stops observing content when disconnected and resumes once on reconnect', async () => {
  const tooltip = document.createElement('test-tip');
  const content = document.createElement('span');
  content.dataset.tipContent = '';
  tooltip.append(content);
  document.body.append(tooltip);

  try {
    content.textContent = 'First update';
    await Promise.resolve();
    expect(tooltip.updatePosition).toHaveBeenCalledTimes(1);

    tooltip.remove();
    content.textContent = 'Detached update';
    await Promise.resolve();
    expect(tooltip.updatePosition).toHaveBeenCalledTimes(1);

    document.body.append(tooltip);
    content.textContent = 'Reconnected update';
    await Promise.resolve();
    expect(tooltip.updatePosition).toHaveBeenCalledTimes(2);
  } finally {
    tooltip.remove();
  }
});
