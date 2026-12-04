// Persist only transaction IDs and public call metadata. Never persist signing keys.
export function txState(tx) {
  const s = String(tx.statusName ?? tx.status ?? '').toUpperCase();
  const execution = String(tx.txExecutionResultName ?? tx.txExecutionResult ?? '').toUpperCase();
  if (['CANCELED','CANCELLED','UNDETERMINED'].includes(s)) return 'failed';
  const success = ['FINISHED_WITH_RETURN','1'].includes(execution);
  if (s === 'FINALIZED') return success ? 'finalized' : 'failed';
  if (s === 'ACCEPTED') return success ? 'accepted' : 'failed';
  return 'pending';
}
export async function trackTransaction({hash,getTransaction,onUpdate,delay=ms=>new Promise(r=>setTimeout(r,ms)),attempts=120}) {
  for(let i=0;i<attempts;i++) {
    const tx=await getTransaction(hash);
    const state=txState(tx);
    onUpdate(state,tx);
    if(state==='finalized') return tx;
    if(state==='failed') throw new Error(`Transaction failed: ${tx.statusName ?? tx.status} / ${tx.txExecutionResultName ?? tx.txExecutionResult}`);
    await delay(3000);
  }
  throw new Error('Still pending. The transaction ID is saved; resume tracking instead of submitting again.');
}
export function transactionResultId(tx){
  const receipts=tx.consensus_data?.leader_receipt??[];
  for(const receipt of [...receipts].reverse()){
    if(receipt.result?.status!=='return')continue;
    try{const id=JSON.parse(receipt.result.payload.readable);if(typeof id==='string'&&/^\d+$/.test(id))return id;}catch{}
  }
  return undefined;
}
