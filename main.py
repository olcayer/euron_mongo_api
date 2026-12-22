from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
from dotenv import load_dotenv


load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

client = AsyncIOMotorClient(MONGO_URI) 
db = client["euron_o"]
euron_data = db["euron_o_coll"]

app = FastAPI()

class eurondata(BaseModel):
    name: str
    phone: int
    city: str
    course: str

class eurondata_patch(BaseModel):
    name: str | None = None
    phone: int | None = None
    city: str | None = None
    course: str | None = None

@app.post("/euron/insert")
async def euron_data_insert_helper(data: eurondata):
    result = await euron_data.insert_one(data.dict())
    return str(result.inserted_id)


def euron_helper(doc):
    doc["id"] = str(doc["_id"])
    del doc["_id"]
    return doc

@app.get("/euron/getdata")
async def get_euron_data():
    items = []
    cursor = euron_data.find({})
    async for document in cursor:
        items.append(euron_helper(document))
    return items


@app.get("/euron/showdata")
async def show_euron_data():
    items = []
    cursor = euron_data.find({})
    async for document in cursor:
        items.append(euron_helper(document))
    return items

@app.put("/euron/update/{id}")
async def update_euron_data(id: str, data: eurondata):
    if not ObjectId.is_valid(id):
        raise HTTPException(
            status_code=400, detail="Invalid ID"
        )
    result = await euron_data.replace_one(
        {"_id": ObjectId(id)},
        data.model_dump()
    )
    if result.matched_count == 1:
        return {"status": "success"}
    raise HTTPException(
        status_code=404, detail="Item not found"
    )

@app.patch("/euron/patch/{id}")
async def patch_euron_data(id: str, data: eurondata_patch):
    if not ObjectId.is_valid(id):
        raise HTTPException(
            status_code=400, detail="Invalid ID"
        )
    update_data = data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )
    if not update_data:
        raise HTTPException(
            status_code=400, detail="No data to update"
        )
    result = await euron_data.update_one(
    {"_id": ObjectId(id)},
    {"$set": data.model_dump(exclude_unset=True)}
    )
    if result.matched_count == 1:
        return {"status": "success"}
    raise HTTPException(
        status_code=404, detail="Item not found"
    )  

@app.delete("/euron/delete/{id}")
async def delete_euron_data(id: str):
    if not ObjectId.is_valid(id):
        raise HTTPException(
            status_code=400, detail="Invalid ID"
        )
    result = await euron_data.delete_one(
        {"_id": ObjectId(id)}
    )
    if result.deleted_count == 1:
        return {"status": "success"}
    raise HTTPException(
        status_code=404, detail="Item not found"
    )