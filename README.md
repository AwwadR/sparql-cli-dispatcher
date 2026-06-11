# SPARQL CLI Dispatcher

A command-line tool that acts as a minimal natural-language to formal-query dispatcher against a Publications knowledge graph. This project was built for the **Module 9 Week A Honors Track Stretch** assignment.

## Overview

This Python-based CLI takes fixed-vocabulary natural-language phrases (intents), translates them into predefined SPARQL queries, and executes them against a local Apache Jena Fuseki triplestore containing a publications dataset.

## Setup & Installation

### 1. Start the Database

Ensure your Apache Jena Fuseki server is running with your `publications.ttl` dataset loaded. If reusing the Docker setup from Integration 9A, run:

```bash
docker compose up -d
```

### 2. Install Dependencies

Activate your virtual environment and install the required Python packages:

```bash
pip install -r requirements.txt
```

## Usage

Run the script by passing your intent wrapped in quotes.

### Successful Query Examples

#### 1. SELECT Query

```bash
$ python query.py "list authors at NeurIPS"

:author000
:author001
:author100
:author004
:author111
:author039
:author044
:author035
:author042
:author086
:author107
:author022
:author055
:author077
:author005
:author090
:author046
```

#### 2. ASK Query

```bash
$ python query.py "are there any unpublished papers"

No
```

#### 3. CONSTRUCT Query

```ttl
PREFIX :     <http://aispire.example.org/publications/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>

:paper017  :authoredBy  :author022 .

:paper016  :authoredBy  :author089 , :author051 , :author041 , :author037 .

:paper015  :authoredBy  :author108 , :author084 , :author015 .

:paper014  :authoredBy  :author055 , :author046 .

:paper013  :authoredBy  :author090 , :author005 , :author000 .

:paper012  :authoredBy  :author077 , :author055 , :author000 .

:paper011  :authoredBy  :author001 , :author000 .

:paper010  :authoredBy  :author022 , :author001 , :author000 .

:paper009  :authoredBy  :author107 , :author086 , :author001 , :author000 .

:paper008  :authoredBy  :author042 , :author035 , :author001 , :author000 .

:paper007  :authoredBy  :author044 , :author039 , :author001 , :author000 .

:paper006  :authoredBy  :author111 , :author004 , :author001 , :author000 .

:paper005  :authoredBy  :author001 , :author000 .

:paper004  :authoredBy  :author100 , :author001 , :author000 .

:paper003  :authoredBy  :author001 , :author000 .

:paper002  :authoredBy  :author001 , :author000 .

:paper001  :authoredBy  :author001 , :author000 .

:paper000  :authoredBy  :author001 , :author000 .
```

### Error Handling

Passing an unsupported phrase will gracefully exit the program (Status Code: 1) and print the available options:

```bash
$ python query.py "invalid phrase here"

Error: Unknown intent 'invalid phrase here'.

Supported intents:
  - 'list authors at NeurIPS'
  - 'papers per topic'
  - 'top 5 cited'
  - 'are there any unpublished papers'
  - 'export authors subgraph'
```

## Intent to SPARQL Mapping

| Natural Language Intent | Query Type | Goal |
|-------------------------|------------|------|
| `list authors at NeurIPS` | SELECT | Returns a distinct list of authors (`:authoredBy`) for papers published at NeurIPS (`:publishedIn`). |
| `papers per topic` | SELECT | Groups papers by topic (`:topic`) and counts them using aggregation. |
| `top 5 cited` | SELECT | Retrieves the highest cited papers (`:citationCount`) sorted in descending order, limited to 5. |
| `are there any unpublished papers` | ASK | Returns a boolean checking if any paper lacks a publication year (`:year`). |
| `export authors subgraph` | CONSTRUCT | Extracts a raw Turtle (TTL) subgraph containing papers and their authors. |

## Running Tests

This project includes a comprehensive pytest suite that verifies intent mapping definitions and validates CLI error behavior and exit codes without needing a live database connection.

```bash
python -m pytest tests/

```

```text
4 passed in 0.73s 
```

## Design Notes

### Separation of Concerns (Client/Server)

The `.ttl` data file is explicitly omitted from this repository. The Python script acts purely as a client connecting to the Fuseki HTTP endpoint, making the tool lightweight and agnostic to where the database is hosted.

### Content Negotiation

The dispatcher automatically adjusts HTTP headers (`Accept`) based on the query type:

- `application/sparql-results+json` for SELECT and ASK queries
- `text/turtle` for CONSTRUCT queries

This allows the CLI to correctly handle Fuseki's different response formats.

### Data Parsing

The CLI dynamically parses verbose SPARQL JSON binding structures and outputs clean, terminal-friendly strings by stripping full URIs down to their prefixes where appropriate.