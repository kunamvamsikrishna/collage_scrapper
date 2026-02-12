"""
Excel exporter module
Converts college data to Excel format using pandas
"""
import pandas as pd
import os
from datetime import datetime
from logger import get_logger
import config


class ExcelExporter:
    """Handles exporting college data to Excel files"""
    
    def __init__(self, output_dir=None):
        """
        Initialize the exporter
        
        Args:
            output_dir: Directory to save Excel files (uses config if None)
        """
        self.logger = get_logger()
        self.output_dir = output_dir if output_dir else config.OUTPUT_CONFIG['output_dir']
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
    
    def export_to_excel(self, colleges, stats=None, filename=None):
        """
        Export college data to Excel file
        
        Args:
            colleges: List of college dictionaries
            stats: Optional statistics dictionary for summary sheet
            filename: Optional custom filename
            
        Returns:
            str: Path to created Excel file
        """
        if not colleges:
            self.logger.warning("No college data to export")
            return None
        
        try:
            # Generate filename if not provided
            if not filename:
                filename = self._generate_filename()
            
            filepath = os.path.join(self.output_dir, filename)
            
            self.logger.info(f"Exporting {len(colleges)} colleges to Excel...")
            
            # Create DataFrame
            df = pd.DataFrame(colleges)
            
            # Add timestamp column if configured
            if config.OUTPUT_CONFIG['include_timestamp']:
                df['scraped_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Reorder columns based on DATA_FIELDS configuration
            df = self._reorder_columns(df)
            
            # Create Excel writer
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # Write main data sheet
                df.to_excel(writer, sheet_name='Colleges', index=False)
                
                # Add summary sheet if configured and stats provided
                if config.OUTPUT_CONFIG['include_summary_sheet'] and stats:
                    self._add_summary_sheet(writer, stats, len(colleges))
                
                # Auto-adjust column widths
                self._adjust_column_widths(writer, df, 'Colleges')
            
            self.logger.info(f"Excel file created successfully: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Failed to export to Excel: {str(e)}")
            return None
    
    def _generate_filename(self):
        """
        Generate filename with timestamp
        
        Returns:
            str: Generated filename
        """
        prefix = config.OUTPUT_CONFIG['filename_prefix']
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"{prefix}_{timestamp}.xlsx"
    
    def _reorder_columns(self, df):
        """
        Reorder DataFrame columns based on config
        
        Args:
            df: pandas DataFrame
            
        Returns:
            DataFrame: Reordered DataFrame
        """
        try:
            # Get configured fields that exist in the DataFrame
            ordered_cols = [col for col in config.DATA_FIELDS if col in df.columns]
            
            # Add any additional columns not in config (e.g., scraped_at)
            remaining_cols = [col for col in df.columns if col not in ordered_cols]
            
            # Combine in order
            final_cols = ordered_cols + remaining_cols
            
            return df[final_cols]
            
        except Exception as e:
            self.logger.warning(f"Could not reorder columns: {str(e)}")
            return df
    
    def _add_summary_sheet(self, writer, stats, total_colleges):
        """
        Add a summary statistics sheet
        
        Args:
            writer: ExcelWriter object
            stats: Statistics dictionary
            total_colleges: Total number of colleges in main sheet
        """
        try:
            # Prepare summary data
            summary_data = {
                'Metric': [],
                'Value': []
            }
            
            # Add timestamp
            summary_data['Metric'].append('Scraping Date')
            summary_data['Value'].append(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            
            # Add total colleges
            summary_data['Metric'].append('Total Colleges Exported')
            summary_data['Value'].append(total_colleges)
            
            # Add additional stats
            for key, value in stats.items():
                summary_data['Metric'].append(key)
                summary_data['Value'].append(value)
            
            # Create DataFrame and write to sheet
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            self.logger.debug("Summary sheet added successfully")
            
        except Exception as e:
            self.logger.warning(f"Could not add summary sheet: {str(e)}")
    
    def _adjust_column_widths(self, writer, df, sheet_name):
        """
        Auto-adjust column widths for better readability
        
        Args:
            writer: ExcelWriter object
            df: DataFrame
            sheet_name: Name of the sheet to adjust
        """
        try:
            worksheet = writer.sheets[sheet_name]
            
            for idx, col in enumerate(df.columns):
                # Calculate max length
                max_length = max(
                    df[col].astype(str).map(len).max(),  # Max length in column
                    len(str(col))  # Column name length
                )
                
                # Set column width (add some padding)
                adjusted_width = min(max_length + 2, 50)  # Cap at 50
                worksheet.column_dimensions[chr(65 + idx)].width = adjusted_width
            
            self.logger.debug(f"Column widths adjusted for sheet: {sheet_name}")
            
        except Exception as e:
            self.logger.warning(f"Could not adjust column widths: {str(e)}")
    
    def export_to_csv(self, colleges, filename=None):
        """
        Export college data to CSV file (alternative format)
        
        Args:
            colleges: List of college dictionaries
            filename: Optional custom filename
            
        Returns:
            str: Path to created CSV file
        """
        if not colleges:
            self.logger.warning("No college data to export")
            return None
        
        try:
            # Generate filename if not provided
            if not filename:
                prefix = config.OUTPUT_CONFIG['filename_prefix']
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{prefix}_{timestamp}.csv"
            
            filepath = os.path.join(self.output_dir, filename)
            
            self.logger.info(f"Exporting {len(colleges)} colleges to CSV...")
            
            # Create DataFrame
            df = pd.DataFrame(colleges)
            
            # Add timestamp column if configured
            if config.OUTPUT_CONFIG['include_timestamp']:
                df['scraped_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Reorder columns
            df = self._reorder_columns(df)
            
            # Export to CSV
            df.to_csv(filepath, index=False, encoding='utf-8')
            
            self.logger.info(f"CSV file created successfully: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Failed to export to CSV: {str(e)}")
            return None
    
    def append_to_existing_excel(self, colleges, existing_filepath):
        """
        Append colleges to an existing Excel file
        
        Args:
            colleges: List of college dictionaries to append
            existing_filepath: Path to existing Excel file
            
        Returns:
            bool: True if successful
        """
        try:
            if not os.path.exists(existing_filepath):
                self.logger.error(f"Excel file does not exist: {existing_filepath}")
                return False
            
            self.logger.info(f"Appending {len(colleges)} colleges to existing file...")
            
            # Read existing data
            existing_df = pd.read_excel(existing_filepath, sheet_name='Colleges')
            
            # Create DataFrame from new colleges
            new_df = pd.DataFrame(colleges)
            
            # Combine DataFrames
            combined_df = pd.concat([existing_df, new_df], ignore_index=True)
            
            # Remove duplicates based on college_name
            combined_df = combined_df.drop_duplicates(subset=['college_name'], keep='last')
            
            # Write back to Excel
            with pd.ExcelWriter(existing_filepath, engine='openpyxl', mode='w') as writer:
                combined_df.to_excel(writer, sheet_name='Colleges', index=False)
                self._adjust_column_widths(writer, combined_df, 'Colleges')
            
            self.logger.info(f"Successfully appended data to {existing_filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to append to Excel: {str(e)}")
            return False
    
    def get_data_statistics(self, colleges):
        """
        Generate statistics about the college data
        
        Args:
            colleges: List of college dictionaries
            
        Returns:
            dict: Statistics dictionary
        """
        if not colleges:
            return {}
        
        try:
            df = pd.DataFrame(colleges)
            
            stats = {
                'Total Colleges': len(colleges),
                'Unique Locations': df['location'].nunique() if 'location' in df else 0,
                'Average Rating': round(df['rating'].mean(), 2) if 'rating' in df else 'N/A',
                'Average Fees': round(df['total_fees'].mean(), 2) if 'total_fees' in df else 'N/A',
                'Min Fees': df['total_fees'].min() if 'total_fees' in df else 'N/A',
                'Max Fees': df['total_fees'].max() if 'total_fees' in df else 'N/A',
            }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error generating statistics: {str(e)}")
            return {}
