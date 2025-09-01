# Guardian Droid Architecture Documentation

## System Overview

Guardian Droid is a comprehensive fake banking APK detection system that implements a multi-layered approach combining static analysis, dynamic analysis, and machine learning to achieve high detection accuracy with minimal false positives.

## Architecture Components

### 1. API Gateway (FastAPI)
- **Purpose**: Central entry point for all client requests
- **Technology**: FastAPI with WebSocket support
- **Key Features**:
  - File upload handling
  - Real-time status updates via WebSocket
  - Request routing and load balancing
  - Authentication and authorization
  - Rate limiting

### 2. Message Queue (Redis)
- **Purpose**: Asynchronous task distribution
- **Technology**: Redis with pub/sub
- **Queues**:
  - `static_analysis_queue`: Static analysis tasks
  - `dynamic_analysis_queue`: Dynamic analysis tasks
  - `ml_inference_queue`: ML prediction tasks

### 3. Static Analysis Worker
- **Purpose**: Analyze APK files without execution
- **Technology**: Python + Androguard
- **Analysis Components**:
  - Permission analysis
  - Certificate validation
  - Code structure analysis
  - String entropy analysis
  - API call analysis
  - Obfuscation detection
  - Banking-specific indicators

### 4. Dynamic Analysis Worker
- **Purpose**: Analyze APK behavior in sandboxed environment
- **Technology**: Docker + Android Emulator
- **Analysis Components**:
  - Behavior monitoring
  - Network traffic analysis
  - File operations monitoring
  - API call monitoring
  - Overlay attack detection
  - Keylogger detection

### 5. ML Inference Service
- **Purpose**: Machine learning-based classification
- **Technology**: Python + scikit-learn
- **Features**:
  - Feature extraction from static and dynamic analysis
  - Random Forest classification
  - Confidence scoring
  - Model persistence and versioning

### 6. Database (PostgreSQL)
- **Purpose**: Persistent storage for analysis results
- **Schema**:
  - `analyses`: Main analysis records
  - `static_analysis`: Static analysis results
  - `dynamic_analysis`: Dynamic analysis results
  - `ml_results`: ML prediction results
  - `threat_intelligence`: Threat intelligence feeds
  - `malicious_samples`: Known malicious samples
  - `benign_samples`: Known benign samples

### 7. File Storage (MinIO)
- **Purpose**: Object storage for APK files
- **Features**:
  - Scalable object storage
  - Version control
  - Access control
  - Web console for management

### 8. Web Dashboard (React)
- **Purpose**: User interface for system interaction
- **Technology**: React + Material-UI
- **Features**:
  - Real-time monitoring
  - File upload interface
  - Analysis results visualization
  - Statistics and reporting
  - System health monitoring

## Data Flow

### 1. APK Upload Process
```
Client → API Gateway → MinIO Storage → Database Record → Queue Tasks
```

### 2. Analysis Pipeline
```
Static Analysis: Queue → Worker → Database → ML Queue
Dynamic Analysis: Queue → Worker → Database → ML Queue
ML Inference: Queue → Service → Database → Status Update
```

### 3. Real-time Updates
```
Analysis Progress → WebSocket → Dashboard → UI Update
```

## Security Features

### 1. Input Validation
- File type validation (APK only)
- File size limits (100MB max)
- Malicious file scanning

### 2. Sandboxing
- Isolated Docker containers
- Network isolation
- Resource limits

### 3. Access Control
- API authentication
- Role-based permissions
- Rate limiting

### 4. Data Protection
- Encrypted storage
- Secure communication
- Audit logging

## Performance Optimizations

### 1. Scalability
- Horizontal scaling with Docker
- Load balancing
- Auto-scaling based on queue size

### 2. Caching
- Redis caching for frequent queries
- Model caching for ML inference
- Result caching for repeated analyses

### 3. Parallel Processing
- Concurrent static and dynamic analysis
- Batch processing for multiple APKs
- Asynchronous task execution

## Monitoring and Logging

### 1. Application Logs
- Structured logging with JSON format
- Log aggregation with Elasticsearch
- Log visualization with Kibana

### 2. Performance Metrics
- Response time monitoring
- Throughput tracking
- Error rate monitoring
- Resource utilization

### 3. Health Checks
- Service health endpoints
- Database connectivity checks
- Queue status monitoring

## Deployment Architecture

### Development Environment
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Local Docker  │    │   Local Storage │    │   Local Network │
│   Containers    │    │   (Volumes)     │    │   (Bridge)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Production Environment
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Load Balancer │    │   Auto Scaling  │    │   CDN/Storage   │
│   (NGINX)       │    │   Groups        │    │   (S3/MinIO)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Technology Stack

### Backend
- **API Framework**: FastAPI
- **Message Queue**: Redis
- **Database**: PostgreSQL
- **Object Storage**: MinIO
- **ML Framework**: scikit-learn
- **APK Analysis**: Androguard

### Frontend
- **Framework**: React
- **UI Library**: Material-UI
- **Charts**: Chart.js
- **State Management**: React Query
- **File Upload**: React Dropzone

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Monitoring**: Elasticsearch + Kibana
- **Logging**: Structured JSON logs

## Configuration Management

### Environment Variables
- Database connection strings
- API keys and secrets
- Service endpoints
- Performance tuning parameters

### Configuration Files
- Docker Compose configuration
- Database schema definitions
- ML model configurations
- Logging configurations

## Backup and Recovery

### Data Backup
- Database backups (PostgreSQL)
- Object storage backups (MinIO)
- Configuration backups
- ML model backups

### Disaster Recovery
- Multi-region deployment
- Automated failover
- Data replication
- Recovery procedures

## Future Enhancements

### 1. Advanced ML
- Deep learning models
- Transfer learning
- Ensemble methods
- AutoML capabilities

### 2. Threat Intelligence
- Real-time threat feeds
- IOC integration
- Community sharing
- Automated updates

### 3. Advanced Analytics
- Predictive analytics
- Trend analysis
- Anomaly detection
- Risk scoring

### 4. Integration
- SIEM integration
- EDR integration
- API integrations
- Webhook support
