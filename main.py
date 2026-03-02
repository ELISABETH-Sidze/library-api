from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(
    title="Library API",
    description="API REST pour gérer une bibliothèque de livres",
    version="1.0.0"
)

class Book(BaseModel):
    id: Optional[int] = None
    title: str = Field(..., min_length=3, max_length=200)
    author: str = Field(..., min_length=2, max_length=100)
    year: Optional[int] = Field(None, ge=1000, le=2100)
    genre: Optional[str] = Field(None, max_length=50)
    isbn: Optional[str] = Field(None, max_length=17)

books_db: List[dict] = []
next_id = 1


@app.get("/")
def read_root():
    return {"message": "Bienvenue sur l'API Library"}


# ✅ GET /books
@app.get("/books", response_model=List[Book])
def get_books(
    author: Optional[str] = None,
    search: Optional[str] = None,
    sort: Optional[str] = None,
    order: str = "asc",
    page: int = 1,
    limit: int = 10
):
    results = books_db.copy()

    # Filtre par auteur
    if author:
        results = [b for b in results if author.lower() in b["author"].lower()]

    # Recherche dans le titre
    if search:
        results = [b for b in results if search.lower() in b["title"].lower()]

    # Tri
    if sort:
        reverse = order == "desc"
        results = sorted(results, key=lambda x: x.get(sort), reverse=reverse)

    # Pagination
    start = (page - 1) * limit
    end = start + limit

    return results[start:end]


# ✅ GET /books/{book_id}
@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int):
    for book in books_db:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


# ✅ POST /books
@app.post("/books", response_model=Book, status_code=status.HTTP_201_CREATED)
def create_book(book: Book):
    global next_id
    book.id = next_id
    next_id += 1
    books_db.append(book.dict())
    return book


# ✅ PUT /books/{book_id}
@app.put("/books/{book_id}", response_model=Book)
def replace_book(book_id: int, book_update: Book):
    for index, book in enumerate(books_db):
        if book["id"] == book_id:
            book_update.id = book_id
            books_db[index] = book_update.dict()
            return book_update
    raise HTTPException(status_code=404, detail="Book not found")


# ✅ PATCH /books/{book_id}
@app.patch("/books/{book_id}", response_model=Book)
def update_book(book_id: int, book_update: Book):
    for index, book in enumerate(books_db):
        if book["id"] == book_id:
            updated_data = book_update.dict(exclude_unset=True)
            books_db[index].update(updated_data)
            return books_db[index]
    raise HTTPException(status_code=404, detail="Book not found")


# ✅ DELETE /books/{book_id}
@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int):
    for index, book in enumerate(books_db):
        if book["id"] == book_id:
            books_db.pop(index)
            return
    raise HTTPException(status_code=404, detail="Book not found")
