"""Inspect a GLB locally. No uploads, no file modifications."""
import argparse
import json
import math
import sys
from console_report import render
from inventory import inspect_glb
from planner import plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model')
    parser.add_argument('--budget', type=float, help='Target MiB for unique image data')
    parser.add_argument('--floor', type=int, default=256, help='Minimum new long edge')
    parser.add_argument('--protect', type=int, action='append', default=[], help='Lock an image ID (repeatable)')
    parser.add_argument('--json', action='store_true', help='Machine-readable output')
    args = parser.parse_args()
    if args.floor < 1 or (args.budget is not None and not 0 < args.budget <= 1e9):
        parser.error('Use a positive floor and a budget in (0, 1e9] MiB')
    try:
        report = inspect_glb(args.model)
        if args.budget is not None:
            known = {i for row in report['images'] for i in row['ids']}
            if set(args.protect) - known:
                parser.error('Protected ID missing or unreadable')
            report['plan'] = plan(report, math.floor(args.budget * 1048576),
                                  args.floor, args.protect)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            render(report)
        if report['skipped']:
            return 2
        return int(args.budget is not None and report['unique_bytes'] > report['plan']['target_bytes'])
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, OverflowError) as error:
        print('Cannot inspect:', ascii(str(error)), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
