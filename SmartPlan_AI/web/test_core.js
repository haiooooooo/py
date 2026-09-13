// Run with Node.js from the project root: node web/test_core.js
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const S=require('./core.js');require('./data.js');
const D=globalThis.SMARTPLAN_DATA;
const cases=JSON.parse(fs.readFileSync(path.join(__dirname,'../results/algorithm_cases.json'),'utf8'));
const catalog=Object.fromEntries(D.courses.map(c=>[c.code,c]));
let count=0;
for(const c of cases.paths){const r=S.astar(catalog,c.completed,c.target);assert.deepEqual(r.path,c.path);assert.equal(r.cost,c.cost);assert.equal(r.expanded,c.expanded);count++;}
for(const c of cases.profiles){const r=S.assessRisk(c.input);assert.ok(Math.abs(r.probability-c.probability)<1e-12);for(const k in c.contributions)assert.ok(Math.abs(r.contributions[k]-c.contributions[k])<1e-12);assert.ok(Math.abs(S.passProbability(c.input,D.model)-c.pass)<1e-7);count++;}
for(const c of cases.schedules){const r=S.schedule(c.requests,c.slots,c.preference);assert.deepEqual(r.items,c.items);assert.equal(r.explored,c.explored);assert.equal(r.score,c.score);count++;}
assert.throws(()=>S.schedule([{code:'A',sessions:2,difficulty:3}],['T2@07:30','T2@19:00']));count++;
assert.throws(()=>S.schedule([{code:'A',sessions:2,difficulty:3},{code:'B',sessions:2,difficulty:3},{code:'C',sessions:1,difficulty:3}],['T2@07:30','T2@09:30','T2@14:00','T3@07:30','T3@09:30']));count++;
assert.deepEqual(S.schedule([],[]).items,[]);count++;
console.log(`${count} cases passed: 15 A*, 16 Bayes/ML, 6 CSP, 3 boundary cases.`);
