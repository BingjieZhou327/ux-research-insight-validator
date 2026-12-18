"""Black-box test for start.py with an actual local server, no sign-in."""
import json,subprocess,sys,re,signal
from urllib.parse import urlsplit
from http.client import HTTPConnection
from pathlib import Path


def main():
    if not __debug__:
        sys.exit('Run the smoke test without optimization.')
    if not Path('start.py').is_file():
        sys.exit('Run from the project root.')

    p=subprocess.Popen([sys.executable, 'start.py','--no-open'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    try:
        for line in p.stdout:
            if line.startswith('Open '):
                address=line.split()[1]
                break
        else:
            raise RuntimeError('server did not launch')
        url=urlsplit(address)
        assert url.hostname=='127.0.0.1'
        def fetch(path,body=None,headers={}):
            c=HTTPConnection(url.hostname,url.port,timeout=10)
            c.request('GET' if body is None else 'POST',path,body,headers)
            r=c.getresponse()
            b=r.read().decode()
            c.close()
            return r.status,b
        status,html=fetch('/')
        assert status==200
        token=re.search(r"const token='([0-9a-f]+)'",html)[1]
        payload=json.loads(html.split('id="data" type="application/json">')[1].split('</script>')[0])
        assert payload['mode']=='offline' and payload['checked']==payload['expected']==40
        print('PASS | start.py serves the local editor and a 40-link pilot')
        headers={'Origin':address.rstrip('/'),'Content-Type':'application/json','X-Review-Token':token}
        assert fetch('/analyze','{}',dict(headers,Origin='https://example.com'))[0]==403
        assert fetch('/analyze','{}',dict(headers,Host='example.com'))[0]==403
        assert fetch('/analyze','{}')[0]==403
        print('PASS | wrong host, origin and missing token are blocked')
        status,data=fetch('/inputs')
        status,response=fetch('/analyze',json.dumps(dict(mode='saved',data=json.loads(data),consent=False)),headers)
        assert status==200
        audit=json.loads(response)['audit']
        assert audit['checked']==audit['expected']==180 and audit['log']['new_model_calls']==0
        assert audit['rows'][4]['citation']=='wrong_participant' and audit['rows'][11]['citation']=='exact_match'
        print('PASS | saved study through the local editor | 180 checks, no new model call')
        study={'data_type':'synthetic','answers':[dict(source_id='S1',participant_id='K1',text='I want captions.'),dict(source_id='S2',participant_id='K2',text='I do not want captions.')],'cases':[dict(case_id='K',finding='All participants want captions.')]}
        status,data=fetch('/import',json.dumps(study),headers)
        assert status==200
        status,resp=fetch('/analyze',json.dumps(dict(data=json.loads(data),mode='offline',consent=False)),headers)
        record=json.loads(resp)
        assert status==200 and record['audit']['rows'][0]['counter']==['S2'] and record['audit']['rows'][0]['verdict']=='contradicted'
        file=Path(record['folder'])/record['audit']['audit_file']
        assert file.is_file() and file.with_suffix('.html').is_file() and (file.parent/'RUN_LOG.md').is_file()
        subprocess.check_call([sys.executable,'-m','scripts.insight','--verify',str(file)],stdout=subprocess.DEVNULL)
        print('PASS | new interview input, counterexample, saved HTML and verified JSON')
    finally:
        p.send_signal(signal.SIGINT)
        try:p.wait(timeout=5)
        except subprocess.TimeoutExpired:p.kill()
        assert p.returncode==0
        print('PASS | server exits on Control-C')


if __name__ == "__main__":
    main()
