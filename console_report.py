"""Readable output with escaped user-controlled text."""
import json


def mib(n):
    return f'{n / 1048576:,.2f} MiB'


def render(report):
    print('GLB DIET   /   RGBA8 + full mip chain')
    print('Per image entry:', mib(report['entry_bytes']))
    print('Unique content: ', mib(report['unique_bytes']))
    for row in report['images']:
        print(f"\n{mib(row['bytes']):>14}  {row['width']}x{row['height']}",
              json.dumps(row['name']), 'IDs', row['ids'])
        if len(row['ids']) > 1:
            print('  Identical bytes. Check color space and sampler before sharing.')
        for slot in sorted(set(row['slots'])):
            print('  ->', json.dumps(slot))
        if not row['slots']:
            print('  No material slot detected. Check extensions before removing.')
    for item in report['skipped']:
        print('SKIPPED', item['id'], item['reason'])
    if report['skipped']:
        print('PARTIAL: totals exclude skipped entries.')
    if 'plan' in report:
        p = report['plan']
        print('\nTarget', mib(p['target_bytes']), '| projected', mib(p['projected_bytes']))
        for edit in p['edits']:
            print('  IDs', edit['ids'], '->', f"{edit['width']}x{edit['height']}",
                  'save', mib(edit['saved']))
        if not p['reachable']:
            print('Target unreachable with current constraints.')
        print('Projection assumes shared identical content. Original file unchanged.')
