from datetime import date, datetime
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .resources import RESOURCES, Resource, coerce_value


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Apartment Maintenance Management API")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


def get_resource(resource_key: str) -> Resource:
    resource = RESOURCES.get(resource_key)
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    return resource


def serialize_item(item: Any, columns: tuple[str, ...] | None = None) -> dict[str, Any]:
    fields = columns or tuple(column.name for column in item.__table__.columns)
    data = {}
    for field in fields:
        value = getattr(item, field)
        if isinstance(value, (date, datetime)):
            value = value.isoformat()
        data[field] = value
    return data


def field_value(item: Any | None, field_name: str) -> Any:
    if item is None:
        return ""
    value = getattr(item, field_name)
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%dT%H:%M")
    if isinstance(value, date):
        return value.isoformat()
    return value


def build_values(resource: Resource, payload: dict[str, Any]) -> dict[str, Any]:
    values = {}
    for field in resource.fields:
        if field.name in payload:
            values[field.name] = coerce_value(resource.model, field.name, payload[field.name])
    return values


def dashboard_counts(db: Session) -> dict[str, int]:
    return {
        key: db.query(func.count(resource.model.id)).scalar() or 0
        for key, resource in RESOURCES.items()
    }


def form_error_message(error: Exception) -> str:
    if isinstance(error, ValueError):
        return "Please enter valid values for every field."
    if isinstance(error, IntegrityError):
        return "Could not save this record. Check that referenced IDs exist and unique fields are not repeated."
    return "Something went wrong while saving. Please check your input and try again."


def render_resource_page(
    resource_key: str,
    request: Request,
    db: Session,
    error: str | None = None,
    edit_item: Any | None = None,
) -> HTMLResponse:
    resource = get_resource(resource_key)
    items = db.query(resource.model).order_by(resource.model.id.desc()).all()
    return templates.TemplateResponse(
        request=request,
        name="resource.html",
        context={
            "resources": RESOURCES,
            "resource": resource,
            "items": items,
            "error": error,
            "edit_item": edit_item,
            "field_value": field_value,
        },
    )


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"resources": RESOURCES, "counts": dashboard_counts(db)},
    )


@app.get("/manage/{resource_key}", response_class=HTMLResponse)
def manage_resource(resource_key: str, request: Request, db: Session = Depends(get_db)):
    return render_resource_page(resource_key, request, db)


@app.get("/manage/{resource_key}/{item_id}/edit", response_class=HTMLResponse)
def edit_resource(resource_key: str, item_id: int, request: Request, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    item = db.get(resource.model, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Record not found")
    return render_resource_page(resource_key, request, db, edit_item=item)


@app.post("/manage/{resource_key}")
async def create_from_form(resource_key: str, request: Request, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    form = await request.form()
    try:
        item = resource.model(**build_values(resource, dict(form)))
        db.add(item)
        db.commit()
    except (ValueError, SQLAlchemyError) as error:
        db.rollback()
        return render_resource_page(resource_key, request, db, form_error_message(error))
    else:
        return RedirectResponse(f"/manage/{resource_key}", status_code=303)


@app.post("/manage/{resource_key}/{item_id}/edit")
async def update_from_form(resource_key: str, item_id: int, request: Request, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    item = db.get(resource.model, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Record not found")

    form = await request.form()
    try:
        for field, value in build_values(resource, dict(form)).items():
            setattr(item, field, value)
        db.commit()
    except (ValueError, SQLAlchemyError) as error:
        db.rollback()
        return render_resource_page(resource_key, request, db, form_error_message(error), item)
    else:
        return RedirectResponse(f"/manage/{resource_key}", status_code=303)


@app.post("/manage/{resource_key}/{item_id}/delete")
def delete_from_form(resource_key: str, item_id: int, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    item = db.get(resource.model, item_id)
    if item:
        try:
            db.delete(item)
            db.commit()
        except SQLAlchemyError:
            db.rollback()
    return RedirectResponse(f"/manage/{resource_key}", status_code=303)


@app.get("/api/{resource_key}")
def api_list(resource_key: str, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    items = db.query(resource.model).order_by(resource.model.id.desc()).all()
    return [serialize_item(item) for item in items]


@app.post("/api/{resource_key}", status_code=201)
async def api_create(resource_key: str, request: Request, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    payload = await request.json()
    try:
        item = resource.model(**build_values(resource, payload))
        db.add(item)
        db.commit()
        db.refresh(item)
    except (ValueError, IntegrityError) as error:
        db.rollback()
        raise HTTPException(status_code=400, detail=form_error_message(error)) from error
    return serialize_item(item)


@app.get("/api/{resource_key}/{item_id}")
def api_get(resource_key: str, item_id: int, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    item = db.get(resource.model, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Record not found")
    return serialize_item(item)


@app.put("/api/{resource_key}/{item_id}")
async def api_update(resource_key: str, item_id: int, request: Request, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    item = db.get(resource.model, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Record not found")

    try:
        payload = await request.json()
        for field, value in build_values(resource, payload).items():
            setattr(item, field, value)

        db.commit()
        db.refresh(item)
    except (ValueError, IntegrityError) as error:
        db.rollback()
        raise HTTPException(status_code=400, detail=form_error_message(error)) from error
    return serialize_item(item)


@app.delete("/api/{resource_key}/{item_id}", status_code=204)
def api_delete(resource_key: str, item_id: int, db: Session = Depends(get_db)):
    resource = get_resource(resource_key)
    item = db.get(resource.model, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Record not found")
    try:
        db.delete(item)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Cannot delete this record because another table still uses it.",
        ) from error
