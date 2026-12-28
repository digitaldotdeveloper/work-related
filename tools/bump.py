"""Set the version everywhere it has to appear.   python tools/bump.py 0.6.2

EVERY js import carries ?v=, not just main.js. Without it a returning player got
the new main.js with a cached old office.js and audio.js for ten minutes: the
new build looked like it had not changed anything. Never edit these by hand.
"""
import glob, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
v = sys.argv[1]
assert re.fullmatch(r'\d+\.\d+\.\d+', v)


def edit(path, pattern, to):
    t = open(path, encoding='utf8', newline='').read()
    n, k = re.subn(pattern, to, t)
    if n != t:
        open(path, 'w', encoding='utf8', newline='').write(n)
    return k


assert edit('js/config.js', r"VERSION = '[\d.]+'", f"VERSION = '{v}'") == 1
assert edit('index.html', r'\?v=[\d.]+', f'?v={v}') == 2
print(sum(edit(f, r"(from '\./[\w-]+\.js)(\?v=[\d.]+)?'", rf"\g<1>?v={v}'")
          for f in glob.glob('js/*.js')), 'imports stamped', v)
