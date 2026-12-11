import os
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect
import pytest


pytestmark = pytest.mark.e2e


def register_user(page, base_url):
    username = f"browser_{uuid4().hex}"
    password = "SecurePass123!"
    response = page.request.post(f"{base_url}/auth/register", data={
        "username": username,
        "email": f"{username}@example.com",
        "first_name": "Browser",
        "last_name": "Tester",
        "password": password,
        "confirm_password": password,
    })
    assert response.status == 201, response.text()
    return {"username": username, "password": password}


def login(page, base_url, credentials):
    page.goto(f"{base_url}/login", wait_until="domcontentloaded")
    page.locator("#username").fill(credentials["username"])
    page.locator("#password").fill(credentials["password"])
    page.locator("#loginForm button[type=submit]").click()
    expect(page).to_have_url(f"{base_url}/dashboard")


def screenshot(page, name):
    directory = os.getenv("BREAD_SCREENSHOT_DIR")
    if directory:
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=path / f"{name}.png", full_page=True)


def add_calculation(page, operation, operands):
    page.locator("#calcType").select_option(operation)
    page.locator("#calcInputs").fill(operands)
    page.get_by_role("button", name="Calculate", exact=True).click()


def test_modulus_in_browser(page, fastapi_server):
    base_url = fastapi_server.rstrip("/")
    login(page, base_url, register_user(page, base_url))

    add_calculation(page, "modulus", "17, 0")
    expect(page.locator("#errorAlert")).to_contain_text("Modulus by zero")
    expect(page.get_by_text("No calculations found")).to_be_visible()

    add_calculation(page, "modulus", "-17, 5")
    row = page.locator("#calculationsTable tr").filter(has_text="Modulus")
    expect(row.get_by_role("cell", name="-2", exact=True)).to_be_visible()
    row.get_by_role("link", name="View", exact=True).click()
    detail_url = page.url
    expect(page.locator("#calculationVisual")).to_contain_text("%")
    page.locator("#editLink").click()
    expect(page.locator("#calcType")).to_have_value("modulus")

    page.locator("#calcInputs").fill("17, 5, 2")
    page.get_by_role("button", name="Save Changes").click()
    expect(page.locator("#errorAlert")).to_contain_text("exactly two numbers")
    page.locator("#calcInputs").fill("7.5, 2")
    expect(page.locator("#previewResult")).to_contain_text("1.5")
    page.get_by_role("button", name="Save Changes").click()
    expect(page).to_have_url(detail_url)
    page.reload(wait_until="domcontentloaded")
    expect(page.locator("#calculationVisual")).to_contain_text("1.5")


def test_calculation_bread_in_browser(page, fastapi_server):
    base_url = fastapi_server.rstrip("/")
    login(page, base_url, register_user(page, base_url))
    expect(page.get_by_text("No calculations found")).to_be_visible()

    add_calculation(page, "addition", "5, 7")
    row = page.locator("#calculationsTable tr").filter(has_text="Addition")
    expect(row.get_by_role("cell", name="12", exact=True)).to_be_visible()
    screenshot(page, "01-add-and-browse")

    view_link = row.get_by_role("link", name="View", exact=True)
    detail_url = base_url + view_link.get_attribute("href")
    view_link.click()
    expect(page.locator("#calcDetails")).to_contain_text("Addition", ignore_case=True)
    expect(page.locator("#calcDetails")).to_contain_text("12")
    screenshot(page, "02-read")

    page.locator("#editLink").click()
    expect(page.locator("#calcInputs")).to_have_value("5, 7")
    page.locator("#calcType").select_option("multiplication")
    page.locator("#calcInputs").fill("3, 8")
    expect(page.locator("#previewResult")).to_contain_text("24")
    screenshot(page, "03-edit")
    page.get_by_role("button", name="Save Changes").click()
    expect(page).to_have_url(detail_url)
    page.reload(wait_until="domcontentloaded")
    expect(page.locator("#calcDetails")).to_contain_text("Multiplication", ignore_case=True)
    expect(page.locator("#calcDetails")).to_contain_text("24")
    screenshot(page, "04-updated-result")

    page.get_by_role("link", name="Back to Dashboard").click()
    add_calculation(page, "subtraction", "10, 6")
    other_row = page.locator("#calculationsTable tr").filter(has_text="Subtraction")
    expect(other_row.get_by_role("cell", name="4", exact=True)).to_be_visible()

    page.goto(detail_url, wait_until="domcontentloaded")
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#deleteBtn").click()
    expect(page).to_have_url(f"{base_url}/dashboard")
    expect(other_row).to_be_visible()
    expect(page.locator("#calculationsTable tr").filter(has_text="Multiplication")).to_have_count(0)
    screenshot(page, "05-after-delete")

    page.goto(detail_url, wait_until="domcontentloaded")
    expect(page.locator("#errorState")).to_be_visible()


def test_calculation_validation_errors_in_browser(page, fastapi_server):
    base_url = fastapi_server.rstrip("/")
    login(page, base_url, register_user(page, base_url))

    add_calculation(page, "addition", "2, 3abc, 4")
    expect(page.locator("#errorAlert")).to_contain_text("valid numbers")
    expect(page.get_by_text("No calculations found")).to_be_visible()
    add_calculation(page, "division", "8, 0")
    expect(page.locator("#errorAlert")).to_contain_text("Division by zero")

    add_calculation(page, "division", "8, 2")
    page.locator("#calculationsTable").get_by_role("link", name="Edit", exact=True).click()
    page.locator("#calcInputs").fill("8, , 2")
    page.get_by_role("button", name="Save Changes").click()
    expect(page.locator("#errorAlert")).to_contain_text("valid numbers")

    # Simulate a record deleted elsewhere while the edit form is open.
    token = page.evaluate("localStorage.getItem('access_token')")
    calc_id = page.url.rsplit("/", 1)[-1]
    response = page.request.delete(
        f"{base_url}/calculations/{calc_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status == 204
    page.locator("#calcInputs").fill("8, 4")
    page.get_by_role("button", name="Save Changes").click()
    expect(page.locator("#errorAlert")).to_contain_text("Calculation not found")


def test_calculation_api_errors_and_ownership(page, fastapi_server):
    base_url = fastapi_server.rstrip("/")
    url = f"{base_url}/calculations"
    payload = {"type": "addition", "inputs": [8, 0]}
    missing_url = f"{url}/{uuid4()}"
    for method, endpoint in [
        ("GET", url), ("POST", url), ("GET", missing_url),
        ("PUT", missing_url), ("DELETE", missing_url),
    ]:
        response = page.request.fetch(endpoint, method=method, data=payload)
        assert response.status == 401

    page.goto(f"{base_url}/dashboard", wait_until="domcontentloaded")
    expect(page).to_have_url(f"{base_url}/login")

    def auth_headers():
        response = page.request.post(f"{base_url}/auth/login", data=register_user(page, base_url))
        assert response.ok, response.text()
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    owner = auth_headers()
    stranger = auth_headers()
    response = page.request.post(url, data=payload, headers=owner)
    assert response.status == 201, response.text()
    original = response.json()
    detail_url = f"{url}/{original['id']}"

    assert page.request.get(url, headers=stranger).json() == []
    assert page.request.get(detail_url, headers=stranger).status == 404
    assert page.request.put(detail_url, data=payload, headers=stranger).status == 404
    assert page.request.delete(detail_url, headers=stranger).status == 404
    assert page.request.get(f"{url}/bad-id", headers=owner).status == 400

    for invalid in [
        {"type": "power", "inputs": [8, 2]},
        {"type": "division", "inputs": [8, 0]},
        {"type": "addition", "inputs": ["bad", 2]},
        {"type": "addition", "inputs": ["Infinity", 2]},
        {"type": "addition", "inputs": [8]},
    ]:
        response = page.request.post(url, data=invalid, headers=owner)
        assert response.status == 422, response.text()

    overflow = {"type": "multiplication", "inputs": [1e308, 10]}
    assert page.request.post(url, data=overflow, headers=owner).status == 400
    response = page.request.put(detail_url, data={"type": "division"}, headers=owner)
    assert response.status == 400, response.text()
    assert "zero" in response.json()["detail"].lower()
    assert page.request.get(detail_url, headers=owner).json() == original

    response = page.request.put(detail_url, data={"type": "subtraction"}, headers=owner)
    assert response.status == 200, response.text()
    updated = page.request.get(detail_url, headers=owner).json()
    assert updated["type"] == "subtraction"
    assert updated["inputs"] == [8, 0]
    assert updated["result"] == 8
