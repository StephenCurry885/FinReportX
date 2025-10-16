from fastapi.testclient import TestClient
from app.main import app


def test_nlu_basic():
    client = TestClient(app)
    r = client.post('/nlu', json={'text': '生成一篇银行业2024年三季度行业研究报告，覆盖招商银行与工商银行对比，关注净息差与不良率'})
    assert r.status_code == 200
    data = r.json()
    assert data['intent'] in ('whole_report','company_compare','indicator_analysis','summary')
    assert isinstance(data['slots'], dict)
    assert 'clarify_questions' in data
