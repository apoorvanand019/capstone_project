"""FastAPI service exposing CRUD operations over the countries database."""

import sqlite3

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from database import CountryDatabaseManager

app = FastAPI(title="Country Data API")
db = CountryDatabaseManager()


class CountryCreate(BaseModel):
    name: str = Field(..., min_length=1)
    capital: str
    population: int = Field(..., ge=0)
    area: float = Field(..., ge=0)


class CountryUpdate(BaseModel):
    capital: str
    population: int = Field(..., ge=0)
    area: float = Field(..., ge=0)


class CountryOut(BaseModel):
    name: str
    capital: str
    population: int
    area: float


@app.get("/countries", response_model=list[CountryOut])
def list_countries():
    return db.read_all()


@app.post("/countries", response_model=CountryOut, status_code=status.HTTP_201_CREATED)
def create_country(country: CountryCreate):
    try:
        db.create(country.model_dump())
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Country '{country.name}' already exists",
        )
    return country.model_dump()


@app.get("/countries/{country_name}", response_model=CountryOut)
def get_country(country_name: str):
    country = db.read_one(country_name)
    if country is None:
        raise HTTPException(status_code=404, detail=f"Country '{country_name}' not found")
    return country


@app.put("/countries/{country_name}", response_model=CountryOut)
def update_country(country_name: str, country: CountryUpdate):
    if not db.update(country_name, country.capital, country.population, country.area):
        raise HTTPException(status_code=404, detail=f"Country '{country_name}' not found")
    return db.read_one(country_name)


@app.delete("/countries/{country_name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_country(country_name: str):
    if not db.delete(country_name):
        raise HTTPException(status_code=404, detail=f"Country '{country_name}' not found")
