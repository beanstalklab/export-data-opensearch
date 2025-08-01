# 🚀 OpenSearch Export Tool - Complete Feature Documentation

## 📋 Table of Contents
1. [Overview](#overview)
2. [Installation & Setup](#installation--setup)
3. [GUI Interface Guide](#gui-interface-guide)
4. [Connection & Explorer Tab](#connection--explorer-tab)
5. [Export Tab](#export-tab)
6. [Schedule Tab](#schedule-tab)
7. [Logs & Results Tab](#logs--results-tab)
8. [Advanced Features](#advanced-features)
9. [Configuration Files](#configuration-files)
10. [Command Line Interface](#command-line-interface)
11. [Troubleshooting](#troubleshooting)
12. [Examples & Use Cases](#examples--use-cases)

---

## 🎯 Overview

OpenSearch Export Tool is a comprehensive Python application designed for efficiently extracting, filtering, and exporting data from OpenSearch clusters. It features both GUI and CLI interfaces, supports multiple output formats, and provides advanced filtering capabilities.

### ✨ Key Features
- **🔌 Connection Management**: Easy OpenSearch cluster connection with SSL support
- **🗂️ Data Explorer**: Interactive browsing of indices, fields, and data structures
- **🎯 Advanced Filtering**: Date ranges, field filters, custom queries, and record limits
- **📊 Multiple Formats**: Export to Parquet, JSON, or CSV with compression options
- **⚡ High Performance**: Batch processing, parallel workers, and efficient memory usage
- **📅 Scheduling**: Automated periodic exports with incremental options
- **🎨 User-Friendly GUI**: Intuitive interface with examples and real-time feedback

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- OpenSearch cluster (local or remote)

### Installation Steps
```bash
# Clone or download the tool
cd opensearch-export-tool

# Install dependencies
pip install -r requirements.txt

# Alternative: Install with async support
pip install 'opensearch-py[async]'

# Launch GUI
python run_tool.py

# Or use CLI
python -m opensearch_tool.main --help
```

### Dependencies
```
opensearch-py[async]>=2.0.0    # OpenSearch client with async support
pandas>=2.0.0                  # Data manipulation
pyarrow>=10.0.0                # Parquet format support
tqdm>=4.65.0                   # Progress bars
python-dateutil>=2.8.0         # Date parsing
pyyaml>=6.0                    # Configuration files
requests>=2.31.0               # HTTP requests
numpy>=1.24.0                  # Numerical operations
```

---

## 🖥️ GUI Interface Guide

### Main Window Layout
The GUI features a tabbed interface with four main sections:

1. **Connection & Explorer** - OpenSearch connection and data browsing
2. **Export** - Export configuration and execution
3. **Schedule** - Automated export scheduling
4. **Logs & Results** - Export logs and result viewing

### Window Size & Layout
- **Optimal Size**: 1400x900 pixels
- **Responsive Design**: Adjusts to different screen sizes
- **Split Panes**: Organized layout with resizable sections

---

## 🔌 Connection & Explorer Tab

### OpenSearch Connection
Configure your OpenSearch cluster connection:

#### Basic Settings
| Field | Default | Description | Example |
|-------|---------|-------------|---------|
| **Host** | `localhost` | OpenSearch server hostname/IP | `opensearch.company.com` |
| **Port** | `9200` | OpenSearch server port | `9200`, `443` |
| **Username** | _(empty)_ | Authentication username | `admin` |
| **Password** | _(empty)_ | Authentication password | `password123` |
| **SSL Enabled** | `False` | Use HTTPS connection | ✅ for production |

#### Connection Testing
- **Test Connection** button validates settings
- **Real-time status** shows connection state:
  - `[OK] Connected` - Successful connection
  - `[ERROR] Failed` - Connection failed
  - `[WARN] No connection` - Not yet connected

### Indices Browser
Explore available indices in your OpenSearch cluster:

#### Features
- **📊 Statistics Display**: Document count and index size
- **🔍 Search Filter**: Filter indices by name
- **📱 Real-time Data**: Live information from connected cluster
- **🔄 Refresh Button**: Update index list
- **👁️ Show All**: Display all available indices

#### Index Information
```
Index Name          | Documents | Size
--------------------|-----------|--------
tb_transactions     | 64,573   | 45.2MB
user_logs          | 1,250,342 | 2.1GB
system_metrics     | 892,156   | 156.8MB
```

### Fields & Structure Explorer
Discover and analyze field structures:

#### Hierarchical Display
- **🌳 Tree Structure**: Nested objects shown as expandable trees
- **🏷️ Field Types**: Data types displayed for each field
- **📝 Sample Values**: Preview actual data values
- **☑️ Interactive Selection**: Checkbox selection for export

#### Field Information
```
Field Name              | Type      | Sample Value
------------------------|-----------|------------------
@timestamp             | date      | 2025-07-31T14:30:00Z
enrich_txn.n_amount    | long      | 150000
enrich_txn.s_state     | keyword   | "Successful"
merchant.name          | text      | "Coffee Shop"
customer.email         | keyword   | "user@example.com"
```

#### Field Management
- **🎯 Select All Fields**: Quick selection of all available fields
- **🗑️ Clear Selection**: Remove all selections
- **🔍 Field Search**: Filter fields by name
- **📋 Common Fields**: Quick access to frequently used fields

### Selected Fields & Sample Data
Preview your field selections and sample data:

#### Selected Fields Display
Shows currently selected fields for export:
```
Selected Fields: @timestamp, merchant.name, amount, status
```

#### Sample Data Preview
JSON preview of actual data with selected fields:
```json
[
  {
    "@timestamp": "2025-07-31T14:30:00Z",
    "merchant": {"name": "Coffee Shop"},
    "amount": 15000,
    "status": "Successful"
  }
]
```

#### Actions
- **🔄 Refresh Preview**: Update sample data
- **📤 Use for Export**: Apply selections to Export tab

---

## 📤 Export Tab

### Export Settings
Configure output options for your data export:

#### Output Configuration
| Setting | Default | Description | Options |
|---------|---------|-------------|---------|
| **Output Directory** | `./exports` | Where files are saved | Any writable directory |
| **Output Format** | `parquet` | File format | `parquet`, `json`, `csv` |
| **Batch Size** | `1000` | Records per batch | `500`, `1000`, `5000`, `10000` |
| **Max Workers** | `4` | Parallel processing threads | `1` to `16` |
| **Enable Compression** | `False` | Compress output files | ✅ for space saving |

#### Format Comparison
| Format | Speed | Size | Compatibility | Use Case |
|--------|-------|------|---------------|----------|
| **Parquet** | ⚡⚡⚡ | 📦 | Analytics tools | Large datasets, analytics |
| **JSON** | ⚡⚡ | 📦📦📦 | Universal | APIs, debugging, readability |
| **CSV** | ⚡ | 📦📦 | Excel, databases | Simple data, spreadsheets |

### Data Filters
Apply sophisticated filtering to your data:

#### Date Field Selection
Choose which field to use for date filtering:
```
Examples: @timestamp, d_create, created_at, updated_time
```

**Helper Buttons:**
- **Auto-Detect**: Automatically find date fields in your data
- **Common Fields**: Show frequently used date field names

#### Date Range Filtering
| Filter | Format | Example | Description |
|--------|--------|---------|-------------|
| **Start Date** | `YYYY-MM-DD` | `2025-07-01` | Filter from this date |
| **End Date** | `YYYY-MM-DD` | `2025-07-31` | Filter until this date |

**Quick Date Buttons:**
- **Today**: Set to current date
- **Yesterday**: Set to previous day
- **This Week**: Set to current week range
- **This Month**: Set to current month range

#### Field Selection
Specify which fields to export:
```
Examples: @timestamp,amount,status,merchant.name
```
- **Comma-separated**: Multiple fields separated by commas
- **Empty**: Export all fields
- **Nested Fields**: Use dot notation for nested objects

#### Record Limiting
Control the number of exported records:
```
Examples: 1000, 10000, 100000
```

**Quick Limit Buttons:**
- **1K**: Set to 1,000 records
- **10K**: Set to 10,000 records
- **100K**: Set to 100,000 records

#### Field Filters
Apply value-based filtering to specific fields:

**Format**: `field:value,field2:value2`

**Examples:**
```
status:Successful,amount:>10000
merchant.country:US,payment_method:credit_card
enrich_txn.s_state:Successful,enrich_txn.n_amount:15000
```

**Data Type Support:**
- **Text**: `status:Successful`
- **Numbers**: `amount:15000`, `amount:>10000`, `amount:<50000`
- **Booleans**: `is_verified:true`
- **Nested**: `merchant.info.country:US`

**Quick Example Buttons:**
- **Amount Filter**: `amount:>10000`
- **Success State**: `enrich_txn.s_state:Successful`

#### Custom Query (JSON)
Advanced OpenSearch Query DSL for complex filtering:

**Example Query:**
```json
{
  "query": {
    "bool": {
      "must": [
        {"range": {"@timestamp": {"gte": "2025-01-01", "lte": "2025-12-31"}}},
        {"term": {"status": "completed"}}
      ],
      "filter": [
        {"exists": {"field": "amount"}},
        {"range": {"amount": {"gte": 100, "lte": 50000}}}
      ]
    }
  },
  "sort": [{"@timestamp": {"order": "desc"}}]
}
```

**Features:**
- **Full Query DSL**: Complete OpenSearch query capabilities
- **Overrides Other Filters**: When used, replaces all other filter settings
- **Example Button**: Insert sample query template
- **Syntax Validation**: Real-time validation of JSON syntax

### Export Actions
Execute and monitor your data export:

#### Export Controls
- **▶️ Start Export**: Begin data extraction and export
- **⏹️ Stop Export**: Cancel running export (graceful shutdown)
- **📊 Progress Bar**: Real-time progress indication
- **📈 Statistics**: Live statistics display

#### Export Process
1. **Validation**: Check connection and settings
2. **Query Building**: Construct OpenSearch query
3. **Data Retrieval**: Batch data extraction
4. **Processing**: Data transformation and cleaning
5. **File Writing**: Save to specified format
6. **Completion**: Result notification and summary

#### Result Notification
Custom dialog with options:
```
┌─────────────────────────────┐
│  Export Complete            │
│                             │
│  Successfully exported      │
│  10,000 documents to JSON   │
│                             │
│   [ Show Log ]   [ OK ]     │
└─────────────────────────────┘
```

- **OK**: Close dialog and continue
- **Show Log**: Open Logs & Results tab for details

---

## 📅 Schedule Tab

### Automated Export Scheduling
Set up recurring exports for continuous data synchronization:

#### Schedule Configuration
| Setting | Description | Options |
|---------|-------------|---------|
| **Enable Scheduling** | Activate automated exports | ✅/❌ |
| **Interval (hours)** | Time between exports | `1`, `6`, `12`, `24` |
| **Incremental** | Only export new data | ✅ Recommended |
| **Last Run** | Display last execution time | Read-only |

#### Scheduling Options
- **Hourly**: `1` hour - High-frequency updates
- **Every 6 Hours**: `6` hours - Regular business updates
- **Twice Daily**: `12` hours - Morning and evening sync
- **Daily**: `24` hours - Once per day backup

#### Incremental Exports
When enabled, only exports data newer than the last run:
- **Efficient**: Reduces processing time and storage
- **Date-based**: Uses configured date field for comparison
- **Automatic**: Tracks last export timestamp
- **Resumable**: Continues from last successful export

### Schedule Management
- **▶️ Start Schedule**: Activate automated exports
- **⏹️ Stop Schedule**: Deactivate scheduling
- **🔄 Run Now**: Execute immediate one-time export
- **📋 View History**: See previous export history

---

## 📊 Logs & Results Tab

### Export Monitoring
Comprehensive logging and result analysis:

#### Real-time Logs
Live display of export process:
```
2025-07-31 19:05:25 - INFO - Connected to OpenSearch: 2.19.1
2025-07-31 19:05:30 - INFO - Query built successfully
2025-07-31 19:05:32 - INFO - Found 64,573 documents matching criteria
2025-07-31 19:05:35 - INFO - Processing batch 1/65 (1000 documents)
2025-07-31 19:06:45 - INFO - Export completed: 64,573 documents in 45.2s
```

#### Export Statistics
Detailed performance metrics:
```
Export Results - 2025-07-31 19:06:45
=====================================
Status: SUCCESS
Total Documents: 64,573
Processing Time: 45.2 seconds
Average Speed: 1,428 docs/second
Files Created: 65
Output Directory: ./exports/20250731/
```

#### Log Categories
- **🔌 CONNECTION**: OpenSearch connection events
- **🔍 QUERY**: Query building and validation
- **📊 PROCESSING**: Data extraction and transformation
- **💾 FILE**: File creation and writing
- **✅ SUCCESS**: Successful completion
- **❌ ERROR**: Error conditions and failures

### Export Results Browser
Navigate and analyze export results:

#### File Management
- **📁 Open Export Directory**: Browse exported files
- **📄 View File Details**: File sizes, timestamps, record counts
- **🔄 Refresh Results**: Update file listing
- **🗑️ Clear Log**: Clear log display

#### Export History
Track all previous exports:
```
Date/Time           | Status  | Records | Format | Duration
--------------------|---------|---------|--------|----------
2025-07-31 19:06:45 | SUCCESS | 64,573  | JSON   | 45.2s
2025-07-31 18:30:15 | SUCCESS | 32,156  | Parquet| 28.7s
2025-07-31 17:45:22 | FAILED  | 0       | CSV    | 2.1s
```

---

## 🔧 Advanced Features

### Performance Optimization

#### Batch Processing
- **Configurable Batch Size**: Adjust for memory and performance
- **Memory Management**: Efficient handling of large datasets
- **Parallel Processing**: Multiple worker threads for speed

#### Optimal Settings by Data Size
| Data Size | Batch Size | Workers | Format |
|-----------|------------|---------|--------|
| < 10K docs | 1,000 | 2 | Any |
| 10K - 100K | 5,000 | 4 | Parquet |
| 100K - 1M | 10,000 | 6 | Parquet |
| > 1M docs | 20,000 | 8 | Parquet |

### Data Type Handling
Automatic conversion and cleaning for export compatibility:

#### Mixed Type Columns
Automatic detection and conversion of problematic data:
- **Lists/Objects**: Converted to JSON strings for Parquet
- **Mixed Types**: Unified to string representation
- **Null Handling**: Proper null value management

#### Field Mapping
```python
# OpenSearch → Export Format
{
  "keyword": "string",
  "text": "string", 
  "long": "integer",
  "double": "float",
  "date": "datetime",
  "boolean": "boolean",
  "object": "json_string"
}
```

### File Organization
Intelligent file naming and organization:

#### Folder Structure
```
exports/
├── 20250731/              # Date-based folders
│   ├── tb_transactions_batch_0000_20250731_190645.json
│   ├── tb_transactions_batch_0001_20250731_190645.json
│   └── ...
├── 20250730/
└── ...
```

#### File Naming Convention
```
{index_name}_batch_{batch_number}_{timestamp}.{extension}
```

**Examples:**
- `tb_transactions_batch_0000_20250731_190645.json`
- `user_logs_batch_0005_20250731_143022.parquet`
- `metrics_batch_0001_20250731_120000.csv.gz`

---

## ⚙️ Configuration Files

### YAML Configuration
Persistent settings storage in `config.yaml`:

```yaml
# OpenSearch connection
opensearch:
  host: "localhost"
  port: 9200
  username: ""
  password: ""
  use_ssl: false
  verify_certs: false

# Export settings
export:
  output_format: "parquet"
  output_dir: "./exports"
  batch_size: 1000
  max_workers: 4
  compress: false
  partition_by_date: true
  date_field: "@timestamp"

# Data filtering
filter:
  start_date: null
  end_date: null
  indices: "*"
  fields: null
  max_records: null
  field_filters: null
  custom_query: null

# Scheduling
schedule:
  enabled: false
  interval_hours: 24
  incremental: true
  last_run: null
```

### Configuration Management
- **Auto-save**: GUI automatically saves settings
- **Manual Edit**: Edit `config.yaml` directly
- **Validation**: Settings validated on load
- **Defaults**: Fallback to sensible defaults

---

## 💻 Command Line Interface

### Basic Usage
```bash
# Help and options
python -m opensearch_tool.main --help

# Basic export
python -m opensearch_tool.main --host localhost --port 9200

# With authentication
python -m opensearch_tool.main --host cluster.com --username admin --password secret

# Specific indices and format
python -m opensearch_tool.main --indices "logs-*" --format json

# Date range filtering
python -m opensearch_tool.main --start-date 2025-07-01 --end-date 2025-07-31

# Field filtering
python -m opensearch_tool.main --fields "@timestamp,message,level"

# Record limiting
python -m opensearch_tool.main --max-records 10000

# Field filters
python -m opensearch_tool.main --field-filters "status:success,level:error"

# Custom date field
python -m opensearch_tool.main --date-field "created_at"

# Performance tuning
python -m opensearch_tool.main --batch-size 5000 --max-workers 8

# Output options
python -m opensearch_tool.main --output-dir /data/exports --compress
```

### CLI Parameters Reference
| Parameter | Short | Type | Description |
|-----------|-------|------|-------------|
| `--host` | `-h` | string | OpenSearch hostname |
| `--port` | `-p` | int | OpenSearch port |
| `--username` | `-u` | string | Authentication username |
| `--password` | `-P` | string | Authentication password |
| `--ssl` | `-s` | flag | Enable SSL/HTTPS |
| `--indices` | `-i` | string | Indices to export |
| `--format` | `-f` | choice | Output format (parquet/json/csv) |
| `--output-dir` | `-o` | string | Output directory |
| `--start-date` | | string | Start date (YYYY-MM-DD) |
| `--end-date` | | string | End date (YYYY-MM-DD) |
| `--date-field` | | string | Date field for filtering |
| `--fields` | | string | Fields to export (comma-separated) |
| `--max-records` | | int | Maximum records to export |
| `--field-filters` | | string | Field-value filters |
| `--batch-size` | | int | Records per batch |
| `--max-workers` | | int | Parallel worker threads |
| `--compress` | | flag | Enable compression |

---

## 🔧 Troubleshooting

### Common Issues & Solutions

#### Connection Problems
**Issue**: `ConnectionError: Connection refused`
```
Causes:
- OpenSearch server not running
- Wrong host/port configuration
- Firewall blocking connection
- SSL/TLS configuration mismatch

Solutions:
✅ Verify OpenSearch is running: curl http://localhost:9200
✅ Check host and port settings
✅ Test with: python -c "import requests; print(requests.get('http://localhost:9200'))"
✅ Check firewall and network settings
✅ Verify SSL settings match cluster configuration
```

#### Export Failures
**Issue**: `No documents found matching the criteria`
```
Causes:
- Incorrect index name
- Date filter excluding all data
- Field filters too restrictive
- Wrong date field specified

Solutions:
✅ Verify index exists: check Connection & Explorer tab
✅ Adjust date range or remove date filters
✅ Check field filter syntax: field:value,field2:value2
✅ Use Auto-Detect for date field selection
✅ Test with minimal filters first
```

#### Performance Issues
**Issue**: Slow export performance
```
Optimization:
✅ Increase batch size (5000-20000 for large datasets)
✅ Add more worker threads (4-8)
✅ Use Parquet format for better compression
✅ Filter fields to reduce data transfer
✅ Use incremental exports for regular updates
```

#### File Format Problems
**Issue**: `Cannot mix list and non-list values`
```
Cause: Mixed data types in columns (Parquet specific)

Solutions:
✅ Tool automatically handles this with data cleaning
✅ Use JSON format for complex nested data
✅ Check export logs for details
✅ Fallback mechanism saves as JSON if Parquet fails
```

### Debug Tools
1. **Debug Script**: Run `python debug_export.py` for detailed diagnostics
2. **Connection Test**: Use Test Connection button in GUI
3. **Log Analysis**: Check Logs & Results tab for detailed error information
4. **Sample Data**: Use Data Explorer to preview data structure

---

## 📚 Examples & Use Cases

### Financial Transaction Analysis
Export payment transaction data for analysis:

```yaml
# Configuration
indices: "tb_transactions"
date_field: "d_create"
start_date: "2025-07-01"
end_date: "2025-07-31"
field_filters: "enrich_txn.s_state:Successful,enrich_txn.n_amount:>10000"
fields: "d_create,enrich_txn.n_amount,enrich_txn.s_state,merchant.name"
format: "parquet"
```

### Log Analysis Pipeline
Extract application logs for monitoring:

```yaml
# Configuration
indices: "logs-*"
date_field: "@timestamp"
start_date: "2025-07-30"
field_filters: "level:ERROR"
fields: "@timestamp,level,message,service,host"
format: "json"
max_records: 50000
```

### Customer Data Export
Export customer information for CRM sync:

```yaml
# Configuration
indices: "customers"
fields: "customer_id,email,name,created_at,last_login"
field_filters: "status:active,country:US"
format: "csv"
batch_size: 5000
```

### Real-time Monitoring Setup
Automated hourly exports for monitoring:

```yaml
# Schedule configuration
schedule:
  enabled: true
  interval_hours: 1
  incremental: true

# Export settings
indices: "metrics-*"
date_field: "timestamp"
fields: "timestamp,cpu_usage,memory_usage,disk_usage,host"
format: "parquet"
```

### Complex Query Example
Advanced filtering with custom query:

```json
{
  "query": {
    "bool": {
      "must": [
        {
          "range": {
            "@timestamp": {
              "gte": "2025-07-01T00:00:00",
              "lte": "2025-07-31T23:59:59"
            }
          }
        },
        {
          "terms": {
            "status": ["success", "completed", "approved"]
          }
        }
      ],
      "filter": [
        {
          "range": {
            "amount": {
              "gte": 1000,
              "lte": 100000
            }
          }
        },
        {
          "exists": {
            "field": "customer.email"
          }
        }
      ],
      "must_not": [
        {
          "term": {
            "test_transaction": true
          }
        }
      ]
    }
  },
  "sort": [
    {
      "@timestamp": {
        "order": "desc"
      }
    }
  ]
}
```

### Data Migration Workflow
Complete index migration process:

1. **Explore Source**: Use Data Explorer to understand structure
2. **Test Small Batch**: Export 1000 records to verify format
3. **Full Export**: Export complete dataset
4. **Validate**: Check exported data integrity
5. **Import**: Load into target system

---

## 🎉 Conclusion

This comprehensive tool provides everything needed for efficient OpenSearch data export:

- **🎯 User-Friendly**: Intuitive GUI with examples and help
- **⚡ High Performance**: Optimized for large datasets
- **🔧 Flexible**: Multiple formats and filtering options
- **📅 Automated**: Scheduling for regular exports
- **🛠️ Robust**: Error handling and recovery
- **📚 Well-Documented**: Complete documentation and examples

For additional support or feature requests, please refer to the troubleshooting section or check the application logs for detailed error information.

**Happy Exporting!** 🚀