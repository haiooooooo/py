(function (root) {
  'use strict';
  const days = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
  const times = ['07:30', '09:30', '14:00', '16:00', '19:00'];
  const stressCpt = {'00': .10, '01': .42, '10': .48, '11': .82};
  const riskCpt = {'000': .04, '001': .52, '010': .45, '011': .82, '100': .32, '101': .72, '110': .70, '111': .93};
  function posterior(e) {
    const s = stressCpt[`${+e.workload_high}${+e.sleep_low}`];
    return s * riskCpt[`1${+e.attendance_low}${+e.missed_high}`] + (1-s) * riskCpt[`0${+e.attendance_low}${+e.missed_high}`];
  }
  function assessRisk(x) {
    const e = {workload_high:x.credits >= 20, sleep_low:x.sleep_hours < 6.5, attendance_low:x.attendance_rate < .8, missed_high:x.missed_assignments >= 2};
    const probability=posterior(e);
    const contributions=Object.fromEntries(Object.entries(e).map(([k,v]) => [k,v ? Math.max(0, probability-posterior({...e,[k]:false})) : 0]));
    const recommendations={attendance_low:'Ưu tiên cải thiện chuyên cần và trao đổi với giảng viên về các buổi đã vắng.',missed_high:'Chia bài tập tồn thành các phần nhỏ và dành hai phiên để hoàn thành.',workload_high:'Trao đổi với cố vấn về khối lượng học hiện tại.',sleep_low:'Xem lại thời gian nghỉ ngơi và sắp xếp lịch học phù hợp.'};
    const ranked=Object.keys(contributions).filter(k=>contributions[k]>0).sort((a,b)=>contributions[b]-contributions[a]);
    return {probability,evidence:e,contributions,level:probability<.3?'Thấp':probability<.6?'Trung bình':'Cao',next_action:ranked.length?recommendations[ranked[0]]:'Duy trì kế hoạch và theo dõi lại vào tuần sau.'};
  }
  function passProbability(x, model) {
    const z=model.features.reduce((sum,k,i)=>sum+(x[k]-model.mean[i])/model.scale[i]*model.coefficient[i], model.intercept);
    return 1/(1+Math.exp(-z));
  }
  function astar(catalog, completed, target) {
    if(!catalog[target]) throw new Error('Môn mục tiêu không tồn tại.');
    const start=new Set(completed);
    for(const code of start) if(!catalog[code]) throw new Error('Môn đã hoàn thành không tồn tại.');
    const required=new Set(), visiting=new Set();
    function visit(code) {
      if(start.has(code) || required.has(code)) return;
      if(visiting.has(code)) throw new Error('Quan hệ tiên quyết có chu trình.');
      if(!catalog[code]) throw new Error('Mã tiên quyết không tồn tại.');
      visiting.add(code);catalog[code].prerequisites.forEach(visit);visiting.delete(code);required.add(code);
    }
    visit(target);
    const key=s=>[...s].sort().join('|');
    const h=s=>[...required].filter(c=>!s.has(c)).length;
    let serial=0,expanded=0;
    const queue=[{state:start,path:[],g:0,f:h(start),serial:serial++}];
    const best=new Map([[key(start),0]]);
    while(queue.length) {
      queue.sort((a,b)=>a.f-b.f || a.g-b.g || a.serial-b.serial);
      const n=queue.shift();
      if(n.g!==best.get(key(n.state))) continue;
      if(n.state.has(target)) return {path:n.path,cost:n.g,expanded,required:[...required].sort()};
      expanded++;
      const eligible=[...required].filter(c=>!n.state.has(c)&&catalog[c].prerequisites.every(p=>n.state.has(p))).sort((a,b)=>catalog[a].difficulty-catalog[b].difficulty || (a<b?-1:a>b?1:0));
      for(const c of eligible) {
        const state=new Set([...n.state,c]), g=n.g+1, k=key(state);
        if(g >= (best.get(k) ?? Infinity)) continue;
        best.set(k,g);queue.push({state,path:[...n.path,c],g,f:g+h(state),serial:serial++});
      }
    }
    throw new Error('Không có lộ trình phù hợp.');
  }
  function schedule(requests, slots, preference='evening', maxPerDay=2) {
    requests=requests.filter(r=>r.sessions>0);
    if(!requests.length) return {items:[],explored:0,score:0};
    if(new Set(requests.map(r=>r.code)).size!==requests.length) throw new Error('Mỗi môn chỉ xuất hiện một lần.');
    if(maxPerDay<1) throw new Error('Giới hạn phiên mỗi ngày phải dương.');
    const parsed=[...new Set(slots)].map(s=>{const [day,time]=s.split('@');if(!days.includes(day)||!times.includes(time))throw new Error('Khung giờ không hợp lệ.');return {day,time};}).sort((a,b)=>days.indexOf(a.day)-days.indexOf(b.day)||times.indexOf(a.time)-times.indexOf(b.time));
    const variables=requests.slice().sort((a,b)=>b.difficulty-a.difficulty||b.sessions-a.sessions||(a.code<b.code?-1:1)).flatMap(r=>Array.from({length:r.sessions},(_,i)=>({code:r.code,session:i+1,difficulty:r.difficulty,key:r.code+'#'+(i+1)})));
    if(parsed.length<variables.length) throw new Error('Không đủ khung giờ cho số phiên yêu cầu.');
    const daily=Object.fromEntries(days.map(day=>[day,parsed.filter(s=>s.day===day).length]));
    const capacity=Object.values(daily).reduce((sum,n)=>sum+Math.min(n,maxPerDay),0);
    if(variables.length>capacity) throw new Error('Số phiên vượt sức chứa của các ngày đã chọn. Hãy thêm ngày hoặc giảm môn.');
    if(requests.some(r=>r.sessions>Object.values(daily).filter(n=>n>0).length)) throw new Error('Một học phần cần nhiều ngày riêng hơn số ngày đang có.');
    const period={morning:['07:30','09:30'],afternoon:['14:00','16:00'],evening:['19:00']}[preference] || [];
    const score=(s,d)=>(period.includes(s.time)?4:0)+(d>=4&&['07:30','09:30'].includes(s.time)?2:0);
    const domains=Object.fromEntries(variables.map(v=>[v.key,parsed.slice().sort((a,b)=>score(b,v.difficulty)-score(a,v.difficulty)||days.indexOf(a.day)-days.indexOf(b.day)||times.indexOf(a.time)-times.indexOf(b.time))]));
    const assigned=new Map(),used=new Set(),dayCount={};let explored=0;
    function allowed(v,s){return !used.has(s.day+'@'+s.time)&&(dayCount[s.day]||0)<maxPerDay && ![...assigned.values()].some(a=>a.code===v.code && a.day===s.day);}
    function search(){
      explored++;
      if(assigned.size===variables.length)return true;
      const pairs=variables.filter(v=>!assigned.has(v.key)).map(v=>({v,d:domains[v.key].filter(s=>allowed(v,s))}));
      if(pairs.some(p=>!p.d.length))return false;
      pairs.sort((a,b)=>a.d.length-b.d.length||b.v.difficulty-a.v.difficulty||(a.v.code<b.v.code?-1:a.v.code>b.v.code?1:a.v.session-b.v.session));
      const {v,d}=pairs[0];
      for(const s of d){
        assigned.set(v.key,{...s,code:v.code,session:v.session});used.add(s.day+'@'+s.time);dayCount[s.day]=(dayCount[s.day]||0)+1;
        if(search())return true;
        assigned.delete(v.key);used.delete(s.day+'@'+s.time);dayCount[s.day]--;
      }
      return false;
    }
    if(!search()) throw new Error('Không tìm thấy lịch thỏa ràng buộc. Hãy thêm ngày rảnh hoặc giảm số phiên.');
    const items=[...assigned.values()].sort((a,b)=>days.indexOf(a.day)-days.indexOf(b.day)||times.indexOf(a.time)-times.indexOf(b.time));
    return {items,explored,score:items.reduce((s,a)=>s+score(a,requests.find(r=>r.code===a.code).difficulty),0)};
  }
  const api={assessRisk,passProbability,astar,schedule,days,times};
  if(typeof module==='object'&&module.exports)module.exports=api;
  root.SmartPlan=api;
})(typeof globalThis==='object'?globalThis:this);
