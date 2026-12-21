/* global afterEach */
import '@testing-library/jest-dom/vitest';

// Testing Library cleans up the DOM automatically (globals: true).
afterEach(() => {
  localStorage.clear();
});
