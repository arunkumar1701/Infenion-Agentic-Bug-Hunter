import argparse
import pandas as pd
import sys
from tqdm import tqdm
from utils.logger import logger
from utils.mcp_client import MCPClient
from utils.llm_factory import create_llm
from pipeline.graph import create_bug_hunter_graph

def load_data(file_path):
    """Load and validate the input CSV"""
    try:
        logger.info(f"Loading data from {file_path}")
        df = pd.read_csv(file_path)
        required_cols = ['ID', 'Code', 'Context']
        
        # Check if columns exist
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
            
        return df
    except Exception as e:
        logger.error(f"Failed to load data: {e}")
        sys.exit(1)

def export_results(results, output_path):
    """Export final results to CSV"""
    try:
        logger.info(f"Exporting results to {output_path}")
        
        # Extract the final_result dictionary from each state
        export_data = [res['final_result'] for res in results if 'final_result' in res]
        
        # Manual CSV writing to avoid quotes around comma-separated lists
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("ID,Bug Line,Explanation\n")
            
            for item in export_data:
                code_id = item.get('ID', '')
                bug_lines = item.get('Bug Line', '')
                explanation = item.get('Explanation', '')
                
                line = f"{code_id},{bug_lines},{explanation}\n"
                f.write(line)
                
        logger.info("Export completed successfully")
    except Exception as e:
        logger.error(f"Failed to export results: {e}")

def main():
    parser = argparse.ArgumentParser(description="LangGraph Agentic Bug Hunter")
    parser.add_argument("--input", required=True, help="Input CSV file path")
    parser.add_argument("--output", required=True, help="Output CSV file path")
    parser.add_argument("--limit", type=int, help="Limit number of samples to process")
    
    args = parser.parse_args()
    
    # 1. Initialize Components
    logger.info("Initializing system components...")
    
    try:
        llm = create_llm()
        mcp_client = MCPClient()
        mcp_client.initialize()
        graph = create_bug_hunter_graph(llm, mcp_client)
    except Exception as e:
        logger.critical(f"Initialization failed: {e}")
        sys.exit(1)
        
    # 2. Load Data
    df = load_data(args.input)
    if args.limit:
        logger.info(f"Limiting processing to first {args.limit} samples")
        df = df.head(args.limit)
        
    logger.info(f"Loaded {len(df)} samples")
    
    # 3. Process Samples Sequentially
    results = []
    
    for index, row in tqdm(df.iterrows(), total=len(df), desc="Processing Samples"):
        try:
            initial_state = {
                "code_id": str(row['ID']),
                "code": str(row['Code']),
                "context": str(row.get('Context', '')),
                "output_ready": False
            }
            
            final_state = graph.invoke(initial_state)
            results.append(final_state)
            
        except Exception as e:
            logger.error(f"Error processing sample ID {row.get('ID', 'unknown')}: {e}")
            results.append({
                "final_result": {
                    "ID": row.get('ID'),
                    "Bug Line": "",
                    "Explanation": f"Error: {str(e)}"
                }
            })
            
    # 4. Export Results
    export_results(results, args.output)
    logger.info("Bug Hunter finished successfully!")

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
