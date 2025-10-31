from sqlalchemy import Column, Integer, Date, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from model.connection import *
import datetime

Base = declarative_base()

class Stat(Base):
    def __init__(self, date = '', visiteurs = 0, connexions = 0, inscriptions = 0):
        self.date = date
        self.visiteurs = visiteurs
        self.connexions = connexions
        self.inscriptions = inscriptions
        self.Session = sessionmaker(bind = engine)
    
    __tablename__ = 'stats'
    date = Column(Date, primary_key=True)
    visiteurs = Column(Integer, default=0)
    connexions = Column(Integer, default=0)
    inscriptions = Column(Integer, default=0)
    
    def Search(self):
        session = self.Session()
        result = session.query(Stat).filter(Stat.date == self.date).first()
        session.commit()

        if result == None:
            return False
        return True
    
    def Get_today(self):
        session = self.Session()
        result = session.query(Stat).filter(Stat.date == self.date).first()

        if result == None:
            return False
        return result
    
    
    def Add(self):
        if self.Search():
            print('Ca existe deja')
        else:
            try:
                session = self.Session()
                session.add(self)
                session.commit()
                session.refresh(self)
            except(sqlalchemy.exc.IntegrityError):
                print("Erreur Un tuple avec le meme id existe deja")
                
                
    def Update(self, date):
        session = self.Session()
        result = session.query(Stat).filter(Stat.date == date).first()
        if result != None:
            if self.visiteurs != 0:
                result.visiteurs = self.visiteurs
            if self.connexions != 0:
                result.connexions = self.connexions
            if self.inscriptions != 0:
                result.inscriptions = self.inscriptions
            
            session.commit()
            return True
        return False
    
    
    
class Reservation(Base):
    def __init__(self, type = 0):
        self.type = type
        self.Session = sessionmaker(bind = engine)
    
    __tablename__ = 'reservation'
    id = Column('id', Integer, primary_key = True, autoincrement = True)
    type = Column('type', String(255))
    
    
    def Search(self):
        session = self.Session()
        result = session.query(Stat).filter(Stat.id == self.id).first()
        session.commit()

        if result == None:
            return False
        return True
    
    
    def Add(self):
        try:
            session = self.Session()
            session.add(self)
            session.commit()
            session.refresh(self)
        except(sqlalchemy.exc.IntegrityError):
            print("Erreur Un tuple avec le meme id existe deja")
                
    def Get_nb_type(self):
        session = self.Session()
        result = session.query(Reservation).filter(Reservation.type == self.type).all()
        return result
    
Base.metadata.create_all(engine)