from pathlib import Path
f=Path('work/v5/radar/refresh.py')
s=f.read_text(encoding='utf8').replace('except (error.URLError, TimeoutError,ConnectionError):','except (error.URLError, TimeoutError,ConnectionError,EOFError,gzip.BadGzipFile):').replace('        return data\n','''        if (parse.urlsplit(url).hostname=='rss.arxiv.org' or url.endswith('MLN2155636147')) and b'</rss>' not in data[-2048:]:
            raise EOFError('订阅数据不完整')
        return data
''')
f.write_text(s,encoding='utf8')
