"""Live Docker/GitHub smoke check. Creates then deletes its own scan."""
import argparse
import time
import json
import httpx

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('url', nargs='?', default='https://github.com/pypa/sampleproject')
parser.add_argument('--base-url', default='http://localhost:3000')
parser.add_argument('--mode', choices=['rules','ai'], default='rules')
args=parser.parse_args()
base=args.base_url.rstrip('/')
with httpx.Client(base_url=base,timeout=105) as client:
    assert client.get('/').status_code==200
    assert client.get('/api/health').json()['status']=='ok'
    if args.mode=='ai':
        assert client.get('/api/ai/status').json()['available'], 'Configure a server-side AI provider key first.'
    result=client.post('/api/scans',json={'url':args.url,'mode':args.mode})
    result.raise_for_status()
    scan_id=result.json()['id']
    print('Submitted real GitHub scan:',scan_id,flush=True)
    try:
        for attempt in range(180):
            scan=client.get('/api/scans/'+scan_id).json()
            if scan['status'] not in {'queued','validating','fetching','analyzing','reporting'}:break
            if attempt%10==0:print('Stage:',scan['status'],flush=True)
            time.sleep(2)
        assert scan['status'] in {'completed','partial'},scan
        report=scan['report']
        assert len(report['commit'])==40 and len(report['results'])==18
        assert report['mode']==args.mode
        if args.mode=='ai':
            assert 'ai_review' in report, report.get('ai_error','AI review missing')
            review=report['ai_review']
            expected={row['rule_id'] for row in report['results'] if row['status'] in {'FAIL','UNKNOWN'}}
            assert {note['rule_id'] for note in review['findings']}==expected
            assert len(review['findings'])==len(expected)
            assert 'installation_guide' in review
            assert client.post('/api/scans/'+scan_id+'/ai').json()==review
            print(json.dumps({'model':review['model'],'ai_findings':len(review['findings']),
                'guide_steps':len(review['installation_guide']['steps']),'cached_review':True}),flush=True)
        else:
            assert 'ai_review' not in report
        exported=client.get('/api/scans/'+scan_id+'/export').json()
        assert exported==report
        md=client.get('/api/scans/'+scan_id+'/export?format=markdown')
        assert md.status_code==200 and report['commit'] in md.text
        with httpx.Client(base_url=base) as stranger:
            assert stranger.get('/api/scans/'+scan_id).status_code==404
            assert stranger.get('/api/scans/'+scan_id+'/export').status_code==404
            assert stranger.post('/api/scans/'+scan_id+'/ai').status_code==404
        print(json.dumps({'repository':report['repository'],'profile':report.get('profile',{}).get('ecosystems'),'status':scan['status'],'score':report['score'],'coverage':report['coverage'],'commit':report['commit'],'files':report['manifest']['files_inspected'],'checks':len(report['results']),'export_matches':True,'session_isolation':True}),flush=True)
    finally:
        deleted=client.delete('/api/scans/'+scan_id)
        assert deleted.status_code==204
        assert client.get('/api/scans/'+scan_id).status_code==404
        print('Smoke scan deleted; no synthetic user history left behind.',flush=True)
