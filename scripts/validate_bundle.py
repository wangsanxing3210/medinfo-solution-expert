#!/usr/bin/env python3
"""Static WorkBuddy package checks; no network or nonstandard dependencies."""
import json, re, struct, sys
from pathlib import Path

def main():
    root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else next((p for p in Path(__file__).resolve().parents if (p/'.codebuddy-plugin/plugin.json').is_file()),Path.cwd())
    errors=[]; warnings=[]
    def check(ok,msg):
        if not ok: errors.append(msg)
    def rel(v):
        p=(root/v).resolve()
        if root not in p.parents: raise ValueError('Path outside plugin: '+v)
        return p
    try:
        m=json.loads((root/'.codebuddy-plugin/plugin.json').read_text(encoding='utf-8'))
        required=['name','version','description','author','agents','agentName','expertType','displayName','profession','displayDescription','avatar','categoryId','defaultInitPrompt','plugin','tags','quickPrompts']
        check(all(k in m for k in required),'Missing manifest fields')
        check(bool(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',m['name'])),'Invalid name')
        check(bool(re.fullmatch(r'\d+\.\d+\.\d+',m['version'])),'Invalid version')
        check(m['expertType']=='agent' and m['name']==m['plugin'],'Inconsistent type or plugin')
        check(len(m['tags'])==len(m['quickPrompts'])==3,'Expected 3 tags/prompts')
        check(m['defaultInitPrompt']==m['quickPrompts'][0],'Init prompt differs')
        check(40<=len(m['displayDescription']['zh'])<=50,'Chinese display description outside 40-50 chars')
        for value in [m['displayName'],m['profession'],m['displayDescription'],m['defaultInitPrompt'],*m['tags'],*m['quickPrompts']]: check(all(isinstance(value.get(k),str) and value[k].strip() for k in ('zh','en')),'Missing bilingual metadata')
        check(bool(m['author'].get('name')),'Missing author name')
        if not m['author'].get('email'): warnings.append('Original author email absent; marketplace submission may require it; do not invent.')
        agent_paths=[rel(x) for x in m['agents']]; check(all(x.is_file() for x in agent_paths),'Agent file missing')
        a=next(p for p in agent_paths if p.stem==m['agentName']); at=a.read_text(encoding='utf-8'); check(bool(re.search(r'^name:\s*'+re.escape(a.stem)+r'\s*$',at,re.M)),'Agent name mismatch')
        check(len(m['skills'])==1,'Expected one skill directory'); s=rel(m['skills'][0]); sf=s/'SKILL.md'; text=sf.read_text(encoding='utf-8'); check(bool(re.search(r'^name:\s*'+re.escape(s.name)+r'\s*$',text,re.M)),'Skill name mismatch')
        check(bool(re.search(r'^description:\s*\S',text,re.M)),'Missing skill description'); check(s.name in at,'Agent missing skill binding')
        front=text.split('---',2)[1]
        expected={'version':m['version'],'display_name':m['displayName']['zh'],'display_name_en':m['displayName']['en'],'description_zh':m['displayDescription']['zh'],'description_en':m['displayDescription']['en']}
        for key,value in expected.items():
            found=re.search(r'^'+key+r':\s*(.+)$',front,re.M)
            check(bool(found) and json.loads(found.group(1))==value,'Skill metadata mismatch: '+key)
        for path in re.findall(r'`((?:references|assets|scripts)/[^`\s]+\.(?:md|py|json|xlsx))`',text): check((s/path).is_file(),'Missing referenced resource '+path)
        av=rel(m['avatar']); data=av.read_bytes(); check(data[:8]==b'\x89PNG\r\n\x1a\n','Avatar not PNG'); check(struct.unpack('>II',data[16:24])==(512,512),'Avatar not 512x512'); check(len(data)<=500000,'Avatar exceeds 500KB')
        check((root/'README.md').is_file(),'Root README missing')
        check(len(list(s.rglob('SKILL.md')))==1,'Unexpected nested skill')
        # Active legacy material must not retain the known bad identifiers.
        for folder in ('references','assets'):
            for p in (s/folder).glob('*.md'):
                if p.name=='policy-ledger.md': continue
                t=p.read_text(encoding='utf-8')
                for bad in ('WS/T 798-2022','WS/T 826-2023','WS/T 855-2024','WS/T 856-2024','WS/T 855-856-2024'):
                    check(bad not in t,'Known mismatched identifier in '+str(p.relative_to(s)))
        for p in root.rglob('*'):
            check(not p.is_symlink(),'Symlink prohibited: '+str(p))
    except (OSError,ValueError,KeyError,TypeError,StopIteration,struct.error) as e: errors.append(str(e))
    print(json.dumps({'static_checks':'PASS' if not errors else 'FAIL','errors':errors,'warnings':warnings,'limitation':'Not a WorkBuddy import, LLM regression, or policy compliance test.'},ensure_ascii=False,indent=2))
    return 1 if errors else 0
if __name__=='__main__': sys.exit(main())
