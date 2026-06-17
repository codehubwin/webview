def test_resume_crud(client, auth_headers):
    # create
    resp = client.post(
        "/api/v1/resumes",
        json={"title": "My CV", "contact_info": {"name": "U"}},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    rid = resp.get_json()["id"]

    # list
    listing = client.get("/api/v1/resumes", headers=auth_headers)
    assert listing.status_code == 200
    assert len(listing.get_json()) == 1

    # add section
    sec = client.post(
        f"/api/v1/resumes/{rid}/sections",
        json={"section_type": "summary", "heading": "Summary", "content": {"text": "hi"}},
        headers=auth_headers,
    )
    assert sec.status_code == 201

    # get with section
    got = client.get(f"/api/v1/resumes/{rid}", headers=auth_headers)
    assert got.status_code == 200
    assert len(got.get_json()["sections"]) == 1

    # patch
    patched = client.patch(
        f"/api/v1/resumes/{rid}", json={"title": "Updated"}, headers=auth_headers
    )
    assert patched.status_code == 200
    assert patched.get_json()["title"] == "Updated"

    # delete
    assert client.delete(f"/api/v1/resumes/{rid}", headers=auth_headers).status_code == 204


def test_cannot_access_others_resume(client, auth_headers):
    created = client.post(
        "/api/v1/resumes", json={"title": "Mine"}, headers=auth_headers
    ).get_json()

    other = client.post(
        "/api/v1/auth/register",
        json={"email": "other@example.com", "password": "password123"},
    ).get_json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}

    resp = client.get(f"/api/v1/resumes/{created['id']}", headers=other_headers)
    assert resp.status_code == 404


def test_invalid_section_type_rejected(client, auth_headers):
    rid = client.post(
        "/api/v1/resumes", json={"title": "X"}, headers=auth_headers
    ).get_json()["id"]
    resp = client.post(
        f"/api/v1/resumes/{rid}/sections",
        json={"section_type": "not_a_type", "content": {}},
        headers=auth_headers,
    )
    assert resp.status_code == 422
