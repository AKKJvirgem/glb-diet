"""Compare two exports and signal increases in unique texture cost."""
import argparse
import sys
from inventory import inspect_glb
from console_report import mib


def compare(before, after):
    delta = after['unique_bytes'] - before['unique_bytes']
    print('Unique:', mib(before['unique_bytes']), '->', mib(after['unique_bytes']))
    print('Change:', f'{delta:+d}', 'bytes')
    for label, first, second in [('Removed', before, after), ('Added', after, before)]:
        other = {r['sha256'] for r in second['images']}
        for row in first['images']:
            if row['sha256'] not in other:
                print(label, ascii(row['name']), row['ids'], mib(row['bytes']))
    if before['skipped'] or after['skipped']:
        print('Partial comparison: skipped images present.', file=sys.stderr)
        return 2
    return int(delta > 0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    args = parser.parse_args()
    try:
        sys.exit(compare(inspect_glb(args.before), inspect_glb(args.after)))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, OverflowError) as error:
        parser.error(ascii(str(error)))
