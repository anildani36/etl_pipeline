# LENS - Legal Editorial Navigation System

# ToDO

## Framework
- Local setup scripts
- Dockerize framework ???
- OR Package this framework and use in fastapi app ??
- Add progress tracking logic with level details.
- Features:
  - FTP Collectors: ftp dropped, ftp from vendor sites.
  - WEST Data conversion
  - Html table 2 image convertor
    - This has 2 functions mainly. For normal length we use html extraction using table tags,
    for long tables I've been using selenium to scroll and take screenshot ultimately joining them as one.
    (Suggest better alternate, here we can use playwright or other)
  - VSAM (but for VSAM modernisation ETTOC DB needs to be migrated to cloud)
- Testing - Unit Test using pytest
- Observability - Logging with OTel and Add grafana/prometheus??

## FastApi App
- Arch:
  - routes53
  - waf ( limit ingress, egress)
  - Api Gateway
  - Lambda or container based apis ??
    - Lambda: reserved + provisional concurrency
    - Container: ALB + min 1 container with 70% cpu threshold for autoscaling
  - SNS/SES
  - Infra control as IaaC with aws-cdk
- Features:
  - FTP file drop with JX and product identifiers
  - Manual Job submission:
    - Full Job
    - Partial Job
  - Job progress tracker(Job id required)
  - Job submission history
  - SNS/SES based notification for job failure/completion with log summary
  - Analytics for job completion/failure, ticket inflow & resolution
  - App & Ownership Inventory:
    - App list under team ownership
    - POC list for app with escalation POC
- Aurora DB PostgreSQL instance
- Login - Username/Password (External Users), MS Oauth (SSO of internal use)
- S3 bucket - read, write
- External Users:
  - FTP file drop access only
- Internal Users:
  - Dashboard
  - Job Submission
  - Job Submission History
  - Collective Redirect Links for Docs, Internal Tools, etc.
  - Analytics

- Internal Tools
1. STATUTES:
   1. SIP Admin
   2. Apache2 Http Job Submission Server: Weil, New Jersey, BCL
   3. HTML table to image converter (TO migrate for webapp arch from desktop)
   4. VSAM (modernized)
2. Rocket:
   1. QueueB
   2. Manual Job Submission
3. Fab Data Pipeline:
   1. Fab Monitor
   2. DIT - Data Inventory Tool
   3. Lexis Adance (Internal)
   4. Lexis+
4. Repositories
5. App & Ownership Inventory


Strategy:
- FTP Drop: 
  1. User will login from webapp
  2. On successful login, user will be redirected to file drop page. We'll try to default the dropdowns
  for JX and product type mapped to that creds.
  3. Once the files are selected, users can click submit button.
  4. on successful submissions files will be transferred to s3 bucket following the directory structure
  JX/product_type/datetime/files
  5. Once all the files transferred, backend will create the trigger/metadata file.
  6. On trigger file creation lambda will be triggered invoking the api endpoint for job submission with
  username as system to identify/maintain job history.
  7. Then on completion/failure the respective SMEs/POC/Team will be notified.
  8. On successful job completion, zip and store O/P files in s3 and clean local storage


API Endpoints:
- auth
  - login
  - login/oauth/ms
  - logout
- dashboard
  - analytics
  - ftp-drop
- job
  - status
  - history
  - submission
    - cron
    - manual
- imp links(lru cache)
    