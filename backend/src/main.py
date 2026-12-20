"""
Project-1 FastAPI application


This is main-entry point with:
- Seperated Concerns (routes, services, repositories, workers)
- Async job queue with arq

"""

from contextlib import asynccontextmanager
import logging
import time

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder



app = FastAPI()


@app.get('/')
def read_root():
    """Root Endpoint"""
    return {
        "name" : "Project-1 API",
        "version":"0.1.0",
        "status":"running",
        "docs" :"/docs",
        "architecture":"job queue"
    }

@app.get('/health')
def health_check():
    """Basic Health Check"""
    return {
        "status":"Healthy"
    }
