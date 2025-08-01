"""
OpenSearch Connector with Async Support
"""

import asyncio
import json
import logging
from typing import Dict, List, Any, AsyncGenerator, Optional
from datetime import datetime, timezone
import pandas as pd
from opensearchpy import OpenSearch, AsyncOpenSearch
from opensearchpy.exceptions import OpenSearchException
from .config import ToolConfig


class OpenSearchConnector:
    """Handles connection and data retrieval from OpenSearch"""
    
    def __init__(self, config: ToolConfig):
        self.config = config
        self.client: Optional[OpenSearch] = None
        self.async_client: Optional[AsyncOpenSearch] = None
        self.logger = logging.getLogger(__name__)
    
    def connect(self) -> bool:
        """Establish connection to OpenSearch"""
        try:
            auth = None
            if self.config.opensearch.username:
                auth = (self.config.opensearch.username, self.config.opensearch.password)
            
            client_config = {
                'hosts': [{'host': self.config.opensearch.host, 'port': self.config.opensearch.port}],
                'http_auth': auth,
                'use_ssl': self.config.opensearch.use_ssl,
                'verify_certs': self.config.opensearch.verify_certs,
                'timeout': self.config.opensearch.timeout,
                'max_retries': 3,
                'retry_on_timeout': True
            }
            
            if self.config.opensearch.ca_certs:
                client_config['ca_certs'] = self.config.opensearch.ca_certs
            
            self.client = OpenSearch(**client_config)
            self.async_client = AsyncOpenSearch(**client_config)
            
            # Test connection
            info = self.client.info()
            self.logger.info(f"Connected to OpenSearch: {info['version']['number']}")
            
            # If username/password provided, test if authentication is actually required
            if self.config.opensearch.username:
                try:
                    # Test if cluster actually requires authentication
                    test_client = OpenSearch(
                        hosts=[{'host': self.config.opensearch.host, 'port': self.config.opensearch.port}],
                        http_auth=None,  # No auth
                        use_ssl=self.config.opensearch.use_ssl,
                        verify_certs=self.config.opensearch.verify_certs,
                        timeout=self.config.opensearch.timeout
                    )
                    test_info = test_client.info()
                    
                    if test_info:  # If connection without auth succeeds
                        self.logger.warning("Authentication credentials provided but cluster doesn't require authentication")
                        
                except Exception:
                    # Good - cluster requires authentication
                    self.logger.info("Authentication required and credentials validated")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to OpenSearch: {e}")
            return False
    
    def test_connection(self) -> tuple[bool, str]:
        """Test connection and return status"""
        try:
            if not self.client:
                if not self.connect():
                    return False, "Failed to establish connection"
            
            info = self.client.info()
            cluster_name = info.get('cluster_name', 'Unknown')
            version = info.get('version', {}).get('number', 'Unknown')
            
            # Check authentication status
            auth_warning = ""
            if self.config.opensearch.username:
                try:
                    # Test if cluster requires authentication
                    test_client = OpenSearch(
                        hosts=[{'host': self.config.opensearch.host, 'port': self.config.opensearch.port}],
                        http_auth=None,  # No auth
                        use_ssl=self.config.opensearch.use_ssl,
                        verify_certs=self.config.opensearch.verify_certs,
                        timeout=self.config.opensearch.timeout
                    )
                    test_client.info()
                    auth_warning = " ⚠️ Auth not required"
                except:
                    auth_warning = " 🔒 Auth validated"
            
            return True, f"Connected to cluster '{cluster_name}' (v{version}){auth_warning}"
            
        except OpenSearchException as e:
            return False, f"OpenSearch error: {e}"
        except Exception as e:
            return False, f"Connection error: {e}"
    
    def get_indices(self) -> List[str]:
        """Get list of available indices"""
        try:
            if not self.client:
                raise Exception("Not connected to OpenSearch")
            
            indices = self.client.cat.indices(format='json')
            return [idx['index'] for idx in indices if not idx['index'].startswith('.')]
        except Exception as e:
            self.logger.error(f"Failed to get indices: {e}")
            return []
    
    def get_sample_documents(self, size: int = 5) -> List[Dict]:
        """Get sample documents for field analysis"""
        try:
            if not self.client:
                raise Exception("Not connected to OpenSearch")
            
            indices = self.config.filter.indices or "*"
            
            # Get sample documents without any filters
            query = {
                "size": size,
                "query": {"match_all": {}}
            }
            
            result = self.client.search(index=indices, body=query)
            documents = []
            
            for hit in result['hits']['hits']:
                if '_source' in hit:
                    documents.append(hit['_source'])
            
            self.logger.info(f"Retrieved {len(documents)} sample documents for field analysis")
            return documents
            
        except Exception as e:
            self.logger.error(f"Failed to get sample documents: {e}")
            return []
    
    def get_index_mapping(self, index_name: str) -> Dict[str, Any]:
        """Get field mapping for specific index"""
        try:
            if not self.client:
                raise Exception("Not connected to OpenSearch")
            
            mapping = self.client.indices.get_mapping(index=index_name)
            return mapping
            
        except Exception as e:
            self.logger.error(f"Failed to get mapping for index {index_name}: {e}")
            return {}
    
    def get_all_fields(self, index_name: str) -> Dict[str, Any]:
        """Extract all fields from index mapping with types and nested structure"""
        try:
            mapping = self.get_index_mapping(index_name)
            if not mapping:
                return {}
            
            # Get the mapping for the index
            index_mapping = mapping.get(index_name, {})
            mappings = index_mapping.get('mappings', {})
            properties = mappings.get('properties', {})
            
            def extract_fields(props, prefix=""):
                """Recursively extract fields from properties"""
                fields = {}
                for field_name, field_info in props.items():
                    full_name = f"{prefix}.{field_name}" if prefix else field_name
                    field_type = field_info.get('type', 'object')
                    
                    # Store field info
                    fields[full_name] = {
                        'type': field_type,
                        'raw_info': field_info
                    }
                    
                    # Handle nested objects
                    if 'properties' in field_info:
                        nested_fields = extract_fields(field_info['properties'], full_name)
                        fields.update(nested_fields)
                
                return fields
            
            return extract_fields(properties)
            
        except Exception as e:
            self.logger.error(f"Failed to extract fields for index {index_name}: {e}")
            return {}
    
    def get_field_sample_values(self, index_name: str, field_name: str, size: int = 10) -> List[Any]:
        """Get sample values for a specific field"""
        try:
            if not self.client:
                raise Exception("Not connected to OpenSearch")
            
            # Query to get unique values for the field
            query = {
                "size": 0,
                "aggs": {
                    "field_values": {
                        "terms": {
                            "field": field_name,
                            "size": size
                        }
                    }
                }
            }
            
            try:
                result = self.client.search(index=index_name, body=query)
                buckets = result.get('aggregations', {}).get('field_values', {}).get('buckets', [])
                return [bucket['key'] for bucket in buckets]
            except:
                # If aggregation fails, try to get sample documents
                query = {
                    "size": size,
                    "_source": [field_name],
                    "query": {"exists": {"field": field_name}}
                }
                
                result = self.client.search(index=index_name, body=query)
                values = []
                for hit in result['hits']['hits']:
                    source = hit.get('_source', {})
                    value = self._get_nested_value(source, field_name)
                    if value is not None and value not in values:
                        values.append(value)
                
                return values[:size]
            
        except Exception as e:
            self.logger.error(f"Failed to get sample values for field {field_name}: {e}")
            return []
    
    def _get_nested_value(self, obj: Dict, field_path: str) -> Any:
        """Get value from nested object using dot notation"""
        try:
            keys = field_path.split('.')
            current = obj
            for key in keys:
                if isinstance(current, dict) and key in current:
                    current = current[key]
                else:
                    return None
            return current
        except:
            return None
    
    def get_index_info(self, index_name: str) -> Dict[str, Any]:
        """Get information about specific index"""
        try:
            if not self.client:
                raise Exception("Not connected to OpenSearch")
            
            mapping = self.client.indices.get_mapping(index=index_name)
            settings = self.client.indices.get_settings(index=index_name)
            stats = self.client.indices.stats(index=index_name)
            
            return {
                'mapping': mapping,
                'settings': settings,
                'stats': stats,
                'doc_count': stats['indices'][index_name]['total']['docs']['count']
            }
        except Exception as e:
            self.logger.error(f"Failed to get index info: {e}")
            return {}
    
    def build_query(self) -> Dict[str, Any]:
        """Build OpenSearch query based on filter configuration"""
        query = {"match_all": {}}
        
        # Apply custom query if provided
        if self.config.filter.custom_query:
            try:
                query = json.loads(self.config.filter.custom_query)
            except json.JSONDecodeError:
                self.logger.warning("Invalid custom query, using match_all")
        
        # Apply date range filter
        if self.config.filter.start_date or self.config.filter.end_date:
            date_filter = {
                "range": {
                    self.config.export.date_field: {}
                }
            }
            
            if self.config.filter.start_date:
                date_filter["range"][self.config.export.date_field]["gte"] = self.config.filter.start_date
            
            if self.config.filter.end_date:
                date_filter["range"][self.config.export.date_field]["lte"] = self.config.filter.end_date
            
            # Combine with existing query
            if query == {"match_all": {}}:
                query = date_filter
            else:
                query = {
                    "bool": {
                        "must": [query, date_filter]
                    }
                }
        
        # Apply field filters
        if self.config.filter.field_filters:
            field_filters = self._parse_field_filters(self.config.filter.field_filters)
            if field_filters:
                # Create term filters for each field
                term_filters = []
                for field, value in field_filters.items():
                    # Try to convert to appropriate type
                    if value.isdigit():
                        term_filters.append({"term": {field: int(value)}})
                    elif value.replace('.', '').isdigit():
                        term_filters.append({"term": {field: float(value)}})
                    elif value.lower() in ['true', 'false']:
                        term_filters.append({"term": {field: value.lower() == 'true'}})
                    else:
                        # Use match for text fields (partial matching)
                        term_filters.append({"match": {field: value}})
                
                if term_filters:
                    if query == {"match_all": {}}:
                        query = {
                            "bool": {
                                "must": term_filters
                            }
                        }
                    else:
                        # Combine with existing query
                        if "bool" in query:
                            query["bool"]["must"].extend(term_filters)
                        else:
                            query = {
                                "bool": {
                                    "must": [query] + term_filters
                                }
                            }
        
        search_body = {"query": query}
        
        # Add source filtering if specified
        if self.config.filter.fields:
            fields = [f.strip() for f in self.config.filter.fields.split(',') if f.strip()]
            if fields:
                search_body["_source"] = fields
        
        return search_body
    
    def _parse_field_filters(self, field_filters_str: str) -> Dict[str, str]:
        """Parse field filters from string format field1:value1,field2:value2"""
        filters = {}
        try:
            for filter_pair in field_filters_str.split(','):
                filter_pair = filter_pair.strip()
                if ':' in filter_pair:
                    field, value = filter_pair.split(':', 1)
                    filters[field.strip()] = value.strip()
                else:
                    self.logger.warning(f"Invalid field filter format: {filter_pair}")
        except Exception as e:
            self.logger.error(f"Error parsing field filters: {e}")
        return filters
    
    def get_total_documents(self, indices: str = None) -> int:
        """Get total number of documents matching the query"""
        try:
            if not self.client:
                raise Exception("Not connected to OpenSearch")
            
            indices = indices or self.config.filter.indices
            search_body = self.build_query()
            
            # Count API only needs the query, not _source
            count_body = {"query": search_body.get("query", {"match_all": {}})}
            
            result = self.client.count(index=indices, body=count_body)
            return result['count']
            
        except Exception as e:
            self.logger.error(f"Failed to get document count: {e}")
            return 0
    
    async def scroll_search(self, 
                           indices: str = None,
                           batch_size: int = None,
                           progress_callback=None) -> AsyncGenerator[List[Dict], None]:
        """Async generator for scrolling through search results"""
        if not self.async_client:
            raise Exception("Async client not initialized")
        
        indices = indices or self.config.filter.indices
        batch_size = batch_size or self.config.export.batch_size
        query = self.build_query()
        
        # Check if max_records is set
        max_records = self.config.filter.max_records
        
        try:
            # Initial search
            result = await self.async_client.search(
                index=indices,
                body=query,
                scroll='5m',
                size=batch_size,
                sort=['_doc']  # Use _doc sort for better performance
            )
            
            scroll_id = result['_scroll_id']
            total_docs = result['hits']['total']['value']
            
            # Adjust total_docs if max_records is set
            if max_records and max_records < total_docs:
                total_docs = max_records
            
            processed_docs = 0
            
            while result['hits']['hits'] and (not max_records or processed_docs < max_records):
                documents = []
                for hit in result['hits']['hits']:
                    # Check if we've reached max_records limit
                    if max_records and processed_docs >= max_records:
                        break
                        
                    doc = hit['_source']
                    doc['_id'] = hit['_id']
                    doc['_index'] = hit['_index']
                    documents.append(doc)
                    processed_docs += 1
                
                if documents:  # Only yield if we have documents
                    if progress_callback:
                        progress_callback(processed_docs, total_docs)
                    
                    yield documents
                
                # Check if we've reached the limit
                if max_records and processed_docs >= max_records:
                    self.logger.info(f"Reached max_records limit: {max_records}")
                    break
                
                # Get next batch
                result = await self.async_client.scroll(
                    scroll_id=scroll_id,
                    scroll='5m'
                )
            
            # Clear scroll
            await self.async_client.clear_scroll(scroll_id=scroll_id)
            
        except Exception as e:
            self.logger.error(f"Error during scroll search: {e}")
            raise
    
    def export_to_dataframe(self, documents: List[Dict]) -> pd.DataFrame:
        """Convert documents to pandas DataFrame"""
        if not documents:
            return pd.DataFrame()
        
        df = pd.DataFrame(documents)
        
        # Convert timestamp fields if they exist
        date_field = self.config.export.date_field
        if date_field in df.columns:
            try:
                df[date_field] = pd.to_datetime(df[date_field])
            except Exception as e:
                self.logger.warning(f"Failed to convert {date_field} to datetime: {e}")
        
        return df
    
    async def close(self):
        """Close connections"""
        if self.async_client:
            await self.async_client.close()
        # Sync client doesn't need explicit closing
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # Sync client cleanup if needed
        pass