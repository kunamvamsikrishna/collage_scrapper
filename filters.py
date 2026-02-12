"""
Filter engine for college data
Applies various filters to determine which colleges to include
"""
from logger import get_logger
import config


class FilterEngine:
    """Manages filtering logic for college data"""
    
    def __init__(self, filters=None):
        """
        Initialize filter engine
        
        Args:
            filters: Dictionary of filter criteria (uses config.FILTERS if None)
        """
        self.logger = get_logger()
        self.filters = filters if filters is not None else config.FILTERS
        self._validate_filters()
    
    def _validate_filters(self):
        """Validate filter configuration"""
        try:
            # Check fees range format
            if self.filters.get('fees_range'):
                fees_range = self.filters['fees_range']
                if not isinstance(fees_range, dict):
                    self.logger.warning("fees_range should be a dictionary with 'min' and 'max' keys")
                    self.filters['fees_range'] = None
                elif 'min' in fees_range and 'max' in fees_range:
                    if fees_range['min'] > fees_range['max']:
                        self.logger.warning("fees_range min is greater than max, swapping values")
                        fees_range['min'], fees_range['max'] = fees_range['max'], fees_range['min']
            
            # Check rating format
            if self.filters.get('min_rating'):
                if not isinstance(self.filters['min_rating'], (int, float)):
                    self.logger.warning("min_rating should be a number")
                    self.filters['min_rating'] = None
            
            self.logger.debug("Filter validation completed")
            
        except Exception as e:
            self.logger.error(f"Error validating filters: {str(e)}")
    
    def apply_filters(self, colleges):
        """
        Apply all configured filters to a list of colleges
        
        Args:
            colleges: List of college dictionaries
            
        Returns:
            list: Filtered list of colleges
        """
        if not colleges:
            return []
        
        initial_count = len(colleges)
        self.logger.info(f"Applying filters to {initial_count} colleges...")
        
        filtered_colleges = []
        
        for college in colleges:
            if self._passes_all_filters(college):
                filtered_colleges.append(college)
        
        filtered_count = len(filtered_colleges)
        removed_count = initial_count - filtered_count
        
        self.logger.info(f"Filtering complete: {filtered_count} colleges passed, {removed_count} removed")
        
        return filtered_colleges
    
    def _passes_all_filters(self, college):
        """
        Check if a college passes all filters
        
        Args:
            college: College data dictionary
            
        Returns:
            bool: True if passes all filters
        """
        # If no filters are set, pass all colleges
        if not self.filters or all(v is None or v == [] for v in self.filters.values()):
            return True
        
        try:
            # Location filter
            if not self._check_location_filter(college):
                self.logger.debug(f"College '{college.get('college_name')}' filtered out by location")
                return False
            
            # Course filter
            if not self._check_course_filter(college):
                self.logger.debug(f"College '{college.get('college_name')}' filtered out by course")
                return False
            
            # Fees range filter
            if not self._check_fees_filter(college):
                self.logger.debug(f"College '{college.get('college_name')}' filtered out by fees")
                return False
            
            # Rating filter
            if not self._check_rating_filter(college):
                self.logger.debug(f"College '{college.get('college_name')}' filtered out by rating")
                return False
            
            # University type filter
            if not self._check_university_type_filter(college):
                self.logger.debug(f"College '{college.get('college_name')}' filtered out by university type")
                return False
            
            # Custom filters can be added here
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error checking filters for college: {str(e)}")
            return False
    
    def _check_location_filter(self, college):
        """
        Check if college matches location filter
        
        Args:
            college: College data dictionary
            
        Returns:
            bool: True if passes filter
        """
        locations = self.filters.get('locations')
        
        # No filter set
        if not locations or locations == []:
            return True
        
        # Get college location data
        college_location = college.get('location', '')
        college_city = college.get('city', '')
        college_state = college.get('state', '')
        
        # Check if any location field matches
        for allowed_location in locations:
            allowed_location_lower = allowed_location.lower()
            
            if (college_location and allowed_location_lower in college_location.lower()) or \
               (college_city and allowed_location_lower in college_city.lower()) or \
               (college_state and allowed_location_lower in college_state.lower()):
                return True
        
        return False
    
    def _check_course_filter(self, college):
        """
        Check if college offers required courses
        
        Args:
            college: College data dictionary
            
        Returns:
            bool: True if passes filter
        """
        required_courses = self.filters.get('courses')
        
        # No filter set
        if not required_courses or required_courses == []:
            return True
        
        courses_offered = college.get('courses_offered', '')
        
        # If no course data available, filter out
        if not courses_offered:
            return False
        
        courses_offered_lower = courses_offered.lower()
        
        # Check if any required course is offered
        for course in required_courses:
            if course.lower() in courses_offered_lower:
                return True
        
        return False
    
    def _check_fees_filter(self, college):
        """
        Check if college fees are within range
        
        Args:
            college: College data dictionary
            
        Returns:
            bool: True if passes filter
        """
        fees_range = self.filters.get('fees_range')
        
        # No filter set
        if not fees_range:
            return True
        
        college_fees = college.get('total_fees')
        
        # If no fees data available, let it pass (or change to False if strict)
        if college_fees is None:
            return True
        
        min_fees = fees_range.get('min', 0)
        max_fees = fees_range.get('max', float('inf'))
        
        return min_fees <= college_fees <= max_fees
    
    def _check_rating_filter(self, college):
        """
        Check if college rating meets minimum threshold
        
        Args:
            college: College data dictionary
            
        Returns:
            bool: True if passes filter
        """
        min_rating = self.filters.get('min_rating')
        
        # No filter set
        if min_rating is None:
            return True
        
        college_rating = college.get('rating')
        
        # If no rating data available, let it pass (or change to False if strict)
        if college_rating is None:
            return True
        
        return college_rating >= min_rating
    
    def _check_university_type_filter(self, college):
        """
        Check if college matches university type filter
        
        Args:
            college: College data dictionary
            
        Returns:
            bool: True if passes filter
        """
        allowed_types = self.filters.get('university_type')
        
        # No filter set
        if not allowed_types or allowed_types == []:
            return True
        
        college_type = college.get('university_type', '')
        
        # If no type data available, filter out
        if not college_type:
            return False
        
        college_type_lower = college_type.lower()
        
        # Check if type matches
        for allowed_type in allowed_types:
            if allowed_type.lower() in college_type_lower:
                return True
        
        return False
    
    def get_filter_summary(self):
        """
        Get a summary of active filters
        
        Returns:
            dict: Summary of filters
        """
        summary = {}
        
        for key, value in self.filters.items():
            if value is not None and value != []:
                summary[key] = value
        
        return summary
    
    def update_filters(self, new_filters):
        """
        Update filter configuration
        
        Args:
            new_filters: Dictionary of new filter values
        """
        self.filters.update(new_filters)
        self._validate_filters()
        self.logger.info(f"Filters updated: {self.get_filter_summary()}")
