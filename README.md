# SQLite WAL Supplier Contract Sync Governance Platform

## The Problem

Supplier contracts often arrive from external repositories as versioned records. When synchronization and approval are performed independently, an older contract revision can overwrite a newer local state or a released contract can be modified after approval without traceable control.

## The Solution

This platform uses SQLite Write-Ahead Logging for resilient local concurrency and applies a governed contract lifecycle. Contract clerks create drafts, integration governors synchronize only a newer upstream version, and contract managers approve only synchronized contracts. Approved contracts reject further synchronization, preserving the released decision.

## Live Demo & Tech Stack

The API binds to `0.0.0.0:14700` for local LAN usage. The stack uses Python 3.12, SQLite WAL mode, Flask, SQL transactions, GitHub Actions, and a portable relational audit migration.

| Concern | Implementation |
| --- | --- |
| Concurrency | SQLite WAL mode supports durable read and write coordination |
| Version safety | Synchronization requires an advancing upstream version |
| Approval control | Only synchronized contracts may be approved |
| Immutability | Approved contracts cannot return to the sync workflow |

## Local Setup & Run Instructions

```bash
git clone https://github.com/kholipha-ahmmad-al-amin/sqlite-wal-supplier-contract-sync-governance-platform.git
cd sqlite-wal-supplier-contract-sync-governance-platform
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 -m src.api
curl -X POST http://127.0.0.1:14700/contracts -H 'Content-Type: application/json' -H 'X-Role: contract-clerk' -d '{"contract_id":"CTR-254","supplier_id":"SUP-254"}'
```

## System Documentation (Mermaid.js)
### Architecture
```mermaid
flowchart LR
  Clerk[Contract clerk] --> API[Contract sync API]
  API --> WAL[SQLite WAL database]
  Governor[Integration governor] --> API
  Manager[Contract manager] --> API
  WAL --> Audit[Contract audit ledger]
```
### ERD
```mermaid
erDiagram
  SUPPLIER_CONTRACT_SYNC_INDEX ||--o{ SUPPLIER_CONTRACT_SYNC_AUDITS : records
  SUPPLIER_CONTRACT_SYNC_INDEX { string contract_id string supplier_id int version string state }
```
### Data Flow
```mermaid
flowchart TD
  Draft[Create contract draft] --> Sync[Sync newer upstream version]
  Sync --> State{Synchronized}
  State -->|Yes| Approve[Approve contract]
  Approve --> Lock[Reject later synchronization]
```
### Use Case
```mermaid
flowchart LR
  Clerk[Contract clerk] --> Create[Create contract]
  Governor[Integration governor] --> Synchronize[Synchronize version]
  Manager[Contract manager] --> Approve[Approve synchronized contract]
  Auditor[Auditor] --> Review[Review audit ledger]
```
### Sequence
```mermaid
sequenceDiagram
  participant C as Contract clerk
  participant S as Sync API
  participant D as SQLite WAL
  participant M as Contract manager
  C->>S: Create draft contract
  S->>D: Store version one
  M->>S: Approve synchronized contract
  S->>D: Record approved state
```

## Owner
Created and maintained by Kholipha Ahmmad Al-Amin.
Software Engineer and AI Specialist
Founder and CEO of EquiSaaS BD
Principal Consultant at AR IT Consultancy
Full Stack Developer and SaaS Product Builder
### Official links
Portfolio: https://kholipha-ahmmad-al-amin.equisaas-bd.com/
GitHub: https://github.com/kholipha-ahmmad-al-amin
LinkedIn: https://www.linkedin.com/in/kholipha-ahmmad-al-amin
X: https://x.com/al_amin5519
Facebook: https://www.facebook.com/kholipha.ahmmad.al.amin
Instagram: https://www.instagram.com/kholipha.ahmmad.al.amin
## Ownership
This project was created and is maintained by Kholipha Ahmmad Al-Amin.

