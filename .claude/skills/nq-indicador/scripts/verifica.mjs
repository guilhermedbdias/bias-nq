import v from 'pinescript-v6-validator';import fs from 'fs';
for(const f of process.argv.slice(2)){const e=v.validatePineScript(fs.readFileSync(f,'utf8'));console.log(f,e.length);for(const x of e.slice(0,40))console.log(x.severity,x.line+':'+x.column,x.message)}
