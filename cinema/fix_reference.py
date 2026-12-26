"""Correct the citation for the SOSP 2021 paper on page 62, including the PDF footer."""
from pathlib import Path
import fitz
old='Guo et al., SOSP 2021, abstract'
new='Chen et al., SOSP 2021, abstract'
for f in ['MSRA26.html','data.json','evidence.md','limitations.md','appendix.py']:
 p=Path(f)
 if p.exists() and old in p.read_text():p.write_text(p.read_text().replace(old,new))
assert new in Path('MSRA26.html').read_text()
p=Path('MSRA26.pdf')
doc=fitz.open(p)
page=doc[61]
if old in page.get_text():
 rect=page.search_for(old)[0]
 span=next(s for b in page.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if 'Guo' in s['text'])
 page.add_redact_annot(rect,fill=False)
 page.apply_redactions(images=0,graphics=0)
 page.insert_text(span['origin'],new,fontsize=span['size'],fontname='helv',color=fitz.sRGB_to_pdf(span['color']))
 doc.save('corrected.pdf',garbage=4,deflate=True)
 doc.close()
 Path('corrected.pdf').replace(p)
doc=fitz.open(p)
assert len(doc)==63 and new in doc[61].get_text()
print('Verified the corrected Forerunner reference on page 62.')

