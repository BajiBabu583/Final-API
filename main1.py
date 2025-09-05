from fastapi import FastAPI

app=FastAPI()


@app.get('/')
def baji():
    return{"name":"Baji","Address":"Hyderabad"}


