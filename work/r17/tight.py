from pathlib import Path
w=Path(__file__).parent
def write(f,s):(w/f).write_text(s,encoding='utf-8-sig')
def read(f):return (w/f).read_text(encoding='utf-8-sig')
s=read('more.py')
if '# final edit' not in s:
 s=s.replace("save('喜剧文案.json',entries)",r"""# final edit
entries[4]['remix']['setup']='AI 帮我省下来的时间，\n跟小时候的压岁钱一模一样。'
entries[11]['remix']['setup']='我跟 AI 一起改代码，\n像两个人钻进被套里找被角。\n它在那头兴奋地喊，\n抓到了！抓到了！'
entries[32]['remix']['punch']='我贴着玻璃听了一会儿。\n它在里面小声练习「滚」。'
entries[19]['remix']['setup']='开会有点像包饺子。\n馅多了，得和点面。\n面多了，又得剁点馅。'
entries[19]['remix']['punch']='公司成立八年了。\n上面那场会，还没散。'
entries[7]['setup']='甲骨文那笔自由现金流，\n取个整，\n差了 4.18 亿美元。'
entries[23]['punch']='那二十秒，我们仨\n都在等我本人说句话。'
entries[42]['punch']='「您去年结婚了。\n这会影响阿姨今年的\n分红政策吗？」'
entries[6]['remix']['punch']='里面是另外 38 篇\n必读论文。'
entries[0]['punch']='他把报告翻回第一页，\n勾了个\n「实验条件已具备」。'
entries[0]['remix']['punch']='我分到的那份，\n是周四凌晨三点二十。\n到三点四十。'
entries[15]['setup']='AI 帮我两天写完了原型。\n第三天，整个研发部\n开了一天会。'
entries[23]['remix']['setup']='让 AI 帮我跟女朋友吵架，\n像小时候找我哥来撑腰。\n我躲在后面听着听着，'
entries[5]['setup']='AI 跟标准答案不一样。\n研究人员重算了一遍，\n改了标准答案。\n我上小学时\n也申请过这个流程。'
entries[13]['punch']='她只问了一个技术问题。\n「训练集哪儿来的？」'
entries[29]['remix']['setup']='拿历史数据炒股，\n跟看完《甄嬛传》再进宫一样。\n哪碗药不能喝，\n我比太医都清楚。'
entries[9]['remix']['punch']='它就等我拎着两袋菜，\n又特别想上厕所那一天。'
entries[8]['setup']='我把自己的招聘信息打了码，\n问闺蜜这工作能不能去。\n她急了。'
entries[8]['punch']='「你现在那破班\n都上成这样了，\n怎么还往下找啊？」'
entries[14]['punch']='导师问设备多少钱。\n「两块。草莓味的。」'
entries[17]['punch']='我从去年吃完自助餐，\n还没来得及脱羽绒服\n那天算起。'
entries[24]['punch']='我家跑步机折起来\n也能塞床底。\n你钻进去跑个五公里试试。'
entries[44]['setup']='相亲，我俩都偷偷用 AI 回微信。\n聊了半个月，难舍难分。\n一见面，十分钟就散了。\n回家，AI 忸怩了半天。'
entries[45]['setup']='哥们儿让 AI 写婚礼誓词。\n怕忘词，背了整整一晚。\n婚礼上，他握着新娘的手，\n哽咽着说，'
entries[41]['setup']='量化机器人问我，\n最多能承受亏多少？\n我说，百分之十。\n它犹豫了半天。'
entries[32]['punch']='「咱俩什么时候\n还能去一趟昨天那个地方？」'
entries[33]['punch']='「您刚才把工资\n都说完了。\n我还坐在这儿。」'
entries[37]['punch']='「你看，博士课题\n这不就有了？」'
entries[36]['setup']='我妈拍着桌子骂，\n「谁啊，一篇论文\n压手里三个月，\n不给人家审！」'
entries[40]['punch']='组合已更名为\n「给闺女的成人礼」。'
entries[47]['punch']='我把九宫格转给他看。\n「你说，自行车后轮\n压线那格，勾不勾？」'
entries[26]['punch']='恭喜。\n他一个人，成了我们平台\n两位年费会员。'
entries[43]['punch']='「我语音五十六秒。\n你十二秒就听完了，\n还回答了最后一个问题？」'
entries[30]['setup']='我让 AI 替我听周会，\n只记跟我有关的。\n散会后收到两条记录。\n10:06　王总问，小陈没来？'
entries[27]['punch']='师傅，我就打个车。\n您给我背比亚迪年报干吗？'
for t in entries:
 r=t.get('remix')
 if not r:continue
 def speak(x):
  return re.sub(r'(?<![，！？。])\n','',x).replace('\n','')
 r['voice']=[speak(r['setup']),speak(r['punch'])]
 srt,r['sec'],r['beats']=subtitle(r)
 (p/'估时字幕'/(t['no']+'-改写.srt')).write_text(srt,encoding='utf-8-sig')
 (p/'自录口播'/(t['no']+'-改写.txt')).write_text('\n\n'.join(r['voice'])+'\n',encoding='utf-8-sig')
save('喜剧文案.json',entries)""")
 write('more.py',s)
s=read('comedy.html')
s=s.replace('if(j<n&&(/[，','if(j<n&&(/\\d[.:]\\d/.test(a.slice(j-1,j+2).join(""))||/\\d[.:]\\d/.test(a.slice(j-2,j+1).join(""))||/[，')
s=s.replace('w*w*.073','w*w*.19').replace("if(j===n&&m<w*.26",r"""if(j<n&&/两个|个人|翻回|毛病|周会|研究|项目|教授|正常|那个|草皮|但是|原型|今年|老吴|笔记|五环|三百|压线|三千|识别|门禁|上班|精装|厘米|额度|学者|试试|我们|本来|现在|时候|代码|出来|这里|电脑|工资|一头|今天|那个|老师|第[一二三]/.test(a[j-1]+a[j]))loss+=w*w*.6
   if(j===n&&m<w*.26""")
write('comedy.html',s)
s=read('app.js')
s=s.replace('改写版 · 一口气读完','改写版 ').replace("${variant?'':'约 '+Math.round(v.sec)+' 秒'}","约 ${Math.round(shown().sec)} 秒")
s=s.replace('<p class="hint">照上面的短帖念，在最后一句前停一拍。换回情景版可取长口播和对应字幕。</p>',"""`<p class="hint">照上面的短帖念，在最后一句前停一拍。</p><div class="row" style="margin-top:14px"><a class="btn" download href="自录口播/${v.no}-改写.txt">短版 TXT ↓</a><a class="btn" download href="估时字幕/${v.no}-改写.srt">短版估时字幕 SRT ↓</a></div>`""").replace("${variant?'`<p","${variant?`<p").replace("</div>`':`<div class=\"beats\">","</div>`:`<div class=\"beats\">")
write('app.js',s)
s=read('end.js').replace("s.hidden=!s.hidden;b.textContent","s.hidden=!s.hidden;$('.turn').hidden=s.hidden;b.textContent").replace('window.onhashchange=route;route()',"""window.onhashchange=route;route()
window.addEventListener('resize',()=>{if(tab!==8)list(true)})""")
write('end.js',s)
