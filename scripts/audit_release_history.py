"""Read-only full-history privacy audit. Prints locators, never suspicious values."""
import subprocess,json,re,zipfile,io,csv,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.verify_release import private_text
def audit():
    commits=subprocess.check_output(['git','rev-list','--all'],text=True).splitlines();objects={}
    for commit in commits:
     for line in subprocess.check_output(['git','ls-tree','-r','--long',commit],text=True).splitlines():
      meta,name=line.split('\t',1);mode,kind,oid,size=meta.split()
      assert kind=='blob'
      entry=objects.setdefault(oid,{'size':int(size),'paths':set(),'commits':set()});entry['paths'].add(name);entry['commits'].add(commit)
    findings=[];largest=[]
    for commit in commits:
     if private_text(subprocess.check_output(['git','cat-file','commit',commit])):findings.append(dict(kind='private_commit_metadata',commit=commit))
    for oid,item in objects.items():
     paths=sorted(item['paths']);data=subprocess.check_output(['git','cat-file','blob',oid]);assert len(data)==item['size']
     def check_text(text,part):
      if private_text(text):findings.append(dict(kind='private_path_or_credential',blob=oid,path=paths[0],part=part))
     for name in paths:
      p=Path(name)
      if p.parts[0]=='private' or p.suffix.lower() in {'.gz','.parquet','.pkl','.pickle','.joblib','.npy','.npz','.arrow','.feather'}:findings.append(dict(kind='forbidden_payload',blob=oid,path=name))
      if item['size']>10*1024*1024:findings.append(dict(kind='oversized',blob=oid,path=name,size=item['size']))
     name=paths[0];suffix=Path(name).suffix.lower()
     if suffix in {'.py','.mjs','.md','.json','.csv','.txt','.yml','.yaml'}:
      check_text(data,'text')
     if suffix=='.ipynb':
      notebook=json.loads(data)
      for i,c in enumerate(notebook['cells']):
       check_text(''.join(c.get('source',[])).encode(),f'cell-{i}-source')
       for j,out in enumerate(c.get('outputs',[])):
        for kind,value in out.get('data',{}).items():
         if kind.startswith('text/'):check_text(''.join(value).encode(),f'cell-{i}-output-{j}')
        if 'text' in out:check_text(''.join(out['text']).encode(),f'cell-{i}-stream-{j}')
     if suffix=='.csv':
      header=next(csv.reader(io.StringIO(data.decode())),[])
      if set(header)&{'loan_id','member_id','application_id','id','issue_d','loan_status'}:findings.append(dict(kind='possible_individual_records',blob=oid,path=name,columns=header))
     if suffix=='.pdf':
      result=subprocess.run(['pdftotext','-','-'],input=data,capture_output=True,check=True);check_text(result.stdout,'pdf-text')
      metadata=subprocess.run(['pdfinfo','-'],input=data,capture_output=True,check=True);check_text(metadata.stdout,'pdf-metadata')
     if suffix=='.png':
      from PIL import Image
      image=Image.open(io.BytesIO(data));check_text(json.dumps(image.info,default=str).encode(),'png-metadata')
     if suffix=='.pptx':
      with zipfile.ZipFile(io.BytesIO(data)) as deck:
       for part in deck.namelist():
        if part.endswith(('.xml','.rels')):check_text(deck.read(part),part)
        if part.endswith('.xlsx'):
         with zipfile.ZipFile(io.BytesIO(deck.read(part))) as book:
          for member in book.namelist():
           if member.endswith(('.xml','.rels')):check_text(book.read(member),part+':'+member)
     largest.append((item['size'],name))
    report=dict(status='FAIL' if findings else 'PASS',commits=len(commits),scope='Every reachable commit and unique tracked blob across all refs. Text, notebook sources and text outputs, PDF text and metadata, PNG metadata, PowerPoint XML and embedded worksheet XML. CSV headers reviewed for row-level fields. Filename and size checks cover every historical version. Chart content is covered by numerical and rendering validation, not general-purpose OCR.',unique_blobs=len(objects),findings=findings,largest_files=sorted(largest,reverse=True)[:10])
    return report

if __name__=='__main__':
    result=audit();print(json.dumps(result,indent=2))
    if result['findings']:raise SystemExit(1)
