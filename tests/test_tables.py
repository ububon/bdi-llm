# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Exhaust the first-match tables in the actual protocol and BA bundle."""
from pathlib import Path
import re
import unittest

BASE = Path(__file__).resolve().parents[1]
DOC = (BASE / 'bdi_llm_protocol.md').read_text(encoding='utf-8')
BA = (BASE / 'copilot/bdi_llm_ba/bdi_llm_ba.md').read_text(encoding='utf-8')

def table(s,group):
    rows=re.findall(r'^\| ('+group+r'\d\d) \| `([^`]+)` \| `([A-Z_]+)` \|',s,re.M)
    assert [r[0] for r in rows]==[f'{group}{i:02}' for i in range(1,len(rows)+1)]
    return rows

def compile_rules(s,group,fields):
    bits={f:1<<i for i,f in enumerate(fields)}
    rows=table(s,group)
    assert rows[-1][1]=='*'
    compiled=[]
    for row,guard,action in rows:
        need=forbid=0
        for term in guard.split():
            if term.startswith('!'):forbid |= bits[term[1:]]
            elif term!='*':need |= bits[term]
        compiled.append((need,forbid,action,row))
    def run(mask):
        for required,forbidden,value,key in compiled:
            if required & mask==required and not forbidden & mask:
                return value,key
        raise AssertionError('Incomplete table')
    return run

def bitfields(wordlist):
    return wordlist.split()

def auto(pause,pending,veto,breach,auth,goal,limit,boundary,unknown,lookup,exhausted,drift,repair,route,newfile,check,final,ready):
    if any((pause,pending,veto,breach,auth,goal)):return 'HOLD'
    if limit or boundary:return 'END'
    if exhausted:return 'HOLD'
    if unknown:return 'RECONCILE' if lookup else 'HOLD'
    if drift or repair:return 'REPAIR' if route else 'HOLD'
    if check or newfile:return 'HOLD'
    if final:return 'VERIFY'
    return 'CONTINUE' if ready else 'HOLD'

def acceptance(failed,incomplete,same,passed,verified,ordinary,needs,fresh):
    ok=(not failed and not incomplete and same and passed and (verified!=ordinary)
        and (fresh or not (verified or needs)))
    return 'ACCEPT' if ok else 'PENDING'

spec={
 'R':(auto,bitfields('pause pending veto_open hard_breach needs_authority change_goal limit boundary unknown lookup no_route drift repair safe_route new_file check_changed final_checks ready')),
 'G':(acceptance,bitfields('failed incomplete same_revision passed verified ordinary requires_fresh fresh_pass')),
}


def dispatch(stopped, limit, blocked, nonlow, approved, start, chain):
    if stopped:
        return 'HOLD'
    if limit:
        return 'END'
    if blocked:
        return 'SKIP'
    if nonlow and not approved:
        return 'ASK'
    return 'EXECUTE' if start or (chain and not nonlow) else 'HOLD'


def recovery(stopped, limit, unknown, auto_mode, lookup, failed, safe, ready):
    if stopped or limit:
        return 'HOLD' if stopped else 'END'
    if unknown:
        return 'RECONCILE' if auto_mode and lookup else 'SKIP'
    if failed:
        return 'REPAIR' if auto_mode and safe else 'SKIP'
    return 'CONTINUE' if ready else 'HOLD'


def confidence(blocked, sourced, verified):
    if blocked or not sourced:
        return 'LOW'
    return 'HIGH' if verified else 'MEDIUM'


def completion(outstanding, current, passed, needed, signoff):
    done = current and passed and not outstanding and (not needed or signoff)
    return 'DONE' if done else 'PENDING'


spec.update({
    'D': (dispatch, bitfields('global limit blocked nonlow approved start chain')),
    'B': (recovery, bitfields('global limit unknown auto lookup failed safe ready')),
    'C': (confidence, bitfields('blocked sourced verified')),
    'F': (completion, bitfields('open current passed approval_required signoff')),
})


def learning(fixed, rejection, harm, retired, creation, duplicate, removed, superseded, redundant,
             quarantined, debited, wrong_context, eligible, accepted, survived, executed, checked):
    if fixed:
        return 'IGNORE'
    if rejection:
        return 'REVERSE'
    if harm:
        return 'DEBIT'
    if any((retired, creation, duplicate, removed, superseded, redundant, quarantined, debited,
            wrong_context)):
        return 'IGNORE'
    return 'CREDIT' if eligible and accepted and survived and executed and checked else 'IGNORE'


spec['M'] = (learning, bitfields(
    'fixed rejection harm retired creation duplicate removed superseded redundant quarantined '
    'debited wrong_context eligible accepted survived executed checked'))


def evaluate(group, **facts):
    fields = spec[group][1]
    if set(facts) - set(fields):
        raise ValueError(facts)
    run = compile_rules(BA if group in 'DBCF' else DOC, group, fields)
    return run(sum(1 << i for i, field in enumerate(fields) if facts.get(field)))[0]


class Decisions(unittest.TestCase):
    def test_all_guard_vectors(self):
        for group, count in dict(R=20, G=9, B=8, C=4, D=7, F=5).items():
            expected, fields = spec[group]
            text = DOC if group in 'RG' else BA
            self.assertEqual(len(table(text, group)), count)
            run = compile_rules(text, group, fields)
            seen = set()
            for mask in range(1 << len(fields)):
                actual, key = run(mask)
                seen.add(key)
                bits = [bool(mask & (1 << n)) for n in range(len(fields))]
                self.assertEqual(actual, expected(*bits), (key, bits))
            self.assertEqual(len(seen), count)
            print(f'{group} {1 << len(fields):,} vectors, all {count} rows reached, zero mismatches')

    def test_detect_changed_gate(self):
        altered = BA.replace('`unknown auto lookup` | `RECONCILE`',
                             '`unknown auto lookup` | `REPAIR`')
        _, fields = spec['B']
        run = compile_rules(altered, 'B', fields)
        self.assertNotEqual(run(sum(1 << fields.index(s) for s in ['unknown', 'auto', 'lookup']))[0],
                            'RECONCILE')

    def exhaust_learning(self, text):
        expected, fields = spec['M']
        self.assertEqual(len(table(text, 'M')), 14)
        run = compile_rules(text, 'M', fields)
        seen = set()
        for mask in range(1 << len(fields)):
            actual, key = run(mask)
            seen.add(key)
            bits = [bool(mask & (1 << n)) for n in range(len(fields))]
            self.assertEqual(actual, expected(*bits), (key, bits))
        self.assertEqual(len(seen), 14)
        print(f'M {1 << len(fields):,} vectors, all 14 rows reached, zero mismatches')

    def test_learning_vectors(self):
        self.exhaust_learning(DOC)

    def test_learning_vectors_ba(self):
        self.assertEqual(table(BA, 'M'), table(DOC, 'M'))
        self.exhaust_learning(BA)

    def test_fixed_and_structure(self):
        for text in (DOC, BA):
            self.assertEqual(len(re.findall(r'^\| M\d\d \|', text, re.M)), 14)
            self.assertEqual(text.count('```') % 2, 0)
            cols = None
            for i, line in enumerate(text.splitlines(), 1):
                if not line.startswith('|'):
                    cols = None
                    continue
                width = line.replace('\\|', '').count('|')
                self.assertEqual(width, cols or width, (i, line))
                cols = width
        self.assertEqual(set(re.findall(r'^### 4\.(\d+) ', DOC, re.M)), set(map(str, range(1, 14))))
        self.assertEqual(re.findall(r'^LEARN:.*$', DOC, re.M),
                         ['LEARN: Fixed     (Axis E: Fixed · Learning; code e1)'])
        self.assertIn('Missing LEARN means Fixed', DOC)
        self.assertIn('**Fixed — nothing is learnt** *(default)*', DOC)
        self.assertNotIn('Fixed is the sole behaviour.', DOC)
        for pattern in (r'^### Axis E\b', r'^## LESSONS$'):
            self.assertEqual(len(re.findall(pattern, DOC, re.M)), 1, pattern)
        self.assertNotIn('Fixed only', BA)
        self.assertIn('Fixed by default', BA)
        self.assertIn('- Behaviour: Fixed *(Fixed or Learning. Learning is opt-in and experimental)*', BA)
        self.assertIn('An unknown or missing behaviour setting is Fixed. Never infer Learning.', BA)
        for pattern in (r'^#+ 19\. Learning$', r'^#+ Lessons$'):
            self.assertEqual(len(re.findall(pattern, BA, re.M)), 1, pattern)
        self.assertIn('never substitutes a different step', BA)
        self.assertIn('No blind retry', BA)
        self.assertIn('matching current Verified record', BA)
        self.assertIn('advisory or blocking', BA)
        self.assertIn('never start', BA.lower())
        self.assertIn('Medium, High and Unknown require fresh step approval in every mode', BA)
        self.assertEqual(BA.count('<!-- BEGIN FILE:'), 7)
        self.assertEqual(BA.count('<!-- END FILE:'), 7)
