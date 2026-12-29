from list import *
r=read(w/'redo.json')
d=read(w/'future.json')[:2]
for a in d:a['focus']=a['start']-2
d+=[dict(key="X01",person="Jensen Huang",show="Stanford SIEPR Economic Summit",date="2024-03-07",url="https://www.youtube.com/watch?v=cEg8cOx7UZk",source="https://www.youtube.com/watch?v=cEg8cOx7UZk",focus=3050,start=3050,end=3060,en="Greatness is not intelligence. Greatness comes from character. And character isn’t formed out of smart people. It’s formed out of people who suffered."),dict(key="X02",person="Elon Musk",show="Lex Fridman Podcast #400",date="2023-11-09",url="https://www.youtube.com/watch?v=JN3KPFbWCy8",source="https://lexfridman.com/elon-musk-4-transcript/",start=2570,end=2582,focus=2570,en="I think we need to understand intelligence, understand consciousness. I mean there are some fundamental questions of what is thought, what is emotion?")]
new('extras.json',r+d)
