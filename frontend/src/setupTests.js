import '@testing-library/jest-dom';
import { cleanup } from '@testing-library/react';
import { afterEach } from 'vitest';

// Automatically clean up DOM nodes after each test case
afterEach(() => {
  cleanup();
});
