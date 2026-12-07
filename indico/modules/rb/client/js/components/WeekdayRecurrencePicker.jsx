// This file is part of Indico.
// Copyright (C) 2002 - 2026 CERN
//
// Indico is free software; you can redistribute it and/or
// modify it under the terms of the MIT License; see the
// LICENSE file for more details.

import PropTypes from 'prop-types';
import React from 'react';
import {Button} from 'semantic-ui-react';

import {FinalField, unsortedArraysEqual} from 'indico/react/forms';

import {getWeekdaysMapping} from '../util';

import './WeekdayRecurrencePicker.module.scss';

export function WeekdayRecurrencePicker({onChange, value, disabled, requireOneSelected}) {
  const handleDayClick = day => {
    const selected = value.includes(day);
    if (disabled || (requireOneSelected && selected && value.length === 1)) {
      return;
    }
    let newValue;
    if (selected) {
      newValue = value.filter(v => v !== day);
    } else {
      newValue = [...value, day];
    }
    newValue.sort();
    onChange(newValue);
  };

  const weekdays = getWeekdaysMapping();

  return (
    <div styleName="picker">
      <Button.Group styleName="days">
        {weekdays.map(weekday => (
          <button
            type="button"
            key={weekday.value}
            value={weekday.value}
            disabled={disabled}
            className={`ui compact button${value.includes(weekday.value) ? ' primary' : ''}`}
            aria-pressed={value.includes(weekday.value)}
            onClick={() => handleDayClick(weekday.value)}
          >
            {weekday.text}
          </button>
        ))}
      </Button.Group>
    </div>
  );
}

WeekdayRecurrencePicker.propTypes = {
  onChange: PropTypes.func.isRequired,
  value: PropTypes.arrayOf(PropTypes.string),
  disabled: PropTypes.bool,
  requireOneSelected: PropTypes.bool,
};

WeekdayRecurrencePicker.defaultProps = {
  value: [],
  disabled: false,
  requireOneSelected: false,
};

export default WeekdayRecurrencePicker;

export function FinalWeekdayRecurrencePicker({name, ...rest}) {
  return (
    <FinalField
      name={name}
      component={WeekdayRecurrencePicker}
      isEqual={unsortedArraysEqual}
      {...rest}
    />
  );
}

FinalWeekdayRecurrencePicker.propTypes = {
  name: PropTypes.string.isRequired,
};
