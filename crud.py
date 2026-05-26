from sqlalchemy.orm import Session 
import models,schemas




def create_cycle(db:Session,cycle:schemas.CycleCreate):
    db_cycle=models.Cycle(start_date=cycle.last_period,duration=cycle.cycle_length)
    db.add(db_cycle)
    db.commit()
    db.refresh(db_cycle)
    return db_cycle




def get_all_cycles(db:Session):
    return db.query(models.Cycle).all()