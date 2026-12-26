"""Regenerate the two searchable companion documents from data.json."""
from pathlib import Path
import collections,json
root=Path(__file__).resolve().parent
d=json.loads((root/'data.json').read_text(encoding='utf-8'))
deck,refs,risks=d['deck'],d['refs'],d['risks']
def link(k):
 name,href=refs[k]
 return f'[{name}]({href})' if href else name
def table(rows):
 out=[]
 for i,row in enumerate(rows):
  out.append('| '+' | '.join(str(z).replace('|',r'\|') for z in row)+' |')
  if i==0:out.append('|'+' --- |'*len(row))
 return '\n'.join(out)
def save(name,p):
 (root/name).write_text('\n\n'.join(p)+'\n',encoding='utf-8')
def heading(s):
 return '## '+str(s)
idx={k:j for j,k in enumerate(risks,1)}
p=['# 논문별 동작 원리와 실험 근거','영문 슬라이드의 표와 계산, 한국어 해설, 원문 위치를 모았다. 논문에서 측정한 값과 가상의 입력으로 계산한 예시를 구분해 읽는다. 각 항목의 끝에서 [검증할 문제](limitations.md)로 이동할 수 있다.',
'1–5쪽은 공통 사례, 6–29쪽은 핵심 논문, 30–40쪽은 관련 연구, 41–45쪽은 종합이다. 46쪽부터는 부록이다. [R14 후속 실험](limitations.md#method-'+str(idx['Relay R14'])+')은 별도로 정리했다.',
'## 원문 목록',table([['논문과 주제','화면에서 참조한 쪽']]+[[link(k),', '.join(str(j) for j,s in enumerate(deck,1) if k in s['refs'])] for k in refs if refs[k][1]])]
for j,s in enumerate(deck,1):
 k=s['key']
 p+=[heading(f'{j:02d} · {k} · '+s['title']),s['setup']]
 if s['rows']:p.append(table(s['rows']))
 p+=['**'+s['result']+'**',s['note'],s['cite'],' · '.join(link(q) for q in s['refs'])]
 if k in idx:p+=[f'[한계와 대조 실험](limitations.md#method-{idx[k]})']
save('evidence.md',p)
z=collections.Counter(a[0] for rows in risks.values() for a in rows)
p=['# 어떤 경우에 문제가 생기는가','관측은 각 연구가 보고한 현상, 범위는 결론을 적용할 수 있는 조건, 가설은 직접 검증해야 할 예상이다. 각 표의 마지막 열은 후속 실험 제안이다. 같은 원인이 여러 연구에서 반복될 수 있다.',
' · '.join(f'{k} {z[k]}건' for k in ('관측','범위','가설')), '[슬라이드별 설명과 원문](evidence.md)',
'  ·  '.join(f'[{k}](#method-{j})' for k,j in idx.items())]
for k,j in idx.items():
 p+=[f'<a id="method-{j}"></a>',heading(k)]
 pages=[(i,s) for i,s in enumerate(deck,1) if s['key']==k]
 if k=='Relay R14':
  p+=['*Verifiable KV Capacity Planning and Admission for Agent Workflows*, Relay R14, 2026년 12월 26일 미공개 연구 요약. 첫 세 행은 GPU 실측이고 마지막 행은 이산사건 모의실험이다. R6와 실험 조건 및 성공 판정이 다르다.']
 elif pages:
  p+=['슬라이드 '+', '.join(str(i) for i,_ in pages)+'쪽 · '+' · '.join(link(q) for q in dict.fromkeys(q for _,s in pages for q in s['refs']))]
 p+=[table([['분류','쟁점','관측 결과 또는 예상 조건','어떻게 검증할까']]+risks[k])]
save('limitations.md',p)
