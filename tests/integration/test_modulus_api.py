from uuid import UUID

from fastapi.testclient import TestClient

from app.main import app
from app.models.calculation import Calculation, Modulus


def test_modulus_routes_persist_valid_changes(db_session, test_user):
    token = test_user.create_access_token({"sub": str(test_user.id)})
    client = TestClient(app, headers={"Authorization": f"Bearer {token}"})
    with client:
        for invalid in ([17, 0], [17, 5, 2]):
            response = client.post("/calculations", json={"type": "modulus", "inputs": invalid})
            assert response.status_code == 422
        assert client.get("/calculations").json() == []

        response = client.post("/calculations", json={"type": "modulus", "inputs": [-17, 5]})
        assert response.status_code == 201, response.text
        created = response.json()
        assert created["result"] == -2
        calculation_id = UUID(created["id"])
        url = f"/calculations/{calculation_id}"
        saved = db_session.get(Calculation, calculation_id)
        assert isinstance(saved, Modulus)
        assert saved.inputs == [-17, 5]

        for invalid in ([17, 0], [17, 5, 2]):
            response = client.put(url, json={"inputs": invalid})
            assert response.status_code == 400
        assert client.get(url).json() == created

        response = client.put(url, json={"inputs": [7.5, 2]})
        assert response.status_code == 200, response.text
        assert response.json()["result"] == 1.5
        db_session.refresh(saved)
        assert saved.inputs == [7.5, 2]
        assert saved.result == 1.5

        response = client.post("/calculations", json={"type": "addition", "inputs": [17, 5]})
        assert response.status_code == 201, response.text
        other_url = f"/calculations/{response.json()['id']}"
        response = client.put(other_url, json={"type": "modulus"})
        assert response.status_code == 200, response.text
        assert client.get(other_url).json()["result"] == 2
