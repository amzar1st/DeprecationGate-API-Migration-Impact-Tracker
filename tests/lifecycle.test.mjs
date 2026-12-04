import test from 'node:test';
import assert from 'node:assert/strict';
import {txState,trackTransaction} from '../src/lifecycle.mjs';
test('acceptance is distinct from successful finality',()=>{
  assert.equal(txState({statusName:'PENDING',txExecutionResultName:'NOT_VOTED'}),'pending');
  assert.equal(txState({statusName:'ACCEPTED',txExecutionResultName:'FINISHED_WITH_RETURN'}),'accepted');
  assert.equal(txState({statusName:'FINALIZED',txExecutionResultName:'FINISHED_WITH_RETURN'}),'finalized');
  assert.equal(txState({statusName:'FINALIZED',txExecutionResultName:'FINISHED_WITH_ERROR'}),'failed');
  assert.equal(txState({statusName:'FINALIZED'}),'failed');
  assert.equal(txState({statusName:'CANCELED'}),'failed');
});
test('polling continues after acceptance and stops on finality',async()=>{
  const states=['PENDING','ACCEPTED','FINALIZED'];const observed=[];let calls=0;
  await trackTransaction({hash:'0xabc',getTransaction:async()=>({statusName:states[calls++],txExecutionResultName:'FINISHED_WITH_RETURN'}),onUpdate:s=>observed.push(s),delay:async()=>{}});
  assert.deepEqual(observed,['pending','accepted','finalized']);assert.equal(calls,3);
});
test('reverted execution stops tracking and does not report success',async()=>{
  await assert.rejects(trackTransaction({hash:'0xabc',getTransaction:async()=>({statusName:'FINALIZED',txExecutionResultName:'FINISHED_WITH_ERROR'}),onUpdate:()=>{},delay:async()=>{}}),/failed/);
});
test('timeouts retain ambiguity and request resumption',async()=>{
  await assert.rejects(trackTransaction({hash:'0xabc',getTransaction:async()=>({statusName:'PENDING'}),onUpdate:()=>{},delay:async()=>{},attempts:2}),/resume tracking/);
});
test('RPC failures surface without resubmission',async()=>{
  let calls=0;await assert.rejects(trackTransaction({hash:'0xabc',getTransaction:async()=>{calls++;throw Error('network unavailable');},onUpdate:()=>{}}),/network unavailable/);assert.equal(calls,1);
});
test('provisional errors can rotate into successful execution',async()=>{
  const steps=[{statusName:'COMMITTING',txExecutionResultName:'FINISHED_WITH_ERROR'},{statusName:'PROPOSING',txExecutionResultName:'NOT_VOTED'},{statusName:'ACCEPTED',txExecutionResultName:'FINISHED_WITH_RETURN'},{statusName:'FINALIZED',txExecutionResultName:'FINISHED_WITH_RETURN'}];let i=0;const seen=[];
  await trackTransaction({hash:'0xabc',getTransaction:async()=>steps[i++],onUpdate:s=>seen.push(s),delay:async()=>{}});
  assert.deepEqual(seen,['pending','pending','accepted','finalized']);
});
test('record IDs are decoded from successful execution, not global counters',async()=>{
  const {transactionResultId}=await import('../src/lifecycle.mjs');
  assert.equal(transactionResultId({consensus_data:{leader_receipt:[{result:{status:'contract_error'}},{result:{status:'return',payload:{readable:'"42"'}}}]}}),'42');
  assert.equal(transactionResultId({consensus_data:{leader_receipt:[{result:{status:'return',payload:{readable:'"injected"'}}}]}}),undefined);
  assert.equal(transactionResultId({}),undefined);
});
