from model.user import *


def if_admin(id):
        session = Admin().Session()
        result = session.query(Admin).filter(Admin.id == id).first()
        session.commit()

        if result == None:
            return False
        return True
    
    
def if_super_admin(id):
    session = Admin().Session()
    result = session.query(Admin).filter(Admin.id == id).first()
    session.commit()

    if result != None and result.is_superadmin == True:
        return True
    return False