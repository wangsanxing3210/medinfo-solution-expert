#!/usr/bin/env python3
"""Offline checks for the canonical source tree; no third-party dependencies."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = 'medinfo-solution-expert'


def validate(root=ROOT):
    root = Path(root)
    errors = []
    def check(ok, message):
        if not ok:
            errors.append(message)
    try:
        version = (root/'VERSION').read_text(encoding='utf-8').strip()
        check(bool(re.fullmatch(r'\d+\.\d+\.\d+', version)), 'Invalid VERSION')
        for name in ('README.md', 'CHANGELOG.md', 'LICENSE', 'PROVENANCE.md',
                     'agents/openai.yaml', 'docs/RELEASING.md', '.github/workflows/ci.yml',
                     'scripts/score_audit.py', 'scripts/build_workbuddy.py', 'scripts/validate_bundle.py',
                     'tests/test_score.py', 'tests/scenario-regression.md', 'tests/test_project_checks.py',
                     'scripts/check_budget.py', 'scripts/check_trace.py', 'assets/budget-check-example.json', 'assets/trace-check-example.json',
                     'assets/medinfo-budget-workbook-v3.4.0.xlsx', 'scripts/check_evidence.py', 'scripts/check_bid.py',
                     'tests/test_evidence_bid.py', 'assets/evidence-check-example.json', 'assets/bid-check-example.json'):
            check((root/name).is_file(), 'Missing source file: '+name)
        skill = (root/'SKILL.md').read_text(encoding='utf-8')
        match = re.match(r'\A---\n(.*?)\n---\n', skill, re.S)
        check(bool(match), 'Missing SKILL.md frontmatter')
        if match:
            meta = dict(line.split(':',1) for line in match.group(1).splitlines() if ':' in line)
            check(set(meta)=={'name','description'}, 'Unexpected canonical frontmatter fields')
            check(meta.get('name','').strip()==NAME, 'Skill name mismatch')
            check(0<len(meta.get('description','').strip())<=1024, 'Invalid description length')
        for ref in re.findall(r'`((?:references|assets|scripts)/[^`\s]+\.(?:md|py|json|xlsx))`', skill):
            check((root/ref).is_file(), 'Missing resource: '+ref)
        check(version in skill, 'SKILL heading version mismatch')
        check(f'version-{version}-' in (root/'README.md').read_text(encoding='utf-8'), 'README version badge mismatch')
        check(f'## v{version} ' in (root/'CHANGELOG.md').read_text(encoding='utf-8').splitlines()[0], 'CHANGELOG version mismatch')
        check(f'v{version}' in (root/'PROVENANCE.md').read_text(encoding='utf-8'), 'Provenance version mismatch')
        check((root/f'docs/RELEASE-v{version}.md').is_file(), 'Release notes missing')
        adapter = root/'integrations/workbuddy'
        m = json.loads((adapter/'.codebuddy-plugin/plugin.json').read_text(encoding='utf-8'))
        check(m['version']==version, 'Adapter version mismatch')
        check(m['name']==NAME and m['agentName']==NAME, 'Adapter identity mismatch')
        check(m['homepage']=='https://github.com/wangsanxing3210/medinfo-solution-expert', 'Source homepage mismatch')
        check(m['license']=='MIT', 'Adapter license mismatch')
        for name in [*m['agents'],m['avatar']]:
            check((adapter/name).is_file(), 'Adapter asset missing: '+name)
        check(m['skills']==[f'./skills/{NAME}'], 'Adapter skill path mismatch')
        for base in ('references','assets'):
            for p in (root/base).glob('*.md'):
                if p.name=='policy-ledger.md':
                    continue
                text=p.read_text(encoding='utf-8')
                for bad in ('WS/T 798-2022','WS/T 826-2023','WS/T 855-2024','WS/T 856-2024','WS/T 855-856-2024'):
                    check(bad not in text, 'Known mismatched identifier: '+str(p.relative_to(root)))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(str(exc))
    return errors

if __name__=='__main__':
    errors=validate()
    print(json.dumps({'source_checks':'FAIL' if errors else 'PASS','errors':errors,
        'limitation':'Static source checks only; not platform approval or policy verification.'},ensure_ascii=False,indent=2))
    sys.exit(bool(errors))
