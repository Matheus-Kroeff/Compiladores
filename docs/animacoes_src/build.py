import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import terminais
OUT = os.path.join(os.path.dirname(__file__), '..', 'img')
os.makedirs(OUT, exist_ok=True)
mods = [terminais]
try:
    import explicacoes; mods.append(explicacoes)
except ImportError:
    pass
for m in mods:
    for name, fn in m.ALL.items():
        svg = fn()
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
            f.write(svg)
        print(name, len(svg)//1024, 'KB')
