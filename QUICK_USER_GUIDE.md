# 🚀 Quick User Guide - OpenSearch Export Tool

## ⚡ Quick Start (5 minutes)

### Step 1: Connect to OpenSearch
1. **Open** `Connection & Explorer` tab
2. **Enter** your OpenSearch details:
   - Host: `localhost` (default)
   - Port: `9200` (default)
   - Username/Password: _(if required)_
3. **Click** `Test Connection`
4. **Wait** for `[OK] Connected` status

### Step 2: Browse Your Data
1. **Click** `Refresh Indices` to see available indices
2. **Select** an index from the tree (left side)
3. **Browse** fields and structure (right side)
4. **Select** fields you want to export (checkboxes)
5. **Click** `Use for Export` to apply selections

### Step 3: Configure Export
1. **Switch** to `Export` tab
2. **Check** settings:
   - Output Directory: `./exports` (default)
   - Format: `parquet` (recommended)
   - Batch Size: `1000` (default)
3. **Set filters** (optional):
   - Date range: `2025-07-01` to `2025-07-31`
   - Field filters: `status:Successful`

### Step 4: Export Data
1. **Click** `Start Export`
2. **Watch** progress bar
3. **Wait** for completion dialog
4. **Click** `Show Log` or `OK`

---

## 🎯 Key Features at a Glance

### 🔌 Connection Features
- **Auto-fill defaults**: `localhost:9200`
- **Real-time status**: Connection validation
- **SSL support**: For secure connections

### 🗂️ Data Explorer
- **Live index browsing**: Real data from your cluster
- **Field structure**: See nested objects and types
- **Sample data**: Preview actual values
- **Smart selection**: Pick exactly what you need

### 📤 Export Options
| Feature | Description | Example |
|---------|-------------|---------|
| **Formats** | Multiple output types | Parquet, JSON, CSV |
| **Date Filters** | Time-based filtering | `2025-07-01` to `2025-07-31` |
| **Field Filters** | Value-based filtering | `status:Successful` |
| **Custom Query** | Advanced OpenSearch DSL | Complex queries |
| **Record Limits** | Control export size | Max 10,000 records |

### ⚡ Performance
- **Batch processing**: 1000 records per batch
- **Parallel workers**: 4 threads default
- **Smart naming**: Organized output files
- **Progress tracking**: Real-time updates

---

## 🔧 Common Use Cases

### 💰 Export Payment Transactions
```
1. Connect to OpenSearch
2. Select index: "tb_transactions"
3. Set date field: "d_create"
4. Add filter: "enrich_txn.s_state:Successful"
5. Choose fields: amount, merchant, status
6. Export to Parquet
```

### 📊 Export System Logs
```
1. Connect to cluster
2. Select index: "logs-*"
3. Set date field: "@timestamp"
4. Add filter: "level:ERROR"
5. Limit to 50,000 records
6. Export to JSON
```

### 👥 Export Customer Data
```
1. Connect to database
2. Select index: "customers"
3. Choose fields: email, name, created_at
4. Add filter: "status:active"
5. Export to CSV
```

---

## 🆘 Quick Troubleshooting

### ❌ Connection Failed
- **Check**: OpenSearch is running (`curl http://localhost:9200`)
- **Verify**: Host and port are correct
- **Test**: Remove username/password if not needed

### ❌ No Documents Found
- **Check**: Index name exists (use Data Explorer)
- **Verify**: Date range is correct
- **Simplify**: Remove all filters and try again

### ❌ Export Failed
- **Check**: Output directory is writable
- **Try**: Different format (JSON instead of Parquet)
- **Reduce**: Batch size if memory issues

### ⚠️ Slow Performance
- **Increase**: Batch size to 5000+
- **Add**: More workers (6-8)
- **Use**: Parquet format
- **Filter**: Only needed fields

---

## 💡 Pro Tips

### 🎯 Efficient Workflows
1. **Start Small**: Test with 1000 records first
2. **Use Data Explorer**: Understand your data structure
3. **Smart Filtering**: Combine date + field filters
4. **Choose Right Format**: Parquet for analytics, JSON for APIs

### ⚡ Performance Optimization
- **Large Datasets**: Use Parquet + higher batch size
- **Regular Exports**: Set up scheduling
- **Network Limits**: Reduce workers if connection is slow
- **Storage Space**: Enable compression for large exports

### 🔧 Advanced Features
- **Custom Queries**: Use for complex filtering
- **Incremental Exports**: Only export new data
- **Field Selection**: Export only what you need
- **Date Field Flexibility**: Choose any date field

---

## 📞 Need Help?

1. **📖 Full Documentation**: See `FEATURE_DOCUMENTATION.md`
2. **🔍 Debug Mode**: Run `python debug_export.py`
3. **📊 Logs**: Check `Logs & Results` tab
4. **🧪 Test Connection**: Use built-in connection test

**Happy Exporting!** 🎉