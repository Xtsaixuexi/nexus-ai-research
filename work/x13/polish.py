from pathlib import Path
p=Path('work/x13/x.js')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('im.height*.52','im.height*.63').replace('im.height*.37','im.height*.36')
s=s.replace('const thread=m===3','const thread=m===3')
s=s.replace("let h=xdraw(p,fs,false),fixed=!pref.native;","""let h=xdraw(p,fs,false),fixed=!pref.native;
 if(fixed&&h<1120&&!feed&&pref.size===0){while(h<1120&&fs<57)h=xdraw(p,++fs,false)}""")
s=s.replace("let y=fixed?Math.max(0,Math.round((1440-h)*(feed||pref.layout==='share'||!pref.nav?.5:.16))):0;","""let extra=fixed&&pref.nav&&pref.layout==='post'&&!feed&&pref.bar&&1440-h>211;
 let y=fixed?Math.max(0,Math.round((1440-h-(extra?174:0))*(feed||pref.layout==='share'||!pref.nav ? .5 : .23))):0;""")
s=s.replace('return {overflow:tall,h,fs}',"""if(extra){
   let yy=y+h+83,[bg,ink,gray,hair,edge,blue,wash]=xp[pref.shade];
   avatar(44,yy-51,102);label('发布你的回复',179,yy,43,gray,400,584);
   ctx.save();ctx.globalAlpha=.52;box(844,yy-45,192,90,45,ink);label('回复',940,yy,39,bg,700,173,'center');ctx.restore();
   line(0,yy+89,1080,hair,3)
 }
 return {overflow:tall,h,fs}""")
s=s.replace("let im=pic(p.custom||PHOTOS[p.ref]),h=Math.round(wide*9/16);","let im=pic(p.custom||PHOTOS[p.ref]),h=Math.round(wide*9/16);")
s=s.replace("if(!share&&pref.nav){if(draw){sym(6,margin+29,66,59,ink,2.25);label('帖子',margin+157,66,54,ink,700)}y+=136}","""if(!share&&pref.nav&&(pref.native||m!==6)){if(draw){sym(6,margin+29,66,59,ink,2.25);label('帖子',margin+157,66,54,ink,700)}y+=136}""")
s=s.replace("if(dm) type((handle?' · ':'')+dm", "if(dm) type((handle?' · ':'')+dm")
p.write_text(s,encoding='utf8')

