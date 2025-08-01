#!/usr/bin/env python3
"""
Debug script for OpenSearch Export Tool
Helps troubleshoot "No documents found" issues
"""

import sys
import os
import json
from datetime import datetime, timedelta

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from opensearch_tool.config import ConfigManager
from opensearch_tool.opensearch_connector import OpenSearchConnector


def test_connection(connector):
    """Test basic connection"""
    print("🔌 Testing connection...")
    success, message = connector.test_connection()
    
    if success:
        print(f"✅ Connection successful: {message}")
        return True
    else:
        print(f"❌ Connection failed: {message}")
        return False


def get_cluster_info(connector):
    """Get cluster information"""
    print("\n📊 Getting cluster information...")
    try:
        if not connector.client:
            connector.connect()
        
        info = connector.client.info()
        health = connector.client.cluster.health()
        
        print(f"  Cluster name: {info.get('cluster_name', 'Unknown')}")
        print(f"  Version: {info.get('version', {}).get('number', 'Unknown')}")
        print(f"  Status: {health.get('status', 'Unknown')}")
        print(f"  Nodes: {health.get('number_of_nodes', 'Unknown')}")
        print(f"  Data nodes: {health.get('number_of_data_nodes', 'Unknown')}")
        
        return True
    except Exception as e:
        print(f"❌ Failed to get cluster info: {e}")
        return False


def list_indices(connector):
    """List all available indices"""
    print("\n📋 Available indices:")
    try:
        indices = connector.get_indices()
        
        if not indices:
            print("  ⚠️  No indices found or unable to retrieve indices")
            return []
        
        print(f"  Found {len(indices)} indices:")
        for i, index in enumerate(indices, 1):
            # Get basic index info
            try:
                stats = connector.client.cat.indices(index=index, format='json')[0]
                doc_count = stats.get('docs.count', 'Unknown')
                store_size = stats.get('store.size', 'Unknown')
                print(f"    {i:2d}. {index:<30} ({doc_count} docs, {store_size})")
            except:
                print(f"    {i:2d}. {index}")
        
        return indices
    except Exception as e:
        print(f"❌ Failed to list indices: {e}")
        return []


def test_index_pattern(connector, pattern):
    """Test index pattern matching"""
    print(f"\n🔍 Testing index pattern: '{pattern}'")
    
    try:
        # Get total count
        total_docs = connector.get_total_documents(pattern)
        print(f"  Total documents matching pattern: {total_docs:,}")
        
        if total_docs == 0:
            print("  ⚠️  No documents found with this pattern")
            
            # Suggest similar indices
            all_indices = connector.get_indices()
            if pattern != "*":
                similar_indices = [idx for idx in all_indices if pattern.replace("*", "") in idx]
                if similar_indices:
                    print("  💡 Similar indices found:")
                    for idx in similar_indices[:5]:
                        print(f"      - {idx}")
        
        return total_docs
    except Exception as e:
        print(f"❌ Error testing pattern: {e}")
        return 0


def test_date_filters(connector, config):
    """Test date filtering"""
    print(f"\n📅 Testing date filters...")
    
    filter_config = config.filter
    
    if not filter_config.start_date and not filter_config.end_date:
        print("  ℹ️  No date filters configured")
        return True
    
    print(f"  Start date: {filter_config.start_date or 'None'}")
    print(f"  End date: {filter_config.end_date or 'None'}")
    print(f"  Date field: {config.export.date_field}")
    
    # Test with and without date filters
    try:
        # Test without date filter
        original_start = filter_config.start_date
        original_end = filter_config.end_date
        
        config.filter.start_date = None
        config.filter.end_date = None
        
        total_without_filter = connector.get_total_documents()
        print(f"  Documents without date filter: {total_without_filter:,}")
        
        # Restore original filters
        config.filter.start_date = original_start
        config.filter.end_date = original_end
        
        total_with_filter = connector.get_total_documents()
        print(f"  Documents with date filter: {total_with_filter:,}")
        
        if total_without_filter > 0 and total_with_filter == 0:
            print("  ⚠️  Date filter is excluding all documents!")
            print("  💡 Suggestions:")
            print("    - Check if date field exists in your data")
            print("    - Verify date format (should be YYYY-MM-DD)")
            print("    - Try expanding date range")
            
            # Suggest recent dates
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            print(f"    - Try: start_date: {start_date.strftime('%Y-%m-%d')}, end_date: {end_date.strftime('%Y-%m-%d')}")
        
        return total_with_filter > 0
        
    except Exception as e:
        print(f"❌ Error testing date filters: {e}")
        return False


def test_custom_query(connector, config):
    """Test custom query"""
    print(f"\n🔍 Testing custom query...")
    
    if not config.filter.custom_query:
        print("  ℹ️  No custom query configured")
        return True
    
    print(f"  Custom query: {config.filter.custom_query}")
    
    try:
        # Test custom query
        query = json.loads(config.filter.custom_query)
        print("  ✅ Query JSON is valid")
        
        # Test query results
        total_docs = connector.get_total_documents()
        print(f"  Documents matching query: {total_docs:,}")
        
        if total_docs == 0:
            print("  ⚠️  Custom query matches no documents!")
            print("  💡 Try simplifying the query or using match_all")
        
        return total_docs > 0
        
    except json.JSONDecodeError as e:
        print(f"  ❌ Invalid JSON in custom query: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Error testing custom query: {e}")
        return False


def test_field_filters(connector, config):
    """Test field filtering"""
    print(f"\n🔧 Testing field filters...")
    
    if not config.filter.field_filters:
        print("  ℹ️  No field filters configured")
        return True
    
    print(f"  Field filters: {config.filter.field_filters}")
    
    try:
        # Test field filters
        total_docs = connector.get_total_documents()
        print(f"  Documents matching field filters: {total_docs:,}")
        
        if total_docs == 0:
            print("  ⚠️  Field filters match no documents!")
            print("  💡 Check field names and values:")
            
            # Parse field filters to show examples
            filters = {}
            for filter_pair in config.filter.field_filters.split(','):
                filter_pair = filter_pair.strip()
                if ':' in filter_pair:
                    field, value = filter_pair.split(':', 1)
                    filters[field.strip()] = value.strip()
            
            print("  Current filters:")
            for field, value in filters.items():
                print(f"    - {field}: {value}")
            
            print("  💡 For payment data, try:")
            print("    - enrich_txn.s_base_txn_type:purchase")
            print("    - enrich_txn.n_amount:>10000")
        
        return total_docs > 0
        
    except Exception as e:
        print(f"  ❌ Error testing field filters: {e}")
        return False


def suggest_fixes(config, indices, has_data):
    """Suggest fixes based on findings"""
    print(f"\n💡 Suggestions to fix 'No documents found':")
    
    suggestions = []
    
    # Index pattern suggestions
    if not has_data:
        suggestions.append("1. 📋 Check index pattern:")
        suggestions.append(f"   Current: '{config.filter.indices}'")
        if indices:
            suggestions.append("   Try these existing indices:")
            for idx in indices[:3]:
                suggestions.append(f"     - {idx}")
        suggestions.append("   Or use '*' to search all indices")
    
    # Date filter suggestions
    if config.filter.start_date or config.filter.end_date:
        suggestions.append("\n2. 📅 Adjust date filters:")
        suggestions.append("   - Remove date filters to test")
        suggestions.append("   - Expand date range")
        suggestions.append("   - Check date field name")
        
        # Suggest wider range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=90)
        suggestions.append(f"   - Try: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    # Custom query suggestions
    if config.filter.custom_query:
        suggestions.append("\n3. 🔍 Simplify custom query:")
        suggestions.append("   - Remove custom query temporarily")
        suggestions.append('   - Try simple: {"match_all": {}}')
    
    # Field suggestions
    if config.filter.fields:
        suggestions.append("\n4. 📝 Check field selection:")
        suggestions.append(f"   Current fields: {config.filter.fields}")
        suggestions.append("   - Remove field filter to get all fields")
        suggestions.append("   - Verify field names exist in data")
    
    # Field filters suggestions
    if config.filter.field_filters:
        suggestions.append("\n5. 🔧 Check field filters:")
        suggestions.append(f"   Current: {config.filter.field_filters}")
        suggestions.append("   - Remove field filters temporarily")
        suggestions.append("   - Verify field names and values")
        suggestions.append("   For payment data try:")
        suggestions.append("     - enrich_txn.s_base_txn_type:purchase")
        suggestions.append("     - enrich_txn.n_amount:>10000")
    
    # Max records suggestion
    if config.filter.max_records:
        suggestions.append(f"\n6. 📊 Max records limit: {config.filter.max_records:,}")
        suggestions.append("   - This will limit export even if more data available")
        suggestions.append("   - Remove limit to export all matching data")
    
    # General suggestions
    suggestions.append("\n7. 🔄 General troubleshooting:")
    suggestions.append("   - Test with minimal filters first")
    suggestions.append("   - Check OpenSearch logs for errors")
    suggestions.append("   - Verify user permissions")
    suggestions.append("   - Try different indices")
    
    for suggestion in suggestions:
        print(suggestion)


def main():
    """Main debug function"""
    print("🔧 OpenSearch Export Debug Tool")
    print("=" * 40)
    print("This tool helps diagnose 'No documents found' issues\n")
    
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.config
    
    print("📋 Current configuration:")
    print(f"  Host: {config.opensearch.host}:{config.opensearch.port}")
    print(f"  Indices: {config.filter.indices}")
    print(f"  Start date: {config.filter.start_date or 'None'}")
    print(f"  End date: {config.filter.end_date or 'None'}")
    print(f"  Max records: {config.filter.max_records or 'No limit'}")
    print(f"  Field filters: {config.filter.field_filters or 'None'}")
    print(f"  Custom query: {'Yes' if config.filter.custom_query else 'No'}")
    print(f"  Fields filter: {config.filter.fields or 'All fields'}")
    
    # Initialize connector
    connector = OpenSearchConnector(config)
    
    # Run tests
    if not test_connection(connector):
        print("\n❌ Cannot proceed - connection failed")
        return 1
    
    if not get_cluster_info(connector):
        print("\n⚠️  Warning: Could not get cluster info")
    
    indices = list_indices(connector)
    
    total_docs = test_index_pattern(connector, config.filter.indices)
    
    has_date_data = test_date_filters(connector, config)
    
    has_query_data = test_custom_query(connector, config)
    
    has_field_filter_data = test_field_filters(connector, config)
    
    # Summary
    print(f"\n📊 Debug Summary:")
    print(f"  Connection: ✅")
    print(f"  Indices found: {len(indices)}")
    print(f"  Documents in pattern: {total_docs:,}")
    print(f"  Date filter OK: {'✅' if has_date_data or not (config.filter.start_date or config.filter.end_date) else '❌'}")
    print(f"  Query filter OK: {'✅' if has_query_data or not config.filter.custom_query else '❌'}")
    print(f"  Field filter OK: {'✅' if has_field_filter_data or not config.filter.field_filters else '❌'}")
    print(f"  Max records: {config.filter.max_records or 'No limit'}")
    
    has_data = total_docs > 0 and has_date_data and has_query_data and has_field_filter_data
    
    if has_data:
        print(f"\n🎉 Found {total_docs:,} documents! Export should work.")
        print("If you're still getting 'No documents found', check:")
        print("- Network connectivity during export")
        print("- OpenSearch server stability")
        print("- Authentication/authorization")
    else:
        suggest_fixes(config, indices, total_docs > 0)
    
    return 0 if has_data else 1


if __name__ == "__main__":
    sys.exit(main())