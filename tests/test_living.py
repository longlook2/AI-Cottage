"""用临时小屋快进真实的路径与聚会状态。"""
import json
import random
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.art import art
from src.life import decor
from src.core import hearth
from src.residents import house
from src.life import living
from src.residents import social

START=1798300000


class Living(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.home=Path(d.name)
        self.h=house.House()
        self.s=social.Social(self.home,START,random.Random(18))
        self.now=START
        self.h.fresh=False
        self.h.last_round=START

    def step(self,bg=False,blocked=False):
        self.now+=1
        self.s.tick(self.h,self.now,blocked,'日常',True,background=bg)
        self.h.tick(self.now,1)

    def test_activities_and_reload(self):
        for i,kind in enumerate(living.ROUTES):
            cast=social.FAMILY[:2+i]
            self.assertFalse(self.s.begin(self.h,self.now,kind,cast,intent='活动'))
            stages=set()
            for _ in range(90):
                scene=self.h.scene
                stages.add(scene.stage)
                if scene.stage==3:
                    for k,dest in zip(scene.cast,scene.seats):
                        p=self.h.people[k]
                        self.assertEqual((p.room,p.x,p.y),dest)
                for k in cast:art.person(k,*scene.pose(self.h.people[k]))
                self.step(True)
                if not self.h.scene:break
            self.assertEqual(stages,{0,1,2,3})
            self.assertIsNone(self.h.scene)
            row=self.s.history[0]
            self.assertTrue(row['background'] and row['prepared'] and not row['cut'])
            self.assertEqual(row['kind'],kind)
            self.assertFalse(self.s.plans.waiting())
        self.assertTrue(all(len(rows)>=1 for rows in self.s.bonds.rows.values()))
        self.assertEqual(len(self.s.bonds.rows['claude-gpt']),3)
        self.assertEqual(social.Social(self.home,self.now).bonds.rows,self.s.bonds.rows)
        for k in social.FAMILY:self.assertTrue(self.s.memory.books[k])

    def test_no_credit_on_interruption(self):
        for stage in range(4):
            self.h.still=True
            self.s.begin(self.h,self.now,'coffee',('gpt','claude'),intent='活动')
            for _ in range(20):
                if self.h.scene.stage==stage:break
                self.step()
            self.assertEqual(self.h.scene.stage,stage)
            self.step(blocked=True)
            self.assertIsNone(self.h.scene)
            self.assertFalse(any(self.s.bonds.rows.values()))
            self.assertFalse(any(self.s.memory.books.values()))

    def test_missing_prop_or_participant(self):
        self.s.begin(self.h,self.now,'puzzle',('gpt','muse'),intent='活动')
        self.h.people[self.h.scene.host].path=[]
        self.step()
        self.assertIsNone(self.h.scene)
        self.s.begin(self.h,self.now,'movie',('gpt','muse'),intent='活动')
        self.h.people['gpt'].state='busy'
        self.step()
        self.assertIsNone(self.h.scene)
        self.assertFalse(self.s.history)

    def test_autonomy_uses_existing_schedule(self):
        self.s.mode,self.s.background='智能','轻量'
        self.s.delay=0
        with patch.object(hearth,'Job') as job:
            self.step(True,True)
            self.assertIsNone(self.h.scene)
            self.h.cue='class'
            self.step(True)
            self.assertIsNone(self.h.scene)
            self.h.cue='night'
            for p in self.h.people.values():p.routine=''
            self.step(True)
            self.assertTrue(self.h.scene.intent)
            for _ in range(100):
                self.step(True)
                if self.s.history:break
            self.assertTrue(self.s.history[0]['prepared'])
            self.assertFalse(living.intention(self.s.history,self.h,self.now))
            job.assert_not_called()

    def test_disabled_and_upcoming(self):
        self.s.delay=0
        self.s.autonomy=False
        self.step()
        self.assertFalse(self.h.scene.intent)
        self.s.end(self.h,self.now,'日常',True)
        with patch.object(self.s.plans,'waiting',return_value=[dict(due=self.now+10)]):
            self.assertTrue(self.s.begin(self.h,self.now,'movie',intent='活动'))
            self.assertIsNone(self.h.scene)

    def test_relationships_and_prompt(self):
        b=self.s.bonds
        pair=('gpt','muse')
        for i in range(43):
            e=dict(at=START+i,kind='game',cast=pair,plan='abc')
            b.record(e,False)
            self.assertFalse(b.record(e,False))
        self.assertEqual(len(b.rows['gpt-muse']),40)
        self.assertEqual(b.scores(pair),(40,100,100))
        self.assertGreater(b.weight(pair,'game'),b.weight(('claude','muse'),'game'))
        for kind in living.ROUTES:
            prompt=hearth.scenario(pair,kind,'day','unknown',START,self.s.memory,[],bond=b.hint(pair))
            self.assertIn('知心好友',prompt[1])
            self.assertIn('现场',prompt[0])

    def test_floor_plan_and_fish(self):
        for bad in (None,42,{},['unknown']*7,[{}]*7):
            self.assertEqual(decor.layout(bad),decor.DEFAULT)
        sig=self.h.backdrop(START)
        pics=set()
        for theme in decor.THEMES:
            new=(theme,'shelf','lamp','tank','empty','tea','fern')
            self.h.layout=decor.layout(json.loads(json.dumps(new)))
            pics.add(art.paint(*sig,self.h.layout).png())
        self.assertEqual(len(pics),4)
        self.assertIsNone(self.h.invite('water'))
        self.assertEqual(self.h.invite('feed','gpt'),'gpt')
        self.h.still=True
        self.h.tick(START,1)
        p=self.h.people['gpt']
        self.assertEqual((p.x,p.y,p.routine),(292,64,'feed'))
