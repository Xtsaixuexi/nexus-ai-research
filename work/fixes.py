from pathlib import Path
p=Path('work/refresh.py')
s=p.read_text(encoding='utf-8-sig').replace('from urllib import request,parse','from urllib import request,parse,error').replace('def fetch(url):','''def fetch(url):
    try:return fetch_one(url)
    except error.HTTPError:raise
    except (error.URLError, TimeoutError,ConnectionError):
        time.sleep(.7)
        return fetch_one(url)
def fetch_one(url):''')
s=s.replace('if not safeurl(x.get(\'url\',\'\')) or not x.get(\'title\'):return', '''if not safeurl(x.get('url','')) or not x.get('title'):return''')
p.write_text(s,encoding='utf-8')
p=Path('work/start.cmd')
s=p.read_text(encoding='ascii').replace('where python','set "launch=--open"\nif /I "%~1"=="--check" set "launch="\nwhere python').replace('refresh.py --open','refresh.py %launch%').replace('if errorlevel 1 pause\npopd\nendlocal','set "res=%ERRORLEVEL%"\nif not "%res%"=="0" if defined launch pause\npopd\nendlocal & exit /b %res%')
p.write_text(s,encoding='ascii')
