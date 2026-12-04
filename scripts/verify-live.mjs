import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {createClient,isSuccessful} from 'genlayer-js';
import {studionet} from 'genlayer-js/chains';
import {TransactionHashVariant} from 'genlayer-js/types';
const deployment=JSON.parse(readFileSync('public/deployment.json'));
const client=createClient({chain:studionet,endpoint:deployment.rpc});
const code=await client.getContractCode(deployment.address);
const local=readFileSync('contracts/deprecation_gate.py','utf8');
if(code!==local)throw Error('Deployed source differs from local source');
const sha256=createHash('sha256').update(code).digest('hex');
if(sha256!==deployment.sourceSha256)throw Error('Configured source hash mismatch');
const tx=await client.getTransaction({hash:deployment.deploymentTx});
if(tx.statusName!=='FINALIZED'||!isSuccessful(tx))throw Error('Deployment is not successfully finalized');
const read=async(functionName,args=[])=>JSON.parse(await client.readContract({address:deployment.address,functionName,args,transactionHashVariant:TransactionHashVariant.LATEST_FINAL}));
const counts=await read('get_counts');
const assessments=await read('list_assessments',[0,20]);
if(!assessments.length)throw Error('No finalized live assessment exists yet');
for(const a of assessments){
 if(a.manifest.components.length!==a.result.components.length)throw Error('Incomplete component coverage');
 for(const c of a.result.components)for(const q of c.citations){
  const norm=x=>x.split(/\s+/).join(' ').trim();
  if(!norm(a.evidence[q.source].excerpt).includes(norm(q.quote)))throw Error('Citation does not match excerpt');
 }
}
const report={checkedAt:new Date().toISOString(),network:'studionet',chainId:await client.getChainId(),address:deployment.address,deploymentTx:deployment.deploymentTx,sourceSha256:sha256,sourceMatches:true,deploymentFinalized:true,counts,assessments};
writeFileSync('docs/live-verification.json',JSON.stringify(report,null,2));
console.log(JSON.stringify({checkedAt:report.checkedAt,address:report.address,sourceMatches:true,counts,outcomes:assessments.map(a=>({id:a.id,verdict:a.result.verdict,components:a.result.components.map(c=>c.verdict)}))},null,2));
