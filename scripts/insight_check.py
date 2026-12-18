"""Offline preflight, real project run and replay. No model or attestation."""
import contextlib
import io
import os
import subprocess
import sys
from pathlib import Path
from scripts import evidence_gate, insight as core, insight_eval as score


def inspect_files():
    names={core.ROOT/'start.py',core.ROOT/'citation_checker.py',core.ROOT/'README.md'}
    for folder in ('scripts','tests','docs','data/development','data/evaluation','reports'):
        root=core.ROOT/folder
        core.require(not root.is_symlink(),'Link in project tree.')
        for p in root.rglob('*'):
            if '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name!='.DS_Store':
                core.require(not p.is_symlink(),'Link in project tree.')
                if p.is_file():
                    names.add(p)
    for name in ('.gitignore','FRICTIONAL.md','RUN_LOG.md','LICENSE','VERIFIED_DATA.md','START-HERE.md','apply_update.py','workbench.patch'):
        if (core.ROOT/name).exists():
            names.add(core.ROOT/name)
    manifest={}
    for p in sorted(names):
        rel=str(p.relative_to(core.ROOT))
        evidence_gate.screen_name(rel)
        core.require(not p.is_symlink() and p.resolve().is_relative_to(core.ROOT),'Unexpected file path.')
        raw=p.read_bytes()
        evidence_gate.screen(raw)
        manifest[rel]=core.pair.sha(raw)
    return manifest


def main():
    cmd='python3 -m scripts.insight_check'
    state={'status':'stopped','model_calls':0,'human_attestation':'not_issued'}
    lines=[]
    def issued(text):
        print(text,flush=True)
        lines.append(text)
    try:
        core.require(len(sys.argv)==1,'Run with no arguments.')
        state['input_screen']=inspect_files()
        issued('PASS | limited privacy pattern screen | '+str(len(state['input_screen']))+' files')
        core.controls()
        data=core.benchmark()
        score.ref.verify()
        state['fault_probe']=score.break_attempt(data)
        issued('PASS | frozen data hashes, missing answer and false attribution controls')
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
        proc=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],
                            cwd=core.ROOT,env=env,capture_output=True,text=True,timeout=150)
        core.require(proc.returncode==0 and 'Ran ' in proc.stderr and proc.stderr.strip().endswith('OK')
                     and 'test_local_server_from_inputs_to_report' in proc.stderr,'Run the test suite with -v and inspect the failure.')
        evidence_gate.screen(proc.stderr.encode())
        state['test_stderr']=proc.stderr
        issued('PASS | '+next(s for s in proc.stderr.splitlines() if s.startswith('Ran ')))
        state['generated']=[]
        for flag in ([],['--benchmark'],['--saved']):
            out=io.StringIO()
            with contextlib.redirect_stdout(out):
                ret=core.main(flag)
            core.require(ret==0,'Review run stopped. Read the stopped audit.')
            path=core.ROOT/next(s[7:] for s in out.getvalue().splitlines() if s.startswith('Audit: '))
            row=core.parse(path.read_bytes())
            core.verify(row)
            core.require(path.with_suffix('.html').read_text(encoding='utf-8')==core.html(row),'HTML and audit differ.')
            state['generated'].append(dict(file=path.name,sha256=core.pair.sha(path.read_bytes())))
            issued(f"PASS | {row['mode']} | {row['checked']}/{row['expected']} links | JSON and HTML replay | {path.name}")
        out=io.StringIO()
        with contextlib.redirect_stdout(out):
            ret=score.main([])
        core.require(ret==0,'Supplement stopped.')
        path=core.ROOT/next(s[7:] for s in out.getvalue().splitlines() if s.startswith('Audit: '))
        supplement=core.parse(path.read_bytes())
        core.require(supplement['scores']==score.compare(data,[{}],False),'Local score drift.')
        state['generated'].append(dict(file=path.name,sha256=core.pair.sha(path.read_bytes())))
        issued(out.getvalue().strip())
        for item in state['generated']:
            raw=(core.ROOT/'reports'/item['file']).read_bytes()
            evidence_gate.screen(raw)
            core.require(core.pair.sha(raw)==item['sha256'],'A generated record changed.')
        state['status']='complete'
        issued('PASS | offline checks finished | no model, signature or publication')
    except core.ERRORS as exc:
        state['reason']=str(exc) if isinstance(exc,core.Stop) else 'Check the package, permissions and test output.'
        lines.append('STOP | '+state['reason'])
    with contextlib.redirect_stdout(io.StringIO()):
        path=core.save(state,cmd,lines,name='workbench-check')
    if state['status']=='stopped':
        print(lines[-1])
    print('Check record: '+str(path.relative_to(core.ROOT)))
    return int(state['status']!='complete')


if __name__=='__main__':
    sys.exit(main())
