from list import *
lst=[]
for k,times in {'G06':[855,855.9,856.33,857.09,857.72,858.1,859.21,860.27,861.62], 'P01':[975.5,975.86,976.3,976.7,977,977.55,977.98,978.3,978.67], 'G07':[918.05,919.88,921.64,923.1,924.8,926.55,928.12], 'P03':[393.2,394.2,395.95,396.89,398.99,400.5,401,402,402.6]}.items():
 r=read(w/(k+'.json'))
 r.update(focus=int(times[0])-5,times=times,override=True,keep=True,key=k+'a')
 lst.append(r)
new('sharper.json',lst)
