from studio import Path,save
from getpass import getpass
import requests,re,subprocess,sys
Path('private').mkdir(exist_ok=True)
def setup():
    token=getpass('Paste your own BotFather token (hidden, blank to skip): ').strip()
    if token:
        if not re.fullmatch(r'\d+:[\w-]+',token): raise ValueError('Unexpected token format')
        api='https://api.telegram.org/bot'+token+'/'
        info=requests.get(api+'getMe',timeout=20).json()['result']
        print('Send a new message to @'+info['username']+' from your own private Telegram account.')
        input('Press Enter after sending it.')
        updates=requests.get(api+'getUpdates',timeout=30).json()['result']
        ids={m['from']['id']:m['from'].get('username','unnamed') for u in updates if (m:=u.get('message')) and m['chat']['type']=='private'}
        print('Recent private senders',ids)
        owner=int(input('Type YOUR numeric user ID from the list (skip unknown senders): '))
        if owner not in ids: raise ValueError('Unknown owner')
        save(Path('private/telegram.json'),dict(owner=owner,token=token))
    if Path('private/client.json').exists() and input('Sign in to YouTube now? y/N ').lower()=='y':
        subprocess.run([sys.executable,'channel.py'],check=True)
    print('Run Start YT.cmd to listen for messages.')
if __name__=='__main__':
    try: setup()
    except Exception as exc: print('Setup incomplete.',type(exc).__name__,'Check the token, network and sender ID.')
