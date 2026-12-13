// This file is part of Indico.
// Copyright (C) 2002 - 2026 CERN
//
// Indico is free software; you can redistribute it and/or
// modify it under the terms of the MIT License; see the
// LICENSE file for more details.

import {findCurrentEntry, setupTimetableNowButton} from './timetable_now';

const entry = (id, start, end, children = '') =>
  `<li class="timetable-item" id="${id}" data-start-dt="${start}" data-end-dt="${end}">
    ${children ? `<ul>${children}</ul>` : ''}
  </li>`;

// Day 1: block (09:00-10:30) with two contributions and gaps, break, parallel blocks, then a gap
// Day 2: one contribution
const TIMETABLE = `
  <ul>
    ${entry(
      'block',
      '2026-12-02T09:00:00+00:00',
      '2026-12-02T10:30:00+00:00',
      entry('c1', '2026-12-02T09:00:00+00:00', '2026-12-02T09:40:00+00:00') +
        entry('c2', '2026-12-02T09:45:00+00:00', '2026-12-02T10:15:00+00:00')
    )}
    ${entry('coffee', '2026-12-02T10:30:00+00:00', '2026-12-02T11:00:00+00:00')}
    ${entry(
      'parallel-a',
      '2026-12-02T11:00:00+00:00',
      '2026-12-02T12:00:00+00:00',
      entry('a1', '2026-12-02T11:00:00+00:00', '2026-12-02T12:00:00+00:00')
    )}
    ${entry(
      'parallel-b',
      '2026-12-02T11:00:00+00:00',
      '2026-12-02T12:00:00+00:00',
      entry('b1', '2026-12-02T11:00:00+00:00', '2026-12-02T12:00:00+00:00')
    )}
    ${entry('afternoon', '2026-12-02T14:00:00+00:00', '2026-12-02T16:00:00+00:00')}
    ${entry('day2', '2026-12-03T09:00:00+00:00', '2026-12-03T10:00:00+00:00')}
  </ul>
`;

describe('findCurrentEntry', () => {
  beforeEach(() => {
    document.body.innerHTML = TIMETABLE;
  });

  const find = isoTime => {
    const result = findCurrentEntry(
      document.querySelectorAll('.timetable-item'),
      new Date(isoTime)
    );
    return result && result.id;
  };

  it.each([
    ['2026-12-02T08:59:00Z', null], // not started yet
    ['2026-12-02T09:00:00Z', 'c1'], // innermost running entry
    ['2026-12-02T09:42:00Z', 'c2'], // gap inside the block: next contribution
    ['2026-12-02T09:50:00Z', 'c2'],
    ['2026-12-02T10:20:00Z', 'c2'], // block continues after its last contribution
    ['2026-12-02T10:30:00Z', 'coffee'], // end time is exclusive
    ['2026-12-02T11:30:00Z', 'a1'], // first of the parallel sessions
    ['2026-12-02T12:30:00Z', 'afternoon'], // gap: next entry
    ['2026-12-02T20:00:00Z', 'day2'], // overnight: first entry of next day
    ['2026-12-03T09:30:00Z', 'day2'],
    ['2026-12-03T10:00:00Z', null], // over
  ])('at %s returns %s', (now, expected) => {
    expect(find(now)).toBe(expected);
  });

  it('ignores entries without valid dates', () => {
    document.body.innerHTML = '<li class="timetable-item" data-start-dt="x" data-end-dt="y"></li>';
    expect(findCurrentEntry(document.querySelectorAll('.timetable-item'))).toBeNull();
  });
});

describe('setupTimetableNowButton', () => {
  const BUTTON = `
    <ind-with-tooltip class="js-timetable-now hidden">
      <button type="button">Now</button>
      <span data-tip-content>Go to the current timetable entry</span>
    </ind-with-tooltip>
  `;

  beforeEach(() => {
    jest.useFakeTimers();
    Element.prototype.scrollIntoView = jest.fn();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it('stays hidden when nothing is going on', () => {
    jest.setSystemTime(new Date('2026-12-01T12:00:00Z'));
    document.body.innerHTML = BUTTON + TIMETABLE;
    setupTimetableNowButton();
    expect(document.querySelector('.js-timetable-now').classList).toContain('hidden');
  });

  it('shows up once the timetable starts and scrolls to the current entry', () => {
    jest.setSystemTime(new Date('2026-12-02T08:59:30Z'));
    document.body.innerHTML = BUTTON + TIMETABLE;
    setupTimetableNowButton();
    const wrapper = document.querySelector('.js-timetable-now');
    expect(wrapper.classList).toContain('hidden');

    jest.advanceTimersByTime(60 * 1000);
    expect(wrapper.classList).not.toContain('hidden');

    wrapper.querySelector('button').click();
    const target = document.getElementById('c1');
    expect(target.scrollIntoView).toHaveBeenCalledTimes(1);
    expect(target.classList).toContain('timetable-now-highlight');
  });
});
