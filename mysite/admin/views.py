from mysite.database.models import UserProfile, SkillCategory, Skill, SkillSwapTransaction
from sqladmin import ModelView

class UserProfileAdmin(ModelView, model=UserProfile):
    column_list = [UserProfile.id, UserProfile.username, UserProfile.time_balance]

class SkillCategoryAdmin(ModelView, model=SkillCategory):
    column_list = [SkillCategory.id, SkillCategory.category_name]

class SkillAdmin(ModelView, model=Skill):
    column_list = [Skill.id, Skill.skill_name, Skill.is_offering, Skill.owner_id]

class SkillSwapTransactionAdmin(ModelView, model=SkillSwapTransaction):
    column_list = [SkillSwapTransaction.id, SkillSwapTransaction.status, SkillSwapTransaction.hours_duration]