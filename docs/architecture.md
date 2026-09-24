# ThreatLens — Architecture

## System architecture
```mermaid
flowchart LR
    subgraph Client
      UI[React SOC Dashboard<br/>Vite + Tailwind + Recharts]
    end
    subgraph API[FastAPI backend]
      R[Routes: detect / alerts / dashboard / model / auth]
      ENG[Detection Engine]
      RISK[Risk Engine]
      AN[AI Analyst]
      REPO[Repository]
    end
    subgraph ML[ML artifacts]
      PRE[Preprocessor]
      CLF[Classifier]
      IF[Isolation Forest]
    end
    DB[(PostgreSQL / SQLite)]
    SIM[Event Simulator]

    UI -->|HTTP /api| R
    SIM -->|/api/detect/batch| R
    R --> ENG --> PRE
    ENG --> CLF
    ENG --> IF
    ENG --> RISK --> REPO --> DB
    R --> AN
    R --> REPO
```

## Detection data flow
```mermaid
flowchart TD
    E[Security event ~40 features] --> P[Preprocess<br/>scale + one-hot]
    P --> C[Classifier<br/>threat type + confidence]
    P --> A[Isolation Forest<br/>anomaly score]
    C --> RK[Risk engine 0-100]
    A --> RK
    E --> RK
    RK --> AL[Alert created + stored]
    AL --> D[Dashboard + AI explanation]
```

## Database ER diagram
```mermaid
erDiagram
    SECURITY_EVENTS ||--o| ALERTS : "raises"
    SECURITY_EVENTS ||--o{ MODEL_PREDICTIONS : "has"
    USERS ||--o{ AUDIT_LOGS : "performs"

    SECURITY_EVENTS {
      int id PK
      string event_id
      datetime timestamp
      string source_ip
      string protocol_type
      string service
      json features
      string prediction
      float confidence
      float anomaly_score
    }
    ALERTS {
      int id PK
      string alert_id
      string event_id FK
      string threat_type
      string risk_level
      int risk_score
      string status
      json evidence
      datetime created_at
    }
    MODEL_PREDICTIONS {
      int id PK
      string event_id FK
      string model_name
      string prediction
      float confidence
    }
    USERS {
      int id PK
      string email
      string password_hash
      string role
    }
    AUDIT_LOGS {
      int id PK
      int user_id FK
      string action
      json meta
    }
```
