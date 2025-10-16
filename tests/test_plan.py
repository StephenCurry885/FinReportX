from fastapi.testclient import TestClient
from app.main import app


def test_plan_outline():
    client = TestClient(app)
    payload = {
        "intent": "whole_report",
        "slots": {
            "industry": "银行",
            "companies": ["招商银行", "工商银行"],
            "period": {"quarter": "2024Q3"},
            "indicators": ["净息差", "不良率"],
            "report_type": "深度报告"
        },
        "confirm": False
    }
    r = client.post('/plan', json=payload)
    assert r.status_code == 200
    data = r.json()
    assert 'outline' in data and isinstance(data['outline'], list) and len(data['outline']) >= 3
    assert data.get('editable') is True
