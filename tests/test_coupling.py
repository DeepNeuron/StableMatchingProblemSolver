from dataclasses import replace
import json
import unittest

from relationships.coupling import (counts, discriminate, exam, gaps, instrument,
                                    meta, phase, refine, rules, substitute, witness)
from relationships.coupling_audit import fixture, observer, transfer
from relationships.interchange import Packet, bridge, join, local_types, repair

ANY = (0,) + (1,)*7


class Observers(unittest.TestCase):
    def test_pinned_panel(self):
        self.assertEqual(exam()["version"],"mutual-choice-ix.1")
        for n,expected in [(2,[2,12,2]),(3,[2,102,150,2]),(4,[2,1880,56204,7448,2])]:
            self.assertEqual(observer(n)["minimum_order"],expected)

    def test_probe_and_impossible_observation(self):
        view = counts(phase(3),2)
        self.assertEqual(discriminate(3,2,view),dict(remaining=2,probe=0,worst_remaining=1))
        for x in range(8):
            for bit in (0,1):
                self.assertEqual(discriminate(3,2,view,iter([(x,bit)]))["remaining"],1)
        self.assertEqual(discriminate(3,2,view,[(0,1),(0,0)])["remaining"],0)
        with self.assertRaises(ValueError):
            discriminate(3,2,view,[(0,True)])
        with self.assertRaises(ValueError):
            counts(phase(3),True)

    def test_substitution_and_replay(self):
        for n in range(2,7):
            r = substitute(n)
            self.assertTrue(r["aligned_matches"] and r["shifted_is_rival"])
            self.assertTrue(r["same_proper_views"])
            self.assertEqual(r["passive_events"],2**n)
            self.assertEqual(r["intervention_disagreements"],n*2**n)
            self.assertNotEqual(counts(phase(n),n),counts(phase(n,1),n))

    def test_contextual_distinctions(self):
        self.assertEqual(gaps(ANY),(42,12,0))
        self.assertEqual(gaps(phase(3)),(0,))
        self.assertEqual([len(set(l)) for l in refine(ANY)],[2,5,8])
        self.assertEqual(witness(ANY,3,7),(0,1))
        self.assertIsNone(witness(phase(3),3,5))
        self.assertEqual(witness(ANY,0,7),())
        with self.assertRaises(ValueError):
            instrument(ANY).predict(0,[-1])

    def test_transfer_and_polarity(self):
        self.assertEqual(transfer(2)["transfers"],1536)
        self.assertEqual([len(meta(n)) for n in (2,3)],[5,16])
        a,b = (instrument(phase(3,i)) for i in (0,1))
        self.assertEqual((a.labels,a.steps),(b.labels,b.steps))
        self.assertNotEqual(a.cue,b.cue)
        for rule in rules(3):
            model = instrument(rule)
            for x in range(8):
                for y in range(8):
                    self.assertEqual(model.labels[x]==model.labels[y],witness(rule,x,y) is None)


class Interchange(unittest.TestCase):
    def setUp(self):
        self.f,self.p,self.s = fixture(ANY)

    def test_stop_before_packet_access(self):
        def fail():
            raise AssertionError("read packet after refusal")
            yield
        for change,status in [({"choice":"withdraw"},"closed"),({"pressure":True},"blocked"),
                              ({"choice":"pause"},"paused"),({"exit_available":None},"unresolved")]:
            r = join(self.f,fail(),self.s+(replace(self.s[-1],**change),))
            self.assertEqual(r.status,status)
            self.assertIsNone(r.rule)
            self.assertEqual(repair(r,"A","B"),())
        self.assertEqual(join(self.f,fail(),self.s[:-1]).status,"unresolved")
        for change in [dict(round_id="next"), dict(trial="reuse"),
                       dict(observers=("A","B"),alphabet=self.f.alphabet[:2])]:
            self.assertEqual(join(replace(self.f,**change),fail(),self.s).status,"unresolved")

    def test_no_inherited_consent(self):
        packet = self.p[0]
        text = packet.encode()
        self.assertEqual(Packet.decode(text),packet)
        with self.assertRaises(ValueError):
            Packet.decode(json.dumps(dict(json.loads(text),authorized=True)))
        with self.assertRaises(ValueError):
            Packet.decode('{"observer":"Z",'+text[1:])
        with self.assertRaises(ValueError):
            replace(packet,observations=(("x","A0",True),))
        self.assertEqual(join(self.f,self.p,()).status,"unresolved")

    def test_no_silent_imputation(self):
        p,*rest = self.p
        rows = p.observations
        event,token,cue = rows[0]
        for changed,status in [(rows[1:],"unresolved"),(rows+rows[:1],"conflict"),
                               (((event,token,1-cue),)+rows[1:],"conflict"),
                               (((event,"foreign",cue),)+rows[1:],"conflict")]:
            r = join(self.f,[replace(p,observations=changed),*rest],self.s)
            self.assertEqual(r.status,status)
            self.assertEqual(r.evidence,())
        self.assertEqual(join(self.f,self.p+(p,),self.s).status,"conflict")
        self.assertEqual(join(self.f,rest,self.s).status,"unresolved")
        wrong = replace(p,scope=replace(self.f.scope(),round_id="old"))
        self.assertEqual(join(self.f,[wrong,*rest],self.s).status,"conflict")

    def test_alignment_cannot_certify_truth(self):
        # Invert one local encoding while keeping event IDs and cues intact.
        f,packets,s = fixture(phase(3))
        p = packets[0]
        bad = replace(p,observations=tuple((e,"A1" if t=="A0" else "A0",c)
                                          for e,t,c in p.observations))
        self.assertEqual(join(f,(bad,)+packets[1:],s).rule,phase(3,1))

    def test_bidirectional_repair(self):
        r = join(self.f,reversed(self.p),self.s)
        self.assertEqual(r.rule,ANY)
        self.assertEqual(r.evidence,self.p)
        for source,target in [("A","B"),("C","A"),("B","C")]:
            ids,layers = local_types(r,source)
            history = repair(r,source,target)
            self.assertEqual([a.status for a,w in history],["loss","loss","exact"])
            for layer,(answer,word) in zip(layers,history[:-1]):
                x,y = answer.collision
                self.assertEqual(layer[x],layer[y])
                delta = 0
                for role in word:
                    delta ^= 1<<self.f.observers.index(role)
                self.assertNotEqual(ANY[ids[x]^delta],ANY[ids[y]^delta])

    def test_direction_and_incomparability(self):
        anchors = tuple((i,i) for i in range(4))
        a,b = tuple("aabb"),tuple("xyxy")
        for source,target in [(a,b),(b,a)]:
            self.assertEqual(bridge(source,target,anchors).status,"loss")
        fine = tuple("abcd")
        self.assertEqual(bridge(fine,b,anchors).status,"exact")
        self.assertEqual(bridge(b,fine,anchors).status,"loss")
        self.assertEqual(bridge(fine,b,anchors[:3]).status,"unresolved")
        self.assertEqual(bridge(fine,b,anchors[:3]+((3,0),)).status,"conflict")
        self.assertEqual(bridge(a,tuple("bbaa"),anchors).mapping,(("a","b"),("b","a")))
