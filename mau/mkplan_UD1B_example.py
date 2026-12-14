"""mau/mkplan_UD1B_example.py — ghi `bo_vung` (vùng chữ bỏ khi so) vào figplan từ hộp chữ đã tách.
    python3 mau/mkplan_UD1B_example.py CFG OUT FIG001 FIG008 …      (CFG/figplan.yaml, OUT/_boxes/FIG.json)"""
import json, yaml, sys, pathlib
cfg, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])   # [12g] bỏ đường dẫn cứng /home/claude/work
p = cfg / 'figplan.yaml'; d = yaml.safe_load(p.read_text(encoding='utf-8'))
extra = {'FIG001': [[600, 110, 940, 395], [985, 126, 1358, 314], [255, 75, 500, 160]], 'FIG008': [[115, 25, 340, 275], [385, 80, 625, 125], [335, 248, 525, 292]], 'FIG017': [[55, 300, 190, 332]], 'FIG014': [[0, 0, 221, 235]], 'FIG016': [[42, 2, 365, 286], [42, 292, 250, 345]]}
for f in sys.argv[3:]:
    b = json.loads((out / '_boxes' / f'{f}.json').read_text(encoding='utf-8')) + extra.get(f, [])
    d[f]['bo_vung'] = b
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding='utf-8')
