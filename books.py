from typing import Optional

from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field
from starlette import status

#inicializando aplicacao
app = FastAPI()

class Book:
    #variaveis que tem q ter
    id: int
    title: str
    author: str
    description: str
    rating: int
    publish_date: int

    #construtor
    def __init__(self, id, title, author, description, rating, publish_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.publish_date = publish_date

#modelo de api
class BookModel(BaseModel):
    #id é opcional pois ele ja é configurado automaticamente
    id: Optional[int] = Field(description="id is not needed on create", default=None)
    #titulo string com no minimo 3 digitos
    title: str = Field(min_length=3)
    #autor string minimo 1 digito
    author: str = Field(min_length=1)
    #descricao string no maximo 100 digitos
    description: str = Field(max_length=100)
    #avaliacao: int -> greater or equal to 0 and less or equal to 5
    rating: int = Field(ge=0, le=5)
    #data de publicacao: int 
    publish_date: int = Field(gt=1999, lt=2031)


    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "A new book",
                "author": "codingwithdiego",
                "description": "a new description for a book",
                "rating": 5,
                "publish_date": 2029
            }
        }
    }



BOOKS = [
        Book(1, 'computer science pro', 'codingwithroby', 'a very nice book', 4, 2004),
        Book(2, 'getting better at FastAPI', 'codingwithroby', 'a nice book', 5, 2012),
        Book(3, 'Software', 'diego', 'a great book', 3, 2023)
]


#retorna a lista de livros
@app.get("/books", status_code=status.HTTP_200_OK)
async def read_all_books():
    return BOOKS

#procura livros pelo id
@app.get("/books/{id}", status_code=status.HTTP_200_OK)
async def read_book(id: int = Path(gt=0)):
    for book in BOOKS:
        if book.id == id:
            return book
    raise HTTPException(status_code=404, detail='Item not found')

#procura de livros pela avaliacao
@app.get("/books/", status_code=status.HTTP_200_OK)
async def read_book(book_rating: int = Query(ge=0, le=5)):
    books_to_return = []
    for book in BOOKS:
        if book.rating == book_rating:
            books_to_return.append(book)
    return books_to_return

@app.get("/books/publish/", status_code=status.HTTP_200_OK)
async def read_books_by_publish_date(published_date: int = Query(gt=1999, lt=2031)):
    books_to_return = []
    for book in BOOKS:
        if book.publish_date == published_date:
            books_to_return.append(book)
    return books_to_return


#cria um livro novo passando o modelo BookModel como obrigatorio
@app.post("/create_book", status_code=status.HTTP_201_CREATED)
async def create_book(book_request: BookModel): 
    new_book = Book(**book_request.model_dump())
    BOOKS.append(put_book_id(new_book))


def put_book_id(book: Book):
    book.id = 1 if len(BOOKS) == 0 else BOOKS[-1].id + 1
    return book


@app.put("/books/update_book", status_code=status.HTTP_204_NO_CONTENT)
async def update_book(book: BookModel):
    book_chaged = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book.id:
            BOOKS[i] == Book(**book.model_dump())
            book_chaged = True
    if not book_chaged:
        raise HTTPException(status_code=404, detail='Item not found')


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int = Path(gt=0)):
    book_deleted = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            BOOKS.pop(i)
            book_deleted = True
            break
    if not book_deleted:
        raise HTTPException(status_code=404, detail='Item not found')
            
    




