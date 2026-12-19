# DS 2022: Systems I — Introduction to Computing

This repository contains some of the coursework, specifically the labs, from DS 2022 at the University of Virginia (Fall 2026). 

Over the course of the semester, I went from shell scripts on my laptop to a cloud data pipeline in this class. The finished pipeline stores 100 Project Gutenberg books in Amazon S3, analyzes them on EC2, AWS Lambda, and UVA's HPC cluster (GPU language-model summaries), keeps the results in MongoDB Atlas, and serves them through a public REST API. The analysis portion is also containerized using Docker.

Each folder is one lab. The lab write-ups and some starter code came from the course. The scripts, queries, configuration and written answers described below are mine.

## Skills and tools

| Area | What I used |
| --- | --- |
| Languages | Python, Bash, SQL |
| Data storage | MySQL on AWS RDS, MongoDB Atlas, Amazon S3 |
| Cloud (AWS) | S3, EC2, Lambda, API Gateway, SSM Parameter Store, CloudWatch, IAM |
| HPC | Slurm job arrays on GPUs, `sacct` and `seff` for job accounting |
| Python libraries | `requests`, `pandas`, `SQLAlchemy`, `mysql-connector`, `pymongo`, `boto3`, `chalice`, Hugging Face `transformers` |
| Tooling | `uv`, Docker, AWS CLI, Git/GitHub |
| Practices | Environment variables for credentials, parameterized SQL, logging, error handling, `set -euo pipefail` |

## The book-analysis pipeline (Labs 06–10)

Labs 06 through 10 build on each other. Together they form a single system:

```mermaid
flowchart LR
    G[Project Gutenberg] -->|stage_books.py| S3[(S3 bucket<br/>100 books)]
    S3 -->|batch job| EC2[EC2 instance]
    S3 -->|upload event| L[Lambda<br/>Chalice app]
    S3 -->|docker run| D[Docker container]
    S3 -->|get_books.sh| H[UVA HPC<br/>Slurm GPU job array]
    EC2 --> M[(MongoDB Atlas<br/>gutenberg.books)]
    L --> M
    D --> M
    H -->|LLM summary + genre| M
    M --> API[REST API<br/>API Gateway + Lambda]
    API --> U[Browser / curl / notebooks]
```

## Labs

| Lab | Topic | Highlights |
| --- | --- | --- |
| [03](lab-03-scripting) | Scripting | GitHub API client in Python, text search and data-cleaning scripts in Bash |
| [04](lab-04-sql) | SQL | Relational schema with a foreign key, bulk CSV-to-MySQL ETL with pandas and SQLAlchemy |
| [05](lab-05-nosql) | NoSQL | Document modeling in MongoDB, a PyMongo report generator |
| [06](lab-06-s3) | Object storage | Automated S3 staging of 100 books, public bucket policy, presigned URLs |
| [07](lab-07-ec2-lambda) | EC2 and Lambda | Batch analysis on a VM, event-driven analysis on S3 upload with Chalice |
| [08](lab-08-hpc) | HPC | Slurm job array of 101 GPU tasks summarizing books with a language model |
| [09](lab-09-containers) | Containers | Dockerfile for a `uv` project, credentials passed in at run time |
| [10](lab-10-api) | Web APIs | Read-only REST API on API Gateway and Lambda, backed by MongoDB |

### Lab 03: Scripting
- **`src/ghevents/github-events.py`**: calls the GitHub REST API for the user set in an environment variable and prints that user's recent events.
- **`analyze-moby-dick.sh`**: downloads *Moby-Dick*, counts whole-word matches for a search term, and writes the matching lines to an output file. It refuses to overwrite an existing file.
- **`convert-bundle.sh`**: downloads a tarball, removes blank lines from a TSV, converts it to CSV, and archives the result.

### Lab 04: SQL
- **`initialize.sql`** and **`media_query.sql`**: a small social-media schema (`users` and `posts` joined by a foreign key), seed data, and a `JOIN` query that filters by number of likes.
- **`src/sql_lab/process.py`**: an ETL script. It loads a mock CSV with pandas, drops incomplete rows, bulk-uploads to MySQL on AWS RDS with SQLAlchemy, and checks the row count after the upload.
- **`src/sql_lab/query.py`**: a parameterized filter query and `GROUP BY` aggregation through `mysql-connector`.

### Lab 05: NoSQL with MongoDB
- **`bookstore.js`**: loads `authors` and `books` collections into MongoDB Atlas with `mongosh`, adds documents with nested fields, and runs an `$in` query across them.
- **`src/nosql_lab/bookstore_report.py`**: connects with PyMongo using credentials from environment variables and prints each author with their books.

### Lab 06: S3 storage
- **`src/s3_lab/stage_books.py`**: a `boto3` script that downloads 100 books (skipping files already downloaded and rate-limiting requests), creates a bucket, turns off Block Public Access, attaches a read-only bucket policy, uploads the books, and publishes an `index.html` landing page.
- **`share_book.sh`**: uploads one book to a private bucket with the AWS CLI and generates a time-limited presigned URL.

### Lab 07: EC2 and Lambda
- **Batch:** launched an EC2 instance with a startup script (provided), ran the provided analysis on all 100 books, and saved one document per book to MongoDB Atlas.
- **Event-driven:** wrote a Chalice app (`book-analyzer/app.py`) that deploys a Lambda function triggered by `s3:ObjectCreated` events. Each new `.txt` upload is analyzed within seconds, and no server runs between uploads.
- Configured the deployment with an IAM role, timeout and memory size. Debugged it with CloudWatch logs (screenshots are in `results/`).
- [`KNOWLEDGE_CHECK.md`](lab-07-ec2-lambda/KNOWLEDGE_CHECK.md) compares the cost and speed of EC2 and Lambda for a 5,000-book backlog versus a trickle of new uploads.

### Lab 08: High-performance computing
- **`get_books.sh`**: copies every book from my S3 bucket to the cluster and writes the file list that the job array reads.
- **`src/book_analysis/summarize.py`**: I wrote `main()` and `upload_summary()`. Each Slurm task picks its book by array index, gets a three-sentence summary and a genre from `Qwen2.5-1.5B-Instruct` (prompting code provided), and adds them to the book's MongoDB document with `$set` and `$push`.
- **`summarize.slurm`**: submits all 101 books as one job array on UVA's `gpu-mig` partition. Each task took about 15 seconds.
- Checked the results with `sacct` and `seff`. The tasks used 1.34 GB of the 16 GB requested, and [`KNOWLEDGE_CHECK.md`](lab-08-hpc/KNOWLEDGE_CHECK.md) explains how I'd size the requests for a 1,000-book run.

### Lab 09: Containers
- **`Dockerfile`**: a `python:3.13-slim` image that installs dependencies from `uv.lock` (`uv sync --frozen`), runs as a non-root user, and uses `ENTRYPOINT`/`CMD`.
- **`.dockerignore`**: keeps credentials, keys, virtual environments and data out of the build context.
- Ran the analysis in a container on 101 books in about 42 seconds. AWS credentials were mounted read-only at run time and never baked into the image ([`results/docker-run.txt`](lab-09-containers/results/docker-run.txt)).

### Lab 10: REST API
Extended the Lab 07 Chalice app with read-only endpoints, deployed to API Gateway:

| Endpoint | Returns |
| --- | --- |
| `GET /` | number of books in the collection |
| `GET /books?author=…` | title and author of every book, sorted by title, with an optional author filter |
| `GET /books/{key}` | the full analysis of one book (word statistics from Lab 07, plus the summary and genre from Lab 08), or `404` if there is none |
| `GET /page` | an HTML list of the books (provided route) |

Sample responses are in [`lab-10-api/results/`](lab-10-api/results).

## Running the labs

Each lab is its own [`uv`](https://docs.astral.sh/uv/) project:

```bash
cd lab-0X-name
uv sync
```

The cloud labs need your own AWS credentials and MongoDB Atlas cluster, set through environment variables or AWS SSM Parameter Store. No credentials are stored in this repository.

## Acknowledgments

Lab instructions and starter code are by Prof. Karsten Siller for DS 2022 at UVA. The original assignments are at [github.com/ksiller](https://github.com/ksiller).
