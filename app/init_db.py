from app.core.database import Base, engine
from app.models import User, Appointment, MedicalRecord

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("CareConnect database tables are ready.")
