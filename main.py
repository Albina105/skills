from fastapi import FastAPI
import uvicorn
# Подключаем абсолютно все созданные модули из папки api
from mysite.api import auth, category, skills, swap, user
from mysite.admin.setup import setup_admin

app = FastAPI(title="Обмен навыками")


app.include_router(user.user_router)
app.include_router(category.category_router)
app.include_router(skills.skills_router)
app.include_router(swap.swap_router)
app.include_router(auth.auth_router)

setup_admin(app)

if __name__ == '__main__':
    uvicorn.run(app, host="127.0.0.1", port=8000)
