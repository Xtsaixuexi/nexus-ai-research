import sys
from pathlib import Path
sys.path.insert(0,'work/v7/radar')
import refresh as r,valueboard as v,paper_lab as pl
d=r.prior(r.OUT)
r.OUT.write_text(r.render(d),encoding='utf8')
v.write(d)

