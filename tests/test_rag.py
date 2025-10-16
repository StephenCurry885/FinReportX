from fastapi.testclient import TestClient
from app.main import app


def test_rag_search():
    client = TestClient(app)
    r = client.post('/rag/search', json={'query': '银行 净息差 招商银行', 'filters': {}, 'section': '行业现状'})
    assert r.status_code == 200
    data = r.json()
    assert 'results' in data
    assert isinstance(data['results'], list)
