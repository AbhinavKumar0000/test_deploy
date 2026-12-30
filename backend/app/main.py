"""A small FastAPI backend: Phase 1 of a backend and networking learning project."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

# The application object. Uvicorn imports it with the name "app.main:app".
app = FastAPI(title="Learning Lab Backend", version="0.1.0")


class ItemCreate(BaseModel):
    """The data that a client sends. Pydantic checks it before our code runs."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100, examples=["keyboard"])
    # gt=0 refuses zero and negative prices. allow_inf_nan=False refuses "Infinity".
    price: float = Field(gt=0, allow_inf_nan=False, examples=[49.99])


class Item(ItemCreate):
    """The data that the server returns. The server, not the client, sets the ID."""

    id: int


# The data lives in the memory of this process. It is lost when the server stops.
items: list[Item] = []


# The default 422 reply repeats the client's input. A value such as 1e999 (infinity)
# cannot be written as JSON, so that reply fails with 500. Send the reply without it.
@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
    details = [{"loc": e["loc"], "msg": e["msg"], "type": e["type"]} for e in error.errors()]
    return JSONResponse(status_code=422, content={"detail": details})


# Each decorator connects an HTTP method and a path to one function.
@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Welcome to the Learning Lab backend. Open /docs to try the API."}


# A hosting platform calls this path to find out if the server is alive.
@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/api/info")
async def info() -> dict[str, str]:
    return {"name": app.title, "version": app.version}


@app.get("/api/items")
async def list_items() -> list[Item]:
    return items


# 201 means "Created".
@app.post("/api/items", status_code=201)
async def create_item(new_item: ItemCreate) -> Item:
    # Items are never deleted, so "length + 1" is always a new ID.
    item = Item(id=len(items) + 1, **new_item.model_dump())
    items.append(item)
    return item


# {item_id} is a path parameter. FastAPI converts it to int, or returns 422.
@app.get("/api/items/{item_id}")
async def get_item(item_id: int) -> Item:
    for item in items:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")
