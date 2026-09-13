'use strict';
const S=SmartPlan,D=SMARTPLAN_DATA;
const catalog=Object.fromEntries(D.courses.map(c=>[c.code,c]));
const defaults={attendance_rate:.78,self_study_hours:9,prior_gpa:2.8,failed_courses:1,missed_assignments:2,sleep_hours:6,credits:21,commute_minutes:45};
const stable={attendance_rate:.92,self_study_hours:14,prior_gpa:3.25,failed_courses:0,missed_assignments:0,sleep_hours:7.2,credits:17,commute_minutes:25};
let profile={...defaults};
const fields=[['attendance_rate','Chuyên cần',50,100,1,'%',100],['self_study_hours','Tự học mỗi tuần',1,28,1,' giờ',1],['prior_gpa','GPA trước đó',1,4,.05,'',1],['missed_assignments','Bài tập trễ',0,6,1,' bài',1],['sleep_hours','Ngủ trung bình',4,9,.1,' giờ',1],['credits','Khối lượng học',9,24,1,' tín chỉ',1],['failed_courses','Môn từng không đạt',0,4,1,' môn',1],['commute_minutes','Di chuyển mỗi ngày',0,120,5,' phút',1]];
const $=id=>document.getElementById(id), fmt=(x,n=2)=>x.toLocaleString('vi-VN',{minimumFractionDigits:n,maximumFractionDigits:n});
function buildInputs(){
  $('inputs').replaceChildren();
  fields.forEach(([key,label,min,max,step,suffix,mult])=>{
    const wrap=document.createElement('label');
    wrap.innerHTML=`<span class="range-label"><span>${label}</span><output id="value-${key}"></output></span><input type="range" id="input-${key}" aria-label="${label}" min="${min}" max="${max}" step="${step}">`;
    $('inputs').append(wrap);$('input-'+key).addEventListener('input',e=>{profile[key]=Number(e.target.value)/mult;updateRisk();});
  });updateRisk();
}
function updateRisk(){
  fields.forEach(([key,label,min,max,step,suffix,mult])=>{$('input-'+key).value=profile[key]*mult;$('value-'+key).textContent=fmt(profile[key]*mult,step<1?2:0)+suffix;});
  const r=S.assessRisk(profile),p=S.passProbability(profile,D.model);
  $('risk-value').textContent=fmt(r.probability*100)+'%';$('risk-level').textContent='Rủi ro '+r.level.toLowerCase();$('risk-level').className='level '+(r.level==='Cao'?'high':r.level==='Thấp'?'low':'');
  $('pass-value').textContent=fmt(p*100)+'%';$('next-action').textContent=r.next_action;
  const labels={workload_high:'Khối lượng học',sleep_low:'Thời gian ngủ',attendance_low:'Chuyên cần',missed_high:'Bài tập trễ'};
  $('factors').innerHTML=Object.entries(r.contributions).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<p><span>${labels[k]}</span><b>−${fmt(v*100)} điểm %</b></p>`).join('');
}
function checked(id){return [...$(id).querySelectorAll('input:checked')].map(e=>e.value);}
function buildChecks(id,entries,selected,callback){
  entries.forEach(([value,title])=>{const label=document.createElement('label');label.title=title;const input=document.createElement('input');input.type='checkbox';input.value=value;input.checked=selected.includes(value);input.addEventListener('change',callback);label.append(input,document.createTextNode(value));$(id).append(label);});
}
function updatePath(){
  try{const p=S.astar(catalog,checked('completed'),$('target').value);$('path-stat').textContent=`${p.cost} môn · ${p.expanded} trạng thái`;
    $('path-output').innerHTML=p.path.map((code,i)=>`<li><span>${i+1}</span><div><strong>${code}</strong>${catalog[code].name}</div></li>`).join('');
    $('path-note').textContent=p.path.length?'Thứ tự thỏa các học phần tiên quyết. Học phần đã hoàn thành được công nhận và không cần học lại.':'Mục tiêu đã hoàn thành; không cần bổ sung học phần.';
  }catch(e){$('path-stat').textContent='Không có kết quả';$('path-output').replaceChildren();$('path-note').textContent=e.message;}
}
function updateSchedule(){
  const selected=checked('schedule-courses'),day=checked('days');
  try{const r=S.schedule(selected.map(code=>({code,sessions:Math.min(catalog[code].weekly_sessions,2),difficulty:catalog[code].difficulty})),day.flatMap(d=>S.times.map(t=>d+'@'+t)),$('preference').value);
    $('schedule-stat').textContent=`${r.items.length} phiên · ${r.explored} nút`;
    if(!selected.length){$('schedule-output').innerHTML='<p class="empty">Chọn học phần cần ôn để xếp lịch.</p>';return;}
    $('schedule-output').innerHTML='<table class="week-grid"><thead><tr><th>Giờ</th>'+S.days.map(d=>`<th>${d}</th>`).join('')+'</tr></thead><tbody>'+S.times.map(time=>'<tr><td class="time">'+time+'</td>'+S.days.map(day=>{const item=r.items.find(i=>i.day===day&&i.time===time);return '<td>'+(item?`<div class="session"><b>${item.code}</b><small>Phiên ${item.session}</small></div>`:'')+'</td>';}).join('')+'</tr>').join('')+'</tbody></table>';
  }catch(e){$('schedule-stat').textContent='Cần điều chỉnh';$('schedule-output').innerHTML='';const p=document.createElement('p');p.className='error';p.textContent=e.message;$('schedule-output').append(p);}
}
function buildEvaluation(){
  const m=D.evaluation.metrics['Logistic Regression'];$('metrics').innerHTML=[['Accuracy',m.accuracy],['Precision',m.precision],['F1',m.f1],['ROC-AUC',m.roc_auc]].map(([k,v])=>`<div class="metric"><small>${k}</small><strong>${fmt(v,4)}</strong></div>`).join('');
  $('evaluation-table').innerHTML='<thead><tr><th>Mô hình</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th><th>AUC</th></tr></thead><tbody>'+Object.entries(D.evaluation.metrics).map(([k,v])=>`<tr class="${k===D.evaluation.deployed_model?'chosen':''}"><td>${k}</td>${['accuracy','precision','recall','f1','roc_auc'].map(a=>'<td>'+fmt(v[a],4)+'</td>').join('')}</tr>`).join('')+'</tbody>';
  const c=D.evaluation.confusion_matrix;$('confusion').innerHTML=`<tr><th>Thực tế</th><th>Dự báo 0</th><th>Dự báo 1</th></tr><tr><th>Không đạt 0</th><td>${c[0][0]}</td><td>${c[0][1]}</td></tr><tr><th>Đạt 1</th><td>${c[1][0]}</td><td>${c[1][1]}</td></tr>`;
}
$('default-profile').addEventListener('click',()=>{profile={...defaults};updateRisk();});$('stable-profile').addEventListener('click',()=>{profile={...stable};updateRisk();});
D.courses.forEach(c=>{const o=document.createElement('option');o.value=c.code;o.textContent=c.code+' · '+c.name;$('target').append(o);});$('target').value='CAP401';$('target').addEventListener('change',updatePath);
buildChecks('completed',D.courses.map(c=>[c.code,c.name]),['PRG101','MAT101','STA101'],updatePath);
buildChecks('schedule-courses',D.courses.map(c=>[c.code,c.name]),['AI201','STA101','WEB201'],updateSchedule);
buildChecks('days',S.days.map(d=>[d,d]),['T2','T3','T4','T5','T6'],updateSchedule);$('preference').addEventListener('change',updateSchedule);
buildInputs();updatePath();updateSchedule();buildEvaluation();
