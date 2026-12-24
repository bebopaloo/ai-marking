// @vitest-environment jsdom
import { render, screen } from '@testing-library/react';
import { expect, it } from 'vitest';
import { App } from './App';
import { fixture } from './shared/fixture';
import { emptySession } from './shared/model';
import { StoreProvider } from './shared/store';

it('shows the teacher view first', () => {
  render(<StoreProvider results={fixture} initial={emptySession}><App homeworks={{ maths: fixture, science: fixture }} /></StoreProvider>);
  expect(screen.getByRole('link', { name: 'Teacher' }).getAttribute('aria-current')).toBe('true');
});
