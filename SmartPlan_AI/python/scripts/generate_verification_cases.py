"""Regenerate Python reference cases for the JavaScript parity checks."""
import itertools
import json
from pathlib import Path
import sys
import joblib
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from smartplan.catalog import load_catalog
from smartplan.astar import astar_learning_path
from smartplan.bayes import assess_risk
from smartplan.csp import StudyRequest,build_study_schedule

def main():
    catalog=load_catalog(ROOT/'data/courses.csv')
    cases={'paths':[],'profiles':[],'schedules':[]}
    for completed in [[],['PRG101','MAT101','STA101'],['ML301'],['AI201','STA101'],['CV401']]:
        for target in ['AI201','CV401','CAP401']:
            r=astar_learning_path(catalog,completed,target)
            cases['paths'].append(dict(completed=completed,target=target,path=list(r.ordered_courses),expanded=r.expanded_states,cost=r.total_cost))
    model=joblib.load(ROOT/'artifacts/pass_model.joblib')
    for w,l,a,m in itertools.product([False,True],repeat=4):
        x=dict(attendance_rate=.78 if a else .92,self_study_hours=9,prior_gpa=2.8,failed_courses=1,missed_assignments=2 if m else 0,sleep_hours=6 if l else 7.2,credits=21 if w else 17,commute_minutes=45)
        r=assess_risk(**{k:x[k] for k in ['attendance_rate','sleep_hours','missed_assignments','credits']})
        cases['profiles'].append(dict(input=x,probability=r.probability,contributions=r.contributions,**{'pass':float(model.predict_proba(pd.DataFrame([x]))[0,1])}))
    for selected in [['AI201','STA101','WEB201'],['AI201','STA101','WEB201','ML301']]:
        slots=[d+'@'+t for d in ['T2','T3','T4','T5','T6'] for t in ['07:30','09:30','14:00','16:00','19:00']]
        for preference in ['morning','afternoon','evening']:
            requests=[StudyRequest(c,min(catalog[c].weekly_sessions,2),catalog[c].difficulty) for c in selected]
            r=build_study_schedule(requests,slots,preferred_period=preference)
            cases['schedules'].append(dict(requests=[dict(code=q.course_code,sessions=q.sessions,difficulty=q.difficulty) for q in requests],slots=slots,preference=preference,items=[dict(code=i.course_code,session=i.session_number,day=i.day,time=i.time) for i in r.items],explored=r.explored_nodes,score=r.preference_score))
    out=ROOT.parent/'results/algorithm_cases.json'
    out.write_text(json.dumps(cases,ensure_ascii=False,indent=2),encoding='utf-8')
    print('algorithm_cases.json: 15 paths, 16 profiles, 6 schedules')

if __name__=='__main__':
    main()
