"""
MySQL Configuration and Connection Management
"""
import mysql.connector
from mysql.connector import Error
import streamlit as st
import os
from typing import Optional

class MySQLConfig:
    """MySQL database configuration and connection management"""
    
    def __init__(self):
        # Database configuration - can be overridden with environment variables
        self.config = {
            'host': os.getenv('MYSQL_HOST', 'localhost'),
            'port': int(os.getenv('MYSQL_PORT', 3306)),
            'database': os.getenv('MYSQL_DATABASE', 'complaint_system'),
            'user': os.getenv('MYSQL_USER', 'root'),
            'password': os.getenv('MYSQL_PASSWORD', 'password'),
            'charset': 'utf8mb4',
            'collation': 'utf8mb4_unicode_ci',
            'autocommit': True,
            'raise_on_warnings': True
        }
    
    def get_connection(self) -> Optional[mysql.connector.MySQLConnection]:
        """
        Get a MySQL database connection
        
        Returns:
            mysql.connector.MySQLConnection or None: Database connection object
        """
        try:
            connection = mysql.connector.connect(**self.config)
            if connection.is_connected():
                return connection
        except Error as e:
            st.error(f"❌ MySQL Connection Error: {e}")
            return None
    
    def test_connection(self) -> bool:
        """
        Test the MySQL database connection
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
                return True
            except Error as e:
                st.error(f"❌ MySQL Test Query Error: {e}")
                return False
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return False
    
    def create_database_if_not_exists(self) -> bool:
        """
        Create the database if it doesn't exist
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Connect without specifying database
            temp_config = self.config.copy()
            temp_config.pop('database', None)
            
            connection = mysql.connector.connect(**temp_config)
            cursor = connection.cursor()
            
            # Create database
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config['database']} "
                         f"CHARACTER SET {self.config['charset']} "
                         f"COLLATE {self.config['collation']}")
            
            st.success(f"✅ Database '{self.config['database']}' ready")
            return True
            
        except Error as e:
            st.error(f"❌ Database Creation Error: {e}")
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_database_info(self) -> dict:
        """
        Get database information and statistics
        
        Returns:
            dict: Database information
        """
        connection = self.get_connection()
        if not connection:
            return {}
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get database version
            cursor.execute("SELECT VERSION() as version")
            version_info = cursor.fetchone()
            
            # Get table count
            cursor.execute(f"SELECT COUNT(*) as table_count FROM information_schema.tables "
                         f"WHERE table_schema = '{self.config['database']}'")
            table_info = cursor.fetchone()
            
            # Get database size
            cursor.execute(f"SELECT ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS size_mb "
                         f"FROM information_schema.tables WHERE table_schema = '{self.config['database']}'")
            size_info = cursor.fetchone()
            
            return {
                'version': version_info['version'] if version_info else 'Unknown',
                'table_count': table_info['table_count'] if table_info else 0,
                'size_mb': size_info['size_mb'] if size_info and size_info['size_mb'] else 0,
                'host': self.config['host'],
                'port': self.config['port'],
                'database': self.config['database'],
                'user': self.config['user']
            }
            
        except Error as e:
            st.error(f"❌ Database Info Error: {e}")
            return {}
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

# Global MySQL configuration instance
mysql_config = MySQLConfig()

def get_mysql_connection():
    """
    Global function to get MySQL connection
    
    Returns:
        mysql.connector.MySQLConnection or None: Database connection
    """
    return mysql_config.get_connection()

def init_mysql_database():
    """
    Initialize MySQL database with all required tables
    
    Returns:
        bool: True if successful, False otherwise
    """
    # First, create database if it doesn't exist
    if not mysql_config.create_database_if_not_exists():
        return False
    
    # Now create tables
    connection = get_mysql_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                full_name VARCHAR(255) NOT NULL,
                role VARCHAR(50) DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_username (username),
                INDEX idx_email (email)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        # Tickets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tickets (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category VARCHAR(100) NOT NULL,
                priority VARCHAR(50) NOT NULL,
                status VARCHAR(50) DEFAULT 'registered',
                ai_confidence DECIMAL(5,2),
                assigned_team VARCHAR(255),
                customer_id INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP NULL,
                escalation_level INT DEFAULT 0,
                satisfaction_rating INT,
                FOREIGN KEY (customer_id) REFERENCES users (id) ON DELETE CASCADE,
                INDEX idx_customer_id (customer_id),
                INDEX idx_status (status),
                INDEX idx_priority (priority),
                INDEX idx_category (category),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        # Chat history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                message TEXT NOT NULL,
                is_bot BOOLEAN NOT NULL,
                intent VARCHAR(100),
                confidence DECIMAL(5,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                INDEX idx_user_id (user_id),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INT AUTO_INCREMENT PRIMARY KEY,
                ticket_id INT,
                user_id INT,
                message TEXT NOT NULL,
                notification_type VARCHAR(100) NOT NULL,
                is_read BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ticket_id) REFERENCES tickets (id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                INDEX idx_ticket_id (ticket_id),
                INDEX idx_user_id (user_id),
                INDEX idx_is_read (is_read)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        connection.commit()
        st.success("✅ MySQL database tables created successfully!")
        return True
        
    except Error as e:
        st.error(f"❌ MySQL Table Creation Error: {e}")
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def show_database_status():
    """Display database connection status and information"""
    st.sidebar.markdown("#### 🗄️ Database Status")
    
    if mysql_config.test_connection():
        st.sidebar.success("🟢 MySQL Connected")
        
        # Show database info
        db_info = mysql_config.get_database_info()
        if db_info:
            with st.sidebar.expander("📊 Database Info"):
                st.write(f"**Version:** {db_info.get('version', 'Unknown')}")
                st.write(f"**Host:** {db_info.get('host', 'Unknown')}")
                st.write(f"**Database:** {db_info.get('database', 'Unknown')}")
                st.write(f"**Tables:** {db_info.get('table_count', 0)}")
                st.write(f"**Size:** {db_info.get('size_mb', 0)} MB")
    else:
        st.sidebar.error("🔴 MySQL Disconnected")
        st.sidebar.warning("Check your MySQL configuration")
