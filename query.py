import argparse
import sys
import requests

# Default Fuseki endpoint based on standard Lab 9A configurations
DEFAULT_ENDPOINT = "http://localhost:3030/publications/query"


# Intent to SPARQL mapping
INTENTS = {
    "list authors at NeurIPS": {
        "type": "SELECT",
        "query": """
            PREFIX : <http://aispire.example.org/publications/>
            SELECT DISTINCT ?author
            WHERE {
                ?paper :publishedIn :NeurIPS ;
                       :authoredBy ?author .
            }
        """
    },
    "papers per topic": {
        "type": "SELECT",
        "query": """
            PREFIX : <http://aispire.example.org/publications/>
            SELECT ?topic (COUNT(?paper) AS ?count)
            WHERE {
                ?paper :topic ?topic .
            }
            GROUP BY ?topic
        """
    },
    "top 5 cited": {
        "type": "SELECT",
        "query": """
            PREFIX : <http://aispire.example.org/publications/>
            SELECT ?paper ?citations
            WHERE {
                ?paper :citationCount ?citations .
            }
            ORDER BY DESC(?citations)
            LIMIT 5
        """
    },
    "are there any unpublished papers": {
        "type": "ASK",
        "query": """
            PREFIX : <http://aispire.example.org/publications/>
            ASK {
                ?paper a :Paper .
                FILTER NOT EXISTS { ?paper :year ?year }
            }
        """
    },
    "export authors subgraph": {
        "type": "CONSTRUCT",
        "query": """
            PREFIX : <http://aispire.example.org/publications/>
            CONSTRUCT {
                ?paper :authoredBy ?author .
            }
            WHERE {
                ?paper a :Paper ;
                       :authoredBy ?author .
            }
            LIMIT 50
        """
    }
}

def get_query_definition(intent: str) -> dict:
    """Retrieves the SPARQL query definition for a given natural language intent."""
    if intent not in INTENTS:
        raise KeyError(intent)
    return INTENTS[intent]

def execute_query(endpoint: str, query_def: dict) -> None:
    """Executes the SPARQL query against the endpoint and prints formatted results."""
    query_type = query_def["type"]
    query_str = query_def["query"]
    
    # Set headers based on query type to ensure Fuseki returns the expected format
    headers = {
        "Accept": "application/sparql-results+json" if query_type in ["SELECT", "ASK"] else "text/turtle"
    }
    
    try:
        response = requests.post(endpoint, data={"query": query_str}, headers=headers)
        response.raise_for_status()
        
        if query_type == "SELECT":
            data = response.json()
            for binding in data.get("results", {}).get("bindings", []):
                row = "\t".join([":" + val["value"].split("/")[-1] for val in binding.values()])
                print(row)
                
        elif query_type == "ASK":
            data = response.json()
            result = data.get("boolean")
            print("Yes" if result else "No")
            
        elif query_type == "CONSTRUCT":
            print(response.text.strip())
            
    except requests.exceptions.RequestException as e:
        print(f"Error communicating with SPARQL endpoint: {e}", file=sys.stderr)
        sys.exit(2)

def main():
    parser = argparse.ArgumentParser(
        description="SPARQL CLI Dispatcher for Publications Dataset",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    supported_intents = "\n".join([f"  - '{k}'" for k in INTENTS.keys()])
    
    parser.add_argument(
        "intent", 
        type=str, 
        help=f"The natural language intent to query. Supported intents:\n{supported_intents}"
    )
    parser.add_argument(
        "--endpoint", 
        type=str, 
        default=DEFAULT_ENDPOINT,
        help="The Fuseki SPARQL endpoint URL"
    )
    
    args = parser.parse_args()
    
    try:
        query_def = get_query_definition(args.intent)
        execute_query(args.endpoint, query_def)
    except KeyError:
        print(f"Error: Unknown intent '{args.intent}'.\n", file=sys.stderr)
        print("Supported intents:", file=sys.stderr)
        print(supported_intents, file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()