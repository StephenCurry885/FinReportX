from fastapi.testclient import TestClient
from app.main import app


def test_generate_basic():
    client = TestClient(app)
    outline = [{"title": "摘要"}, {"title": "行业现状与趋势"}]
    slots = {"industry": "银行", "companies": ["招商银行","工商银行"], "period": {"quarter":"2024Q3"}, "indicators":["净息差","不良率"]}
    r = client.post('/generate', json={"outline": outline, "slots": slots})
    assert r.status_code == 200
    data = r.json()
    assert 'sections' in data and len(data['sections']) >= 1
    assert 'final_polished' in data and '风险提示' in data['final_polished']
