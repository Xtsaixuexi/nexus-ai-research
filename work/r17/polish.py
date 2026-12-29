from pathlib import Path
w=Path(__file__).parent
f=w/'comedy.html';t=f.read_text(encoding='utf-8-sig')
t=t.replace('/两个|个人|','/两人|一般|手指|老板|声「|周岁|两袋|口袋|那个|最后|一个|我的|儿子|前任|练习|今年|明年|去年|信息|客户|那声|家里|摁住|桌子|代聊|问我|三年|时候|这周|再说|两个|个人|')
t=t.replace('function rows(t,size,wt){font(size,wt);return t?',r"""const manual={
'像两个人钻进被套里找被角。':'像两个人钻进被套里\n找被角。',
'我把自己的招聘信息打了码，':'我把自己的招聘信息\n打了码，',
'它在里面小声练习「滚」。':'它在里面小声练习\n「滚」。',
'跟小时候的压岁钱一模一样。':'跟小时候的压岁钱\n一模一样。',
'花了三年，把几万份资料做成了能用人话搜的知识库。':'花了三年，把几万份资料\n做成了能用人话搜的知识库。',
'第一次搜「毕业论文」，排第一的是我三年前的备忘录。':'第一次搜「毕业论文」，\n排第一的是我\n三年前的备忘录。',
'我读博第一年，导师儿子拿着高考志愿表问我，哪个专业好找工作。':'我读博第一年，导师儿子\n拿着高考志愿表问我，\n哪个专业好找工作。',
'我妈低头翻了翻家里的账本。':'我妈低头翻了翻\n家里的账本。',
'这种零头你们一般怎么处理？':'这种零头，|你们一般怎么处理？'.replace('，|','\n'),
'回来预测他们家明年要办周岁宴。':'回来预测他们家\n明年要办周岁宴。',
'前两小时放在「我的待办」。':'前两小时放在\n「我的待办」。',
'我跟点外卖的 AI 说了半年，别放香菜。':'我跟点外卖的 AI 说了半年，\n别放香菜。',
'「现在知道我为啥不生二胎了吧？」':'「现在知道我为啥\n不生二胎了吧？」',
'还回答了最后一个问题？」':'还回答了\n最后一个问题？」',
'我和相亲对象都让 AI 代聊，感觉像两家大人给孩子订了娃娃亲。':'我和相亲对象都让 AI 代聊，\n感觉像两家大人\n给孩子订了娃娃亲。',
'别人拍「我跟老板拍桌子了」，我连看三遍。':'别人拍「我跟老板拍桌子了」，\n我连看三遍。',
'合伙人问，代码是 AI 写的，测试是 AI 跑的，文档也是 AI 出的。':'合伙人问，代码是 AI 写的，\n测试是 AI 跑的，\n文档也是 AI 出的。'
}
function rows(t,size,wt){font(size,wt);t=t.split('\n').map(x=>manual[x]||x).join('\n');return t?""")
t=t.replace('for(;f>35;f--){','for(;f>35;f--){').replace('if(h<=901)break','if(h<=901 && (!page || page!==2 || f<=71 || b.length<=r.punch.split("\\n").length))break')
f.write_text(t,encoding='utf8')
f=w/'merge.py';t=f.read_text(encoding='utf-8-sig')
t=t.replace("if 'const JOKES='not in t:", """if 'const JOKES='in t:
 j={v['no']:[v['setup'],v['punch']]for v in entries[:30]}
 t=t[:t.index('const JOKES=')]+'const JOKES='+enc(j)+'\\n'+t[t.index('const sections='):]
 f.write_text(t,encoding='utf8')
if 'const JOKES='not in t:""")
f.write_text(t,encoding='utf8')
