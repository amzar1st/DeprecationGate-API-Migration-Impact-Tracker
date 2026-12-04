"""Deterministic contract tests with a mocked GenVM boundary.
These do not prove live LLM accuracy or replace the documented live tests.
"""
import copy
import importlib.util
import json
import pathlib
import sys
import types
import unittest

class Return:
    def __init__(self, value): self.calldata = value

class Contract:
    def __new__(cls):
        obj = super().__new__(cls)
        obj.integrations, obj.owners, obj.assessments = {}, {}, {}
        return obj

def consensus(leader, validator):
    value = leader()
    if not validator(Return(value)):
        raise ValueError("Consensus rejected")
    return value

gl = types.SimpleNamespace(Contract=Contract, public=types.SimpleNamespace(write=lambda f:f, view=lambda f:f),
    message=types.SimpleNamespace(sender_address="0xowner"),
    vm=types.SimpleNamespace(Return=Return,run_nondet_unsafe=consensus),
    nondet=types.SimpleNamespace(web=types.SimpleNamespace(),exec_prompt=None))
stub = types.ModuleType('genlayer')
stub.gl, stub.TreeMap, stub.u256 = gl, dict, int
sys.modules['genlayer'] = stub
path = pathlib.Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location('deprecation_gate',path/'contracts/deprecation_gate.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((path/'public/example-manifest.json').read_text())
        self.e = json.loads((path/'public/example-evidence.json').read_text())
        self.contract = module.DeprecationGate()
        gl.message.sender_address = "0xowner"
        self.result = {'verdict':'ACTION_REQUIRED','components':[
            {'id':'rate-monitor','verdict':'ACTION_REQUIRED','deadline':'NOT_DOCUMENTED','reason':'The declared migration removes the rate properties used by this component.','citations':[{'source':0,'quote':'The rate property has been deprecated since 2021'}]},
            {'id':'repo-reader','verdict':'NO_DOCUMENTED_IMPACT','deadline':'NOT_DOCUMENTED','reason':'The supplied rate limit change does not apply to this repository endpoint.','citations':[{'source':0,'quote':'read rate limit information from resources.core instead of rate.'}]}
        ]}
        self.fetches = 0
        def render(url, mode):
            self.fetches += 1
            return self.e[0]['excerpt']
        gl.nondet.web.render = render
        gl.nondet.exec_prompt = lambda prompt, **kwargs: {'agree':True} if prompt.startswith('Independently audit') else copy.deepcopy(self.result)

    def register(self): return self.contract.register_integration(json.dumps(self.m))

    def test_registration_is_immutable_and_owned(self):
        a,b = self.register(),self.register()
        self.assertEqual((a,b),('1','2'))
        self.m['name']='New revision'
        self.assertEqual(json.loads(self.contract.get_integration(a))['manifest']['name'],'Release Operations')
        self.assertEqual(json.loads(self.contract.get_integration(a))['owner'],'0xowner')

    def test_manifest_rejects_duplicate_ids(self):
        self.m['components'][1]['id']='rate-monitor'
        with self.assertRaises(ValueError): self.register()

    def test_manifest_rejects_raw_credentials(self):
        self.m['components'][0]['auth']='ghp_real-token'
        with self.assertRaises(ValueError): self.register()

    def test_manifest_rejects_extra_fields(self):
        self.m['secret']='token'
        with self.assertRaises(ValueError): self.register()

    def test_manifest_limits(self):
        self.m['components'] *= 5
        with self.assertRaises(ValueError): self.register()

    def test_version_is_required(self):
        self.m['target_version']='latest'
        with self.assertRaises(ValueError): self.register()

    def test_authority_allowlist_rejects_ssrf(self):
        for url in ['http://localhost','https://docs.github.com.evil.test/en/rest','https://docs.github.com/en/rest/about-the-rest-api/breaking-changes?redirect=evil']:
            e=copy.deepcopy(self.e);e[0]['url']=url
            with self.assertRaises(ValueError):module.evidence_check(json.dumps(e))

    def test_duplicate_sources_rejected(self):
        with self.assertRaises(ValueError):module.evidence_check(json.dumps(self.e*2))

    def test_verdict_and_citation_validation(self):
        self.assertEqual(module.result_check(self.result,self.m,self.e),self.result)
        self.result['components'][0]['citations'][0]['quote']='An invented quotation that has no supporting source'
        with self.assertRaises(ValueError):module.result_check(self.result,self.m,self.e)

    def test_coverage_must_match_component_order(self):
        self.result['components'].reverse()
        with self.assertRaises(ValueError):module.result_check(self.result,self.m,self.e)

    def test_overall_aggregation_cannot_hide_required_action(self):
        self.result['verdict']='NO_DOCUMENTED_IMPACT'
        with self.assertRaises(ValueError):module.result_check(self.result,self.m,self.e)

    def test_complete_consensus_persists_hashes_and_history(self):
        key=self.register();self.contract.assess(key,json.dumps(self.e));self.contract.assess(key,json.dumps(self.e))
        self.assertEqual(self.fetches,4) # leader and independent validator per assessment
        out=json.loads(self.contract.get_assessment('1'))
        self.assertEqual(len(out['source_sha256'][0]),64)
        self.assertEqual(len(out['manifest_sha256']),64)
        self.assertEqual(len(out['evidence_sha256']),64)
        self.assertEqual(out['manifest'],self.m)
        self.assertEqual(json.loads(self.contract.get_counts()),{'integrations':1,'assessments':2})

    def test_non_owner_cannot_assess(self):
        key=self.register();gl.message.sender_address='0xattacker'
        with self.assertRaises(ValueError):self.contract.assess(key,json.dumps(self.e))
        self.assertEqual(self.fetches,0)
        self.assertEqual(self.contract.assessment_count,0)

    def test_unverified_excerpt_never_writes_assessment(self):
        key=self.register();gl.nondet.web.render=lambda *args,**kwargs:'unrelated page'
        with self.assertRaises(ValueError):self.contract.assess(key,json.dumps(self.e))
        self.assertEqual(self.contract.assessment_count,0)

    def test_changed_source_snapshot_rejects_consensus(self):
        key=self.register();n=[0]
        def render(*args,**kwargs):
            n[0]+=1;return self.e[0]['excerpt']+str(n[0])
        gl.nondet.web.render=render
        with self.assertRaisesRegex(ValueError,'Consensus rejected'):self.contract.assess(key,json.dumps(self.e))
        self.assertEqual(self.contract.assessment_count,0)

    def test_independent_verdict_disagreement_rejects(self):
        key=self.register();n=[0]
        def prompt(p, **kwargs):
            n[0]+=1;r=copy.deepcopy(self.result)
            if n[0]>1:r['components'][0]['verdict']='INSUFFICIENT_EVIDENCE';r['verdict']='INSUFFICIENT_EVIDENCE'
            return r
        gl.nondet.exec_prompt=prompt
        with self.assertRaisesRegex(ValueError,'Consensus rejected'):self.contract.assess(key,json.dumps(self.e))

    def test_semantic_audit_can_reject_identical_verdicts(self):
        key=self.register();gl.nondet.exec_prompt=lambda p, **kwargs: {'agree':False} if p.startswith('Independently audit') else copy.deepcopy(self.result)
        with self.assertRaisesRegex(ValueError,'Consensus rejected'):self.contract.assess(key,json.dumps(self.e))

    def test_deadline_fact_disagreement_rejects(self):
        a=copy.deepcopy(self.result);a['components'][0]['deadline']='2028-03-10'
        self.assertNotEqual(module.facts(a),module.facts(self.result))

    def test_wording_does_not_need_byte_equality(self):
        a=copy.deepcopy(self.result);a['components'][0]['reason']='A different explanation of the same supported migration.'
        self.assertEqual(module.facts(a),module.facts(self.result))

    def test_pagination_bounds(self):
        self.assertEqual(json.loads(self.contract.list_assessments(0,20)),[])
        for off,lim in [(-1,20),(0,0),(0,21)]:
            with self.assertRaises(ValueError):self.contract.list_assessments(off,lim)

if __name__=='__main__': unittest.main()
