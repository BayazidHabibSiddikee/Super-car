"""Fail when a generated FreeCAD report includes unresolved problems."""
import json
from pathlib import Path

failed = False
for variant in ('single', 'dual'):
    report = Path(__file__).with_name(f'fit_{variant}.json')
    data = json.loads(report.read_text())
    problems = {key: value for key, value in data.items()
                if key in ('invalid', 'failed', 'intersections') and value}
    steering = {angle: pairs for angle, pairs in data['steering'].items() if pairs}
    if steering:
        problems['steering'] = steering
    print(f'{variant}: {len(data["intersections"])} stationary overlaps, '
          f'{sum(map(len, steering.values()))} moving overlaps, '
          f'{len(data["failed"])} failed calculations')
    if problems:
        failed = True
        print(json.dumps(problems, indent=2))
raise SystemExit(1 if failed else 0)
