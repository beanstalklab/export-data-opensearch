"""
Data Processor for OpenSearch Export Tool
"""

import asyncio
import os
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any, Callable, Optional
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
import numpy as np

from .config import ToolConfig
from .opensearch_connector import OpenSearchConnector


class DataProcessor:
    """Handles data processing and export operations"""
    
    def __init__(self, config: ToolConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.connector = OpenSearchConnector(config)
        self._setup_output_directory()
    
    def _setup_output_directory(self):
        """Create output directory if it doesn't exist"""
        output_dir = Path(self.config.export.output_directory)
        output_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir = output_dir
    
    def _generate_filename(self, batch_num: int = 0, 
                          date_partition: str = None) -> str:
        """Generate meaningful filename for export (without duplicate dates)"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Get meaningful index name instead of generic "opensearch_export"
        indices_name = self._get_indices_name()
        
        # Use only timestamp to avoid duplicate dates in filename
        filename = f"{indices_name}_batch_{batch_num:04d}_{timestamp}"
        
        # Add extension based on format
        extensions = {
            'parquet': '.parquet',
            'json': '.json',
            'csv': '.csv'
        }
        
        filename += extensions.get(self.config.export.output_format, '.data')
        
        if self.config.export.compress and self.config.export.output_format in ['json', 'csv']:
            filename += '.gz'
        
        return filename

    def _get_indices_name(self) -> str:
        """Get meaningful name from indices configuration"""
        indices = self.config.filter.indices
        
        if not indices or indices == "*":
            return "all_indices"
        
        # Clean and format indices name for filename
        # Replace special characters and limit length
        clean_name = indices.replace(",", "_").replace("*", "all").replace(" ", "_")
        clean_name = "".join(c for c in clean_name if c.isalnum() or c in "_-")
        
        # Limit length and ensure it's meaningful
        if len(clean_name) > 30:
            clean_name = clean_name[:30]
        
        return clean_name if clean_name else "data_export"
    
    def _get_date_partition(self, df: pd.DataFrame) -> str:
        """Extract date partition from DataFrame"""
        date_field = self.config.export.date_field
        
        if date_field not in df.columns:
            # Use current date as fallback instead of "unknown"
            return datetime.now().strftime("%Y%m%d")
        
        try:
            # Get the most common date (mode)
            dates = pd.to_datetime(df[date_field])
            date_str = dates.dt.date.mode().iloc[0].strftime("%Y%m%d")
            return date_str
        except Exception as e:
            self.logger.warning(f"Failed to extract date partition: {e}")
            # Use current date as fallback instead of "unknown"
            return datetime.now().strftime("%Y%m%d")
    
    def _clean_dataframe_for_parquet(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean DataFrame for Parquet compatibility"""
        df_clean = df.copy()
        
        for col in df_clean.columns:
            try:
                # Check if column has mixed types (list and non-list)
                column_data = df_clean[col]
                has_lists = any(isinstance(x, (list, dict)) for x in column_data if pd.notna(x))
                
                if has_lists:
                    # Convert all values to strings for problematic columns
                    df_clean[col] = column_data.apply(
                        lambda x: json.dumps(x, default=str) if pd.notna(x) else None
                    )
                    self.logger.info(f"Converted column '{col}' to JSON strings for Parquet compatibility")
                
                # Handle other problematic types
                elif column_data.dtype == 'object':
                    # Try to infer and convert to string if needed
                    try:
                        pd.to_numeric(column_data, errors='raise')
                    except (ValueError, TypeError):
                        df_clean[col] = column_data.astype(str)
                        
            except Exception as e:
                self.logger.warning(f"Could not clean column '{col}': {e}")
                # Fallback: convert to string
                df_clean[col] = df_clean[col].astype(str)
        
        return df_clean
    
    def _save_parquet(self, df: pd.DataFrame, filepath: Path) -> bool:
        """Save DataFrame as Parquet file"""
        try:
            # Clean DataFrame for Parquet compatibility
            df_clean = self._clean_dataframe_for_parquet(df)
            
            # Convert to PyArrow table for better performance
            table = pa.Table.from_pandas(df_clean)
            
            compression = 'snappy' if self.config.export.compress else None
            
            pq.write_table(
                table,
                filepath,
                compression=compression,
                write_statistics=True,
                use_dictionary=True
            )
            
            self.logger.info(f"Saved Parquet file: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save Parquet file: {e}")
            # Fallback to JSON if Parquet fails
            self.logger.info(f"Attempting fallback to JSON format for file: {filepath}")
            json_filepath = filepath.with_suffix('.json')
            return self._save_json(df, json_filepath)
            
        return False
    
    def _save_json(self, df: pd.DataFrame, filepath: Path) -> bool:
        """Save DataFrame as JSON file"""
        try:
            # Convert to records format for better readability
            data = df.to_dict(orient='records')
            
            if self.config.export.compress:
                import gzip
                with gzip.open(filepath, 'wt', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            else:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            
            self.logger.info(f"Saved JSON file: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save JSON file: {e}")
            return False
    
    def _save_csv(self, df: pd.DataFrame, filepath: Path) -> bool:
        """Save DataFrame as CSV file"""
        try:
            if self.config.export.compress:
                compression = 'gzip'
            else:
                compression = None
            
            df.to_csv(
                filepath,
                index=False,
                encoding='utf-8',
                compression=compression
            )
            
            self.logger.info(f"Saved CSV file: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save CSV file: {e}")
            return False
    
    def save_batch(self, df: pd.DataFrame, batch_num: int) -> Optional[str]:
        """Save a batch of data to file"""
        if df.empty:
            return None
        
        # Get date partition if enabled
        date_partition = None
        if self.config.export.partition_by_date:
            date_partition = self._get_date_partition(df)
            
            # Create date subdirectory
            date_dir = self.output_dir / date_partition
            date_dir.mkdir(exist_ok=True)
            output_dir = date_dir
        else:
            output_dir = self.output_dir
        
        filename = self._generate_filename(batch_num, date_partition)
        filepath = output_dir / filename
        
        # Save based on format
        success = False
        if self.config.export.output_format == 'parquet':
            success = self._save_parquet(df, filepath)
        elif self.config.export.output_format == 'json':
            success = self._save_json(df, filepath)
        elif self.config.export.output_format == 'csv':
            success = self._save_csv(df, filepath)
        
        return str(filepath) if success else None
    
    async def export_data(self, 
                         progress_callback: Callable[[int, int, str], None] = None,
                         status_callback: Callable[[str], None] = None) -> Dict[str, Any]:
        """Main export function"""
        
        if status_callback:
            status_callback("Connecting to OpenSearch...")
        
        if not self.connector.connect():
            raise Exception("Failed to connect to OpenSearch")
        
        if status_callback:
            status_callback("Getting total document count...")
        
        total_docs = self.connector.get_total_documents()
        if total_docs == 0:
            return {
                'success': False,
                'message': 'No documents found matching the criteria',
                'files': [],
                'stats': {}
            }
        
        if status_callback:
            status_callback(f"Found {total_docs:,} documents. Starting export...")
        
        # Export statistics
        stats = {
            'total_documents': total_docs,
            'processed_documents': 0,
            'files_created': 0,
            'start_time': datetime.now(),
            'errors': []
        }
        
        exported_files = []
        batch_num = 0
        
        try:
            async for documents in self.connector.scroll_search(
                progress_callback=lambda processed, total: progress_callback(
                    processed, total, f"Processing batch {batch_num + 1}..."
                ) if progress_callback else None
            ):
                
                # Convert to DataFrame
                df = self.connector.export_to_dataframe(documents)
                
                if not df.empty:
                    # Save batch
                    if status_callback:
                        status_callback(f"Saving batch {batch_num + 1}...")
                    
                    filepath = self.save_batch(df, batch_num)
                    if filepath:
                        exported_files.append(filepath)
                        stats['files_created'] += 1
                    else:
                        stats['errors'].append(f"Failed to save batch {batch_num}")
                    
                    stats['processed_documents'] += len(df)
                    batch_num += 1
                
                # Give other tasks a chance to run
                await asyncio.sleep(0)
        
        except Exception as e:
            stats['errors'].append(str(e))
            self.logger.error(f"Export error: {e}")
        
        finally:
            await self.connector.close()
        
        stats['end_time'] = datetime.now()
        stats['duration'] = (stats['end_time'] - stats['start_time']).total_seconds()
        
        success = len(exported_files) > 0 and len(stats['errors']) == 0
        
        return {
            'success': success,
            'message': 'Export completed successfully' if success else 'Export completed with errors',
            'files': exported_files,
            'stats': stats
        }
    
    def get_export_summary(self) -> Dict[str, Any]:
        """Get summary of all exports in output directory"""
        summary = {
            'output_directory': str(self.output_dir),
            'files': [],
            'total_size': 0,
            'file_count': 0
        }
        
        try:
            for file_path in self.output_dir.rglob('*'):
                if file_path.is_file():
                    file_stats = file_path.stat()
                    summary['files'].append({
                        'name': file_path.name,
                        'path': str(file_path),
                        'size': file_stats.st_size,
                        'modified': datetime.fromtimestamp(file_stats.st_mtime),
                        'format': file_path.suffix.lstrip('.')
                    })
                    summary['total_size'] += file_stats.st_size
                    summary['file_count'] += 1
            
            # Sort by modification time (newest first)
            summary['files'].sort(key=lambda x: x['modified'], reverse=True)
            
        except Exception as e:
            self.logger.error(f"Failed to get export summary: {e}")
        
        return summary
    
    def cleanup_old_exports(self, keep_days: int = 7) -> int:
        """Clean up old export files"""
        cutoff_time = datetime.now().timestamp() - (keep_days * 24 * 3600)
        deleted_count = 0
        
        try:
            for file_path in self.output_dir.rglob('*'):
                if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
                    file_path.unlink()
                    deleted_count += 1
                    self.logger.info(f"Deleted old export file: {file_path}")
        
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
        
        return deleted_count