from pathlib import Path
p=Path('work/check-ui.cjs')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("await c('.flag'); await p.reload()", """await c('button[onclick^="cross("]');assert((await p.locator('#pop .line').count())>1);await c('#pop button')
 await p.locator('select[aria-label="采集范围"]').selectOption('diff');assert.equal(await p.locator('.stream').count(),Math.min(12,await p.evaluate(()=>changes.length)))
 await n(0);await c('.flag'); await p.reload()""")
s=s.replace("console.log('done',width,errs);","console.log('done',width,errs);assert(!errs.length);")
p.write_text(s,encoding='utf-8')
