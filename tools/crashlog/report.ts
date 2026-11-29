// One Crash Logger SSE log to a ranked report: the crash, up to five diagnoses with their evidence, up to five suspect
// files, the records the log names. The parser and rules in vendor/ are Ciltress's skyrim-modding-tools-core
// (src/backend/skyrim/crash, GPL-3.0-only), themselves a port of Phostwood's Skyrim Crash Log Analyzer (GPL-3.0); this
// entry is ours and replaces their mod-manager attribution with the file names alone.
//   node --experimental-transform-types --no-warnings tools/crashlog/report.ts <crash-*.log>   -> JSON on stdout
import { readFileSync } from 'node:fs';
import { parseCrashLog } from './vendor/crashLog.ts';
import { CrashView, evidenceRank, type Confidence, type CrashRule, type Evidence, type Finding } from './vendor/crashRules.ts';
import { CRASH_RULES } from './vendor/rules/index.ts';
import { candidates } from './vendor/suspects.ts';

const ORDER: Record<Confidence, number> = { certain: 0, likely: 1, possible: 2 };
const PLACE: Record<string, string> = {
    firstLine: 'first line', callStack: 'call stack', stackScan: 'stack scan', relevantObjects: 'relevant objects',
    modelRequests: 'model requests', modelPaths: 'model paths', missingMasters: 'missing masters', gameState: 'game state'
};
const describe = (e: Evidence) => `${PLACE[e.place] ?? e.place}${e.place === 'firstLine' ? '' : ` ${e.index}`}: ${e.text.slice(0, 200)}`;

function rank(view: CrashView, rules: readonly CrashRule[]) {
    const found: (Finding & { rule: string; order: number })[] = [];
    rules.forEach((rule, order) => {
        let result;
        try { result = rule.diagnose(view); } catch { return; }
        for (const f of [result ?? []].flat()) found.push({ ...f, rule: rule.id, order });
    });
    return found.sort((a, b) => {
        const [ra, rb] = [evidenceRank(a), evidenceRank(b)];
        return ORDER[a.confidence] - ORDER[b.confidence] || ra[0] - rb[0] || ra[1] - rb[1] || a.order - b.order;
    });
}

const file = process.argv[2];
const log = parseCrashLog(readFileSync(file, 'utf8'));
const view = new CrashView(log);
const ranked = rank(view, CRASH_RULES);
const out = {
    file,
    game: log.gameVersion, crashLogger: log.loggerVersion, time: log.crashTime,
    crash: {
        exception: log.exception.name,
        at: log.exception.module ? `${log.exception.module}+${log.exception.offset}` : undefined,
        firstLine: log.firstLine,
        loadingModel: log.models.find(m => m.inProgress)?.path,
        gameState: log.sections.gameState?.map(l => l.trim())
    },
    diagnoses: ranked.filter(f => !f.setup).slice(0, 5).map(f => ({
        title: f.title, confidence: f.confidence, explain: f.explain, fix: f.fix, evidence: f.evidence.slice(0, 3).map(describe), rule: f.rule
    })),
    setup: ranked.filter(f => f.setup).slice(0, 3).map(f => ({ title: f.title, fix: f.fix, rule: f.rule })),
    suspects: candidates(log).slice(0, 8).map(c => ({ file: c.file, kind: c.kind, evidence: c.evidence.slice(0, 2).map(describe) })),
    records: log.records.slice(0, 8),
    plugins: log.plugins.length
};
process.stdout.write(JSON.stringify(out, null, 1) + '\n');
