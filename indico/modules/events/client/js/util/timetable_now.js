// This file is part of Indico.
// Copyright (C) 2002 - 2026 CERN
//
// Indico is free software; you can redistribute it and/or
// modify it under the terms of the MIT License; see the
// LICENSE file for more details.

const ENTRY_SELECTOR = '.timetable-item[data-start-dt][data-end-dt]';
const HIGHLIGHT_CLASS = 'timetable-now-highlight';
const UPDATE_INTERVAL = 60 * 1000; // ms

function getEntries(elements) {
  return Array.from(elements, el => ({
    el,
    start: new Date(el.dataset.startDt),
    end: new Date(el.dataset.endDt),
  })).filter(({start, end}) => !isNaN(start) && !isNaN(end));
}

// the first entry with the earliest start time, or `null` if there are no entries
function findFirst(entries) {
  return entries.length ? entries.reduce((a, b) => (b.start < a.start ? b : a)) : null;
}

// the last entry with the latest start time, or `null` if there are no entries
function findLast(entries) {
  return entries.length ? entries.reduce((a, b) => (b.start >= a.start ? b : a)) : null;
}

/**
 * Find the timetable entry that is taking place at the given time.
 *
 * If several entries are running (e.g. a session block and one of its
 * contributions), the innermost one is returned. With parallel sessions,
 * the first one on the page wins. If nothing is running (e.g. during a gap
 * in the timetable or overnight in a multi-day event), the next upcoming
 * entry is returned instead.
 *
 * Returns `null` if the timetable has not started yet or is already over.
 */
export function findCurrentEntry(elements, now = new Date()) {
  const entries = getEntries(elements);
  if (!entries.some(({start}) => start <= now)) {
    return null;
  }

  const running = entries.filter(({start, end}) => start <= now && now < end);
  if (running.length) {
    // elements are in document order, so nested entries always come after their parent
    const target = running.reduce((a, b) => (a.el.contains(b.el) ? b : a));
    const children = entries.filter(({el}) => el !== target.el && target.el.contains(el));
    if (!children.length) {
      return target.el;
    }
    // we are in a gap between the contributions of a session block: go to the next one,
    // or to the last one if the block continues after its last contribution
    const child = findFirst(children.filter(({start}) => start > now)) || findLast(children);
    return child.el;
  }

  const upcoming = findFirst(entries.filter(({start}) => start > now));
  return upcoming ? upcoming.el : null;
}

/**
 * Set up the "Now" button in the event header.
 *
 * The button is only visible while there is a current (or upcoming)
 * timetable entry on the page. Clicking it scrolls to that entry.
 */
export function setupTimetableNowButton(container = document) {
  const wrapper = container.querySelector('.js-timetable-now');
  if (!wrapper) {
    return;
  }

  const findTarget = () => findCurrentEntry(container.querySelectorAll(ENTRY_SELECTOR));
  const update = () => wrapper.classList.toggle('hidden', !findTarget());

  wrapper.querySelector('button').addEventListener('click', () => {
    const target = findTarget();
    if (!target) {
      update();
      return;
    }
    const reduceMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    target.scrollIntoView({behavior: reduceMotion ? 'auto' : 'smooth', block: 'start'});
    target.classList.remove(HIGHLIGHT_CLASS);
    // force a reflow so the highlight animation restarts when clicking again
    void target.offsetWidth; // eslint-disable-line no-void
    target.classList.add(HIGHLIGHT_CLASS);
    target.addEventListener('animationend', () => target.classList.remove(HIGHLIGHT_CLASS), {
      once: true,
    });
  });

  update();
  setInterval(update, UPDATE_INTERVAL);
}
