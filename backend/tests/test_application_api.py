from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.models.job_application import JobApplication


def create_test_application(
    db,
    company_name="Test Company",
    job_title="Software Developer",
    status="noted",
    applied_time=None
):
    application = JobApplication(
        company_name=company_name,
        job_title=job_title,
        status=status,
        applied_time=applied_time
    )
    db.add(application)
    db.flush()
    return application


# CREATE

def test_create_application(client, db):
    response = client.post(
        "/applications",
        json={
            "company_name": "Vertex Systems",
            "job_title": "Python Software Engineer",
            "location": "Calgary",
            "status": "applied"
        }
    )

    assert response.status_code == 201
    data = response.json()

    assert data["company_name"] == "Vertex Systems"
    assert data["job_title"] == "Python Software Engineer"
    assert data["location"] == "Calgary"
    assert data["status"] == "applied"
    assert data["id"] is not None

    application = db.get(JobApplication, data["id"])
    assert application is not None


def test_create_application_invalid_request(client):
    response = client.post(
        "/applications",
        json={"company_name": "Vertex Systems"}
    )

    assert response.status_code == 422


def test_create_application_invalid_status(client):
    response = client.post(
        "/applications",
        json={
            "company_name": "Vertex Systems",
            "job_title": "Developer",
            "status": "invalid"
        }
    )

    assert response.status_code == 422


def test_create_application_negative_salary(client):
    response = client.post(
        "/applications",
        json={
            "company_name": "Vertex Systems",
            "job_title": "Developer",
            "salary_min": -100
        }
    )

    assert response.status_code == 422


# GET LIST

def test_get_applications(client, db):
    create_test_application(db, company_name="Company A")
    create_test_application(db, company_name="Company B")

    response = client.get("/applications")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_applications_pagination(client, db):
    create_test_application(db, company_name="Company A")
    create_test_application(db, company_name="Company B")
    create_test_application(db, company_name="Company C")

    response = client.get(
        "/applications",
        params={"skip": 1, "limit": 1}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_applications_filter_by_status(client, db):
    create_test_application(db, status="noted")
    create_test_application(db, status="interviewing")

    response = client.get(
        "/applications",
        params={"status_filter": "interviewing"}
    )

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["status"] == "interviewing"


def test_get_applications_search_company(client, db):
    create_test_application(db, company_name="Vertex Systems")
    create_test_application(db, company_name="Other Company")

    response = client.get(
        "/applications",
        params={"search": "vertex"}
    )

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["company_name"] == "Vertex Systems"


def test_get_applications_search_job_title(client, db):
    create_test_application(db, job_title="Python Developer")
    create_test_application(db, job_title="Frontend Developer")

    response = client.get(
        "/applications",
        params={"search": "python"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["job_title"] == "Python Developer"


def test_get_applications_sort_by_company_name(client, db):
    create_test_application(db, company_name="Zebra Inc.")
    create_test_application(db, company_name="Alpha Inc.")

    response = client.get(
        "/applications",
        params={
            "sort_by": "company_name",
            "descending": "false"
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data[0]["company_name"] == "Alpha Inc."
    assert data[1]["company_name"] == "Zebra Inc."


def test_get_applications_invalid_sort_field(client):
    response = client.get(
        "/applications",
        params={"sort_by": "invalid"}
    )

    assert response.status_code == 422


def test_get_applications_invalid_status_filter(client):
    response = client.get(
        "/applications",
        params={"status_filter": "invalid"}
    )

    assert response.status_code == 422


def test_get_applications_after_filter(client, db):
    now = datetime.now(timezone.utc)

    create_test_application(
        db,
        company_name="Older",
        applied_time=now - timedelta(days=10)
    )
    create_test_application(
        db,
        company_name="Newer",
        applied_time=now - timedelta(days=2)
    )

    response = client.get(
        "/applications",
        params={"after": (now - timedelta(days=5)).isoformat()}
    )

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["company_name"] == "Newer"


def test_get_applications_before_filter(client, db):
    now = datetime.now(timezone.utc)

    create_test_application(
        db,
        company_name="Older",
        applied_time=now - timedelta(days=10)
    )
    create_test_application(
        db,
        company_name="Newer",
        applied_time=now - timedelta(days=2)
    )

    response = client.get(
        "/applications",
        params={"before": (now - timedelta(days=5)).isoformat()}
    )

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["company_name"] == "Older"


def test_get_applications_invalid_date_range(client):
    now = datetime.now(timezone.utc)

    response = client.get(
        "/applications",
        params={
            "after": now.isoformat(),
            "before": (now - timedelta(days=1)).isoformat()
        }
    )

    assert response.status_code == 400


# GET ONE

def test_get_application(client, db):
    application = create_test_application(db)

    response = client.get(f"/applications/{application.id}")

    assert response.status_code == 200
    assert response.json()["id"] == str(application.id)


def test_get_application_not_found(client):
    response = client.get(f"/applications/{uuid4()}")

    assert response.status_code == 404


# UPDATE

def test_update_application(client, db):
    application = create_test_application(db)

    response = client.patch(
        f"/applications/{application.id}",
        json={
            "company_name": "Updated Company",
            "status": "interviewing"
        }
    )

    assert response.status_code == 200

    data = response.json()
    assert data["company_name"] == "Updated Company"
    assert data["status"] == "interviewing"


def test_update_application_not_found(client):
    response = client.patch(
        f"/applications/{uuid4()}",
        json={"status": "interviewing"}
    )

    assert response.status_code == 404


def test_update_application_null_company_name(client, db):
    application = create_test_application(db)

    response = client.patch(
        f"/applications/{application.id}",
        json={"company_name": None}
    )

    assert response.status_code == 422


def test_update_application_invalid_status(client, db):
    application = create_test_application(db)

    response = client.patch(
        f"/applications/{application.id}",
        json={"status": "invalid"}
    )

    assert response.status_code == 422


# DELETE

def test_delete_application(client, db):
    application = create_test_application(db)
    application_id = application.id

    response = client.delete(f"/applications/{application_id}")

    assert response.status_code == 204
    assert db.get(JobApplication, application_id) is None


def test_delete_application_not_found(client):
    response = client.delete(f"/applications/{uuid4()}")

    assert response.status_code == 404
