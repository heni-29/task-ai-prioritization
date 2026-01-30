from database import engine, Base
from models.user import User
from models.team import Team, TeamMember
from models.task import Task, TaskDependency
from models.ai import AIPrioritization, AITaskScore

Base.metadata.create_all(bind=engine)

print("Tables created successfully.")
