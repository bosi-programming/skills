"""Run both assembly lines against identical sandbox scenarios and compare paired trials."""
import argparse
from pathlib import Path
from statistics import mean

from run_scenarios import DEFAULT_MODEL, DEFAULT_OUT, SKILLS, discover, load, run_one

NORMAL, LITE = 'assembly-line', 'assembly-line-lite'
DRIVERS = (NORMAL, LITE)
METRICS = ('tokens', 'cache_read', 'cache_write', 'seconds', 'cost')


def passed(row):
    delegated = any(tool in ('Agent', 'Task') for tool in row['tools'])
    return row['passed'] and not (row['skill'] == LITE and delegated)


def summarize(rows):
    groups = {}
    for row in rows:
        if row['arm'] != 'with' or row['skill'] not in DRIVERS:
            continue
        key = (row['model'], row['scenario'], row['trial'])
        group = groups.setdefault(key, {})
        if not row.get('error') and not row.get('touched_settings') and row.get('tokens') is not None:
            group[row['skill']] = row
    pairs = [group for group in groups.values() if len(group) == 2]
    successes = [p for p in pairs if all(passed(r) for r in p.values())]
    stats = {'pairs': len(pairs), 'dropped': len(groups) - len(pairs), 'both_passed': len(successes)}
    for skill in DRIVERS:
        stats[skill] = {'passed': sum(passed(p[skill]) for p in pairs)}
        for metric in METRICS:
            values = [p[skill][metric] for p in successes if all(r.get(metric) is not None for r in p.values())]
            stats[skill][metric] = mean(values) if values else None
    base = stats[NORMAL]['tokens']
    stats['savings'] = 100 * (1 - stats[LITE]['tokens'] / base) if base else None
    return stats


def report(name, rows):
    stats = summarize(rows)
    print(f"{name}: {stats['pairs']} pairs, {stats['dropped']} dropped, means over {stats['both_passed']} joint passes")
    for skill in DRIVERS:
        values = stats[skill]
        fields = ' '.join(f"{m}={values[m]:.3f}" if values[m] is not None else f'{m}=n/a' for m in METRICS)
        print(f"  {skill}: pass={values['passed']}/{stats['pairs']} {fields}")
    if stats['savings'] is not None:
        print(f"  Lite token savings: {stats['savings']:.1f}%")


def run_case(case, args):
    for trial in range(1, args.trials + 1):
        for driver in (DRIVERS if trial % 2 else reversed(DRIVERS)):
            item = {**case, 'skill': driver, 'skill_dir': SKILLS / 'factory' / driver}
            row, status = run_one(item, 'with', trial, args.model, args.out, args.timeout)
            verdict = row['error'] or ('pass' if passed(row) else 'fail')
            print(f"{driver} {row['scenario']} #{trial}: {verdict} ({status})", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default=DEFAULT_MODEL)
    parser.add_argument('--scenario')
    parser.add_argument('--trials', type=int, default=1)
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT.parent / 'compare-lines')
    parser.add_argument('--timeout', type=int, default=600)
    parser.add_argument('--report-only', action='store_true')
    args = parser.parse_args()
    cases = discover([LITE], args.scenario)
    if not cases or args.trials < 1:
        parser.error('select at least one scenario and trial')
    if not args.report_only:
        for case in cases:
            run_case(case, args)
    rows = load(args.out, args.model)
    if not args.report_only:
        rows = [r for r in rows if r['trial'] <= args.trials]
    for case in cases:
        name = case['data']['name']
        report(name, [r for r in rows if r['scenario'] == name])


if __name__ == '__main__':
    main()
