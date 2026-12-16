// Runs the beta front end's own domain functions (extracted from web/index.html) on test cases,
// so tests/test_parity_js.py can compare them with the Python port.
// Usage: node beta_harness.js <index.html>  < cases.json  > results.json
// cases.json: {"today":"YYYY-MM-DD", "mandates":[...], "cgt":[{"rows":[...],"T":{...}}]}
'use strict';
const fs = require('fs');
const vm = require('vm');

const html = fs.readFileSync(process.argv[2], 'utf8');
const lines = html.split('\n');

function balanced(text) {
  let n = 0;
  for (const ch of text) { if ('{[('.includes(ch)) n++; else if ('}])'.includes(ch)) n--; }
  return n === 0;
}
function grab(startRe) {
  const i = lines.findIndex(l => startRe.test(l));
  if (i < 0) throw new Error('Not found in beta: ' + startRe);
  let out = lines[i];
  let j = i;
  while (!balanced(out)) { j++; out += '\n' + lines[j]; }
  return out;
}

const names = [
  /^const STAGES=\[/, /^const TYPES=/, /^const DAY=/, /^const addDays=/, /^const parseD=/, /^const isoD=/, /^const revK=/,
  /^function plan\(m\)\{/, /^function status\(m\)\{/, /^const progress=/, /^const projGo=/,
  /^function stageAge\(m\)\{/, /^const ESCTO=/, /^function escalation\(m\)/, /^const CONN=\[/, /^const ISTAT=/,
  /^const PSTAGE=/, /^const PASK=/, /^function partnerStatus\(m\)/, /^const PROB0=/, /^const CPI_ASSUMED=/,
  /^const INV=/, /^function cgt\(rows,T\)\{/, /^function cgtReform\(rows,T\)\{/, /^const SEED=\[/,
];
const src = names.map(grab).join('\n');

const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const [y, mo, d] = input.today.split('-').map(Number);
const prelude = `const today=()=>new Date(${y},${mo - 1},${d});\n`;
const epilogue = `
const out={seed:SEED,prob0:PROB0,mandates:[],cgt:[]};
for(const m of INPUT.mandates){
  const p=plan(m),s=status(m),a=stageAge(m),pg=projGo(m);
  out.mandates.push({id:m.id,
    plan:{s:p.s.map(x=>[isoD(new Date(x[0])),isoD(new Date(x[1]))]),crit:p.crit,cp:p.cp,floatW:p.floatW},
    status:{k:s.k,t:s.t,late:s.late,ready:s.ready,due:s.due===undefined?null:s.due},
    progress:progress(m), projGo:isNaN(pg)?null:isoD(pg), revK:revK(m),
    stageAge:a?{days:a.days,sla:a.sla,over:a.over,started:a.started}:null,
    escalation:escalation(m),
    partner:m.goLive?partnerStatus(m):null});
}
for(const c of INPUT.cgt){out.cgt.push({today:cgt(c.rows,c.T),reform:cgtReform(c.rows,c.T)})}
OUT=out;`;
const ctx = { INPUT: input, OUT: null };
vm.createContext(ctx);
vm.runInContext(prelude + src + epilogue, ctx);
process.stdout.write(JSON.stringify(ctx.OUT));
