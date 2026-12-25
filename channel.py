from studio import Path,read,save
from datetime import datetime,timezone,timedelta
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import AuthorizedSession
from google_auth_oauthlib.flow import InstalledAppFlow

api='https://www.googleapis.com/youtube/v3/'
upload='https://www.googleapis.com/upload/youtube/v3/'
token=Path('private/token.json')
scopes=['https://www.googleapis.com/auth/'+x for x in ('youtube.force-ssl','yt-analytics.readonly')]
def session():
    return AuthorizedSession(Credentials.from_authorized_user_file(token,scopes))
def result(r):
    r.raise_for_status()
    return r.json()
def status(vid):
    return result(session().get(api+'videos',params=dict(part='status,statistics',id=vid),timeout=30))['items'][0]
def publish(d,j,when):
    state=d/'upload.json'
    s=session()
    if state.exists():
        vid=read(state)['id']
        if status(vid)['status']['privacyStatus']!='private':
            raise ValueError('Already published')
    else:
        meta=dict(snippet=dict(title=j['title'],description=j.get('description',j['title']),categoryId='27'),status=dict(privacyStatus='private'))
        r=s.post(upload+'videos',params=dict(part='snippet,status',uploadType='resumable'),json=meta,timeout=40)
        r.raise_for_status()
        with (d/'video.mp4').open('rb') as f:
            vid=result(s.put(r.headers['Location'],data=f,headers={'Content-Type':'video/mp4'},timeout=1800))['id']
        save(state,dict(id=vid))
    with (d/f"thumb{j['thumb']}.jpg").open('rb') as f:
        result(s.post(upload+'thumbnails/set',params=dict(videoId=vid,uploadType='media'),data=f,headers={'Content-Type':'image/jpeg'},timeout=60))
    st=dict(privacyStatus='public')
    if when:
        if datetime.fromisoformat(when)<=datetime.now(timezone.utc): raise ValueError('Schedule expired')
        st=dict(privacyStatus='private',publishAt=when)
    result(s.put(api+'videos',params=dict(part='status'),json=dict(id=vid,status=st),timeout=60))
    return vid

def report(vid):
    x=status(vid)
    a=x['statistics']
    msg=f"https://youtu.be/{vid}\n{x['status']['privacyStatus']} | "+' · '.join(f"{a.get(k,'—')} {k[:-5]}" for k in ['viewCount','likeCount','commentCount'])
    today=datetime.now(timezone.utc).date()
    r=session().get('https://youtubeanalytics.googleapis.com/v2/reports',params=dict(ids='channel==MINE',startDate=str(today-timedelta(days=28)),endDate=str(today),metrics='averageViewDuration,averageViewPercentage,subscribersGained',filters='video=='+vid),timeout=30)
    if r.ok and r.json().get('rows'):
        sec,pct,subs=r.json()['rows'][0]
        msg+=f'\nLast 28 days | avg {sec}s ({pct}%) | +{subs} subscribers'
    else: msg+='\nDetailed analytics unavailable.'
    return msg

if __name__=='__main__':
    flow=InstalledAppFlow.from_client_secrets_file('private/client.json',scopes)
    credentials=flow.run_local_server(port=0)
    token.write_text(credentials.to_json())
