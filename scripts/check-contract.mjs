import {readFileSync} from 'node:fs';
import {createClient} from 'genlayer-js';
import {studionet} from 'genlayer-js/chains';
const c=createClient({chain:studionet,endpoint:'https://studio.genlayer.com/api'});
try { console.log(JSON.stringify(await c.getContractSchemaForCode(readFileSync('contracts/deprecation_gate.py','utf8')),null,2)); } catch(e){ console.error(e.shortMessage||e.message);process.exitCode=1; }
