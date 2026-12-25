from studio import *
def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def subtitles(rows,offset):
    out=[]
    for a,b,s in rows:
        if b<=a or not s: continue
        lines=textwrap.wrap(s,42)
        chunks=['\n'.join(lines[i:i+2]) for i in range(0,len(lines),2)]
        for k,chunk in enumerate(chunks):
            x=a+offset+(b-a)*k/len(chunks)
            y=a+offset+(b-a)*(k+1)/len(chunks)
            out.append(f'{len(out)+1}\n{stamp(x)} --> {stamp(y)}\n{chunk}\n\n')
    return ''.join(out)
def render(d,progress=None):
    from shorts import render_short
    from editorial import plan
    j=read(d/'timeline.json')
    if not j.get('shots'):
        plan(j, duration(d/'clean.wav')<=90)
        save(d/'timeline.json',j)
    (d/'dirty').touch()
    (d/'review.json').unlink(missing_ok=True)
    return render_short(d,j,progress)
if __name__=='__main__':render(Path('jobs/sample'))
