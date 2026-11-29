import type { CrashRule } from '../crashRules.ts';
import { graphicsRules } from './graphics.ts';
import { knownRules } from './known.ts';
import { memoryRules } from './memory.ts';
import { pluginRules } from './plugins.ts';
import { skseRules } from './skse.ts';

/** Every crash rule, the one list readCrashLog runs; crashRules.test.ts holds their ids unique. */
export const CRASH_RULES: readonly CrashRule[] = [
    ...pluginRules,
    ...memoryRules,
    ...graphicsRules,
    ...skseRules,
    ...knownRules
];
