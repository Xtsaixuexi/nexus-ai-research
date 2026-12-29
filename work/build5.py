import sys
from pathlib import Path
sys.path.insert(0,'work/v5/radar')
import refresh as r,valueboard as v
d=r.prior(r.OUT)
r.OUT.write_text(r.render(d),encoding='utf8')
v.write(d)
print(v.FILE.stat().st_size)

