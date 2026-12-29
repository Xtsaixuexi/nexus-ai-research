from prepare import *
from update import update
p=w/'render.cjs'
s=loadstr(p).replace('#P02 article:first-child img{width:138%;height:138%;left:-38%;top:-7%}', '#P02 article:first-child img{width:100%;height:100%;left:0;top:0}')
put(p,s)
new('choices.json',{'G07':'012456','P02':'013469','W03':'01356','W04':'2345','W06':'0246','W02':'1356','X01':'0246'})
update()
import pair
