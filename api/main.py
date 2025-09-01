from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import redis
import json
import uuid
import os
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor
import minio
from minio.error import S3Error
import logging
from typing import List, Dict, Any
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Guardian Droid API",
    description="Fake Banking APK Detection System API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/guardian_droid")
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")

# Initialize connections
redis_client = redis.from_url(REDIS_URL)
minio_client = minio.Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False
)

# WebSocket connections for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

def get_db_connection():
    """Get database connection"""
    return psycopg2.connect(DATABASE_URL)

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        # Create MinIO bucket if it doesn't exist
        if not minio_client.bucket_exists("apk-uploads"):
            minio_client.make_bucket("apk-uploads")
        logger.info("MinIO bucket initialized")
    except Exception as e:
        logger.error(f"Failed to initialize MinIO: {e}")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Guardian Droid API is running", "status": "healthy"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    health_status = {
        "api": "healthy",
        "redis": "unknown",
        "database": "unknown",
        "minio": "unknown"
    }
    
    # Check Redis
    try:
        redis_client.ping()
        health_status["redis"] = "healthy"
    except:
        health_status["redis"] = "unhealthy"
    
    # Check Database
    try:
        conn = get_db_connection()
        conn.close()
        health_status["database"] = "healthy"
    except:
        health_status["database"] = "unhealthy"
    
    # Check MinIO
    try:
        minio_client.bucket_exists("apk-uploads")
        health_status["minio"] = "healthy"
    except:
        health_status["minio"] = "unhealthy"
    
    return health_status

@app.post("/upload")
async def upload_apk(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    source: str = "manual",
    user_id: str = None
):
    """Upload APK for analysis"""
    
    if not file.filename.endswith('.apk'):
        raise HTTPException(status_code=400, detail="Only APK files are allowed")
    
    # Generate unique ID for this analysis
    analysis_id = str(uuid.uuid4())
    
    try:
        # Save file to MinIO
        file_content = await file.read()
        minio_client.put_object(
            "apk-uploads",
            f"{analysis_id}/{file.filename}",
            file_content,
            length=len(file_content)
        )
        
        # Create analysis record in database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO analyses (id, filename, source, user_id, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (analysis_id, file.filename, source, user_id, "uploaded", datetime.utcnow()))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        # Queue analysis tasks
        background_tasks.add_task(queue_static_analysis, analysis_id)
        background_tasks.add_task(queue_dynamic_analysis, analysis_id)
        
        # Broadcast to WebSocket clients
        await manager.broadcast(json.dumps({
            "type": "analysis_started",
            "analysis_id": analysis_id,
            "filename": file.filename,
            "timestamp": datetime.utcnow().isoformat()
        }))
        
        return {
            "analysis_id": analysis_id,
            "status": "uploaded",
            "message": "APK uploaded successfully and queued for analysis"
        }
        
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail="Upload failed")

@app.get("/analysis/{analysis_id}")
async def get_analysis_status(analysis_id: str):
    """Get analysis status and results"""
    
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # Get analysis record
        cursor.execute("""
            SELECT * FROM analyses WHERE id = %s
        """, (analysis_id,))
        
        analysis = cursor.fetchone()
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        # Get static analysis results
        cursor.execute("""
            SELECT * FROM static_analysis WHERE analysis_id = %s
        """, (analysis_id,))
        static_results = cursor.fetchone()
        
        # Get dynamic analysis results
        cursor.execute("""
            SELECT * FROM dynamic_analysis WHERE analysis_id = %s
        """, (analysis_id,))
        dynamic_results = cursor.fetchone()
        
        # Get ML results
        cursor.execute("""
            SELECT * FROM ml_results WHERE analysis_id = %s
        """, (analysis_id,))
        ml_results = cursor.fetchone()
        
        return {
            "analysis": dict(analysis),
            "static_analysis": dict(static_results) if static_results else None,
            "dynamic_analysis": dict(dynamic_results) if dynamic_results else None,
            "ml_results": dict(ml_results) if ml_results else None
        }
        
    finally:
        cursor.close()
        conn.close()

@app.get("/analyses")
async def list_analyses(
    limit: int = 50,
    offset: int = 0,
    status: str = None,
    source: str = None
):
    """List all analyses with optional filtering"""
    
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        query = "SELECT * FROM analyses WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = %s"
            params.append(status)
        
        if source:
            query += " AND source = %s"
            params.append(source)
        
        query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        analyses = cursor.fetchall()
        
        return {
            "analyses": [dict(analysis) for analysis in analyses],
            "total": len(analyses),
            "limit": limit,
            "offset": offset
        }
        
    finally:
        cursor.close()
        conn.close()

@app.get("/statistics")
async def get_statistics():
    """Get system statistics"""
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Total analyses
        cursor.execute("SELECT COUNT(*) FROM analyses")
        total_analyses = cursor.fetchone()[0]
        
        # Malicious detections
        cursor.execute("SELECT COUNT(*) FROM analyses WHERE status = 'malicious'")
        malicious_count = cursor.fetchone()[0]
        
        # Benign detections
        cursor.execute("SELECT COUNT(*) FROM analyses WHERE status = 'benign'")
        benign_count = cursor.fetchone()[0]
        
        # Pending analyses
        cursor.execute("SELECT COUNT(*) FROM analyses WHERE status IN ('uploaded', 'processing')")
        pending_count = cursor.fetchone()[0]
        
        # Recent detections (last 24 hours)
        cursor.execute("""
            SELECT COUNT(*) FROM analyses 
            WHERE created_at >= NOW() - INTERVAL '24 hours'
        """)
        recent_count = cursor.fetchone()[0]
        
        return {
            "total_analyses": total_analyses,
            "malicious_detections": malicious_count,
            "benign_detections": benign_count,
            "pending_analyses": pending_count,
            "recent_analyses_24h": recent_count,
            "detection_rate": (malicious_count / total_analyses * 100) if total_analyses > 0 else 0
        }
        
    finally:
        cursor.close()
        conn.close()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back for testing
            await manager.send_personal_message(f"Message received: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

def queue_static_analysis(analysis_id: str):
    """Queue static analysis task"""
    try:
        redis_client.lpush("static_analysis_queue", analysis_id)
        logger.info(f"Queued static analysis for {analysis_id}")
    except Exception as e:
        logger.error(f"Failed to queue static analysis: {e}")

def queue_dynamic_analysis(analysis_id: str):
    """Queue dynamic analysis task"""
    try:
        redis_client.lpush("dynamic_analysis_queue", analysis_id)
        logger.info(f"Queued dynamic analysis for {analysis_id}")
    except Exception as e:
        logger.error(f"Failed to queue dynamic analysis: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
