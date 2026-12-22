# 🗃️ Relational database

**Use it when** you have an approved need for PostgreSQL, such as PostGIS.

> [!CAUTION]
> PostgreSQL on CDP is a restricted technology in beta. It needs approval from the CDP Service Owner and a design
> discussion with the CDP team. MongoDB remains the default for backends.

Where a service has a genuine relational need, such as PostGIS spatial queries, a backend can have its own Aurora
PostgreSQL Serverless v2 cluster. The service connects with short-lived IAM tokens instead of a password, and schema
changes run as Liquibase migrations through the Portal.

## How it fits together

```mermaid
flowchart LR
    GH["GitHub repo<br/>Liquibase changesets"]:::ext

    subgraph CDP["CDP environment"]
        direction LR
        PORTAL["CDP Portal<br/>update database"]:::platform
        subgraph PRZ["Protected zone"]
            BE["my-service-backend"]:::be
            subgraph AUR["Aurora PostgreSQL Serverless v2"]
                direction TB
                W[("Writer")]:::data
                R[("Reader replica")]:::data
            end
        end
        RDS["RDS IAM auth"]:::platform
    end

    GH -->|"publish-db-migrations action"| PORTAL
    PORTAL -->|"apply as my_service_backend_ddl"| W
    BE -->|"1. generate auth token"| RDS
    BE -->|"2. TLS, as my_service_backend (DML)"| W
    W -.->|"replication"| R

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style CDP fill:#ffffff,stroke:#546e7a,stroke-width:2px
    style PRZ fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
    style AUR fill:#fdf8fe,stroke:#6a1b9a,stroke-dasharray:4
```

## How it works on CDP

1. After approval, CDP creates a cluster for the backend in every environment. By default it has one writer, one
   reader, and scales from 0.5 to 4 ACUs.
1. Two users are created. The DML user has the same name as the service and is used by the running application. The
   DDL user has a `_ddl` suffix and is used only for migrations.
1. The application generates an IAM auth token with the AWS RDS signer, connects over TLS using the AWS RDS
   certificates, and gets a new token before the old one expires.
1. Liquibase changesets live in the service's repository. A GitHub action publishes them, and you apply them from the
   Portal. Liquibase contexts let a changeset target particular environments.

## Things to know

- Everything is in the `public` schema and grants are already in place. Don't create schemas.
- Database names use `_` where the service name has `-`.
- Extensions such as `postgis`, `pgcrypto`, `pg_trgm` and `vector` are installed by default. Ask for others.
- Logs are in OpenSearch in the `cdp-rds-postgresql` index, and a Grafana dashboard is created automatically.

## Build it

- [Use PostgreSQL](../../engineers/build/use-postgresql.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Relational Databases](../../engineers/build/use-postgresql.md)
- [Frontend, backend and database](frontend-backend-mongo.md)
