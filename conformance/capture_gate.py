"""Record an unchanged source gate exit; scans are evidence by owner decision."""
import json
import os
from pathlib import Path
import subprocess
import sys


def findings(document):
    rows = document.get('blockingRecords', document.get('findings', []))
    return [{ 'scanner': r['scanner'], 'id': r.get('id', r.get('vulnerability')),
              'package': r['package'], 'installed': r['installed'], 'reason': r['reason'] }
            for r in rows if r.get('decision', r.get('state')) in {'block', 'blocked'}]


def main():
    name, report, *command = sys.argv[1:]
    status = subprocess.run(command, check=False).returncode
    record = {'image': name, 'exit_code': status, 'outcome': 'pass' if status == 0 else 'fail',
              'requirement': 'R-PKG-004', 'blocking_findings': []}
    try:
        record['blocking_findings'] = findings(json.loads(Path(report).read_text()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        record.update(outcome='fail', error='gate evidence missing or malformed')
    target = Path(os.environ['RUNNER_TEMP']) / 'gate-evidence'
    target.mkdir(exist_ok=True)
    (target / (name + '.json')).write_text(json.dumps(record, indent=2) + '\n')
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
        summary.write(f"\n## {'R-PKG-004 not met' if record['outcome'] == 'fail' else 'R-PKG-004 met'}: {name}\n\nSource gate exit code: {status}. Scans are evidence; disposable conformance continues.\n")
    # Explicitly captured above, never continue-on-error or a changed source gate.
    return 0


if __name__ == '__main__':
    sys.exit(main())
