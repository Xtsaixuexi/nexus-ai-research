from list import *
def retry(k):
 v=read(w/(k+'.json'))
 a=v.get('align')
 if a and a['cost']<=.3*a['total']:
  v.update(focus=int(a['begin'])-1,start=a['begin'],end=a['end'],override=True,keep=True)
 if k=='F07':v['en']='In today’s world, taking nine months to test and validate it would just be impossible. We’d always be behind.'
 if k=='F02':v.update(focus=1220)
 return v
new('redo.json',[retry(k) for k in sys.argv[1:]])
