from pathlib import Path
from fastapi import FastAPI,Depends,HTTPException,responses,status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from database import create_engine,Base,get_db,sessionmaker,sessionLoad,engine
from schema import user,signup,expense,income
from auth import hash_password,verify_password,create_access_token,get_current_user
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import session
from models import User,Expense,Income

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"



app=FastAPI()
Base.metadata.create_all(bind=engine)
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"],)



@app.get("/hello")
def home_page():
  return "hello and welcome to the home page here"


from sqlalchemy.orm import Session

@app.post("/register")
def register_user(asd: user, db: Session = Depends(get_db)):

    if asd.pass1 != asd.pass2:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match"
        )

    existing_email = db.query(User).filter(
        User.email == asd.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    existing_phone = db.query(User).filter(
        User.phone == asd.phone
    ).first()

    if existing_phone:
        raise HTTPException(
            status_code=409,
            detail="Phone number already exists"
        )

    hashed_password = hash_password(asd.pass1)

    new_user = User(
        name=asd.name,
        email=asd.email,
        phone=asd.phone,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token(new_user.id)

    return {
        "message": "User created successfully",
        "access_token": token,
        "token_type": "bearer"
    }



@app.get("/login")
def login_page_get():
  return FileResponse(FRONTEND_DIR / "sign.html")


@app.post("/login")
def sign_up(asd:signup,db:session=Depends(get_db)):
  z=db.query(User).filter(User.email==asd.email).first()
  if z is None or not verify_password(asd.pass1,z.password): 
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="the enteredddd email or the password is wrong")
  
  token=create_access_token(z.id)
  
  return {
        "access_token": token,
        "token_type": "bearer"
    }

@app.get("/home")
def home_page(current_user:User=Depends(get_current_user)):
  return {
    "message":"user has logged in succesfuly using jwt",
    "user_id":current_user.id,
    "name":current_user.name,
    "email":current_user.email
  }
  
@app.post("/expense")
def expense_page(asd:expense,db:session=Depends(get_db),current_user:User=Depends(get_current_user)):
  exp=Expense(amount=asd.amount,desc=asd.desc,cat=asd.cat,time=asd.time,user_id=current_user.id)
  db.add(exp)
  db.commit()
  db.refresh(exp)
  return {
    "message":"your expense have been added to the database",
    "expense_id":exp.id,
    "user_id":current_user.id,
    "amount":exp.amount
  }
  
@app.get("/view")
def view_expense_page(current_user:User=Depends(get_current_user),db:session=Depends(get_db)):
  z=db.query(Expense).filter(Expense.user_id==current_user.id).all()
  print(z)
  return z


@app.get("/remove")
def remove_expense_page():
  return FileResponse(FRONTEND_DIR / "remove.html")


@app.get("/analytics")
def analytics_page():
  return FileResponse(FRONTEND_DIR / "analytics.html")


@app.delete("/expense/{expense_id}")
def delete_expense(expense_id:int,db:session=Depends(get_db),current_user:User=Depends(get_current_user)):
  exp=db.query(Expense).filter(Expense.id==expense_id,Expense.user_id==current_user.id).first()
  if exp is None:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Expense not found")
  db.delete(exp)
  db.commit()
  return {
    "message":"Expense deleted successfully",
    "expense_id":expense_id
  }


@app.post("/income")
def add_income(asd:income,db:session=Depends(get_db),current_user:User=Depends(get_current_user)):
  inc=Income(
    amount=asd.amount,
    source=asd.source,
    date=asd.date,
    payment_method=asd.payment_method,
    user_id=current_user.id
  )
  db.add(inc)
  db.commit()
  db.refresh(inc)
  return {
    "message":"your income has been added to the database",
    "income_id":inc.id,
    "user_id":current_user.id,
    "amount":inc.amount
  }


@app.get("/income")
def view_income(current_user:User=Depends(get_current_user),db:session=Depends(get_db)):
  return db.query(Income).filter(Income.user_id==current_user.id).all()


# @app.get("/login.html")
# def login_html():
#   return FileResponse(FRONTEND_DIR / "sign.html")


app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
