import copy
import os
import tempfile
import unittest
from pathlib import Path
from scripts import round_source as r

class RoundTests(unittest.TestCase):
    def setUp(self):
        self.cwd=os.getcwd()
        self.temp=tempfile.TemporaryDirectory()
        os.chdir(self.temp.name)
        for p in [r.SOURCE,r.OUT,r.INDEX.parent,r.ROOT/'audits',r.ROOT/'review-log']:
            p.mkdir(parents=True,exist_ok=True)
        self.rows=[]
        self.src={}
        for n in range(1,65):
            file=f'{n:02}-fixture.json'
            lines=[(n-1)>>i&1 for i in range(6)]
            row=dict(number=n,name=f'Fixture {n}',lines=lines,file=file)
            self.rows.append(row)
            obj=dict(number=n,name=row['name'],lines=lines,editorial={k:k for k in r.EDITABLE},lineReadings=[dict(position=i,title='title',interpretation='text') for i in range(1,7)],source={'sha256':'original'})
            obj['editorial']['artwork']='art.webp'
            if n in [1,2]:
                obj['specialReading']=dict(type='special',title='special',interpretation='text',distilledWisdom='wisdom')
            self.src[n]=obj
            r.write(r.SOURCE/file,obj)
        r.write(r.INDEX,self.rows)
        r.write(r.STATE,dict(version='source-revision-1.0',enabled=False,pauseAfter=1,hexagrams=[dict(number=n,status='pending',reworks=0) for n in range(1,65)]))
        self.rows,self.by_lines=r.index()
    def tearDown(self):
        os.chdir(self.cwd)
        self.temp.cleanup()
    def fixture(self,n):
        file=self.rows[n-1]['file']
        out=copy.deepcopy(self.src[n])
        out['editorial']['title']='revised'
        r.write(r.OUT/file,out)
        other=((n-1)^1)+1
        dest=((n-1)^3)+1
        scenarios=[dict(kind=k,main=m,changingPositions=p,emerging=e,observation='test') for k,m,p,e in [('static',n,[],None),('main',n,[1,2],dest),('changing-line',n,[1],other),('emerging',other,[1],n)]]
        audit=dict(number=n,sourceFile=file,witnesses=[dict(id=i,title=i,layer=l,url='https://example.com',accessed='2026-12-21') for i,l in [('a','jing'),('b','zhuan'),('c','commentary')]],anchors=[dict(id='e',witnessId='a',locator='test',gloss='test')],meaning={k:'test' for k in ['nature','movement','timeAndPosition','limits','uncertainty']},decisions=[dict(path=k,decision='keep' if k!='editorial.title' else 'revise',reason='test',anchorIds=['e']) for k in sorted(r.paths(out))],scenarios=scenarios,lineChecks=[dict(position=i,observation='test') for i in range(1,7)],reviews={'faithfulness':'test','editorial':'test'},acceptance='PASS_WORKER')
        r.write(r.ROOT/'audits'/f'{n:02}.json',audit)
        (r.ROOT/'review-log'/f'{n:02}.md').write_text('test\nPASS\n')
        return out,audit
    def test_pilot_pause_and_resume(self):
        self.assertEqual(r.run('signal'),'TOKA_SOURCE_WAIT paused')
        self.assertEqual(r.run('start'),'TOKA_SOURCE_NEXT hex=01')
        self.assertEqual(r.run('claim',1),'TOKA_SOURCE_WAIT hex=01')
        with self.assertRaises(ValueError): r.run('claim',1)
        self.fixture(1)
        self.assertEqual(r.run('finish',1),'TOKA_SOURCE_ROUND_DONE hex=01')
        self.assertEqual(r.run('signal'),'TOKA_SOURCE_WAIT paused')
        self.assertEqual(r.read(r.STATE)['hexagrams'][1]['status'],'pending')
        self.assertEqual(r.run('start'),'TOKA_SOURCE_NEXT hex=02')
    def test_rework_budget(self):
        r.run('start')
        for k in range(4):
            r.run('claim',1)
            (r.ROOT/'review-log'/'01.md').write_text(f'Failure evidence\nFAIL attempt={k}\n')
            expected=f'TOKA_SOURCE_REWORK hex=01 retry={k+1}' if k<3 else 'TOKA_SOURCE_BLOCKED hex=01'
            self.assertEqual(r.run('fail',1),expected)
            self.assertEqual(r.run('signal'),expected)
        with self.assertRaises(ValueError): r.run('claim',2)
    def test_immutability(self):
        out,a=self.fixture(1)
        out['lines'][0]=1
        r.write(r.OUT/self.rows[0]['file'],out)
        with self.assertRaisesRegex(ValueError,'Immutable'): r.verify(1,self.rows,self.by_lines)
    def test_missing_anchor(self):
        out,a=self.fixture(1)
        a['decisions'][0]['anchorIds']=['not-found']
        r.write(r.ROOT/'audits'/'01.json',a)
        with self.assertRaisesRegex(ValueError,'Unsupported'): r.verify(1,self.rows,self.by_lines)
    def test_wrong_emerging(self):
        out,a=self.fixture(1)
        a['scenarios'][1]['emerging']=64
        r.write(r.ROOT/'audits'/'01.json',a)
        with self.assertRaisesRegex(ValueError,'Wrong emerging'): r.verify(1,self.rows,self.by_lines)
    def test_keep_must_equal(self):
        out,a=self.fixture(1)
        next(d for d in a['decisions'] if d['path']=='editorial.title')['decision']='keep'
        r.write(r.ROOT/'audits'/'01.json',a)
        with self.assertRaisesRegex(ValueError,'Decision/content'): r.verify(1,self.rows,self.by_lines)
    def test_complete_all(self):
        d=r.read(r.STATE)
        del d['pauseAfter']
        r.write(r.STATE,d)
        r.run('start')
        for n in range(1,65):
            r.run('claim',n)
            self.fixture(n)
            r.run('finish',n)
        self.assertEqual(r.run('signal'),'TOKA_SOURCE_DONE total=64')
if __name__=='__main__': unittest.main()
