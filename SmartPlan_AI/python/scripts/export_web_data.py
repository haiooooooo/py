"""Export the trained model and catalog to the offline browser application."""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]

def main():
    with (ROOT / 'data/courses.csv').open(encoding='utf-8', newline='') as f:
        courses = list(csv.DictReader(f))
    for c in courses:
        c['prerequisites'] = [p for p in c['prerequisites'].split('|') if p]
        for key in ('credits', 'difficulty', 'weekly_sessions'):
            c[key] = int(c[key])
    data = {'courses': courses}
    for key, name in [('model', 'browser_model.json'), ('evaluation', 'evaluation.json')]:
        data[key] = json.loads((ROOT / 'artifacts' / name).read_text(encoding='utf-8'))
    target = ROOT.parent / 'web/data.js'
    target.write_text('globalThis.SMARTPLAN_DATA = ' + json.dumps(data, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')
    print(target.name)

if __name__ == '__main__':
    main()
