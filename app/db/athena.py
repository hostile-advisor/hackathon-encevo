"""AWS Athena database service"""

import boto3
from pyathena import connect
from pyathena.pandas.cursor import PandasCursor
from typing import List, Dict, Any, Optional
import pandas as pd
from app.core.config import settings


class AthenaService:
    """Service for querying AWS Athena"""
    
    def __init__(self):
        self.region = settings.AWS_REGION
        self.database = settings.ATHENA_DATABASE
        self.catalog = settings.ATHENA_CATALOG
        self.output_location = settings.ATHENA_OUTPUT_LOCATION
        self.workgroup = settings.ATHENA_WORKGROUP
        
        # AWS credentials (if not using IAM role)
        self.aws_access_key_id = settings.AWS_ACCESS_KEY_ID or None
        self.aws_secret_access_key = settings.AWS_SECRET_ACCESS_KEY or None
    
    def get_connection(self):
        """Create a connection to Athena"""
        connection_params = {
            "region_name": self.region,
            "schema_name": self.database,
            "catalog_name": self.catalog,
            "work_group": self.workgroup,
            "cursor_class": PandasCursor
        }
        
        # Add credentials if provided
        if self.aws_access_key_id and self.aws_secret_access_key:
            connection_params["aws_access_key_id"] = self.aws_access_key_id
            connection_params["aws_secret_access_key"] = self.aws_secret_access_key
        
        print(f"[DEBUG] Connecting to Athena with database: {self.database}, catalog: {self.catalog}")
        return connect(**connection_params)
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute a query and return results as a pandas DataFrame
        
        Args:
            query: SQL query to execute
            
        Returns:
            DataFrame with query results
        """
        # Try using boto3 client directly for more control
        import time
        
        athena_client = boto3.client(
            'athena',
            region_name=self.region,
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key
        )
        
        print(f"[DEBUG] About to execute query: {query}")
        print(f"[DEBUG] Database: {self.database}, Catalog: {self.catalog}")
        
        # Start query execution
        response = athena_client.start_query_execution(
            QueryString=query,
            QueryExecutionContext={
                'Database': self.database,
                'Catalog': self.catalog
            },
            WorkGroup=self.workgroup
        )
        
        query_execution_id = response['QueryExecutionId']
        print(f"[DEBUG] Query execution ID: {query_execution_id}")
        
        # Wait for query to complete
        max_wait = 60
        wait_interval = 1
        elapsed = 0
        
        while elapsed < max_wait:
            query_status = athena_client.get_query_execution(QueryExecutionId=query_execution_id)
            status = query_status['QueryExecution']['Status']['State']
            
            print(f"[DEBUG] Query status: {status} (waited {elapsed}s)")
            
            if status == 'SUCCEEDED':
                print(f"[DEBUG] Query succeeded! Fetching results...")
                break
            elif status in ['FAILED', 'CANCELLED']:
                reason = query_status['QueryExecution']['Status'].get('StateChangeReason', 'Unknown')
                print(f"[ERROR] Query {status}: {reason}")
                return pd.DataFrame()
            
            time.sleep(wait_interval)
            elapsed += wait_interval
        
        if status != 'SUCCEEDED':
            print(f"[ERROR] Query timed out after {max_wait}s")
            return pd.DataFrame()
        
        # Get query results
        result_paginator = athena_client.get_paginator('get_query_results')
        result_iterator = result_paginator.paginate(QueryExecutionId=query_execution_id)
        
        results = []
        columns = []
        
        for result_page in result_iterator:
            if not columns and 'ResultSet' in result_page:
                # Get column names from first page
                column_info = result_page['ResultSet']['ResultSetMetadata']['ColumnInfo']
                columns = [col['Name'] for col in column_info]
                print(f"[DEBUG] Columns: {columns}")
            
            if 'ResultSet' in result_page:
                rows = result_page['ResultSet']['Rows']
                # Skip header row if it's the first page
                start_idx = 1 if not results else 0
                
                for row in rows[start_idx:]:
                    data = [field.get('VarCharValue', None) for field in row['Data']]
                    results.append(data)
        
        print(f"[DEBUG] Fetched {len(results)} rows")
        
        if results and columns:
            df = pd.DataFrame(results, columns=columns)
            print(f"[DEBUG] DataFrame shape: {df.shape}")
            print(f"[DEBUG] First few rows:\n{df.head()}")
            return df
        else:
            return pd.DataFrame()
    
    def query_table(
        self,
        table_name: Optional[str] = None,
        columns: str = "*",
        where_clause: Optional[str] = None,
        limit: Optional[int] = None,
        order_by: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Query a table with optional filters
        
        Args:
            table_name: Name of the table (defaults to configured table)
            columns: Columns to select (default: *)
            where_clause: WHERE clause without the WHERE keyword
            limit: Maximum number of rows to return
            order_by: ORDER BY clause without the ORDER BY keyword
            
        Returns:
            List of dictionaries representing rows
        """
        table = table_name or settings.ATHENA_TABLE
        
        # Quote table name if it contains special characters
        quoted_table = f'"{table}"' if '-' in table or ' ' in table else table
        
        # Since database is set in connection, we can query the table directly
        query = f"SELECT {columns} FROM {quoted_table}"
        
        if where_clause:
            query += f" WHERE {where_clause}"
        
        if order_by:
            query += f" ORDER BY {order_by}"
        
        if limit:
            query += f" LIMIT {limit}"
        
        # Debug: log the final query
        print(f"Executing Athena query: {query}")
        print(f"[DEBUG] Using database: {self.database}, catalog: {self.catalog}")
        
        df = self.execute_query(query)
        
        # Debug: log result count
        print(f"Query returned {len(df)} rows")
        print(f"[DEBUG] DataFrame info before conversion:")
        print(f"[DEBUG] Shape: {df.shape}")
        print(f"[DEBUG] Columns: {df.columns.tolist()}")
        if len(df) > 0:
            print(f"[DEBUG] First row: {df.iloc[0].to_dict()}")
        
        # Convert DataFrame to list of dictionaries
        result = df.to_dict('records')
        print(f"[DEBUG] Converted to {len(result)} records")
        return result
    
    def get_all_data(
        self,
        table_name: Optional[str] = None,
        limit: int = 1000
    ) -> List[Dict[str, Any]]:
        """
        Get all data from the table with a limit
        
        Args:
            table_name: Name of the table (defaults to configured table)
            limit: Maximum number of rows (default: 1000)
            
        Returns:
            List of dictionaries representing rows
        """
        return self.query_table(table_name=table_name, limit=limit)
    
    def get_table_schema(self, table_name: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Get the schema of a table
        
        Args:
            table_name: Name of the table (defaults to configured table)
            
        Returns:
            List of column information
        """
        table = table_name or settings.ATHENA_TABLE
        
        # Quote catalog, database and table names if they contain special characters
        quoted_catalog = f'"{self.catalog}"' if '-' in self.catalog or ' ' in self.catalog else self.catalog
        quoted_db = f'"{self.database}"' if '-' in self.database or ' ' in self.database else self.database
        quoted_table = f'"{table}"' if '-' in table or ' ' in table else table
        
        query = f"DESCRIBE {quoted_catalog}.{quoted_db}.{quoted_table}"
        
        df = self.execute_query(query)
        return df.to_dict('records')
    
    def count_rows(self, table_name: Optional[str] = None, where_clause: Optional[str] = None) -> int:
        """
        Count rows in the table
        
        Args:
            table_name: Name of the table (defaults to configured table)
            where_clause: Optional WHERE clause without the WHERE keyword
            
        Returns:
            Number of rows
        """
        table = table_name or settings.ATHENA_TABLE
        
        # Quote catalog, database and table names if they contain special characters
        quoted_catalog = f'"{self.catalog}"' if '-' in self.catalog or ' ' in self.catalog else self.catalog
        quoted_db = f'"{self.database}"' if '-' in self.database or ' ' in self.database else self.database
        quoted_table = f'"{table}"' if '-' in table or ' ' in table else table
        
        query = f"SELECT COUNT(*) as count FROM {quoted_catalog}.{quoted_db}.{quoted_table}"
        
        if where_clause:
            query += f" WHERE {where_clause}"
        
        df = self.execute_query(query)
        return int(df['count'].iloc[0])


# Singleton instance
athena_service = AthenaService()
