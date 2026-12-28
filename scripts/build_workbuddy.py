#!/usr/bin/env python3
"""Build a WorkBuddy ZIP from the one canonical Skill source. Python 3.10+."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from validate_source import validate, ROOT, NAME


def build(output_dir, root=ROOT):
    root=Path(root).resolve()
    errors=validate(root)
    if errors:
        raise ValueError('; '.join(errors))
    version=(root/'VERSION').read_text(encoding='utf-8').strip()
    adapter=root/'integrations/workbuddy'
    output_dir=Path(output_dir).resolve()
    output_dir.mkdir(parents=True,exist_ok=True)
    archive=output_dir/f'{NAME}-v{version}-workbuddy-expert.zip'
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)/NAME
        stage.mkdir()
        for dirname in ('.codebuddy-plugin','agents','avatars'):
            shutil.copytree(adapter/dirname,stage/dirname)
        shutil.copy2(adapter/'README.md',stage/'README.md')
        skill=stage/'skills'/NAME
        skill.mkdir(parents=True)
        for name in ('SKILL.md','LICENSE','CHANGELOG.md','PROVENANCE.md'):
            shutil.copy2(root/name,skill/name)
        (skill/'README.md').write_text(f'# {NAME} v{version}\n\n本目录为 WorkBuddy 自动构建的技能。原始源码：https://github.com/wangsanxing3210/medinfo-solution-expert 。作者 Michael；MIT 许可见 LICENSE，来源见 PROVENANCE.md。业务规则见 SKILL.md。\n\n本地评分：`python scripts/score_audit.py assets/audit-input-example.json`；预算复算：`python scripts/check_budget.py assets/budget-check-example.json`；追溯检查：`python scripts/check_trace.py assets/trace-check-example.json`；证据元数据：`python scripts/check_evidence.py assets/evidence-check-example.json`；招标矩阵：`python scripts/check_bid.py assets/bid-check-example.json`；Excel预算工作簿在assets目录；单元测试：`python -m unittest discover -s tests -p "test_*.py"`。未在真实客户端完成导入及模型回归。\n',encoding='utf-8')
        for dirname in ('assets','references'):
            shutil.copytree(root/dirname,skill/dirname,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.DS_Store'))
        for dirname,names in {'scripts':('score_audit.py','check_budget.py','check_trace.py','check_evidence.py','check_bid.py','validate_bundle.py'),'tests':('test_score.py','test_project_checks.py','test_evidence_bid.py','scenario-regression.md')}.items():
            (skill/dirname).mkdir()
            for name in names:
                shutil.copy2(root/dirname/name,skill/dirname/name)
        manifest=stage/'.codebuddy-plugin/plugin.json'
        m=json.loads(manifest.read_text(encoding='utf-8'))
        # WorkBuddy-specific presentation fields, not a second maintained Skill body.
        fields={'version':version,'display_name':m['displayName']['zh'],
                'display_name_en':m['displayName']['en'],
                'description_zh':m['displayDescription']['zh'],
                'description_en':m['displayDescription']['en']}
        metadata='\n'.join(f'{k}: {json.dumps(v,ensure_ascii=False)}' for k,v in fields.items())
        p=skill/'SKILL.md'
        canonical=p.read_text(encoding='utf-8')
        p.write_text(re.sub(r'\A---\n(.*?)\n---\n',lambda g:'---\n'+g.group(1)+'\n'+metadata+'\nagent_created: true\n---\n',canonical,count=1,flags=re.S),encoding='utf-8')
        subprocess.run([sys.executable,str(root/'scripts/validate_bundle.py'),str(stage)],check=True)
        # Stable ordering, timestamps and file modes make the archive reproducible.
        with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
            for file in sorted(stage.rglob('*')):
                if file.is_file():
                    info=ZipInfo(file.relative_to(stage).as_posix(),date_time=(1980,1,1,0,0,0))
                    info.compress_type=ZIP_DEFLATED
                    info.create_system=3
                    info.external_attr=0o100644<<16
                    z.writestr(info,file.read_bytes(),compresslevel=9)
        with ZipFile(archive) as z:
            if z.testzip() is not None:
                raise ValueError('ZIP integrity check failed')
        checksum=hashlib.sha256(archive.read_bytes()).hexdigest()
        archive.with_suffix('.zip.sha256').write_text(f'{checksum}  {archive.name}\n',encoding='ascii')
    return archive

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=ROOT/'dist')
    args=parser.parse_args()
    try:
        print(build(args.output_dir))
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        parser.exit(1,f'Build failed: {exc}\n')
