# Architecture diagrams

## Entity-relationship diagram

```mermaid
erDiagram
    USER ||--o| STUDENT_PROFILE : has
    USER ||--o| COMPANY : owns
    USER ||--o{ NOTIFICATION : receives
    USER ||--o{ AUDIT_LOG : performs
    STUDENT_PROFILE }o--o{ SKILL : lists
    STUDENT_PROFILE ||--o{ CV_VERSION : uploads
    STUDENT_PROFILE ||--o{ APPLICATION : submits
    COMPANY ||--o{ POSTING : publishes
    POSTING }o--o{ SKILL : requires
    POSTING ||--o{ APPLICATION : receives
    CV_VERSION ||--o{ APPLICATION : "attached to"
    APPLICATION ||--o{ APPLICATION_STATUS_HISTORY : logs
    APPLICATION ||--o{ INTERVIEW : schedules
```

## Application status workflow

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> UNDER_REVIEW : employer
    SUBMITTED --> REJECTED : employer
    SUBMITTED --> WITHDRAWN : student
    UNDER_REVIEW --> SHORTLISTED : employer
    UNDER_REVIEW --> REJECTED : employer
    UNDER_REVIEW --> WITHDRAWN : student
    SHORTLISTED --> INTERVIEW_SCHEDULED : employer schedules interview
    SHORTLISTED --> SELECTED : employer (row-locked capacity check)
    SHORTLISTED --> REJECTED : employer
    SHORTLISTED --> WITHDRAWN : student
    INTERVIEW_SCHEDULED --> SELECTED : employer (row-locked capacity check)
    INTERVIEW_SCHEDULED --> REJECTED : employer
    INTERVIEW_SCHEDULED --> WITHDRAWN : student
    SELECTED --> [*]
    REJECTED --> [*]
    WITHDRAWN --> [*]
```

## Posting status workflow

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> PENDING_APPROVAL : employer submits
    PENDING_APPROVAL --> APPROVED : officer approves
    PENDING_APPROVAL --> REJECTED : officer rejects
    REJECTED --> PENDING_APPROVAL : employer resubmits
    APPROVED --> PENDING_APPROVAL : substantive edit
    DRAFT --> CLOSED : employer closes
    PENDING_APPROVAL --> CLOSED : employer closes
    APPROVED --> CLOSED : employer closes or last position filled
    REJECTED --> CLOSED : employer closes
    CLOSED --> [*]
```
