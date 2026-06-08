from fastapi import FastAPI
from sqladmin import Admin
from mysite.database.db import engine
from .views import UserProfileAdmin, SkillCategoryAdmin, SkillAdmin, SkillSwapTransactionAdmin

def setup_admin(shop_app: FastAPI):
    admin = Admin(shop_app, engine)
    admin.add_view(UserProfileAdmin)
    admin.add_view(SkillCategoryAdmin)
    admin.add_view(SkillAdmin)
    admin.add_view(SkillSwapTransactionAdmin)