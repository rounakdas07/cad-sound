import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
query='https://clinicaltrials.gov/api/v2/studies?query.term=%22CADScor%22+OR+%22CAD-det%22+OR+%22CADence+system%22+OR+%22heart+sound%22+OR+%22phonoCardiography%22+OR+%22coronary+sound%22+OR+%22acoustic%22&countTotal=true&pageSize=1000&fields=BriefSummary%2CNCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Coronary+Artery+Disease+OR+Chest+Pain+OR+Coronary+Stenosis'
registry=json.loads(get(query))
studies=registry['studies']
assert len(studies)==registry['totalCount'] and 'nextPageToken' not in registry, 'Split a result above 1,000 records before comparing.'
src=[('ClinicalTrials.gov structured records',query)]
seen=set()
discard=collections.Counter()
rows=[]
def match(pattern,text):
    return re.search(pattern,text,re.I) is not None
def join(values):
    return ' | '.join(dict.fromkeys(s.strip() for s in values if s.strip()))
def bad(test,reason):
    if test:discard[reason]+=1
    return test
def count(col,value='Yes'):
    return sum(r[col]==value for r in rows)
def finish(cols,method,scope,order,actions,headline,summary):
    summarise('Registry records',len(studies),discard,rows,cols+['Source URL'],src,method,scope,order,actions,headline,summary,'All searches used the US National Library of Medicine registry. Terms can miss synonyms. Each NCT identifier counts once. The query returns live records that may change after this extract.')
for study in studies:
    p=study['protocolSection']
    ids=p['identificationModule']
    n=ids['nctId']
    t=ids.get('briefTitle','').strip()
    st=p['statusModule']
    if bad(n in seen,'Duplicate identifier') or bad(not t or st.get('studyFirstPostDateStruct',{}).get('date','9999')>'2026-12-16','Missing title or not posted by 16 December 2026'):continue
    seen.add(n)
    link='https://clinicaltrials.gov/study/'+n
    c=join(p.get('conditionsModule',{}).get('conditions',[]))
    ivs=p.get('armsInterventionsModule',{}).get('interventions',[])
    iv=join(u['name'] for u in ivs)
    types=join(u['type'] for u in ivs)
    body=join([t,c,iv])
    sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name']
    des=p.get('designModule',{})
    size=des.get('enrollmentInfo',{})
    age=p.get('eligibilityModule',{})
    om=p.get('outcomesModule',{})
    first=om.get('primaryOutcomes',[])
    measures=first+om.get('secondaryOutcomes',[])
    ms=join(a.get('measure','') for a in measures)
    abstract=p.get('descriptionModule',{}).get('briefSummary','')
    text=join([body,abstract,ms])
    if bad(not match(r'coronary (?:artery (?:disease|stenosis)|arterial|stenosis|lesion|disease)|\bcad\b|cadscor|cadence|cad.det',t),'Title does not specify a coronary target or named coronary device'):continue
    acoustic=r'cadscor|cadence|cad.det|heart sounds?|acoustic(?:ally)? (?:signal|signature|record|diagnos|detect|data|based|device|sensor)|phonocardiogra'
    if bad(not match(acoustic,join([t,iv,abstract])),'No coronary sound method or named acoustic system'):continue
    if bad(not size.get('count') or st['overallStatus']=='WITHDRAWN','Zero, unknown enrolment or withdrawn'):continue
    if bad(not ms,'No explicit outcome measures'):continue
    references=[('CT',r'\bCCTA\b|\bCTA\b|(?:CT|computed tomograph\w*)[- ]+(?:coronary )?angiogra'),('Invasive',r'\bICA\b|invasive coronary angio|catheteri[sz]ation'),('Flow reserve',r'\bFFR\b|fractional flow reserve')]
    refs=[label for label,exp in references if match(exp,text)]
    if not refs and match('angiogra',text):refs.append('Angiography, route unspecified')
    metrics=[word for word in ['accuracy','sensitivity','specificity','predictive value','area under','AUC'] if match(r'\b'+word+r'\b',ms)]
    rows.append([n,t,int(bool(refs))+int(bool(metrics)),', '.join(refs) or 'No match',', '.join(metrics) or 'No match',size['count'],size['type'].lower(),st['overallStatus'].replace('_',' ').lower(),ms,link])
rows.sort(key=lambda r:(-r[2],r[6]!='actual',-r[5],r[0]))
assert len(rows)>=10
finish(['Trial','Coronary study','Signals','Reference wording','Accuracy terms in outcomes','Enrolment','Count type','Status','Outcome names'],
'The search covered coronary disease, chest pain and stenosis. Titles had to identify a coronary target or coronary device. The title, intervention or summary had to name an acoustic approach or a CADScor, CADence or CAD-det system. We excluded withdrawn or zero enrolment records. Reference terms were checked across these fields, conditions and outcome names. Accuracy terms were checked only in primary and secondary outcome names.',
'These are mentions. A scan may only be part of the background or an entry criterion. Terms can be absent even when a procedure was used. CT means computed tomography. Accuracy terms include accuracy, sensitivity, specificity, predictive value and area under a curve (AUC). Read the protocol before using any reference test or definition of disease. Nothing here compares device accuracy.',
'One point for an angiography or flow reserve term and one for a named accuracy term. Ties favour actual enrolment, larger counts and then the ID.',
[f'{rows[0][0]} · Check the CADScor comparison separately. Other accuracy endpoints in this study concern different imaging methods.',
 f'{rows[1][0]} · Compare the sensitivity and specificity definitions and check which patients had CT or standard angiography.',
 f'{rows[2][0]} · Review how this smaller planned study separates accuracy from patch wearability. Its enrolment is an estimate.'],
f'{count(2,2)} of {len(rows)} coronary sound studies name both a comparison method and an accuracy measure',
f'Angiography or a flow reserve measure appears in {sum(r[3]!="No match" for r in rows)} records. In {sum(r[4]!="No match" for r in rows)}, a main or secondary outcome explicitly names an accuracy measure. The overlap gives a short reading list for a team deciding how to document a comparison of a chest sensor with imaging.')
