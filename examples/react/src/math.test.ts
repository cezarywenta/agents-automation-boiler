import { describe, expect, it } from 'vitest';
import { add } from './math';
describe('add', () => { it('adds', () => expect(add(2,3)).toBe(5)); });
