from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field  # <- Sudah ditambah Field di sini
from typing import Optional
from datetime import date

import mysql.connector
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = FastAPI(title="Kas RW Backend API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

# Schema dengan Example Value agar Swagger tidak default ke tulisan "string"
class TransactionBase(BaseModel):
    tanggal: date = Field(..., examples=["2026-05-18"])
    keterangan: str = Field(..., examples=["Uang kas bulanan warga"])
    jenis: str = Field(..., examples=["pemasukan"])
    jumlah: float = Field(..., examples=[50000.0])

    # Konfigurasi skema json bawaan untuk Swagger UI otomatis membaca contoh di atas
    model_config = {
        "json_schema_extra": {
            "example": {
                "tanggal": "2026-05-18",
                "keterangan": "Uang kas bulanan warga",
                "jenis": "pemasukan",
                "jumlah": 50000.0
            }
        }
    }

class UpdateTransaksi(BaseModel):
    tanggal: Optional[date] = None
    keterangan: Optional[str] = None
    jenis: Optional[str] = None
    jumlah: Optional[float] = None

@app.get("/")
def root():
    return {"message": "Welcome to the Kas RW Backend API!"}

@app.post("/transaksi", status_code=201)
def create_transaksi(transaksi: TransactionBase):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "INSERT INTO transaksi (tanggal, keterangan, jenis, jumlah) VALUES (%s, %s, %s, %s)"
        
        # .strip().lower() memastikan data teks bersih dan berbentuk huruf kecil sesuai ENUM database
        values = (
            transaksi.tanggal,
            str(transaksi.keterangan).strip(),
            str(transaksi.jenis).strip().lower(),
            transaksi.jumlah,
        )
        
        cursor.execute(query, values)
        conn.commit()
        new_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return {"id": new_id, "message": "Transaction created successfully!"}
        
    except mysql.connector.Error as err:
        raise HTTPException(status_code=400, detail=f"Database Error: {err}")