"""
GUI Interface for OpenSearch Export Tool
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Optional

from .config import ConfigManager, ToolConfig
from .data_processor import DataProcessor
from .opensearch_connector import OpenSearchConnector

# Modern colors and styling
COLORS = {
    'primary': '#2563eb',      # Blue
    'primary_dark': '#1d4ed8', # Darker blue
    'success': '#059669',      # Green
    'warning': '#d97706',      # Orange
    'danger': '#dc2626',       # Red
    'secondary': '#6b7280',    # Gray
    'light': '#f9fafb',        # Light gray
    'white': '#ffffff',        # White
    'dark': '#1f2937',         # Dark gray
    'border': '#e5e7eb'        # Border gray
}

# Simple text labels (no icons for Ubuntu compatibility)
LABELS = {
    'connect': 'Connect',
    'export': 'Export',
    'settings': 'Settings',
    'schedule': 'Schedule',
    'logs': 'Logs',
    'success': '[OK]',
    'error': '[ERROR]',
    'warning': '[WARN]',
    'info': '[INFO]',
    'folder': 'Browse',
    'file': 'File',
    'search': 'Search',
    'filter': 'Filter',
    'download': 'Export',
    'play': 'Test',
    'stop': 'Stop',
    'refresh': 'Refresh',
    'help': 'Help',
    'database': 'Database',
    'chart': 'Results',
    'lightning': 'Processing',
    'shield': 'Security'
}


class OpenSearchToolGUI:
    """Main GUI application for OpenSearch export tool"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("OpenSearch Export Tool v1.0 - Payment Data Manager")
        self.root.geometry("1400x900")
        self.root.minsize(900, 650)
        
        # Configure style
        self.setup_styles()
        
        # Configuration
        self.config_manager = ConfigManager()
        self.processor = None
        self.export_thread = None
        self.is_exporting = False
        
        # Connection status tracking
        self.is_connected = False
        self.connection_verified = False
        
        # Export result storage (to avoid auto tab switching)
        self.last_export_result = None
        
        # Setup logging
        self.setup_logging()
        
        # Create GUI
        self.create_widgets()
        self.load_config_to_gui()
        
        # Style
        self.setup_styles()
    
    def setup_logging(self):
        """Setup logging for the application"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_styles(self):
        """Setup modern custom styles"""
        style = ttk.Style()
        
        # Configure notebook style
        style.configure('Modern.TNotebook', background=COLORS['light'])
        style.configure('Modern.TNotebook.Tab', 
                       padding=[20, 10], 
                       font=('Arial', 10, 'bold'))
        
        # Configure button styles
        style.configure('Primary.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=[20, 10])
        
        style.configure('Success.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=[15, 8])
        
        style.configure('Warning.TButton',
                       font=('Arial', 9),
                       padding=[10, 6])
        
        style.configure('Danger.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=[15, 8])
        
        style.configure('Action.TButton', 
                       font=('Arial', 10, 'bold'),
                       padding=[15, 8])
        
        # Configure frame styles
        style.configure('Card.TFrame',
                       background=COLORS['white'],
                       borderwidth=1,
                       relief='solid')
        
        style.configure('Header.TFrame',
                       background=COLORS['primary'])
        
        # Configure label styles
        style.configure('Title.TLabel',
                       font=('Arial', 14, 'bold'),
                       foreground=COLORS['dark'])
        
        style.configure('Header.TLabel',
                       font=('Arial', 12, 'bold'),
                       foreground=COLORS['primary'])
        
        style.configure('Success.TLabel',
                       font=('Arial', 10, 'bold'),
                       foreground=COLORS['success'])
        
        style.configure('Error.TLabel',
                       font=('Arial', 10, 'bold'),
                       foreground=COLORS['danger'])
        
        style.configure('Warning.TLabel',
                       font=('Arial', 10, 'bold'),
                       foreground=COLORS['warning'])
        
        style.configure('Info.TLabel',
                       font=('Arial', 10),
                       foreground=COLORS['primary'])
        
        style.configure('Secondary.TLabel',
                       font=('Arial', 9),
                       foreground=COLORS['secondary'])
    
    def create_header(self):
        """Create application header"""
        header_frame = tk.Frame(self.root, bg=COLORS['primary'], height=60)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Header content
        content_frame = tk.Frame(header_frame, bg=COLORS['primary'])
        content_frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=10)
        
        # Title and subtitle
        title_label = tk.Label(content_frame, 
                              text="OpenSearch Export Tool",
                              font=('Arial', 16, 'bold'),
                              bg=COLORS['primary'],
                              fg='white')
        title_label.pack(side=tk.LEFT, anchor=tk.W)
        
        subtitle_label = tk.Label(content_frame,
                                 text="High-Performance Payment Data Manager",
                                 font=('Arial', 10),
                                 bg=COLORS['primary'],
                                 fg='#93c5fd')
        subtitle_label.pack(side=tk.LEFT, anchor=tk.W, padx=(20, 0))
        
        # Status indicator
        self.connection_status = tk.Label(content_frame,
                                         text="[WARN] Not Connected",
                                         font=('Arial', 10, 'bold'),
                                         bg=COLORS['primary'],
                                         fg=COLORS['warning'])
        self.connection_status.pack(side=tk.RIGHT, anchor=tk.E)
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Create main header
        self.create_header()
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root, style='Modern.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Create tabs
        self.create_connection_tab()
        self.create_export_tab()
        self.create_schedule_tab()
        self.create_logs_tab()
        
        # Status bar
        self.create_status_bar()
    
    def create_connection_tab(self):
        """Create connection configuration tab with side-by-side layout"""
        connection_frame = ttk.Frame(self.notebook)
        self.notebook.add(connection_frame, text="  Connection & Explorer  ")
        
        # Main horizontal split pane
        main_horizontal_paned = ttk.PanedWindow(connection_frame, orient=tk.HORIZONTAL)
        main_horizontal_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # LEFT SIDE: Connection + Indices
        left_container = ttk.Frame(main_horizontal_paned)
        main_horizontal_paned.add(left_container, weight=1)
        
        # OpenSearch Configuration
        conn_group = ttk.LabelFrame(left_container, text="  OpenSearch Connection  ", padding=8)
        conn_group.pack(fill=tk.X, padx=5, pady=5)
        
        # Host
        ttk.Label(conn_group, text="Host:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.host_var = tk.StringVar(value="localhost")  # Default placeholder
        host_entry = ttk.Entry(conn_group, textvariable=self.host_var, width=30)
        host_entry.grid(row=0, column=1, sticky=tk.W, pady=2)
        
        # Port
        ttk.Label(conn_group, text="Port:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.port_var = tk.StringVar(value="9200")  # Default OpenSearch port
        port_entry = ttk.Entry(conn_group, textvariable=self.port_var, width=30)
        port_entry.grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # Username
        ttk.Label(conn_group, text="Username:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.username_var = tk.StringVar()
        ttk.Entry(conn_group, textvariable=self.username_var, width=30).grid(row=2, column=1, sticky=tk.W, pady=2)
        
        # Password
        ttk.Label(conn_group, text="Password:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.password_var = tk.StringVar()
        ttk.Entry(conn_group, textvariable=self.password_var, show="*", width=30).grid(row=3, column=1, sticky=tk.W, pady=2)
        
        # SSL options
        self.use_ssl_var = tk.BooleanVar()
        ttk.Checkbutton(conn_group, text="Use SSL", variable=self.use_ssl_var).grid(row=4, column=0, sticky=tk.W, pady=2)
        
        self.verify_certs_var = tk.BooleanVar()
        ttk.Checkbutton(conn_group, text="Verify Certificates", variable=self.verify_certs_var).grid(row=4, column=1, sticky=tk.W, pady=2)
        
        # Test connection button
        test_btn = ttk.Button(conn_group, text="Test Connection", 
                             command=self.test_connection, style='Primary.TButton')
        test_btn.grid(row=5, column=0, columnspan=2, pady=15)
        
        # Connection status
        self.connection_status_label = ttk.Label(conn_group, text="[WARN] Not connected", 
                                                style='Warning.TLabel')
        self.connection_status_label.grid(row=6, column=0, columnspan=2, pady=5)
        
        # Indices section (on left side)
        indices_group = ttk.LabelFrame(left_container, text="  Indices  ", padding=5)
        indices_group.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # RIGHT SIDE: Fields Management
        right_container = ttk.Frame(main_horizontal_paned)
        main_horizontal_paned.add(right_container, weight=2)
        
        # Right side vertical paned for fields structure and selected fields
        right_vertical_paned = ttk.PanedWindow(right_container, orient=tk.VERTICAL)
        right_vertical_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Index controls
        index_controls = ttk.Frame(indices_group)
        index_controls.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(index_controls, text="Refresh Indices", 
                  command=self.refresh_indices, style='Primary.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(index_controls, text="Show All", 
                  command=self.show_all_indices, style='Action.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(index_controls, text="Clear Indices", 
                  command=self.clear_indices, style='Warning.TButton').pack(side=tk.LEFT, padx=2)
        
        # Search box for indices
        search_frame = ttk.Frame(indices_group)
        search_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        self.index_search_var = tk.StringVar()
        self.index_search_var.trace('w', self.filter_indices)
        ttk.Entry(search_frame, textvariable=self.index_search_var, width=25).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Index listbox with details
        index_listbox_frame = ttk.Frame(indices_group)
        index_listbox_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create Treeview for indices with columns
        self.index_tree = ttk.Treeview(index_listbox_frame, columns=('docs', 'size'), show='tree headings', height=10)
        self.index_tree.heading('#0', text='Index Name')
        self.index_tree.heading('docs', text='Documents')
        self.index_tree.heading('size', text='Size')
        self.index_tree.column('#0', width=200)
        self.index_tree.column('docs', width=100)
        self.index_tree.column('size', width=80)
        
        # Scrollbars for index tree
        index_tree_scroll_v = ttk.Scrollbar(index_listbox_frame, orient=tk.VERTICAL, command=self.index_tree.yview)
        index_tree_scroll_h = ttk.Scrollbar(index_listbox_frame, orient=tk.HORIZONTAL, command=self.index_tree.xview)
        self.index_tree.configure(yscrollcommand=index_tree_scroll_v.set, xscrollcommand=index_tree_scroll_h.set)
        
        self.index_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        index_tree_scroll_v.pack(side=tk.RIGHT, fill=tk.Y)
        index_tree_scroll_h.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Bind index selection
        self.index_tree.bind('<<TreeviewSelect>>', self.on_index_select)
        
        # Fields & Structure section (on right side)
        field_frame = ttk.LabelFrame(right_vertical_paned, text="  Fields & Structure  ", padding=6)
        right_vertical_paned.add(field_frame, weight=3)
        
        # Field controls
        field_controls = ttk.Frame(field_frame)
        field_controls.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(field_controls, text="Select All Fields", 
                  command=self.select_all_fields, style='Primary.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(field_controls, text="Clear Selection", 
                  command=self.clear_field_selection, style='Action.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(field_controls, text="Common Fields", 
                  command=self.select_common_fields, style='Action.TButton').pack(side=tk.LEFT, padx=2)
        
        # Search box for fields
        field_search_frame = ttk.Frame(field_frame)
        field_search_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(field_search_frame, text="Search Fields:").pack(side=tk.LEFT)
        self.field_search_var = tk.StringVar()
        self.field_search_var.trace('w', self.filter_fields)
        ttk.Entry(field_search_frame, textvariable=self.field_search_var, width=25).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Field tree with details
        field_tree_frame = ttk.Frame(field_frame)
        field_tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create Treeview for fields with columns
        self.field_tree = ttk.Treeview(field_tree_frame, columns=('type', 'sample'), show='tree headings', height=8)
        self.field_tree.heading('#0', text='Field Name')
        self.field_tree.heading('type', text='Type')
        self.field_tree.heading('sample', text='Sample Values')
        self.field_tree.column('#0', width=250)
        self.field_tree.column('type', width=120)
        self.field_tree.column('sample', width=300)
        
        # Scrollbars for field tree
        field_tree_scroll_v = ttk.Scrollbar(field_tree_frame, orient=tk.VERTICAL, command=self.field_tree.yview)
        field_tree_scroll_h = ttk.Scrollbar(field_tree_frame, orient=tk.HORIZONTAL, command=self.field_tree.xview)
        self.field_tree.configure(yscrollcommand=field_tree_scroll_v.set, xscrollcommand=field_tree_scroll_h.set)
        
        # Pack field tree and scrollbars
        self.field_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        field_tree_scroll_v.pack(side=tk.RIGHT, fill=tk.Y)
        field_tree_scroll_h.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Bind field tree events
        self.field_tree.bind('<Button-1>', self.on_field_click)
        self.field_tree.bind('<Double-1>', self.on_field_double_click)
        
        # Selected Fields & Sample Data section
        preview_frame = ttk.LabelFrame(right_vertical_paned, text="  Selected Fields & Sample Data  ", padding=6)
        right_vertical_paned.add(preview_frame, weight=2)
        
        # Selected fields display
        selected_fields_frame = ttk.Frame(preview_frame)
        selected_fields_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(selected_fields_frame, text="Selected Fields:", font=('Arial', 9, 'bold')).pack(anchor=tk.W)
        self.selected_fields_text = tk.Text(selected_fields_frame, height=4, width=50, font=('Arial', 9))
        self.selected_fields_text.pack(fill=tk.X, pady=2)
        
        # Preview controls
        preview_controls = ttk.Frame(preview_frame)
        preview_controls.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(preview_controls, text="Refresh Preview", 
                  command=self.refresh_preview, style='Action.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(preview_controls, text="Use for Export", 
                  command=self.use_selected_for_export, style='Success.TButton').pack(side=tk.RIGHT, padx=2)
        
        # Sample data preview
        ttk.Label(preview_frame, text="Sample Data Preview:", font=('Arial', 9, 'bold')).pack(anchor=tk.W, pady=(5, 0))
        self.preview_text = scrolledtext.ScrolledText(preview_frame, height=5, width=50, font=('Arial', 9))
        self.preview_text.pack(fill=tk.BOTH, expand=True, pady=2)
        
        # Initialize data structures
        self.current_index = None
        self.index_data = {}
        self.field_data = {}
        self.selected_fields = set()
        self.field_checkboxes = {}  # Track checkbox states
        
    
    def create_export_tab(self):
        """Create export configuration tab with split layout"""
        export_frame = ttk.Frame(self.notebook)
        self.notebook.add(export_frame, text="  Export  ")
        
        # Create main container with two columns
        main_container = ttk.Frame(export_frame)
        main_container.pack(fill=tk.BOTH, expand=True, padx=8, pady=5)
        
        # Left column - Configuration
        left_frame = ttk.Frame(main_container)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Right column - Filters and Actions
        right_frame = ttk.Frame(main_container)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Export Configuration (Left Column)
        export_group = ttk.LabelFrame(left_frame, text="  Export Settings  ", padding=8)
        export_group.pack(fill=tk.X, pady=(0, 10))
        
        # Output directory
        ttk.Label(export_group, text="Output Directory:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.output_dir_var = tk.StringVar(value="./exports")  # Default export directory
        output_entry = ttk.Entry(export_group, textvariable=self.output_dir_var, width=40)
        output_entry.grid(row=0, column=1, sticky=tk.W, pady=2)
        ttk.Button(export_group, text="Browse", 
                  command=self.browse_output_dir, style='Action.TButton').grid(row=0, column=2, padx=10, pady=2)
        
        # Output format
        ttk.Label(export_group, text="Output Format:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.format_var = tk.StringVar()
        format_combo = ttk.Combobox(export_group, textvariable=self.format_var, 
                                   values=["parquet", "json", "csv"], state="readonly")
        format_combo.grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # Batch size
        ttk.Label(export_group, text="Batch Size:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.batch_size_var = tk.StringVar(value="1000")  # Default batch size
        batch_entry = ttk.Entry(export_group, textvariable=self.batch_size_var, width=20)
        batch_entry.grid(row=2, column=1, sticky=tk.W, pady=2)
        
        # Max workers
        ttk.Label(export_group, text="Max Workers:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.max_workers_var = tk.StringVar(value="4")  # Default worker count
        workers_entry = ttk.Entry(export_group, textvariable=self.max_workers_var, width=20)
        workers_entry.grid(row=3, column=1, sticky=tk.W, pady=2)
        
        # Options
        self.compress_var = tk.BooleanVar()
        ttk.Checkbutton(export_group, text="Enable Compression", variable=self.compress_var).grid(row=4, column=0, sticky=tk.W, pady=2)
        
        self.partition_by_date_var = tk.BooleanVar()
        ttk.Checkbutton(export_group, text="Partition by Date", variable=self.partition_by_date_var).grid(row=4, column=1, sticky=tk.W, pady=2)
        
        # Data Filters (Right Column)
        filter_group = ttk.LabelFrame(right_frame, text="  Data Filters  ", padding=8)
        filter_group.pack(fill=tk.X, pady=(0, 10))
        
        # Date range
        ttk.Label(filter_group, text="Start Date (YYYY-MM-DD):").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.start_date_var = tk.StringVar()
        ttk.Entry(filter_group, textvariable=self.start_date_var, width=20).grid(row=0, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(filter_group, text="End Date (YYYY-MM-DD):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.end_date_var = tk.StringVar()
        ttk.Entry(filter_group, textvariable=self.end_date_var, width=20).grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # Quick date buttons
        date_buttons_frame = ttk.Frame(filter_group)
        date_buttons_frame.grid(row=0, column=2, rowspan=2, padx=10, pady=2)
        
        ttk.Button(date_buttons_frame, text="7 Days", 
                  command=lambda: self.set_date_range(7), style='Warning.TButton').pack(pady=2)
        ttk.Button(date_buttons_frame, text="30 Days", 
                  command=lambda: self.set_date_range(30), style='Warning.TButton').pack(pady=2)
        ttk.Button(date_buttons_frame, text="Clear", 
                  command=self.clear_date_range, style='Warning.TButton').pack(pady=2)
        
        # Date field for filtering (moved from Export Settings)
        date_field_label_frame = ttk.Frame(filter_group)
        date_field_label_frame.grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=(10, 2))
        
        ttk.Label(date_field_label_frame, text="Date Field for filtering:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        ttk.Label(date_field_label_frame, text="💡 Choose which field to use for date range filtering", 
                 font=('Arial', 8), foreground='blue').pack(anchor=tk.W)
        
        date_field_input_frame = ttk.Frame(filter_group)
        date_field_input_frame.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        self.date_field_var = tk.StringVar()
        date_field_entry = ttk.Entry(date_field_input_frame, textvariable=self.date_field_var, width=30, font=('Arial', 10))
        date_field_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        # Add placeholder text for date field
        date_field_entry.insert(0, "e.g. @timestamp, d_create, created_at")
        date_field_entry.config(foreground='gray')
        
        def on_date_field_focus_in(event):
            if date_field_entry.get() == "e.g. @timestamp, d_create, created_at":
                date_field_entry.delete(0, tk.END)
                date_field_entry.config(foreground='black')
        
        def on_date_field_focus_out(event):
            if not date_field_entry.get():
                date_field_entry.insert(0, "e.g. @timestamp, d_create, created_at")
                date_field_entry.config(foreground='gray')
        
        date_field_entry.bind('<FocusIn>', on_date_field_focus_in)
        date_field_entry.bind('<FocusOut>', on_date_field_focus_out)
        
        ttk.Button(date_field_input_frame, text="Auto-Detect", 
                  command=self.auto_detect_date_fields, style='Action.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(date_field_input_frame, text="Common Fields", 
                  command=self.show_common_date_fields, style='Action.TButton').pack(side=tk.LEFT, padx=2)
        
        # Selected index display (from Data Explorer)
        index_display_frame = ttk.Frame(filter_group)
        index_display_frame.grid(row=4, column=0, columnspan=3, sticky=tk.W, pady=(10, 2))
        
        ttk.Label(index_display_frame, text="Selected Index:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        self.selected_index_label = ttk.Label(index_display_frame, text="None (select from Data Explorer)", 
                                            font=('Arial', 10), foreground='gray')
        self.selected_index_label.pack(anchor=tk.W)
        
        # Fields selection
        ttk.Label(filter_group, text="Fields (comma-separated, empty for all):").grid(row=5, column=0, sticky=tk.W, pady=2)
        self.fields_var = tk.StringVar()
        ttk.Entry(filter_group, textvariable=self.fields_var, width=50).grid(row=5, column=1, columnspan=2, sticky=tk.W, pady=2)
        
        # Max records
        ttk.Label(filter_group, text="Max Records (limit):").grid(row=6, column=0, sticky=tk.W, pady=2)
        self.max_records_var = tk.StringVar()
        ttk.Entry(filter_group, textvariable=self.max_records_var, width=20).grid(row=6, column=1, sticky=tk.W, pady=2)
        
        # Quick limit buttons
        limit_buttons_frame = ttk.Frame(filter_group)
        limit_buttons_frame.grid(row=6, column=2, padx=10, pady=2)
        
        ttk.Button(limit_buttons_frame, text="1K", 
                  command=lambda: self.max_records_var.set("1000"), style='Warning.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(limit_buttons_frame, text="10K", 
                  command=lambda: self.max_records_var.set("10000"), style='Warning.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(limit_buttons_frame, text="Clear", 
                  command=lambda: self.max_records_var.set(""), style='Warning.TButton').pack(side=tk.LEFT, padx=2)
        
        # Field filters with clear format explanation
        filter_info_frame = ttk.Frame(filter_group)
        filter_info_frame.grid(row=7, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        ttk.Label(filter_info_frame, text="Field Filters:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        ttk.Label(filter_info_frame, text="✅ Format: field:value,field2:value2", font=('Arial', 8), foreground='blue').pack(anchor=tk.W)
        ttk.Label(filter_info_frame, text="⚠️  Must include ':' and value!", font=('Arial', 8), foreground='red').pack(anchor=tk.W)
        
        self.field_filters_var = tk.StringVar()
        field_filters_entry = ttk.Entry(filter_group, textvariable=self.field_filters_var, width=65, font=('Arial', 10))
        field_filters_entry.grid(row=8, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        # Example field filters for payment data
        example_frame = ttk.Frame(filter_group)
        example_frame.grid(row=9, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        ttk.Label(example_frame, text="Working Examples:", font=('Arial', 8, 'bold')).pack(anchor=tk.W)
        
        examples_btn_frame = ttk.Frame(example_frame)
        examples_btn_frame.pack(anchor=tk.W, pady=2)
        
        ttk.Button(examples_btn_frame, text="Amount=12300", 
                  command=lambda: self.field_filters_var.set("enrich_txn.n_amount:12300")).pack(side=tk.LEFT, padx=2)
        ttk.Button(examples_btn_frame, text="Purchase Type", 
                  command=lambda: self.field_filters_var.set("enrich_txn.s_base_txn_type:purchase")).pack(side=tk.LEFT, padx=2)
        ttk.Button(examples_btn_frame, text="Success State", 
                  command=lambda: self.field_filters_var.set("enrich_txn.s_state:Successful")).pack(side=tk.LEFT, padx=2)
        ttk.Button(examples_btn_frame, text="Clear", 
                  command=lambda: self.field_filters_var.set("")).pack(side=tk.LEFT, padx=2)

        # Custom query with examples
        custom_query_label_frame = ttk.Frame(filter_group)
        custom_query_label_frame.grid(row=10, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        ttk.Label(custom_query_label_frame, text="Custom Query (JSON):", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        ttk.Label(custom_query_label_frame, text="💡 Advanced OpenSearch Query DSL - overrides all other filters", font=('Arial', 8), foreground='blue').pack(anchor=tk.W)
        
        self.custom_query_text = scrolledtext.ScrolledText(filter_group, height=4, width=60)
        self.custom_query_text.grid(row=11, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        # Add example button for custom query
        custom_query_btn_frame = ttk.Frame(filter_group)
        custom_query_btn_frame.grid(row=12, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        ttk.Button(custom_query_btn_frame, text="Example", 
                  command=self.insert_custom_query_example).pack(side=tk.LEFT, padx=2)
        ttk.Button(custom_query_btn_frame, text="Clear", 
                  command=lambda: self.custom_query_text.delete("1.0", tk.END)).pack(side=tk.LEFT, padx=2)
        
        # Export Actions (Right Column - Bottom)
        export_control_group = ttk.LabelFrame(right_frame, text="  Export Actions  ", padding=8)
        export_control_group.pack(fill=tk.X, pady=(10, 0))
        
        # Export buttons
        buttons_frame = ttk.Frame(export_control_group)
        buttons_frame.pack(fill=tk.X, pady=5)
        
        self.export_button = ttk.Button(buttons_frame, text="Start Export", 
                                       command=self.start_export, style='Success.TButton')
        self.export_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_button = ttk.Button(buttons_frame, text="Stop Export", 
                                     command=self.stop_export, state=tk.DISABLED, style='Danger.TButton')
        self.stop_button.pack(side=tk.LEFT)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(export_control_group, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(10, 5))
        
        # Progress label
        self.progress_label = ttk.Label(export_control_group, text="Ready to export")
        self.progress_label.pack(pady=2)
    
    # create_data_explorer_tab removed - merged into connection tab
    
    # Duplicate data explorer tab removed - content merged into connection tab
        
    def create_schedule_tab(self):
        """Create scheduling tab"""
        schedule_frame = ttk.Frame(self.notebook)
        self.notebook.add(schedule_frame, text="  Schedule  ")
        
        schedule_group = ttk.LabelFrame(schedule_frame, text="  Export Scheduling  ", padding=8)
        schedule_group.pack(fill=tk.X, padx=8, pady=5)
        
        self.schedule_enabled_var = tk.BooleanVar()
        ttk.Checkbutton(schedule_group, text="Enable Scheduled Export", 
                       variable=self.schedule_enabled_var).pack(anchor=tk.W, pady=5)
        
        ttk.Label(schedule_group, text="Interval (hours):").pack(anchor=tk.W)
        self.interval_var = tk.StringVar()
        ttk.Entry(schedule_group, textvariable=self.interval_var, width=20).pack(anchor=tk.W, pady=2)
        
        self.incremental_var = tk.BooleanVar()
        ttk.Checkbutton(schedule_group, text="Incremental Export (only new data)", 
                       variable=self.incremental_var).pack(anchor=tk.W, pady=5)
        
        ttk.Label(schedule_group, text="Last Run:").pack(anchor=tk.W)
        self.last_run_label = ttk.Label(schedule_group, text="Never")
        self.last_run_label.pack(anchor=tk.W, pady=2)
    
    def create_logs_tab(self):
        """Create logs and results tab"""
        logs_frame = ttk.Frame(self.notebook)
        self.notebook.add(logs_frame, text="  Logs & Results  ")
        
        # Export results
        results_group = ttk.LabelFrame(logs_frame, text="  Export Results  ", padding=8)
        results_group.pack(fill=tk.X, padx=8, pady=5)
        
        self.results_text = scrolledtext.ScrolledText(results_group, height=10)
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Buttons
        buttons_frame = ttk.Frame(results_group)
        buttons_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(buttons_frame, text="Open Directory", 
                  command=self.open_export_directory, style='Action.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Clear Results", 
                  command=self.clear_results, style='Warning.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Summary", 
                  command=self.show_export_summary, style='Action.TButton').pack(side=tk.LEFT, padx=5)
    
    def create_status_bar(self):
        """Create status bar at bottom"""
        status_frame = tk.Frame(self.root, bg=COLORS['light'], height=30)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        status_frame.pack_propagate(False)
        
        self.status_bar = tk.Label(status_frame, text="[INFO] Ready to export payment data", 
                                  bg=COLORS['light'], fg=COLORS['secondary'], 
                                  font=('Arial', 9), anchor=tk.W)
        self.status_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=5)
    
    def load_config_to_gui(self):
        """Load configuration values to GUI"""
        config = self.config_manager.config
        
        # Connection settings
        self.host_var.set(config.opensearch.host)
        self.port_var.set(str(config.opensearch.port))
        self.username_var.set(config.opensearch.username)
        self.password_var.set(config.opensearch.password)
        self.use_ssl_var.set(config.opensearch.use_ssl)
        self.verify_certs_var.set(config.opensearch.verify_certs)
        
        # Export settings
        self.output_dir_var.set(config.export.output_directory)
        self.format_var.set(config.export.output_format)
        self.batch_size_var.set(str(config.export.batch_size))
        self.max_workers_var.set(str(config.export.max_workers))
        self.compress_var.set(config.export.compress)
        self.partition_by_date_var.set(config.export.partition_by_date)
        self.date_field_var.set(config.export.date_field)
        
        # Filter settings  
        # Note: indices selection now handled by Data Explorer
        # self.indices_var.set(config.filter.indices)
        if config.filter.start_date:
            self.start_date_var.set(config.filter.start_date)
        if config.filter.end_date:
            self.end_date_var.set(config.filter.end_date)
        if config.filter.fields:
            self.fields_var.set(config.filter.fields)
        if config.filter.max_records:
            self.max_records_var.set(str(config.filter.max_records))
        if config.filter.field_filters:
            self.field_filters_var.set(config.filter.field_filters)
        if config.filter.custom_query:
            self.custom_query_text.insert(tk.END, config.filter.custom_query)
        
        # Schedule settings
        self.schedule_enabled_var.set(config.schedule.enabled)
        self.interval_var.set(str(config.schedule.interval_hours))
        self.incremental_var.set(config.schedule.incremental)
        if config.schedule.last_run:
            self.last_run_label.config(text=config.schedule.last_run)
    
    def save_config_from_gui(self):
        """Save GUI values to configuration"""
        try:
            # Connection settings
            self.config_manager.update_opensearch_config(
                host=self.host_var.get(),
                port=int(self.port_var.get() or 9200),
                username=self.username_var.get(),
                password=self.password_var.get(),
                use_ssl=self.use_ssl_var.get(),
                verify_certs=self.verify_certs_var.get()
            )
            
            # Export settings
            self.config_manager.update_export_config(
                output_directory=self.output_dir_var.get(),
                output_format=self.format_var.get(),
                batch_size=int(self.batch_size_var.get() or 10000),
                max_workers=int(self.max_workers_var.get() or 4),
                compress=self.compress_var.get(),
                partition_by_date=self.partition_by_date_var.get(),
                date_field=self.date_field_var.get()
            )
            
            # Filter settings
            custom_query = self.custom_query_text.get("1.0", tk.END).strip()
            max_records = None
            if self.max_records_var.get().strip():
                try:
                    max_records = int(self.max_records_var.get())
                except ValueError:
                    pass
            
            # Get selected fields
            selected_fields = self.fields_var.get()
            
            # Get date field (handle placeholder text)
            date_field = self.date_field_var.get()
            if date_field == "e.g. @timestamp, d_create, created_at":
                date_field = None  # Ignore placeholder text
            
            self.config_manager.update_filter_config(
                indices=self.current_index or "*",  # Use current index from Data Explorer or default to all
                start_date=self.start_date_var.get() or None,
                end_date=self.end_date_var.get() or None,
                fields=selected_fields or None,
                max_records=max_records,
                field_filters=self.field_filters_var.get() or None,
                custom_query=custom_query or None,
                date_field=date_field
            )
            
            # Schedule settings
            self.config_manager.update_schedule_config(
                enabled=self.schedule_enabled_var.get(),
                interval_hours=int(self.interval_var.get() or 24),
                incremental=self.incremental_var.get()
            )
            
            return True
        except Exception as e:
            messagebox.showerror("Configuration Error", f"Failed to save configuration: {e}")
            return False
    
    def test_connection(self):
        """Test OpenSearch connection"""
        if not self.save_config_from_gui():
            return
        
        self.connection_status.config(text="[INFO] Testing connection...", fg=COLORS['primary'])
        self.root.update()
        
        def test_in_thread():
            connector = OpenSearchConnector(self.config_manager.config)
            success, message = connector.test_connection()
            
            # Update UI in main thread
            self.root.after(0, lambda: self.update_connection_status(success, message))
        
        threading.Thread(target=test_in_thread, daemon=True).start()
    
    def update_connection_status(self, success: bool, message: str):
        """Update connection status in UI"""
        # Update connection tracking flags
        self.is_connected = success
        self.connection_verified = success
        
        if success:
            # Update header status
            self.connection_status.config(text="[OK] Connected", fg=COLORS['success'])
            # Update connection tab status
            if hasattr(self, 'connection_status_label'):
                self.connection_status_label.config(text=f"[OK] {message}", style='Success.TLabel')
        else:
            # Update header status
            self.connection_status.config(text="[ERROR] Not Connected", fg=COLORS['danger'])
            # Update connection tab status
            if hasattr(self, 'connection_status_label'):
                self.connection_status_label.config(text=f"[ERROR] {message}", style='Error.TLabel')
            
            # Clear indices list when connection fails
            self.indices_listbox.delete(0, tk.END)
    
    def browse_indices(self):
        """Browse available indices"""
        # Check if connection has been verified first
        if not self.connection_verified:
            messagebox.showwarning(
                "Connection Required", 
                "Please test your connection first by clicking 'Test Connection' in the Connection tab.\n\n" +
                "Indices information will be retrieved from the actual OpenSearch database after a successful connection."
            )
            return
            
        if not self.save_config_from_gui():
            return
        
        # Show loading status
        self.indices_listbox.delete(0, tk.END)
        self.indices_listbox.insert(0, "Loading indices from OpenSearch...")
        
        def get_indices():
            try:
                connector = OpenSearchConnector(self.config_manager.config)
                if connector.connect():
                    indices = connector.get_indices()
                    if indices:
                        self.root.after(0, lambda: self.update_export_indices_list(indices))
                    else:
                        self.root.after(0, lambda: self.show_no_indices_found())
                else:
                    self.root.after(0, lambda: self.show_connection_failed())
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to get indices: {e}"))
        
        threading.Thread(target=get_indices, daemon=True).start()
    
    def update_export_indices_list(self, indices: list):
        """Update indices listbox in export tab"""
        self.indices_listbox.delete(0, tk.END)
        for index in indices:
            self.indices_listbox.insert(tk.END, index)
        
        # Note: Index selection now handled by Data Explorer
        # Bind double-click to select index
        # def on_double_click(event):
        #     selection = self.indices_listbox.curselection()
        #     if selection:
        #         selected_indices = [self.indices_listbox.get(i) for i in selection]
        #         current = self.indices_var.get()
        #         if current and current != "*":
        #             new_indices = current + "," + ",".join(selected_indices)
        #         else:
        #             new_indices = ",".join(selected_indices)
        #         self.indices_var.set(new_indices)
        # 
        # self.indices_listbox.bind("<Double-Button-1>", on_double_click)
    
    def show_no_indices_found(self):
        """Show message when no indices are found"""
        self.indices_listbox.delete(0, tk.END)
        self.indices_listbox.insert(0, "No indices found in OpenSearch")
        self.indices_listbox.insert(1, "Check your OpenSearch installation and permissions")
    
    def show_connection_failed(self):
        """Show message when connection fails during browse"""
        self.indices_listbox.delete(0, tk.END)
        self.indices_listbox.insert(0, "Failed to connect to OpenSearch")
        self.indices_listbox.insert(1, "Please check your connection settings")
        # Reset connection status
        self.is_connected = False
        self.connection_verified = False
        self.connection_status.config(text="[ERROR] Connection Lost", fg=COLORS['danger'])
    
    # Note: This method is no longer needed with Data Explorer
    # def clear_indices_text(self):
    #     """Clear the indices text box"""
    #     self.indices_var.set("")
    
    def browse_output_dir(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory(initialdir=self.output_dir_var.get())
        if directory:
            self.output_dir_var.set(directory)
    
    def set_date_range(self, days: int):
        """Set date range for last N days"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        self.start_date_var.set(start_date.strftime("%Y-%m-%d"))
        self.end_date_var.set(end_date.strftime("%Y-%m-%d"))
    
    def clear_date_range(self):
        """Clear date range"""
        self.start_date_var.set("")
        self.end_date_var.set("")
    
    def validate_field_filters(self) -> bool:
        """Validate field filters format before export"""
        field_filters = self.field_filters_var.get().strip()
        
        # Empty is OK
        if not field_filters:
            return True
        
        # Check format
        errors = []
        try:
            for filter_pair in field_filters.split(','):
                filter_pair = filter_pair.strip()
                if not filter_pair:
                    continue
                    
                if ':' not in filter_pair:
                    errors.append(f"Missing ':' in '{filter_pair}'")
                else:
                    field, value = filter_pair.split(':', 1)
                    if not field.strip():
                        errors.append(f"Empty field name in '{filter_pair}'")
                    if not value.strip():
                        errors.append(f"Empty value in '{filter_pair}'")
        except Exception as e:
            errors.append(f"Invalid format: {e}")
        
        if errors:
            messagebox.showerror(
                "Field Filters Format Error",
                "Field filters must use format: field:value,field2:value2\\n\\n" +
                "Errors found:\\n" + "\\n".join(f"• {error}" for error in errors) +
                "\\n\\nWorking Examples:\\n" +
                "• enrich_txn.n_amount:12300\\n" +
                "• enrich_txn.s_base_txn_type:purchase\\n" +
                "• enrich_txn.s_state:Successful"
            )
            return False
        
        return True
    
    def auto_detect_date_fields(self):
        """Auto-detect date fields from OpenSearch data"""
        if not self.connection_verified:
            messagebox.showwarning(
                "Connection Required",
                "Please test your connection first to auto-detect date fields."
            )
            return
            
        if not self.current_index:
            messagebox.showwarning(
                "Index Required",
                "Please select an index from the Data Explorer first."
            )
            return
        
        def detect_fields():
            try:
                from opensearch_tool.opensearch_connector import OpenSearchConnector
                connector = OpenSearchConnector(self.config_manager.config)
                if connector.connect():
                    # Get index mapping to find all fields with their types
                    mapping = connector.get_index_mapping(self.current_index)
                    all_fields = connector.get_all_fields(self.current_index)
                    
                    # Get sample documents from the selected index
                    sample_docs = connector.client.search(
                        index=self.current_index,
                        body={"query": {"match_all": {}}, "size": 10}
                    )["hits"]["hits"]
                    
                    # Extract source documents
                    source_docs = [doc["_source"] for doc in sample_docs]
                    
                    # Analyze for date fields using both mapping and sample data
                    date_fields = self.analyze_date_fields_comprehensive(all_fields, source_docs, mapping)
                    
                    if date_fields:
                        self.root.after(0, lambda: self.show_detected_date_fields(date_fields))
                    else:
                        self.root.after(0, lambda: messagebox.showinfo(
                            "No Date Fields Found",
                            f"No obvious date fields detected in index '{self.current_index}'.\\n\\n" +
                            "You can manually specify a date field name."
                        ))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Error", "Failed to connect to OpenSearch"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to detect date fields: {e}"))
        
        threading.Thread(target=detect_fields, daemon=True).start()
    
    def analyze_date_fields_comprehensive(self, all_fields: dict, documents: list, mapping: dict) -> list:
        """Analyze fields using mapping info, field list, and sample documents"""
        potential_fields = set()
        
        # 1. Check mapping for date types
        def check_mapping_recursive(mapping_obj, prefix=""):
            if isinstance(mapping_obj, dict):
                if 'properties' in mapping_obj:
                    for field_name, field_info in mapping_obj['properties'].items():
                        full_field = f"{prefix}.{field_name}" if prefix else field_name
                        
                        # Check if field type is date
                        if isinstance(field_info, dict) and field_info.get('type') == 'date':
                            potential_fields.add(full_field)
                        
                        # Recurse into nested properties
                        if 'properties' in field_info:
                            check_mapping_recursive(field_info, full_field)
        
        if mapping:
            check_mapping_recursive(mapping)
        
        # 2. Check field names from all_fields
        common_date_names = [
            'timestamp', '@timestamp', 'date', 'created_at', 'updated_at',
            'd_create', 'd_update', 'created', 'modified', 'time',
            'datetime', 'event_time', 'log_time', 'last_modified',
            'creation_date', 'modification_date', 'event_timestamp'
        ]
        
        for field_path, field_info in all_fields.items():
            # Check if field name suggests it's a date
            field_name = field_path.split('.')[-1].lower()
            if any(name in field_name for name in ['date', 'time', 'timestamp', 'created', 'updated']):
                potential_fields.add(field_path)
            
            # Check if field name is in common date names
            if field_name in [name.lower() for name in common_date_names]:
                potential_fields.add(field_path)
        
        # 3. Analyze sample data for date-like values
        date_patterns = [
            r'\\d{4}-\\d{2}-\\d{2}',  # YYYY-MM-DD
            r'\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}',  # ISO datetime
            r'\\d{4}/\\d{2}/\\d{2}',  # YYYY/MM/DD
            r'\\d{13}',  # Timestamp in milliseconds
            r'\\d{10}',  # Timestamp in seconds
        ]
        
        def check_field_recursive(obj, prefix=""):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    full_key = f"{prefix}.{key}" if prefix else key
                    
                    # Check if value looks like a date
                    if isinstance(value, str):
                        import re
                        for pattern in date_patterns:
                            if re.search(pattern, value):
                                potential_fields.add(full_key)
                                break
                    elif isinstance(value, (int, float)) and len(str(int(value))) in [10, 13]:
                        # Potential timestamp
                        potential_fields.add(full_key)
                    
                    # Recurse into nested objects
                    if isinstance(value, dict):
                        check_field_recursive(value, full_key)
                    elif isinstance(value, list) and value and isinstance(value[0], dict):
                        check_field_recursive(value[0], full_key)
        
        # Analyze sample documents
        for doc in documents[:5]:  # Limit to first 5 docs for performance
            check_field_recursive(doc)
        
        # Return sorted unique fields
        return sorted(list(potential_fields))
    
    def analyze_date_fields(self, documents: list) -> list:
        """Analyze documents to find potential date fields"""
        if not documents:
            return []
        
        date_patterns = [
            r'\\d{4}-\\d{2}-\\d{2}',  # YYYY-MM-DD
            r'\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}',  # ISO datetime
            r'\\d{4}/\\d{2}/\\d{2}',  # YYYY/MM/DD
        ]
        
        potential_fields = set()
        common_date_names = [
            'timestamp', '@timestamp', 'date', 'created_at', 'updated_at',
            'd_create', 'd_update', 'created', 'modified', 'time',
            'datetime', 'event_time', 'log_time'
        ]
        
        def check_field_recursive(obj, prefix=""):
            """Recursively check fields in nested objects"""
            if isinstance(obj, dict):
                for key, value in obj.items():
                    full_key = f"{prefix}.{key}" if prefix else key
                    
                    # Check if field name suggests it's a date
                    if any(name in key.lower() for name in ['date', 'time', 'timestamp', 'created', 'updated']):
                        potential_fields.add(full_key)
                    
                    # Check if field name is in common date names
                    if key.lower() in [name.lower() for name in common_date_names]:
                        potential_fields.add(full_key)
                    
                    # Check if value looks like a date
                    if isinstance(value, str):
                        import re
                        for pattern in date_patterns:
                            if re.search(pattern, value):
                                potential_fields.add(full_key)
                                break
                    
                    # Recurse into nested objects
                    elif isinstance(value, dict):
                        check_field_recursive(value, full_key)
                    elif isinstance(value, list) and value and isinstance(value[0], dict):
                        check_field_recursive(value[0], full_key)
        
        # Analyze each document
        for doc in documents[:3]:  # Analyze first 3 docs
            check_field_recursive(doc)
        
        return sorted(list(potential_fields))
    
    def show_detected_date_fields(self, date_fields: list):
        """Show detected date fields to user"""
        if not date_fields:
            return
        
        # Create popup window
        popup = tk.Toplevel(self.root)
        popup.title("Detected Date Fields")
        popup.geometry("500x400")
        popup.transient(self.root)
        popup.grab_set()
        
        # Center the popup
        popup.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        ttk.Label(popup, text="Select a date field for filtering:", font=('Arial', 12, 'bold')).pack(pady=10)
        
        # Listbox with detected fields
        listbox_frame = ttk.Frame(popup)
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(listbox_frame, yscrollcommand=scrollbar.set, font=('Arial', 10))
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        for field in date_fields:
            listbox.insert(tk.END, field)
        
        # Select first item by default
        if date_fields:
            listbox.selection_set(0)
        
        # Buttons
        button_frame = ttk.Frame(popup)
        button_frame.pack(pady=10)
        
        def select_field():
            selection = listbox.curselection()
            if selection:
                selected_field = date_fields[selection[0]]
                self.date_field_var.set(selected_field)
                popup.destroy()
        
        ttk.Button(button_frame, text="Select", command=select_field, style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=popup.destroy).pack(side=tk.LEFT, padx=5)
        
        # Double-click to select
        listbox.bind('<Double-Button-1>', lambda e: select_field())
    
    def show_common_date_fields(self):
        """Show common date field names"""
        common_fields = [
            "timestamp",
            "@timestamp", 
            "d_create",
            "d_update",
            "created_at",
            "updated_at",
            "date",
            "datetime",
            "created",
            "modified",
            "event_time",
            "log_time",
            "enrich_txn.d_create",
            "enrich_txn.d_update",
            "msp_invoice.d_create"
        ]
        
        # Create popup window
        popup = tk.Toplevel(self.root)
        popup.title("Common Date Fields")
        popup.geometry("400x500")
        popup.transient(self.root)
        popup.grab_set()
        
        # Center the popup
        popup.geometry("+%d+%d" % (self.root.winfo_rootx() + 100, self.root.winfo_rooty() + 50))
        
        ttk.Label(popup, text="Common Date Field Names:", font=('Arial', 12, 'bold')).pack(pady=10)
        ttk.Label(popup, text="Click to select and use:", font=('Arial', 9)).pack(pady=5)
        
        # Listbox with common fields
        listbox_frame = ttk.Frame(popup)
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(listbox_frame, yscrollcommand=scrollbar.set, font=('Arial', 10))
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        for field in common_fields:
            listbox.insert(tk.END, field)
        
        # Buttons
        button_frame = ttk.Frame(popup)
        button_frame.pack(pady=10)
        
        def select_field():
            selection = listbox.curselection()
            if selection:
                selected_field = common_fields[selection[0]]
                self.date_field_var.set(selected_field)
                popup.destroy()
        
        ttk.Button(button_frame, text="Select", command=select_field, style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=popup.destroy).pack(side=tk.LEFT, padx=5)
        
        # Double-click to select
        listbox.bind('<Double-Button-1>', lambda e: select_field())
    
    # Data Explorer Methods
    def refresh_indices(self):
        """Refresh the indices list"""
        if not self.connection_verified:
            messagebox.showwarning(
                "Connection Required",
                "Please test your connection first in the Connection tab."
            )
            return
        
        def get_indices():
            try:
                from opensearch_tool.opensearch_connector import OpenSearchConnector
                connector = OpenSearchConnector(self.config_manager.config)
                if connector.connect():
                    # Get indices with stats
                    indices = connector.get_indices()
                    index_stats = {}
                    
                    for index in indices:
                        try:
                            stats = connector.client.cat.indices(index=index, format='json')[0]
                            index_stats[index] = {
                                'docs': stats.get('docs.count', '0'),
                                'size': stats.get('store.size', '0')
                            }
                        except:
                            index_stats[index] = {'docs': '0', 'size': '0'}
                    
                    self.root.after(0, lambda: self.update_indices_list(indices, index_stats))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Error", "Failed to connect to OpenSearch"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to refresh indices: {e}"))
        
        threading.Thread(target=get_indices, daemon=True).start()
    
    def update_indices_list(self, indices: list, stats: dict):
        """Update the indices tree view"""
        # Clear existing items
        for item in self.index_tree.get_children():
            self.index_tree.delete(item)
        
        self.index_data = {}
        
        # Add indices to tree
        for index in indices:
            index_stats = stats.get(index, {'docs': '0', 'size': '0'})
            docs = index_stats['docs']
            size = index_stats['size']
            
            # Format numbers for display
            try:
                docs_formatted = f"{int(docs):,}" if docs != '0' else '0'
            except:
                docs_formatted = docs
                
            item_id = self.index_tree.insert('', tk.END, text=index, values=(docs_formatted, size))
            self.index_data[item_id] = index
    
    def show_all_indices(self):
        """Show all indices (including system indices)"""
        self.refresh_indices()
    
    def clear_indices(self):
        """Clear all indices and reset the Data Explorer"""
        # Confirm action
        if messagebox.askyesno(
            "Clear Indices", 
            "This will clear all loaded indices and field data.\n\nAre you sure you want to continue?",
            icon='warning'
        ):
            # Clear index tree
            for item in self.index_tree.get_children():
                self.index_tree.delete(item)
            
            # Clear field tree  
            for item in self.field_tree.get_children():
                self.field_tree.delete(item)
            
            # Reset data structures
            self.index_data.clear()
            self.field_data.clear()
            self.selected_fields.clear()
            self.field_checkboxes.clear()
            self.current_index = None
            
            # Reset selected index display in Export tab
            self.selected_index_label.config(text="None (select from Data Explorer)", foreground='gray')
            
            # Clear search boxes
            self.index_search_var.set("")
            self.field_search_var.set("")
            
            # Clear preview texts
            self.selected_fields_text.delete(1.0, tk.END)
            self.preview_text.delete(1.0, tk.END)
            
            # Show message
            self.index_tree.insert('', tk.END, text='Click "Refresh Indices" to load indices', values=('', ''))
            self.field_tree.insert('', tk.END, text='Select an index to view fields', values=('', ''))
            
            messagebox.showinfo("Cleared", "All indices and field data have been cleared.")
    
    def filter_indices(self, *args):
        """Filter indices based on search term"""
        search_term = self.index_search_var.get().lower()
        
        # Show/hide items based on search
        for item in self.index_tree.get_children():
            index_name = self.index_tree.item(item, 'text').lower()
            if search_term in index_name:
                self.index_tree.reattach(item, '', tk.END)
            else:
                self.index_tree.detach(item)
    
    def on_index_select(self, event):
        """Handle index selection"""
        selection = self.index_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        index_name = self.index_data.get(item)
        if index_name:
            self.current_index = index_name
            
            # Update selected index display in Export tab
            self.selected_index_label.config(text=f"📋 {index_name}", foreground='black')
            
            self.load_fields_for_index(index_name)
    
    def load_fields_for_index(self, index_name: str):
        """Load fields for selected index"""
        def get_fields():
            try:
                from opensearch_tool.opensearch_connector import OpenSearchConnector
                connector = OpenSearchConnector(self.config_manager.config)
                if connector.connect():
                    fields = connector.get_all_fields(index_name)
                    self.root.after(0, lambda: self.update_fields_tree(fields))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Error", "Failed to connect to OpenSearch"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to load fields: {e}"))
        
        # Show loading
        for item in self.field_tree.get_children():
            self.field_tree.delete(item)
        self.field_tree.insert('', tk.END, text="Loading fields...", values=('', ''))
        
        threading.Thread(target=get_fields, daemon=True).start()
    
    def update_fields_tree(self, fields: dict):
        """Update the fields tree with hierarchical structure"""
        # Clear existing items
        for item in self.field_tree.get_children():
            self.field_tree.delete(item)
        
        self.field_data = fields
        self.field_checkboxes = {}
        
        # Organize fields hierarchically
        field_hierarchy = {}
        
        for field_name, field_info in fields.items():
            parts = field_name.split('.')
            current_level = field_hierarchy
            
            for i, part in enumerate(parts):
                if part not in current_level:
                    current_level[part] = {'children': {}, 'field_info': None}
                
                if i == len(parts) - 1:  # Last part (leaf)
                    current_level[part]['field_info'] = field_info
                    current_level[part]['full_name'] = field_name
                
                current_level = current_level[part]['children']
        
        # Build tree
        def add_to_tree(parent, data, prefix=""):
            for name, info in sorted(data.items()):
                full_name = info.get('full_name', f"{prefix}.{name}" if prefix else name)
                field_info = info.get('field_info')
                
                if field_info:  # Leaf node (actual field)
                    field_type = field_info.get('type', 'unknown')
                    # Get sample values asynchronously
                    item_id = self.field_tree.insert(parent, tk.END, 
                                                   text=f"☐ {name}", 
                                                   values=(field_type, "Loading..."))
                    self.field_checkboxes[item_id] = {'checked': False, 'field_name': full_name}
                    
                    # Load sample values in background
                    self.load_sample_values(item_id, full_name)
                else:  # Parent node
                    item_id = self.field_tree.insert(parent, tk.END, 
                                                   text=f"📁 {name}", 
                                                   values=('object', ''))
                    add_to_tree(item_id, info['children'], full_name)
        
        add_to_tree('', field_hierarchy)
    
    def load_sample_values(self, item_id: str, field_name: str):
        """Load sample values for a field"""
        def get_sample():
            try:
                from opensearch_tool.opensearch_connector import OpenSearchConnector
                connector = OpenSearchConnector(self.config_manager.config)
                if connector.connect():
                    samples = connector.get_field_sample_values(self.current_index, field_name, 3)
                    sample_text = ", ".join(str(s)[:50] for s in samples[:3]) if samples else "No data"
                    self.root.after(0, lambda: self.update_field_sample_safe(item_id, sample_text))
                else:
                    self.root.after(0, lambda: self.update_field_sample_safe(item_id, "Error"))
            except Exception as e:
                self.root.after(0, lambda: self.update_field_sample_safe(item_id, "Error"))
        
        threading.Thread(target=get_sample, daemon=True).start()
    
    def update_field_sample_safe(self, item_id: str, sample_text: str):
        """Safely update field sample value (check if item still exists)"""
        try:
            if self.field_tree.exists(item_id):
                self.field_tree.set(item_id, 'sample', sample_text)
        except tk.TclError:
            # Item was deleted, ignore
            pass
    
    def on_field_click(self, event):
        """Handle field click for checkbox toggle"""
        item = self.field_tree.identify('item', event.x, event.y)
        if item and item in self.field_checkboxes:
            self.toggle_field_checkbox(item)
    
    def on_field_double_click(self, event):
        """Handle field double-click"""
        item = self.field_tree.identify('item', event.x, event.y)
        if item and item in self.field_checkboxes:
            field_name = self.field_checkboxes[item]['field_name']
            # Show detailed field info
            self.show_field_details(field_name)
    
    def toggle_field_checkbox(self, item_id: str):
        """Toggle field checkbox state"""
        if item_id not in self.field_checkboxes:
            return
        
        checkbox_data = self.field_checkboxes[item_id]
        checkbox_data['checked'] = not checkbox_data['checked']
        field_name = checkbox_data['field_name']
        
        # Update display
        current_text = self.field_tree.item(item_id, 'text')
        if checkbox_data['checked']:
            new_text = current_text.replace('☐', '☑')
            self.selected_fields.add(field_name)
        else:
            new_text = current_text.replace('☑', '☐')
            self.selected_fields.discard(field_name)
        
        self.field_tree.item(item_id, text=new_text)
        self.update_selected_fields_display()
    
    def update_selected_fields_display(self):
        """Update the selected fields text display"""
        self.selected_fields_text.delete(1.0, tk.END)
        if self.selected_fields:
            fields_text = ", ".join(sorted(self.selected_fields))
            self.selected_fields_text.insert(1.0, fields_text)
        else:
            self.selected_fields_text.insert(1.0, "No fields selected")
    
    def select_all_fields(self):
        """Select all fields"""
        for item_id, data in self.field_checkboxes.items():
            if not data['checked']:
                self.toggle_field_checkbox(item_id)
    
    def clear_field_selection(self):
        """Clear all field selections"""
        for item_id, data in self.field_checkboxes.items():
            if data['checked']:
                self.toggle_field_checkbox(item_id)
    
    def select_common_fields(self):
        """Select commonly used fields"""
        common_patterns = ['id', 'timestamp', 'date', 'created', 'updated', 'name', 'type', 'status']
        
        for item_id, data in self.field_checkboxes.items():
            field_name = data['field_name'].lower()
            if any(pattern in field_name for pattern in common_patterns):
                if not data['checked']:
                    self.toggle_field_checkbox(item_id)
    
    def filter_fields(self, *args):
        """Filter fields based on search term"""
        search_term = self.field_search_var.get().lower()
        
        def show_item_and_parents(item):
            """Show item and all its parents"""
            self.field_tree.reattach(item, self.field_tree.parent(item), tk.END)
            parent = self.field_tree.parent(item)
            if parent:
                show_item_and_parents(parent)
        
        def filter_recursive(parent=''):
            """Recursively filter items"""
            for item in self.field_tree.get_children(parent):
                item_text = self.field_tree.item(item, 'text').lower()
                children = self.field_tree.get_children(item)
                
                if search_term in item_text:
                    show_item_and_parents(item)
                elif children:
                    filter_recursive(item)
                else:
                    self.field_tree.detach(item)
        
        if search_term:
            # First hide all items
            for item in self.field_tree.get_children():
                self.field_tree.detach(item)
            # Then show matching items
            filter_recursive()
        else:
            # Show all items
            for item in self.field_tree.get_children():
                self.field_tree.reattach(item, '', tk.END)
    
    def show_field_details(self, field_name: str):
        """Show detailed information about a field"""
        field_info = self.field_data.get(field_name, {})
        
        details = f"Field: {field_name}\\n"
        details += f"Type: {field_info.get('type', 'unknown')}\\n"
        
        raw_info = field_info.get('raw_info', {})
        if 'format' in raw_info:
            details += f"Format: {raw_info['format']}\\n"
        if 'index' in raw_info:
            details += f"Indexed: {raw_info['index']}\\n"
        
        messagebox.showinfo("Field Details", details)
    
    def refresh_preview(self):
        """Refresh sample data preview for selected fields"""
        if not self.selected_fields or not self.current_index:
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, "No fields selected or no index selected")
            return
        
        def get_preview():
            try:
                from opensearch_tool.opensearch_connector import OpenSearchConnector
                connector = OpenSearchConnector(self.config_manager.config)
                if connector.connect():
                    # Get sample documents with only selected fields
                    query = {
                        "size": 3,
                        "_source": list(self.selected_fields),
                        "query": {"match_all": {}}
                    }
                    
                    result = connector.client.search(index=self.current_index, body=query)
                    documents = [hit['_source'] for hit in result['hits']['hits']]
                    
                    import json
                    preview_text = json.dumps(documents, indent=2, default=str)
                    self.root.after(0, lambda: self.update_preview_display(preview_text))
                else:
                    self.root.after(0, lambda: self.update_preview_display("Error: Failed to connect"))
            except Exception as e:
                self.root.after(0, lambda: self.update_preview_display(f"Error: {e}"))
        
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(1.0, "Loading preview...")
        
        threading.Thread(target=get_preview, daemon=True).start()
    
    def use_selected_for_export(self):
        """Apply selected fields to export configuration"""
        if not self.selected_fields:
            messagebox.showwarning("No Fields Selected", "Please select some fields first")
            return
        
        # Update export configuration with selected fields
        self.fields_var.set(",".join(sorted(self.selected_fields)))
        
        # Switch to export tab
        self.notebook.select(1)  # Export tab is usually index 1
        
        # Show confirmation
        messagebox.showinfo("Fields Applied", 
                          f"Applied {len(self.selected_fields)} selected fields to export configuration.\n\n" +
                          f"Fields: {', '.join(sorted(list(self.selected_fields)[:5]))}{'...' if len(self.selected_fields) > 5 else ''}")
    
    def update_preview_display(self, text: str):
        """Update preview display"""
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(1.0, text)
    
    def apply_selection_to_export(self):
        """Apply selected fields and index to export configuration"""
        if not self.current_index:
            messagebox.showwarning("No Index Selected", "Please select an index first")
            return
        
        if not self.selected_fields:
            messagebox.showwarning("No Fields Selected", "Please select some fields first")
            return
        
        # Update export configuration
        # Note: indices selection now handled differently
        # self.indices_var.set(self.current_index) 
        self.fields_var.set(",".join(sorted(self.selected_fields)))
        
        # Switch to export tab
        self.notebook.select(1)  # Export tab is usually index 1
        
        messagebox.showinfo("Configuration Applied", 
                          f"Applied configuration:\\n" +
                          f"Index: {self.current_index}\\n" +
                          f"Fields: {len(self.selected_fields)} selected\\n\\n" +
                          f"Switched to Export tab to configure additional settings.")
    
    def start_export(self):
        """Start export process"""
        # Check connection status first
        if not self.connection_verified:
            messagebox.showwarning(
                "Connection Required", 
                "Please test your connection first by clicking 'Test Connection' in the Connection tab.\\n\\n" +
                "Export will connect to the actual OpenSearch database you specify."
            )
            return
        
        # Validate field filters format before proceeding
        if not self.validate_field_filters():
            return
            
        if not self.save_config_from_gui():
            return
        
        # Validate configuration
        valid, errors = self.config_manager.validate_config()
        if not valid:
            messagebox.showerror("Configuration Error", "\n".join(errors))
            return
        
        self.is_exporting = True
        self.export_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.progress_var.set(0)
        self.progress_label.config(text="Starting export...")
        
        # Start export in separate thread
        self.export_thread = threading.Thread(target=self.run_export, daemon=True)
        self.export_thread.start()
    
    def stop_export(self):
        """Stop export process"""
        self.is_exporting = False
        self.export_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.progress_label.config(text="Export stopped by user")
    
    def run_export(self):
        """Run export in background thread"""
        try:
            self.processor = DataProcessor(self.config_manager.config)
            
            # Create event loop for async operations
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            def progress_callback(processed, total, message):
                if not self.is_exporting:
                    return
                
                progress = (processed / total) * 100 if total > 0 else 0
                self.root.after(0, lambda: self.update_progress(progress, message, processed, total))
            
            def status_callback(message):
                self.root.after(0, lambda: self.update_status(message))
            
            # Run export
            result = loop.run_until_complete(
                self.processor.export_data(
                    progress_callback=progress_callback,
                    status_callback=status_callback
                )
            )
            
            # Update UI with results
            self.root.after(0, lambda: self.export_completed(result))
            
        except Exception as e:
            self.root.after(0, lambda: self.export_error(str(e)))
        finally:
            loop.close()
    
    def update_progress(self, progress: float, message: str, processed: int, total: int):
        """Update progress bar and label"""
        self.progress_var.set(progress)
        self.progress_label.config(text=f"[EXPORT] {message} ({processed:,}/{total:,} docs - {progress:.1f}%)")
        self.status_bar.config(text=f"[PROCESSING] {message}")
    
    def update_status(self, message: str):
        """Update status message"""
        self.status_bar.config(text=f"[INFO] {message}")
    
    def insert_custom_query_example(self):
        """Insert example custom query"""
        example_query = """{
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
}"""
        self.custom_query_text.delete("1.0", tk.END)
        self.custom_query_text.insert("1.0", example_query)
    
    def show_quick_guide(self):
        """Show quick user guide in a popup"""
        try:
            with open("QUICK_USER_GUIDE.md", "r", encoding="utf-8") as f:
                content = f.read()
            self.show_documentation_window("Quick User Guide", content)
        except FileNotFoundError:
            messagebox.showwarning("File Not Found", 
                                 "QUICK_USER_GUIDE.md not found in current directory.")
    
    def show_full_documentation(self):
        """Show full documentation in a popup"""
        try:
            with open("FEATURE_DOCUMENTATION.md", "r", encoding="utf-8") as f:
                content = f.read()
            self.show_documentation_window("Full Feature Documentation", content)
        except FileNotFoundError:
            messagebox.showwarning("File Not Found", 
                                 "FEATURE_DOCUMENTATION.md not found in current directory.")
    
    def show_documentation_window(self, title: str, content: str):
        """Show documentation in a scrollable window"""
        # Create documentation window
        doc_window = tk.Toplevel(self.root)
        doc_window.title(title)
        doc_window.geometry("1000x700")
        
        # Center on main window
        doc_window.update_idletasks()
        main_x = self.root.winfo_x()
        main_y = self.root.winfo_y()
        main_width = self.root.winfo_width()
        main_height = self.root.winfo_height()
        
        x = main_x + (main_width // 2) - 500
        y = main_y + (main_height // 2) - 350
        doc_window.geometry(f"+{x}+{y}")
        
        # Make resizable
        doc_window.resizable(True, True)
        
        # Main frame
        main_frame = ttk.Frame(doc_window, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(main_frame, text=title, font=('Arial', 14, 'bold')).pack(anchor=tk.W, pady=(0, 10))
        
        # Text area with scrollbar
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create text widget with scrollbar
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=('Consolas', 10), 
                             bg='white', fg='black', relief='sunken', bd=1)
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        # Pack scrollbar and text
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Insert content
        text_widget.insert("1.0", content)
        text_widget.config(state=tk.DISABLED)  # Make read-only
        
        # Close button
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Close", 
                  command=doc_window.destroy).pack(side=tk.RIGHT)
        
        # Focus and bring to front
        doc_window.transient(self.root)
        doc_window.focus_set()
    
    def show_export_result_dialog(self, title: str, message: str, result_type: str) -> bool:
        """Show simple export result dialog with OK and Show Log buttons (messagebox style)
        
        Args:
            title: Dialog title
            message: Dialog message
            result_type: 'success', 'warning', or 'error'
            
        Returns:
            True if user clicked Show Log, False if clicked OK
        """
        # Create simple dialog window (messagebox style)
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x150")
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus_set()
        
        # Result variable
        show_log = tk.BooleanVar(value=False)
        
        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Message label (simple like messagebox)
        message_label = ttk.Label(main_frame, text=message, 
                                 font=('Arial', 11), wraplength=350,
                                 justify='left')
        message_label.pack(pady=(0, 20), fill=tk.X)
        
        # Buttons frame (bottom)
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        def on_ok():
            show_log.set(False)
            dialog.destroy()
        
        def on_show_log():
            show_log.set(True)
            dialog.destroy()
        
        # Buttons (like messagebox style - right aligned)
        ok_button = ttk.Button(button_frame, text="OK", command=on_ok, width=10)
        ok_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        log_button = ttk.Button(button_frame, text="Show Log", command=on_show_log, width=10)
        log_button.pack(side=tk.RIGHT)
        
        # Set default button (Enter = OK, Escape = OK)
        dialog.bind('<Return>', lambda e: on_ok())
        dialog.bind('<Escape>', lambda e: on_ok())
        
        # Center dialog on main window (not screen)
        dialog.update_idletasks()
        
        # Get main window position and size
        main_x = self.root.winfo_x()
        main_y = self.root.winfo_y()
        main_width = self.root.winfo_width()
        main_height = self.root.winfo_height()
        
        # Calculate center position relative to main window
        dialog_width = dialog.winfo_width()
        dialog_height = dialog.winfo_height()
        
        x = main_x + (main_width // 2) - (dialog_width // 2)
        y = main_y + (main_height // 2) - (dialog_height // 2)
        
        dialog.geometry(f"+{x}+{y}")
        
        # Wait for dialog to close
        dialog.wait_window()
        
        return show_log.get()
    
    def export_completed(self, result: dict):
        """Handle export completion"""
        self.is_exporting = False
        self.export_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        
        if result['success']:
            self.progress_var.set(100)
            self.progress_label.config(text="[OK] Export completed successfully!")
            self.update_status("Export completed successfully")
            # Custom dialog with Show Log option
            if self.show_export_result_dialog("Export Complete", result['message'], "success"):
                self.display_export_results(result)
        else:
            self.progress_label.config(text="[WARN] Export completed with errors")
            self.update_status("Export completed with errors")
            # Custom dialog with Show Log option
            if self.show_export_result_dialog("Export Warning", result['message'], "warning"):
                self.display_export_results(result)
        
        # Store results without auto-displaying
        self.last_export_result = result
    
    def export_error(self, error_message: str):
        """Handle export error"""
        self.is_exporting = False
        self.export_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.progress_label.config(text="Export failed")
        
        # Custom dialog with Show Log option
        if self.show_export_result_dialog("Export Error", error_message, "error"):
            # Show logs tab if user wants to see details
            self.notebook.select(3)
    
    def display_export_results(self, result: dict):
        """Display export results in logs tab"""
        self.results_text.delete("1.0", tk.END)
        
        # Format results
        output = f"Export Results - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        output += "=" * 50 + "\n\n"
        
        output += f"Status: {'SUCCESS' if result['success'] else 'FAILED'}\n"
        output += f"Message: {result['message']}\n\n"
        
        stats = result.get('stats', {})
        if stats:
            output += "Statistics:\n"
            output += f"  Total Documents: {stats.get('total_documents', 0):,}\n"
            output += f"  Processed Documents: {stats.get('processed_documents', 0):,}\n"
            output += f"  Files Created: {stats.get('files_created', 0)}\n"
            output += f"  Duration: {stats.get('duration', 0):.2f} seconds\n\n"
        
        files = result.get('files', [])
        if files:
            output += "Created Files:\n"
            for file_path in files:
                output += f"  - {file_path}\n"
            output += "\n"
        
        errors = stats.get('errors', [])
        if errors:
            output += "Errors:\n"
            for error in errors:
                output += f"  - {error}\n"
        
        self.results_text.insert("1.0", output)
        
        # Switch to logs tab (only when called explicitly)
        self.notebook.select(3)
    
    def open_export_directory(self):
        """Open export directory in file manager"""
        import subprocess
        import sys
        
        directory = self.config_manager.config.export.output_directory
        
        try:
            if sys.platform == "win32":
                subprocess.run(["explorer", directory])
            elif sys.platform == "darwin":
                subprocess.run(["open", directory])
            else:
                subprocess.run(["xdg-open", directory])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open directory: {e}")
    
    def clear_results(self):
        """Clear results text"""
        self.results_text.delete("1.0", tk.END)
    
    def show_export_summary(self):
        """Show export summary"""
        if not self.processor:
            self.processor = DataProcessor(self.config_manager.config)
        
        try:
            summary = self.processor.get_export_summary()
            
            # Create summary window
            summary_window = tk.Toplevel(self.root)
            summary_window.title("Export Summary")
            summary_window.geometry("600x400")
            
            # Summary text
            summary_text = scrolledtext.ScrolledText(summary_window)
            summary_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=5)
            
            # Format summary
            output = f"Export Directory: {summary['output_directory']}\n"
            output += f"Total Files: {summary['file_count']}\n"
            output += f"Total Size: {summary['total_size'] / (1024*1024):.2f} MB\n\n"
            
            output += "Files:\n"
            for file_info in summary['files']:
                size_mb = file_info['size'] / (1024*1024)
                output += f"  {file_info['name']} ({size_mb:.2f} MB) - {file_info['modified']}\n"
            
            summary_text.insert("1.0", output)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get export summary: {e}")
    
    def run(self):
        """Run the GUI application"""
        self.root.mainloop()


if __name__ == "__main__":
    app = OpenSearchToolGUI()
    app.run()