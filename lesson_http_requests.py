from fastapi import FastAPI, HTTPException
from typing import Optional, List, Dict, Tuple
from pydantic import BaseModel

# Инициализация класса приложения
app = FastAPI()

# Классы-наследники pydantic.BaseModel для проверки соответствия типов
class Author(BaseModel):
    id: int
    name: str
    lastname: str
    age: int

class Article(BaseModel):
    id: int
    headline: str
    author_id: int
    body: str

class ArticleCreate(BaseModel):
    headline: str
    body: str
    author_id: int

class ArticleEdit(BaseModel):
    headline: str
    body: str

# Список авторов
authors_list = [
    {'id': 1, 'name': 'Ivan', 'lastname': 'Ivanov', 'age': 25},
    {'id': 2, 'name': 'Sergey', 'lastname': 'Sergeev', 'age': 41},
    {'id': 3, 'name': 'Kirill', 'lastname': 'Kirillov', 'age': 33},
    {'id': 4, 'name': 'Nikolay', 'lastname': 'Nikolaev', 'age': 29},
    {'id': 5, 'name': 'Alexander', 'lastname': 'Alexandrov', 'age': 48}
]

# Список статей
articles_list = [
    {'id': 1, 'headline': 'headline1', 'author_id': 1, 'body': 'body1'},
    {'id': 2, 'headline': 'headline2', 'author_id': 2, 'body': 'body2'},
    {'id': 3, 'headline': 'headline3', 'author_id': 3, 'body': 'body3'},
    {'id': 4, 'headline': 'headline4', 'author_id': 4, 'body': 'body4'},
    {'id': 5, 'headline': 'headline5', 'author_id': 5, 'body': 'body5'}
]

def find_author_by_id(id: int) -> Author:
    """Функция поиска автора по его id"""
    for author in authors_list:
        if author['id'] == id:
            return Author(**author)
    raise ValueError("Author not found")

@app.post("/articles/add")
async def add_article(article: ArticleCreate) -> Tuple[Article, Author]:
    """Функция добавления статьи"""
    try:
        author = find_author_by_id(article.author_id)
        new_article_id = len(articles_list) + 1
        new_article = {'id': new_article_id, 'headline': article.headline,
                        'author_id': article.author_id, 'body': article.body}
        articles_list.append(new_article)
        return (Article(**new_article), author)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail='Author not found')
    
@app.put("/articles/edit/{id}")
async def edit_article(id: int, article_edit: ArticleEdit) -> Tuple[Article, Author]:
    """Функция редактирования статьи"""
    for article in articles_list:
        if article['id'] == id:
            if article_edit.headline:
                article['headline'] = article_edit.headline
            if article_edit.body:
                article['body'] = article_edit.body
            return (Article(**article), find_author_by_id(article['id']))
    raise HTTPException(status_code=404, detail='Article')

@app.delete("/articles/delete/{id}")
async def delete_article(id: int) -> str:
    """Функция удаления статьи"""
    for article in articles_list:
        if article['id'] == id:
            articles_list.remove(article)
            return "Article removed successfully"
    raise HTTPException(status_code=404, detail="Article not found")


@app.get("/")
async def home() -> str:
    """Функция показа домашней страницы"""
    return "Welcome!"

@app.get("/articles")
async def get_all_articles() -> List[Tuple[Article, Author]]:
    """Функция показа страницы со всеми статьями"""
    return [(Article(**article), find_author_by_id(article['author_id'])) for article in articles_list]

@app.get("/articles/{id}")
async def get_article_by_id(id: int) -> Tuple[Article, Author]:
    """Функция показа страницы со статьёй с определённым id"""
    for article in articles_list:
        if article['id'] == id:
            return (Article(**article), find_author_by_id(article['author_id']))
    raise HTTPException(404, detail="Article not found")

@app.get("/search")
async def search(article_id: Optional[int] = None) -> Dict[str, Optional[Tuple[Article, Author]]]:
    """Функция отображения страницы для поиска статьи по её id"""
    if article_id:
        for article in articles_list:
            if article['id'] == article_id:
                return {"data": (Article(**article), find_author_by_id(article['author_id']))}
    else:
        return {"data": None}