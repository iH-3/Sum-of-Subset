#!/usr/bin/env python3
"""Complete finite replay for the companion size-81 exclusion proof.

Release template: installed as verification/upper80/check.py only after
all proof roots and the written analytic adoption audit are complete.
The written proof supplies actual-set applicability; this is not a
formal proof-assistant certificate. Python 3.10+, standard library only.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = ROOT / 'data/upper80_sources.json'
TASKS = [
    ('research', 'verify_research.py', 'verification.json', 'PASS_NEW_LEMMAS_ONLY_NOT_UPPER80'),
    ('structure', 'verify_structure80.py', 'structure80_verification.json', 'PASS_RECORDED_STRUCTURAL_ARITHMETIC_NOT_GLOBAL_PROOF'),
    ('parameterization', 'verify_parameterization.py', 'parameterization_verification.json', 'PASS_EXACT_PARAMETERIZATION'),
    ('exceptions', 'verify_exceptions.py', 'exceptions_verification.json', 'PASS_CONDITIONAL_EXCEPTION_MODELS_NOT_UPPER80'),
    ('coverage', 'verify_model_coverage.py', 'model_coverage_verification.json', 'PASS_ALL_CONDITIONAL_MODELS_NOT_GLOBAL_THEOREM'),
    ('geometry', 'check_geometry_samples.py', 'geometry_samples.json', 'PASS_CONCRETE_GEOMETRY_REGRESSIONS_ONLY'),
    ('tail_thresholds', 'check_tail_thresholds.py', None, 'PASS_TAIL_THRESHOLD_REGRESSION_NOT_GLOBAL_PROOF'),
    ('leading_density', 'check_leading_density.py', None, 'PASS_LEADING_DENSITY_REGRESSION_NOT_GLOBAL_PROOF'),
    ('fixed_overlap', 'check_fixed_overlap.py', None, 'PASS_FIXED_OVERLAP_GEOMETRY_NOT_GLOBAL_PROOF'),
    ('inverse_clipping', 'check_inverse_clips.py', 'inverse_clip_samples.json', 'PASS_CONCRETE_INVERSE_CLIPPING_ONLY'),
    ('tail_overlap', 'check_tail_overlap.py', 'tail_overlap_samples.json', 'PASS_CONCRETE_TAIL_CORE_OVERLAPS_ONLY'),
    ('controls', 'verify_negative_controls.py', 'negative_controls_verification.json', 'PASS_NEGATIVE_CONTROLS'),
]
REQUIRED = {'baseline81', *(task[0] for task in TASKS)}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
    return hashlib.sha256(raw).hexdigest()


def validate():
    manifest = json.loads(MANIFEST.read_text())
    need(manifest['schema'] == 'upper80-sources-v1', 'source manifest schema')
    need(set(manifest['required_checks']) == REQUIRED, 'complete check inventory')
    pinned = {}
    for item in manifest['files']:
        name = item['path']; path = Path(name)
        need(not path.is_absolute() and '..' not in path.parts and name not in pinned, 'safe unique source path')
        need(sha(ROOT / path) == item['sha256'], 'source mismatch: ' + name)
        pinned[name] = item['sha256']
    previous_path = ROOT / 'data/upper81_sources.json'
    need(pinned.get('data/upper81_sources.json') == sha(previous_path), 'pinned baseline manifest')
    previous = json.loads(previous_path.read_text())
    need(all(pinned.get(x['path']) == x['sha256'] for x in previous['files']), 'transitive baseline sources')
    for name in ['check.py', 'model.py', 'packet_io.py', 'uniform_system.py', 'verify_advanced.py',
                 'verify_bulk.py', 'verify_easy_certificates.py', 'verify_owner_inventory.py',
                 'exact_geometry.py', 'STRUCTURAL_PROOF.md', 'README.md',
                 *(task[1] for task in TASKS)]:
        need('verification/upper80/' + name in pinned, 'unpinned checker component: ' + name)
    for name in ['all_base_exact.json', 'bulk_exact.json', 'advanced_complete.json',
                 'advanced_alpha_source.json', 'exceptions_exact.json']:
        need('verification/upper80/' + name + '.gz' in pinned, 'unpinned proof packet: ' + name)
    for name in ['upper80_complete_20261101.tex', 'upper80_complete_20261101.pdf']:
        need('reports/' + name in pinned, 'unpinned written proof: ' + name)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--new-only', action='store_true', help='Skip the inherited upper bound; explicitly reports partial verification.')
    args = parser.parse_args()
    need(sys.version_info >= (3, 10), 'Python 3.10+ required')
    started = time.perf_counter(); manifest = validate(); manifest_sha = sha(MANIFEST)
    output = args.output.resolve(); output.parent.mkdir(parents=True, exist_ok=True)
    detail = output.parent / (output.stem + '_details'); detail.mkdir(exist_ok=True)
    flags = ['-I', '-S', '-B', *(['-O'] if sys.flags.optimize else [])]
    results = {}; timings = []

    def run(name, script, extra=()):
        begin = time.perf_counter(); log = detail / (name + '.log')
        print('RUN', name, flush=True)
        with log.open('w') as stream:
            process = subprocess.run([sys.executable, *flags, str(script), *extra], cwd=ROOT,
                                     stdout=stream, stderr=subprocess.STDOUT)
        need(process.returncode == 0, 'failed ' + name + '; see ' + str(log))
        timings.append(dict(name=name, seconds=round(time.perf_counter() - begin, 3)))
        return log

    if not args.new_only:
        destination = detail / 'baseline81.json'
        run('baseline81', ROOT / 'verification/upper81/check.py', ['--output', str(destination)])
        baseline = json.loads(destination.read_text())
        need(baseline['status'] == 'PASS_COMPLETE_FINITE_REPLAY', 'complete baseline replay')
        results['baseline81'] = baseline
        print('PASS baseline81', flush=True)
    for name, script, receipt, status in TASKS:
        log = run(name, HERE / script, ['--require-complete'] if name == 'coverage' else [])
        result = json.loads((HERE / receipt).read_text() if receipt else log.read_text())
        need(result['status'] == status, 'unexpected checker result: ' + name)
        if name == 'coverage':
            need(result['closed'] == result['catalogue'] == 4654 and not result['remaining'], 'complete main catalogue')
        if name == 'exceptions':
            need(result['closed'] == 88 and result['open'] == 0, 'complete exceptional catalogue')
        (detail / (name + '.json')).write_text(json.dumps(result, indent=2) + '\n')
        results[name] = result
        print('PASS', name, flush=True)
    expected = REQUIRED - ({'baseline81'} if args.new_only else set())
    need(set(results) == expected, 'all required checks executed')
    validate(); need(sha(MANIFEST) == manifest_sha, 'sources unchanged during replay')
    finite = {name: results[name] for name in sorted(REQUIRED - {'baseline81'})}
    result = dict(schema='upper80-replay-v1',
                  status='PASS_NEW_FINITE_CHECKS_ONLY' if args.new_only else 'PASS_COMPLETE_FINITE_REPLAY',
                  written_upper_bound=None if args.new_only else 80,
                  formal_proof_assistant_verified=False,
                  finite_digest=digest(finite),
                  baseline_finite_digest=None if args.new_only else results['baseline81']['finite_digest'],
                  source_manifest_sha256=manifest_sha, source_files=len(manifest['files']),
                  optimization=sys.flags.optimize, timestamp_utc=datetime.now(timezone.utc).isoformat(),
                  seconds=round(time.perf_counter() - started, 3),
                  coverage=results['coverage'], controls=results['controls'], tasks=timings)
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(result['status'], result['finite_digest'], flush=True)


if __name__ == '__main__':
    main()
