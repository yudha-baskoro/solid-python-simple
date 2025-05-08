# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import (
    user_routes, 
    auth_routes, 
    material_property_routes, 
    material_property_item_routes, 
    uom_routes, 
    material_category_routes,
    material_category_item_routes
)

app = FastAPI()

origins = [
    "http://localhost:3000",
    "https://prodis.bmrpallets.com"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router, prefix="/api/v1")
app.include_router(user_routes.router, prefix="/api/v1")
app.include_router(uom_routes.router, prefix="/api/v1")
app.include_router(material_property_routes.router, prefix="/api/v1")
app.include_router(material_property_item_routes.router, prefix="/api/v1")
app.include_router(material_category_routes.router, prefix="/api/v1")
app.include_router(material_category_item_routes.router, prefix="/api/v1")