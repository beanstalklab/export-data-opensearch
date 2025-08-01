# OpenSearch Export Tool

Một công cụ toàn diện để export dữ liệu từ OpenSearch với giao diện GUI và hỗ trợ command line.

## ✨ Tính năng chính

- **GUI thân thiện**: Giao diện đồ họa dễ sử dụng, chạy trên cả Windows và Linux
- **Hiệu suất cao**: Xử lý bất đồng bộ với batch processing
- **Đa dạng format**: Hỗ trợ xuất Parquet, JSON, CSV
- **Tối ưu lưu trữ**: Compression và partitioning theo ngày
- **Linh hoạt filter**: Filter theo thời gian, custom query, fields
- **Scheduling**: Hẹn giờ export tự động
- **Cross-platform**: Chạy trên Windows, Linux, macOS

## 🚀 Cài đặt nhanh

### Cách 1: Chạy trực tiếp (Khuyến nghị)

```bash
# Clone hoặc download source code
git clone [repository-url]
cd opensearch-export-tool

# Chạy tool (sẽ tự động cài đặt dependencies)
python run_tool.py
```

### Cách 2: Cài đặt thông qua pip

```bash
# Cài đặt dependencies
pip install -r requirements.txt

# Chạy tool
python -m opensearch_tool.main
```

### Cách 3: Cài đặt như package

```bash
pip install -e .
opensearch-export
```

## 🖥️ Sử dụng

### GUI Mode (Khuyến nghị)

#### Windows:
```bash
# Double-click file run_tool.bat
# Hoặc
python run_tool.py
```

#### Linux/macOS:
```bash
chmod +x run_tool.sh
./run_tool.sh
# Hoặc
python3 run_tool.py
```

### Command Line Mode

```bash
# Export với cấu hình mặc định
python -m opensearch_tool.main --cli

# Export với tùy chỉnh
python -m opensearch_tool.main --cli \
    --host localhost \
    --port 9200 \
    --indices "payment-logs-*" \
    --output-dir ./exports \
    --output-format parquet \
    --start-date 2024-01-01 \
    --end-date 2024-01-31
```

## 📋 Hướng dẫn sử dụng GUI

### 1. Tab Connection
- **OpenSearch Connection**: Nhập thông tin kết nối (host, port, username, password)
- **SSL Settings**: Cấu hình SSL nếu cần
- **Test Connection**: Kiểm tra kết nối
- **Indices Selection**: Chọn indices cần export

### 2. Tab Export  
- **Export Settings**: Chọn format (Parquet/JSON/CSV), thư mục output
- **Performance**: Cấu hình batch size, max workers
- **Options**: Compression, partition by date
- **Data Filters**: Filter theo thời gian, fields, custom query
- **Export Control**: Start/Stop export, progress tracking

### 3. Tab Schedule
- **Scheduling**: Cấu hình export tự động
- **Incremental**: Chỉ export dữ liệu mới

### 4. Tab Logs & Results
- **Export Results**: Xem kết quả export
- **File Management**: Mở thư mục output, xem summary

## ⚙️ Cấu hình

Tool sử dụng file `config.yaml` để lưu cấu hình:

```yaml
opensearch:
  host: localhost
  port: 9200
  username: ""
  password: ""
  use_ssl: false
  verify_certs: true

export:
  output_format: parquet
  output_directory: ./exports
  batch_size: 10000
  max_workers: 4
  compress: true
  partition_by_date: true
  date_field: timestamp

filter:
  indices: "*"
  start_date: null
  end_date: null
  fields: null
  custom_query: null

schedule:
  enabled: false
  interval_hours: 24
  incremental: true
```

## 🎯 Các format export được hỗ trợ

### Parquet (Khuyến nghị)
- **Ưu điểm**: Nén tốt nhất, tốc độ đọc nhanh, hỗ trợ schema
- **Sử dụng**: Phân tích dữ liệu lớn, data warehouse
- **Import**: Pandas, Spark, BigQuery, Snowflake

### JSON
- **Ưu điểm**: Dễ đọc, flexible schema
- **Sử dụng**: Debug, small datasets, web applications  
- **Import**: ElasticSearch, MongoDB, Any JSON parser

### CSV
- **Ưu điểm**: Universal support, Excel compatible
- **Sử dụng**: Reporting, Excel analysis
- **Import**: Excel, pandas, SQL databases

## 🔧 Tối ưu hiệu suất

### Cấu hình để có tốc độ tối đa:

1. **Batch Size**: 
   - Dữ liệu nhỏ (< 1GB): 5,000 - 10,000
   - Dữ liệu lớn (> 1GB): 10,000 - 50,000

2. **Max Workers**: 
   - CPU cores * 2 (thường 4-8)

3. **Output Format**: 
   - Parquet (nhanh nhất + nén tốt)

4. **Compression**: 
   - Bật để tiết kiệm disk space

5. **Partition by Date**: 
   - Bật cho dữ liệu time-series

### Ví dụ cấu hình cho dữ liệu payment lớn:
```yaml
export:
  output_format: parquet
  batch_size: 20000
  max_workers: 8
  compress: true
  partition_by_date: true
  date_field: transaction_timestamp
```

## 📊 Import dữ liệu đã export

### Import vào OpenSearch khác:
```python
# Sử dụng opensearch-py
import pandas as pd
from opensearchpy import OpenSearch, helpers

# Đọc Parquet file
df = pd.read_parquet('export_file.parquet')

# Convert to docs và bulk insert
client = OpenSearch([{'host': 'new-host', 'port': 9200}])
docs = df.to_dict('records')
helpers.bulk(client, docs, index='new-index')
```

### Import vào Pandas:
```python
import pandas as pd

# Parquet
df = pd.read_parquet('export_file.parquet')

# JSON
df = pd.read_json('export_file.json')

# CSV
df = pd.read_csv('export_file.csv')
```

### Import vào Spark:
```python
# PySpark
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("DataImport").getOrCreate()

# Parquet (khuyến nghị)
df = spark.read.parquet('export_directory/')

# JSON
df = spark.read.json('export_file.json')
```

## 🛠️ Xử lý sự cố

### Lỗi AsyncOpenSearch (Phổ biến nhất):
```bash
❌ ImportError: cannot import name 'AsyncOpenSearch'
```
**Nguyên nhân**: opensearch-py thiếu async support

**Cách fix:**
```bash
# Cách 1: Auto fix
python fix_async_support.py

# Cách 2: Manual fix  
pip install 'opensearch-py[async]'

# Cách 3: Reinstall dependencies
pip install -r requirements.txt
```

### Lỗi kết nối:
- Kiểm tra host, port
- Verify username/password
- Kiểm tra SSL settings
- Test network connectivity

### Lỗi memory:
- Giảm batch_size
- Giảm max_workers
- Tăng RAM hoặc sử dụng streaming

### Export chậm:
- Tăng batch_size
- Tăng max_workers (trong giới hạn CPU)
- Sử dụng SSD cho output directory
- Kiểm tra network bandwidth

### Lỗi permissions:
- Kiểm tra quyền write vào output directory
- Kiểm tra quyền read từ OpenSearch

## 📝 Logs

Tool tạo log file `opensearch_tool.log` trong thư mục hiện tại với thông tin:
- Connection events
- Export progress
- Errors và warnings
- Performance metrics

## 🤝 Hỗ trợ

### System Requirements:
- Python 3.8+
- RAM: Minimum 4GB, khuyến nghị 8GB+
- Disk: Đủ space cho exported data
- Network: Stable connection to OpenSearch

### Dependencies chính:
- opensearch-py: OpenSearch client
- pandas: Data manipulation
- pyarrow: Parquet support
- tkinter: GUI (built-in Python)

## 📄 License

MIT License - xem file LICENSE để biết thêm chi tiết.

## 🔄 Phiên bản

**v1.0.0** - Initial release
- GUI interface hoàn chỉnh
- Multi-format export
- Async processing
- Scheduling support
- Cross-platform compatibility

## 🆕 New Features: Record Limit & Field Filters

### **🔢 Giới hạn số lượng records:**
```bash
# Export chỉ 1000 records đầu tiên
python run_tool.py --cli --max-records 1000

# Export 10K records với format tối ưu
python run_tool.py --cli \
  --indices "payment-logs-*" \
  --max-records 10000 \
  --output-format parquet

# Combine với các filters khác
python run_tool.py --cli \
  --max-records 5000 \
  --start-date 2024-01-01 \
  --output-format json
```

### **🔍 Filter theo giá trị fields:**
```bash
# Export chỉ giao dịch "purchase"
python run_tool.py --cli \
  --field-filters "enrich_txn.s_base_txn_type:purchase"

# Filter theo nhiều fields
python run_tool.py --cli \
  --field-filters "enrich_txn.s_base_txn_type:purchase,status:completed"

# Filter theo amount (số học)
python run_tool.py --cli \
  --field-filters "enrich_txn.n_amount:>100000"

# Combine filters cho payment data
python run_tool.py --cli \
  --indices "tb_transactions" \
  --field-filters "enrich_txn.s_base_txn_type:purchase,enrich_txn.n_amount:>50000" \
  --max-records 2000 \
  --output-format parquet
```

### **📋 Field Filter Format:**
- **Text fields**: `field_name:value` (exact match)
- **Numeric fields**: `field_name:>1000` (greater than)  
- **Boolean fields**: `field_name:true` hoặc `field_name:false`
- **Multiple filters**: Ngăn cách bằng dấu phẩy

### **🎯 Payment Data Examples:**
```bash
# Giao dịch purchase trên 100K
--field-filters "enrich_txn.s_base_txn_type:purchase,enrich_txn.n_amount:>100000"

# Giao dịch đã hoàn thành từ merchant cụ thể  
--field-filters "status:completed,merchant_id:MERCHANT_001"

# Giao dịch theo currency
--field-filters "currency:USD,enrich_txn.s_base_txn_type:purchase"
```

### **💡 Use Cases:**
- **Sampling**: Export mẫu data để test
- **Development**: Giới hạn data cho dev environment  
- **Specific Analysis**: Chỉ export data cần thiết
- **Performance**: Giảm thời gian export cho big datasets
- **Cost Optimization**: Giảm storage và transfer costs