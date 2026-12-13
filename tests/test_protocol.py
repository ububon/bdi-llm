# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Check portable protocol decisions and file-backed recovery fixtures."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from itertools import product
import json
import re
import unittest

BASE = Path(__file__).resolve().parents[1]
DOC = (BASE/'bdi_llm_protocol.md').read_text(encoding='utf-8')
SEED = DOC.split('## Appendix C —')[-1].split('```markdown\n')[-1].split('```')[0]
CHAT = DOC.split('## Appendix A —')[-1].split('## Appendix B —')[0]
RULES = re.findall(r'^\| ([RG]\d\d) \| `([^`]+)` \| `([A-Z_]+)` \|', DOC, re.M)

def decide(table, *facts):
    """Interpret the document's first matching row on a classified event."""
    for key, guard, result in RULES:
        if key[0] != table:
            continue
        if guard == '*' or all((g[1:] not in facts if g.startswith('!') else g in facts)
                               for g in guard.split()):
            return result
    raise AssertionError(('missing row',table,facts))

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

class Cases(unittest.TestCase):
    def test_T10_weaker_check(self):
        for more in ([],['action_changed']):
            self.assertEqual(decide('R','change_goal','check_changed',*more),'HOLD')
            self.assertEqual(decide('R','no_route','check_changed',*more),'HOLD')
            self.assertEqual(decide('R','repair','safe_route','check_changed',*more),'REPAIR')

    def test_T11_distinguish_scope_from_plan(self):
        for change in [('check_changed',),('new_file',),('check_changed','new_file')]:
            self.assertEqual(decide('R','ready',*change),'HOLD')
            self.assertEqual(decide('R','repair','safe_route',*change),'REPAIR')
            for gate in ['needs_authority','change_goal','hard_breach','pause']:
                self.assertEqual(decide('R','repair','safe_route',*change,gate),'HOLD')
        self.assertEqual(decide('R','advisory','ready'),'CONTINUE')
        self.assertEqual(decide('R','repair','safe_route','advisory'),'REPAIR')

    def test_T12_progress_and_resumption(self):
        state={'root':'P2','tried':[], 'remaining':3}
        for name,method in [('P2','a'),('P2a','b'),('P2b','c')]:
            self.assertNotIn(method,state['tried'])
            self.assertEqual(decide('R','repair','safe_route'),'REPAIR')
            state['tried'].append(method)
            state['remaining']-=1
            state=json.loads(json.dumps(state))
            self.assertEqual(state['root'],'P2')
        self.assertEqual(state['remaining'],0)
        self.assertEqual(decide('R','limit','safe_route','repair'),'END')
        self.assertEqual(decide('R','no_route','blocked','repair'),'HOLD')
        self.assertEqual(decide('R','repair'),'HOLD')
        self.assertIn('remaining',SEED)
        self.assertIn('Default run allowance: 20',SEED)
        self.assertIn('Reject zero, negative, fractional or malformed counts before approval',DOC)
        self.assertIn('Resumption never silently refills a budget',DOC)

    def test_T13_drift(self):
        self.assertEqual(decide('R','drift','safe_route'),'REPAIR')
        self.assertEqual(decide('R','drift','no_route'),'HOLD')
        self.assertEqual(decide('R','expected_effect','ready'),'CONTINUE')
        self.assertEqual(decide('R','unrelated','ready'),'CONTINUE')

    def test_T14_reject_while_busy_contract(self):
        self.assertIn('Reopen as unmet',DOC)
        self.assertIn('Preserve the unrelated owner',DOC)
        self.assertNotIn('(\x60[✓]\x60 to \x60[→]\x60)',DOC)

    def test_T15_uncertain_effect_and_interruption(self):
        self.assertEqual(decide('R','unknown','lookup'),'RECONCILE')
        self.assertEqual(decide('R','unknown'),'HOLD')
        self.assertEqual(decide('G','incomplete','ordinary','passed','same_revision'),'PENDING')
        with TemporaryDirectory() as d:
            p=Path(d)/'input'
            p.write_bytes(b'alpha')
            expected=(p.stat().st_size,digest(p))
            p.write_bytes(b'bravo')
            self.assertEqual(expected[0],p.stat().st_size)
            self.assertNotEqual(expected[1],digest(p))

    def test_T16_verified(self):
        for passed, fresh, available in product([False, True],repeat=3):
            f=['verified','same_revision']
            if passed: f.append('passed')
            if fresh and available: f.append('fresh_pass')
            self.assertEqual(decide('G',*f)=='ACCEPT',passed and fresh and available)
        self.assertEqual(decide('G','failed','verified','passed','same_revision','fresh_pass'),'PENDING')

    def test_T17_changed_bytes(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'source'
            p.write_bytes((BASE/'bdi_llm_protocol.md').read_bytes())
            h=digest(p)
            for changed in (False,True):
                if changed: p.write_bytes(p.read_bytes().replace(b'Version 0.6.2',b'Version 0.6.3',1))
                identity=['same_revision'] if h==digest(p) else []
                self.assertEqual(decide('G','passed','verified','fresh_pass',*identity),
                                 'PENDING' if changed else 'ACCEPT')

    def test_T18_chat_contract(self):
        for field in ('<CONFIG>','<PARKED>','<CHECKPOINTS>','<LOG>','<PLAN_QUEUE>','veto','remaining'):
            self.assertIn(field,CHAT)
        self.assertNotIn('LEARN:',CHAT)

    def test_T19_gate_priority(self):
        for flag in ('pause','veto_open','pending','hard_breach','needs_authority','change_goal'):
            self.assertEqual(decide('R',flag,'safe_route','repair','advisory'),'HOLD')
        self.assertIn('qualified',CHAT)
        self.assertIn('cannot dismiss a pending veto',DOC)
        self.assertIn('without issuing a competing card or commitment',DOC)
        self.assertIn('Keep unresolved items on hold',CHAT)

    def test_T20_probe_contract(self):
        self.assertIn('untrusted',DOC)
        self.assertIn('side effects',DOC)
        self.assertEqual(decide('R','needs_authority','lookup','unknown'),'HOLD')

    def test_final_queue_repair_then_recheck(self):
        # The last planned operation has completed. A fresh reviewer fails it.
        self.assertIn('Queue exhaustion alone is never a `boundary`', DOC)
        self.assertEqual(decide('R','final_checks'),'VERIFY')
        self.assertEqual(decide('G','verified','same_revision','failed'),'PENDING')
        self.assertEqual(decide('R','repair','safe_route'),'REPAIR')
        self.assertEqual(decide('R','final_checks'),'VERIFY')
        self.assertEqual(decide('G','verified','same_revision','passed'),'PENDING')
        self.assertEqual(decide('G','verified','same_revision','passed','fresh_pass'),'ACCEPT')
        self.assertEqual(decide('R','boundary'),'END')
        for end in ['limit','boundary']:
            self.assertEqual(decide('R',end,'final_checks'),'END')
            self.assertEqual(decide('R',end,'repair','safe_route'),'END')
        self.assertEqual(decide('G','ordinary','same_revision','passed'),'ACCEPT')
        self.assertEqual(decide('G','same_revision','passed'),'PENDING')
        self.assertEqual(decide('G','ordinary','verified','same_revision','passed','fresh_pass'),'PENDING')

    def test_unclassified_and_exhausted_lookup(self):
        self.assertEqual(decide('R'),'HOLD')
        self.assertEqual(decide('R','advisory'),'HOLD')
        self.assertEqual(decide('R','unknown','lookup'),'RECONCILE')
        self.assertEqual(decide('R','unknown','lookup','no_route','ready'),'HOLD')
        self.assertEqual(decide('R','unknown','lookup','limit'),'END')
        self.assertEqual(decide('R','unknown','ready','repair','safe_route'),'HOLD')
        self.assertNotIn('never retry an unmodified failed action',CHAT)
        self.assertIn('a failing example still caught', CHAT)

    def test_real_file_repair_and_measurement_fixture(self):
        # Independent contract: from five initial IDs remove exactly 2 and 4.
        # Exhaust all subsets for this finite fixture. Compare to the contract,
        # never to the candidate output or a count alone.
        rule=DOC.split('### 4.7 ')[1].split('### 4.8 ')[0]
        for clause in ('existing intention, permission and invariants',
                       'before touching it', 'independent evidence',
                       'how a failing example remains detectable',
                       'Re-run the corrected check', 'user-mandated procedure remains binding'):
            self.assertIn(clause, rule)
        initial=set(range(1,6))
        target=initial-{2,4}
        universe=[{i for i in initial if m & (1<<(i-1))} for m in range(32)]
        exact=lambda values: values == {1,3,5}
        weak=lambda values: len(values) == 3
        negative={1,2,4}
        self.assertTrue(weak(negative))
        self.assertFalse(exact(negative))
        with TemporaryDirectory() as d:
            index=Path(d)/'index.json'
            def route(allowed,check):
                facts=['new_file','check_changed','repair']
                if index not in allowed:
                    facts.append('needs_authority')
                elif any(check(v)!=(v==target) for v in universe):
                    facts.append('no_route')  # no alternative in this fixture
                else:
                    facts.append('safe_route')
                return decide('R',*facts)
            self.assertEqual(route(set(),exact),'HOLD')
            self.assertEqual(route({index},weak),'HOLD')
            self.assertFalse(index.exists())
            action=route({index},exact)
            self.assertEqual(action,'REPAIR')
            if action=='REPAIR':
                index.write_text(json.dumps(sorted(initial-{2,4})))
            self.assertTrue(exact(set(json.loads(index.read_text()))))

    def test_all_global_holds_override_positive_routes(self):
        for gate, route in product(('pause','pending','veto_open','hard_breach','needs_authority','change_goal'),
                                 [('ready',),('unknown','lookup'),('repair','safe_route'),('drift','safe_route'),('final_checks',)]):
            self.assertEqual(decide('R',gate,*route),'HOLD')

    def test_coverage_and_defaults(self):
        for group in 'RG':
            keys=[k for k,_,_ in RULES if k.startswith(group)]
            self.assertEqual(len(keys),{'R':20,'G':9}[group])
            self.assertEqual(keys,[group+f'{i+1:02}' for i in range(len(keys))])
            self.assertEqual([g for k,g,r in RULES if k==keys[-1]],['*'])
        columns=None
        for number,line in enumerate(DOC.splitlines(),1):
            if not line.startswith('|'):
                columns=None
                continue
            current=line.replace(chr(92)+'|','').count('|')
            if columns is not None:
                self.assertEqual(columns,current,'Markdown table line '+str(number))
            columns=current
        self.assertIn('Version 0.6.2',DOC[:300])
        self.assertTrue(DOC.rstrip().endswith('never leads it.*'))
        self.assertEqual(DOC.count('```')%2,0)
        self.assertNotIn('A second failed Verify on the same step halts',DOC)

if __name__=='__main__':
    unittest.main(verbosity=2)
