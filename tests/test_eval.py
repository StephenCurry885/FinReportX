from fastapi.testclient import TestClient
from app.main import app


def test_eval_basic():
    client = TestClient(app)
    r = client.post('/evaluate', json={'hypo': '银行行业研究摘要：净息差小幅下行。', 'ref': '净息差下行，行业承压。', 'use_judge': True})
    assert r.status_code == 200
    data = r.json()
    assert 'bleu' in data and 'rougeL' in data
    if data.get('judge'):
        j = data['judge']
        for k in ['fact','logic','readability','coverage','weighted']:
            assert k in j
