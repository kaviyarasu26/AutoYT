import unittest,tempfile
from unittest.mock import patch
import bot
from studio import Path,read,save
class Checks(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(dir='jobs')
        self.addCleanup(tmp.cleanup)
        self.d=Path(tmp.name)
        self.state={'job':self.d.name}
        self.j=dict(title='Test',thumb=1,intro=10,clips={},rows=[[0,90,'Line']])
        save(self.d/'timeline.json',self.j)
        for name in ['video.mp4','thumb1.jpg','clean.wav','source.audio']:
            (self.d/name).write_bytes(b'fixture')
        save(self.d/'review.json',dict(code='test',approved=False,digest=bot.fingerprint(self.d)))
    def run_cmd(self,text):
        with patch('bot.say'): bot.handle({'text':text},self.state)
    def test_open(self):
        sample=Path('jobs/sample/timeline.json')
        with patch.object(Path,'glob',return_value=[sample]),patch.object(Path,'exists',return_value=True):
            self.run_cmd('/open')
            self.assertEqual(self.state['job'],'sample')
        with patch.object(Path,'glob',return_value=[sample,Path('jobs/23/timeline.json')]),patch('bot.say') as say:
            bot.handle({'text':'/open'},self.state)
            self.assertIn('/open_23',say.call_args.args[0])
        with patch.object(Path,'exists',return_value=True),patch('bot.preview'):
            for msg,expected in [('/open_23','23'),('/sample','sample'),('/open   23','23'),('/open sample','sample')]:
                self.run_cmd(msg)
                self.assertEqual(self.state['job'],expected)
    def test_progress(self):
        with patch.object(bot,'owner',1,create=True),patch('bot.tg',return_value={'message_id':9}) as tg:
            bar=bot.Progress()
            bar(10,'Starting')
            bar(100,'Complete')
            self.assertEqual(tg.call_args.args[0],'editMessageText')
            self.assertEqual(tg.call_args.kwargs['message_id'],9)
            self.assertIn('100%',tg.call_args.kwargs['text'])
    def test_short(self):
        with patch('bot.preview') as preview:
            self.run_cmd('/short')
            preview.assert_called_once_with(Path('jobs/1'))
            self.assertEqual(self.state['job'],'1')
    def test_listener(self):
        import queue
        q=queue.Queue()
        msg=dict(chat={'id':7},text='/short',**{'from':{'id':7}})
        with patch.object(bot,'owner',7,create=True),patch('bot.say') as say:
            self.assertTrue(bot.receive(msg,q))
            say.assert_called_once_with('Work in progress...')
            self.assertEqual(q.get_nowait(),msg)
            self.assertTrue(bot.receive(dict(msg,chat={'id':9},text='/stop'),q))
            self.assertFalse(bot.receive(dict(msg,text='/stop'),q))
            self.assertTrue(q.empty())
    def test_pacing(self):
        j=dict(format='short',rows=[[0,.2,'Way too fast'],[1,9,'Hello']],shots=[[0,'walk','']])
        self.assertIn('7/10',bot.review_notes(j))
    def test_animation(self):
        from shorts import frame
        j=dict(rows=[],shots=[])
        for mode in ('hook','story','walk','meet','pay','buy','debits','shock','empty','cash','ledger','save','skip','debt','grow','years','future','compare','coin'):
            with self.subTest(mode=mode):
                j['shots']=[[0,mode,'Title']]
                im=frame(j,1.12,3)
                self.assertEqual(im.size,(1080,1920))
                self.assertEqual(im.crop((140,1599,864,1620)).tobytes(),frame(j,1.47,3).crop((140,1599,864,1620)).tobytes())
    def test_automatic_sound(self):
        from soundtrack import cues,effect_track,RATE
        j={'shots':[[0,'walk',''],[3,'pay',''],[5,'buy',''],[7,'shock',''],[9,'empty',''],[11,'save','']]}
        fx,events=effect_track(j,15*RATE)
        self.assertEqual(len(fx),15*RATE)
        self.assertTrue({'steps','credit','pay','shock','hollow','drop','swipe','ring'} <= {k for _,k in events})
        self.assertIn((5.92,'pay'),events)
        for t,name in events:
            self.assertGreater(abs(fx[round(t*RATE):round((t+.5)*RATE)]).max(),.01,name)
        self.assertFalse(cues([[0,'buy','']],.4))
    def test_samples(self):
        with patch('bot.preview') as preview:
            for cmd,name in (('/sampleShot','1'),('/sampleshot@KA_AutoYTBot','1'),('/sample','sample'),('/short','1')):
                self.run_cmd(cmd)
                self.assertEqual(self.state['job'],name)
                preview.assert_called_with(Path('jobs')/name)
    def test_narration_hook(self):
        from editorial import brief,plan
        data=dict(rows=[[0,4,'I earn ₹75,000 a month.'],[4,8,'Where did my income go?']],title='Example')
        for short in (True,False):
            plan(data,short)
            self.assertEqual(data['amount'],'₹75,000')
            self.assertEqual(data['format'],'short' if short else 'long')
            self.assertEqual(brief(data)[1][0],'Where did my income go?')
            self.assertTrue(data['shots'])
            self.assertNotIn('40,000',str(data))
    def test_no_question(self):
        from editorial import brief,plan
        data=dict(rows=[[0,4,'Build a reading habit.'],[4,6,'Read daily.']],title='Reading')
        plan(data,False)
        self.assertEqual(brief(data)[0],'')
        self.assertIn('habit',brief(data)[1][0])
        data['headline']='Five pages'
        self.assertEqual(brief(data)[1][0],'Five pages')
    def test_overlay_intro(self):
        j=dict(format='long',intro=3,rows=[[0,2,'Start'],[2,8,'Later']])
        bot.correction(j,'0:04 caption Corrected')
        self.assertEqual(j['rows'][1][2],'Corrected')
    def test_landscape(self):
        import cinema
        from editorial import plan
        data=dict(rows=[[0,4,'I earn ₹75,000 a month.'],[4,8,'Where did my income go?']],title='Example')
        plan(data,False)
        for t,_,_ in data['shots']:
            self.assertEqual(cinema.frame(data,t+.5,8).size,(1920,1080))
    def test_expired_review_link(self):
        with patch.object(Path,'glob',return_value=[]):
            with self.assertRaises(ValueError):self.run_cmd('/approve_1234abcd')
    def test_guard(self):
        with patch('channel.publish') as pub:
            with self.assertRaises(ValueError): self.run_cmd('/publish test')
            self.run_cmd('/approve test')
            (self.d/'video.mp4').write_bytes(b'changed')
            with self.assertRaises(ValueError): self.run_cmd('/publish test')
            pub.assert_not_called()
    def test_scheduled(self):
        with patch('channel.publish',return_value='id') as pub:
            self.run_cmd('/approve test')
            self.run_cmd('/schedule test 2099-01-01 19:30')
            self.assertEqual(pub.call_args.args[2],'2099-01-01T14:00:00+00:00')
            self.assertFalse((self.d/'review.json').exists())
    def test_edit(self):
        self.run_cmd('/approve test')
        with patch('bot.render'),patch('bot.preview'):
            self.run_cmd('1:25 caption Correct line')
        self.assertFalse((self.d/'review.json').exists())
        self.assertEqual(read(self.d/'timeline.json')['rows'][0][2],'Correct line')
    def test_clean(self):
        work=self.d/'work'
        work.mkdir()
        (work/'0001.jpg').touch()
        (work/'keep.jpg').touch()
        bot.cleanup(self.d)
        self.assertFalse((work/'0001.jpg').exists())
        for name in ['work/keep.jpg','source.audio','video.mp4','thumb1.jpg','timeline.json']:
            self.assertTrue((self.d/name).exists())
    def test_wait_for_public(self):
        save(self.d/'upload.json',dict(submitted=True,id='test'))
        with patch.object(Path,'glob',return_value=[self.d/'upload.json']),patch('channel.status',return_value={'status':{'privacyStatus':'private'}}),patch('bot.cleanup') as clean:
            bot.tick()
            clean.assert_not_called()
    def test_tanglish(self):
        bot.correction(self.j,'intro 3 seconds mattum podhum')
        self.assertEqual(self.j['intro'],3)
if __name__=='__main__': unittest.main()
