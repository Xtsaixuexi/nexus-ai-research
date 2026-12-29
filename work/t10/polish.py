from pathlib import Path
w=Path(__file__).parent
p=w/'prepare.py'
s=p.read_text(encoding='utf-8-sig')
s=s.replace('我们想成为什么样的人？\',\'等到有一天，工作\',\'不再是为了糊口。','我们会选择成为什么样的人——\',\'当我们不再需要工作\',\'来维持生计的时候？').replace('有些问题，你真能解决，\',\'只要眼光放得够长远。', '有些问题，你的确能解决，\',\'只要你把眼光放长远。').replace('说不定你就会遇到\',\'一个了不起的发现。','说不定就能做出\',\'了不起的发现。')
s=s.replace('我们愿意舍弃的部分/how much of that','我们究竟愿意/how much of that').replace('究竟有多少？/are we willing to give up?','放弃其中的多少？/are we willing to give up?')
s=s.replace('  d=read(w/(k+',"""  if k=='W01':lines=newlines(lines,idx,['一个人没走过','我走的那条路，','并不意味着','他就成不了优秀的数学家。'])
  if k=='W03':lines=newlines(lines,idx,['我们的人生阅历，','承受痛苦的能力，','还有我们的决心，','这些和智力','是不同的概念。'])
  if k=='G07':lines=newlines(lines,idx,['也许最有诗意的用法，','就是借助人工智能，','去增进人的智慧，','也就是所谓的 HI，','去激发人的潜能，','让人更清楚自己为何努力。'])
  if k=='G03':lines=newlines(lines,idx,['只有让人人','都能用上人工智能，','我们才能确保','这份财富惠及','社会的每一个角落。'])
  if k=='E07':lines=newlines(lines,idx,['哪些难题、哪些领域，','忽然有了突破口？','你要为这样的世界','做好准备。'])
  d=read(w/(k+""")
p.write_text(s,encoding='utf8')
