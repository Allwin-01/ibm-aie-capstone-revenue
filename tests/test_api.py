import pytest
from revenue_test.app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_initial_predict_fails(client):
    """ Test that predict fails if the models have not been trained yet. """
    response = client.post("/predict", json={"country": "all", "year": "2018", "month": "1", "day": "5"})
    assert response.status_code == 500
    assert "Models are not loaded" in response.get_json()['error']