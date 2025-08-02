import pandas as pd
import os
import re
import difflib
from colorama import Fore, init, Style
import subprocess

init(autoreset=True)

validation_rules = {
    "Name": {"type": "Text", "mandatory": True},
    "Age": {"type": "Number", "mandatory": True, "range": {"min": 18, "max": 100}},
    "Gender": {"type": "SingleSelect", "mandatory": True, "valid_values": ["Male", "Female"]},
    "Village Name": {"type": "Text", "mandatory": True},
    "Panchayath Name": {"type": "Text", "mandatory": True},
    "Unique ID Number": {
        "type": "Text",
        "mandatory": True,
        "special_rule": "dc_to_99"
    },
    "Screening Timestamp": {"type": "Date & Time", "mandatory": True},
    "Heart Rate": {"type": "Number", "mandatory": False, "range": {"min": 40, "max": 200}},
    "SPO2": {"type": "Number", "mandatory": False, "range": {"min": 41, "max": 100}},
    "GRBS": {"type": "Number", "mandatory": False},
    "Screening done for": {"type": "Text","mandatory": True,"special_rule": "normalize_screening"},
    "Findings": {
        "type": "Text",
        "mandatory": False,
        "special_rule": "normalize_findings"
    },
    "Homogenous leukoplakia - Location": {
    "type": "Text",
    "mandatory": False,
    "special_rule": "normalize_homogenous_location"
},
    "Homogenous leukoplakia - Lesion dimension": {  # Change from original nested structure
        "type": "Text",
        "mandatory": False,
        "special_rule": "normalize_homogenous_dimension"
    },
    "Oral punch biopsy indicated": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes and willing", "Yes and unwilling", "No"],
        "special_rule": "normalize_biopsy_indication"
    },
    "Breast Examination Right breast" : {
    "type": "MultiSelect",  # Changed to MultiSelect
    "mandatory": False,
    "valid_values": [
        "Axillary Nodes palpable",
        "Fixed Suspicious Lump",
        "Freely Mobile Lump",
        "Nipple Discharge",
        "Normal",
        "Thickening"
    ],
    "special_rule": "normalize_breast_examination_right"
},
"Breast Examination Left breast" : {
    "type": "MultiSelect",  # Changed to MultiSelect
    "mandatory": False,
    "valid_values": [
        "Axillary Nodes palpable",
        "Fixed Suspicious Lump",
        "Freely Mobile Lump",
        "Nipple Discharge",
        "Normal",
        "Thickening"
    ],
    "special_rule": "normalize_breast_examination_left"
}, "Abnormality location Right breast" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Inner lower quadrant",
        "Inner upper quadrant",
        "Outer lower quadrant",
        "Outer upper quadrant"
    ],
    "special_rule": "normalize_breast_abnormality_location_right"
}, "Abnormality location Left breast" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Inner lower quadrant",
        "Inner upper quadrant",
        "Outer lower quadrant",
        "Outer upper quadrant"
    ],
    "special_rule": "normalize_breast_abnormality_location_left"
}, "Nipple discharge": {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Blood stained",
        "Grumous",
        "Multiple Duct",
        "Serous",
        "Single Duct"
    ],
    "special_rule": "normalize_nipple_discharge"
}, "Information": {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Irregular menstruation",
        "Under menstruation",
        "Post hysterectomy status",
        "Unwilling for cervical examination",
        "WDPV"
    ],
    "special_rule": "normalize_information"
},"Per Speculum ": {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Bloody discharge present",
        "Endocervical polyp present",
        "Erosion present",
        "Growth present",
        "Lesion Present",
        "Nabothian cyst present",
        "Requires further test",
        "SCJ fully visible",
        "SCJ partially visible",
        "Strawberry cervix",
        "White discharge present",
        "VIA done last year"
    ],
    "special_rule": "normalize_per_speculum"
},"Recommendation": {
    "type": "SingleSelect",
    "mandatory": False,
    "valid_values": [
        "No intervention",
        "Recommendation to hospital",
        "Local Procedure-Laser",
        "Local Procedure-Ultrasound",
        "Local Procedure-Mammography",
        "Local Procedure-Colposcopy",
        "Next screening date"
    ],
    "special_rule": "normalize_recommendation"
},"Cervical Punch biopsy indicated": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes and willing", "Yes and unwilling", "No"],
        "special_rule": "normalize_biopsy_indication"
},"Pap smear taken ": {
    "type": "SingleSelect",
    "mandatory": False,
    "valid_values": [
        "Yes",
        "No",
        "Unwilling"
    ],
    "special_rule": "normalize_pap_smear_taken"
},"Next screening date": {
    "type": "Date",
    "mandatory": False,
    "special_rule": "validate_next_screening_date"
},"Homogenous Leukoplakia - Location" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Anterior vestibule lower",
        "Anterior vestibule upper",
        "Floor of the mouth",
        "Hard palate",
        "Lateral border of tongue left",
        "Lateral border of tongue right",
        "Left buccal mucosa",
        "Lower labial mucosa",
        "Lower left GBS",
        "Lower right GBS",
        "Retro molar trigone",
        "Right buccal mucosa",
        "Soft palate",
        "Upper labial mucosa",
        "Upper left GBS",
        "Upper right GBS"
    ],
    "special_rule": "normalize_homogenous_location"
},"Homogenous leukoplakia - Lesion dimension" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Less than 2 cm diameter",
        "2-4 cm diameter",
        "more than 4cm diameter",
        "diffused"
    ],
    "special_rule": "normalize_homogenous_dimension"
},"Non Homogenous leukoplakia - Location" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Anterior vestibule lower",
        "Anterior vestibule upper",
        "Floor of the mouth",
        "Hard palate",
        "Lateral border of tongue left",
        "Lateral border of tongue right",
        "Left buccal mucosa",
        "Lower labial mucosa",
        "Lower left GBS",
        "Lower right GBS",
        "Retro molar trigone",
        "Right buccal mucosa",
        "Soft palate",
        "Upper labial mucosa",
        "Upper left GBS",
        "Upper right GBS"
    ],
    "special_rule": "normalize_homogenous_location"
},"Non Homogenous leukoplakia - Lesion dimension" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Less than 2 cm diameter",
        "2-4 cm diameter",
        "more than 4cm diameter",
        "diffused"
    ],
    "special_rule": "normalize_homogenous_dimension"
},"Non Homogenous leukoplakia - Location" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Anterior vestibule lower",
        "Anterior vestibule upper",
        "Floor of the mouth",
        "Hard palate",
        "Lateral border of tongue left",
        "Lateral border of tongue right",
        "Left buccal mucosa",
        "Lower labial mucosa",
        "Lower left GBS",
        "Lower right GBS",
        "Retro molar trigone",
        "Right buccal mucosa",
        "Soft palate",
        "Upper labial mucosa",
        "Upper left GBS",
        "Upper right GBS"
    ],
    "special_rule": "normalize_homogenous_location"
},"Non Homogenous leukoplakia - Lesion dimension" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Less than 2 cm diameter",
        "2-4 cm diameter",
        "more than 4cm diameter",
        "diffused"
    ],
    "special_rule": "normalize_homogenous_dimension"
},"Erythroleukoplakia - Location" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Anterior vestibule lower",
        "Anterior vestibule upper",
        "Floor of the mouth",
        "Hard palate",
        "Lateral border of tongue left",
        "Lateral border of tongue right",
        "Left buccal mucosa",
        "Lower labial mucosa",
        "Lower left GBS",
        "Lower right GBS",
        "Retro molar trigone",
        "Right buccal mucosa",
        "Soft palate",
        "Upper labial mucosa",
        "Upper left GBS",
        "Upper right GBS"
    ],
    "special_rule": "normalize_homogenous_location"
},"Erythroleukoplakia - Lesion dimension" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Less than 2 cm diameter",
        "2-4 cm diameter",
        "more than 4cm diameter",
        "diffused"
    ],
    "special_rule": "normalize_homogenous_dimension"
},"Erythroplakia - Location" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Anterior vestibule lower",
        "Anterior vestibule upper",
        "Floor of the mouth",
        "Hard palate",
        "Lateral border of tongue left",
        "Lateral border of tongue right",
        "Left buccal mucosa",
        "Lower labial mucosa",
        "Lower left GBS",
        "Lower right GBS",
        "Retro molar trigone",
        "Right buccal mucosa",
        "Soft palate",
        "Upper labial mucosa",
        "Upper left GBS",
        "Upper right GBS"
    ],
    "special_rule": "normalize_homogenous_location"
},"Erythroplakia - Lesion dimension" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Less than 2 cm diameter",
        "2-4 cm diameter",
        "more than 4cm diameter",
        "diffused"
    ],
    "special_rule": "normalize_homogenous_dimension"
},"Suspicious ulcer present - Location" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Anterior vestibule lower",
        "Anterior vestibule upper",
        "Floor of the mouth",
        "Hard palate",
        "Lateral border of tongue left",
        "Lateral border of tongue right",
        "Left buccal mucosa",
        "Lower labial mucosa",
        "Lower left GBS",
        "Lower right GBS",
        "Retro molar trigone",
        "Right buccal mucosa",
        "Soft palate",
        "Upper labial mucosa",
        "Upper left GBS",
        "Upper right GBS"
    ],
    "special_rule": "normalize_homogenous_location"
},"Suspicious ulcer present - Lesion dimension" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Less than 2 cm diameter",
        "2-4 cm diameter",
        "more than 4cm diameter"
    ],
    "special_rule": "normalize_homogenous_dimension"
},"Suspicious growth" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Anterior vestibule lower",
        "Anterior vestibule upper",
        "Floor of the mouth",
        "Hard palate",
        "Lateral border of tongue left",
        "Lateral border of tongue right",
        "Left buccal mucosa",
        "Lower labial mucosa",
        "Lower left GBS",
        "Lower right GBS",
        "Retro molar trigone",
        "Right buccal mucosa",
        "Soft palate",
        "Upper labial mucosa",
        "Upper left GBS",
        "Upper right GBS"
    ],
    "special_rule": "normalize_homogenous_location"
},"Suspicious growth - Lesion dimension" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Less than 2 cm diameter",
        "2-4 cm diameter",
        "more than 4cm diameter"
    ],
    "special_rule": "normalize_homogenous_dimension"
},"Advised bilateral screening mammography": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes", "No", "Other"],
        "special_rule": "normalize_mammo_indication"
},"Advised bilateral screening ultrasound": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes", "No", "Other"],
        "special_rule": "normalize_mammo_indication"
},"FNAC done when indicated": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes", "No", "Other"],
        "special_rule": "normalize_mammo_indication"
},"Nipple discharge smear taken when indicated": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes", "No", "Other"],
        "special_rule": "normalize_mammo_indication"
},"Recommendation": {
    "type": "SingleSelect",
    "mandatory": False,
    "valid_values": [
        "No intervention",
        "Recommendation to hospital",
        "Local Procedure-Laser",
        "Local Procedure-Ultrasound",
        "Local Procedure-Mammography",
        "Local Procedure-Colposcopy",
        "Next screening date"
    ],
    "special_rule": "normalize_recommendation"
},"OSMF": {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Atrophic glossitis",
        "blanching",
        "Burning mouth",
        "Palpable fibrous bands",
        "Restricted mouth opening",
        "Restricted tongue movement",
        "Shrunken uvula"
    ],
    "special_rule": "normalize_osmf"
},"Lichen planus present": {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Atrophic LP",
        "Bullous LP",
        "Erosive LP",
        "Papular LP",
        "Plaque LP",
        "Reticular LP"
    ],
    "special_rule": "normalize_lichen_planus"
},"Lichen planus present - Lesion location" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "reft buccal mucosa",
        "right buccal mucosa",
    ],
    "special_rule": "normalize_lichen_location"
},"Smokers Palate" : {
    "type": "MultiSelect",
    "mandatory": False,
    "valid_values": [
        "Hard palate",
        "Soft palate",
    ],
    "special_rule": "normalize_smoker_location"
},"VIA": {
    "type": "SingleSelect",
    "mandatory": False,
    "valid_values": ["Positive", "Negative"],
    "special_rule": "normalize_via"
},"Hypertension present": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes", "No"],
        # "special_rule": "normalize_biopsy_indication"
    }
,"K/C/O [HTN]": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["on treatment","not treated", "currently not on treatment", "completed treatment"],
        # "special_rule": "normalize_biopsy_indication"
},"Diabetes present": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes", "No"],
        # "special_rule": "normalize_biopsy_indication"
    }
,"K/C/O DM": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["on treatment","not treated", "currently not on treatment", "completed treatment"],
        # "special_rule": "normalize_biopsy_indication"
},"Cancer present": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["Yes", "No"],
        # "special_rule": "normalize_biopsy_indication"
    }
,"K/C/O Cancer": {
        "type": "SingleSelect",
        "mandatory": False,
        "valid_values": ["on treatment","not treated", "currently not on treatment", "completed treatment"],
        # "special_rule": "normalize_biopsy_indication"
},"Oral cavity Photos" : {
        "type": "MultiSelect",
        "mandatory": False,
},"Oral cavity Photos": {
    "type": "MultiSelect",
    "mandatory": False,
    "delimiter": ",",
    "valid_prefix": "https://drive.google.com/"
},
"Breast Photos": {
    "type": "MultiSelect",
    "mandatory": False,
    "delimiter": ",",
    "valid_prefix": "https://drive.google.com/"
},
"Releveant images": {
    "type": "MultiSelect",
    "mandatory": False,
    "delimiter": ",",
    "valid_prefix": "https://drive.google.com/"
}

}

def clean_column_name(name):
    return re.sub(r'\s+', ' ', str(name).strip()).lower()

def map_columns(actual_columns, expected_columns):
    mapping = {}
    actual_clean = {clean_column_name(c): c for c in actual_columns}
    for expected in expected_columns:
        match = difflib.get_close_matches(clean_column_name(expected), actual_clean.keys(), n=1, cutoff=0.6)
        if match:
            mapping[actual_clean[match[0]]] = expected
            print(f"{Fore.GREEN}Mapped '{actual_clean[match[0]]}' to '{expected}'")
        else:
            print(f"{Fore.RED}No match found for '{expected}'")
    return mapping

def normalize_homogenous_location(val):
    """
    Normalizes homogenous leukoplakia location entries with these rules:
    - Enforces only valid location values
    - Converts commas to semicolons for multiple selections
    - Properly capitalizes each location according to standard form
    - Uses fuzzy string matching for flexibility and spelling corrections
    
    Args:
        val: The input value to normalize
        
    Returns:
        Normalized string with semicolon-separated valid locations
    """
    import pandas as pd
    import re
    from fuzzywuzzy import fuzz
    from fuzzywuzzy import process
    from colorama import Fore
    
    if pd.isna(val) or str(val).strip() == "":
        return val
    
    # Define allowed locations with proper capitalization
    allowed_locations = [
        "Anterior vestibule lower",
        "Anterior vestibule upper",
        "Floor of the mouth",
        "Hard palate",
        "Lateral border of tongue left",
        "Lateral border of tongue right",
        "Left buccal mucosa",
        "Lower labial mucosa",
        "Lower left GBS",
        "Lower right GBS",
        "Retro molar trigone",
        "Right buccal mucosa",
        "Soft palate",
        "Upper labial mucosa",
        "Upper left GBS",
        "Upper right GBS"
    ]
    
    # Split by commas or semicolons and process each entry
    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r',|;', val_clean)]
    normalized_entries = []
    
    # Threshold for fuzzy matching (0-100, higher means more strict matching)
    FUZZY_THRESHOLD = 80
    
    for entry in raw_entries:
        if not entry:
            continue
            
        # Try exact match with allowed locations (case insensitive)
        entry_lower = entry.lower()
        exact_match = False
        for allowed in allowed_locations:
            if entry_lower == allowed.lower():
                if allowed not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(allowed)
                exact_match = True
                break
        
        if exact_match:
            continue
        
        # Use fuzzy matching to find the closest match
        best_match, score = process.extractOne(entry, allowed_locations, scorer=fuzz.token_sort_ratio)
        
        if score >= FUZZY_THRESHOLD:
            if best_match not in normalized_entries:  # Avoid duplicates
                normalized_entries.append(best_match)
                # Optionally print info about the match
                # print(f"Fuzzy matched '{entry}' to '{best_match}' with score {score}")
        else:
            # If no good match found, prompt user for correction
            print(f"{Fore.YELLOW}Warning: Unrecognized homogenous leukoplakia location: '{entry}'")
            print(f"Closest match: '{best_match}' with confidence score {score}/100")
            choice = input(f"Enter correct location from list, 'A' to accept suggestion, 'S' to skip, or 'D' to delete: ").strip()
            
            if choice.upper() == 'S':
                normalized_entries.append(entry)  # Keep original
            elif choice.upper() == 'D':
                pass  # Skip this entry (delete)
            elif choice.upper() == 'A':
                if best_match not in normalized_entries:
                    normalized_entries.append(best_match)
            elif choice in allowed_locations:
                normalized_entries.append(choice)
            else:
                print(f"{Fore.RED}Unrecognized input. Keeping original value.")
                normalized_entries.append(entry)
    
    # Join normalized entries with semicolons
    return "; ".join(normalized_entries)

def normalize_lichen_location(val):
    """
    Normalizes homogenous leukoplakia location entries with these rules:
    - Enforces only valid location values
    - Converts commas to semicolons for multiple selections
    - Properly capitalizes each location according to standard form
    - Uses fuzzy string matching for flexibility and spelling corrections
    
    Args:
        val: The input value to normalize
        
    Returns:
        Normalized string with semicolon-separated valid locations
    """
    import pandas as pd
    import re
    from fuzzywuzzy import fuzz
    from fuzzywuzzy import process
    from colorama import Fore
    
    if pd.isna(val) or str(val).strip() == "":
        return val
    
    # Define allowed locations with proper capitalization
    allowed_locations = [
        "left buccal mucosa",
        "right buccal mucosa",
    ]
    
    # Split by commas or semicolons and process each entry
    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r',|;', val_clean)]
    normalized_entries = []
    
    # Threshold for fuzzy matching (0-100, higher means more strict matching)
    FUZZY_THRESHOLD = 80
    
    for entry in raw_entries:
        if not entry:
            continue
            
        # Try exact match with allowed locations (case insensitive)
        entry_lower = entry.lower()
        exact_match = False
        for allowed in allowed_locations:
            if entry_lower == allowed.lower():
                if allowed not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(allowed)
                exact_match = True
                break
        
        if exact_match:
            continue
        
        # Use fuzzy matching to find the closest match
        best_match, score = process.extractOne(entry, allowed_locations, scorer=fuzz.token_sort_ratio)
        
        if score >= FUZZY_THRESHOLD:
            if best_match not in normalized_entries:  # Avoid duplicates
                normalized_entries.append(best_match)
                # Optionally print info about the match
                # print(f"Fuzzy matched '{entry}' to '{best_match}' with score {score}")
        else:
            # If no good match found, prompt user for correction
            print(f"{Fore.YELLOW}Warning: Unrecognized Lichen planus location: '{entry}'")
            print(f"Closest match: '{best_match}' with confidence score {score}/100")
            choice = input(f"Enter correct location from list, 'A' to accept suggestion, 'S' to skip, or 'D' to delete: ").strip()
            
            if choice.upper() == 'S':
                normalized_entries.append(entry)  # Keep original
            elif choice.upper() == 'D':
                pass  # Skip this entry (delete)
            elif choice.upper() == 'A':
                if best_match not in normalized_entries:
                    normalized_entries.append(best_match)
            elif choice in allowed_locations:
                normalized_entries.append(choice)
            else:
                print(f"{Fore.RED}Unrecognized input. Keeping original value.")
                normalized_entries.append(entry)

def normalize_smoker_location(val):
    """
    Normalizes homogenous leukoplakia location entries with these rules:
    - Enforces only valid location values
    - Converts commas to semicolons for multiple selections
    - Properly capitalizes each location according to standard form
    - Uses fuzzy string matching for flexibility and spelling corrections
    
    Args:
        val: The input value to normalize
        
    Returns:
        Normalized string with semicolon-separated valid locations
    """
    import pandas as pd
    import re
    from fuzzywuzzy import fuzz
    from fuzzywuzzy import process
    from colorama import Fore
    
    if pd.isna(val) or str(val).strip() == "":
        return val
    
    # Define allowed locations with proper capitalization
    allowed_locations = [
        "Hard palate",
        "Soft palate",
    ]
    
    # Split by commas or semicolons and process each entry
    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r',|;', val_clean)]
    normalized_entries = []
    
    # Threshold for fuzzy matching (0-100, higher means more strict matching)
    FUZZY_THRESHOLD = 80
    
    for entry in raw_entries:
        if not entry:
            continue
            
        # Try exact match with allowed locations (case insensitive)
        entry_lower = entry.lower()
        exact_match = False
        for allowed in allowed_locations:
            if entry_lower == allowed.lower():
                if allowed not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(allowed)
                exact_match = True
                break
        
        if exact_match:
            continue
        
        # Use fuzzy matching to find the closest match
        best_match, score = process.extractOne(entry, allowed_locations, scorer=fuzz.token_sort_ratio)
        
        if score >= FUZZY_THRESHOLD:
            if best_match not in normalized_entries:  # Avoid duplicates
                normalized_entries.append(best_match)
                # Optionally print info about the match
                # print(f"Fuzzy matched '{entry}' to '{best_match}' with score {score}")
        else:
            # If no good match found, prompt user for correction
            print(f"{Fore.YELLOW}Warning: Unrecognized Smokers: '{entry}'")
            print(f"Closest match: '{best_match}' with confidence score {score}/100")
            choice = input(f"Enter correct location from list, 'A' to accept suggestion, 'S' to skip, or 'D' to delete: ").strip()
            
            if choice.upper() == 'S':
                normalized_entries.append(entry)  # Keep original
            elif choice.upper() == 'D':
                pass  # Skip this entry (delete)
            elif choice.upper() == 'A':
                if best_match not in normalized_entries:
                    normalized_entries.append(best_match)
            elif choice in allowed_locations:
                normalized_entries.append(choice)
            else:
                print(f"{Fore.RED}Unrecognized input. Keeping original value.")
                normalized_entries.append(entry)
    
    # Join normalized entries with semicolons
    return "; ".join(normalized_entries)



def normalize_homogenous_dimension(val):
    """
    Normalizes homogenous leukoplakia lesion dimension entries with these rules:
    - Enforces only valid dimension values
    - Converts commas to semicolons for multiple selections
    - Properly capitalizes each dimension according to standard form
    - Uses regex matching for flexibility and spelling corrections
    - Uses fuzzy matching for close matches
    
    Args:
        val: The input value to normalize
        
    Returns:
        Normalized string with semicolon-separated valid dimensions
    """
    if pd.isna(val) or str(val).strip() == "":
        return val
    
    # Import fuzzy matching if needed
    try:
        from fuzzywuzzy import fuzz
    except ImportError:
        print(f"{Fore.YELLOW}Warning: fuzzywuzzy package not installed. Fuzzy matching will be disabled.")
        # Define a simple ratio function as fallback
        def fuzz_ratio(s1, s2):
            return 0 if s1 != s2 else 100
        class FuzzDummy:
            def ratio(self, s1, s2):
                return fuzz_ratio(s1, s2)
        fuzz = FuzzDummy()
    
    # Define allowed dimensions with proper capitalization
    allowed_dimensions = [
        "Less than 2 cm diameter",
        "2-4 cm diameter",
        "more than 4cm diameter",
        "diffused"
    ]
    
    # Define regex patterns for matching common variations and spelling mistakes
    dimension_patterns = {
        r"less\s*than\s*2\s*cm(?:\s*dia(?:me)?t(?:er|re)?)?": "Less than 2 cm diameter",
        r"<\s*2\s*cm(?:\s*dia(?:me)?t(?:er|re)?)?": "Less than 2 cm diameter",
        r"2\s*-\s*4\s*cm(?:\s*dia(?:me)?t(?:er|re)?)?": "2-4 cm diameter",
        r"more\s*than\s*4\s*cm(?:\s*dia(?:me)?t(?:er|re)?)?": "more than 4cm diameter",
        r">\s*4\s*cm(?:\s*dia(?:me)?t(?:er|re)?)?": "more than 4cm diameter",
        r"diffused?": "diffused"
    }
    
    # Split by commas or semicolons and process each entry
    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r',|;', val_clean)]
    normalized_entries = []
    
    # Attempt to auto-correct before asking for manual input
    for entry in raw_entries:
        if not entry:
            continue
            
        # Try exact match with allowed dimensions (case insensitive)
        entry_lower = entry.lower()
        exact_match = False
        for allowed in allowed_dimensions:
            if entry_lower == allowed.lower():
                if allowed not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(allowed)
                exact_match = True
                break
        
        if exact_match:
            continue
            
        # Try pattern matching for variations and spelling corrections
        pattern_match = False
        for pattern, canonical in dimension_patterns.items():
            if re.search(r'^' + pattern + r'$', entry_lower, re.IGNORECASE):
                if canonical not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(canonical)
                pattern_match = True
                break
                
        if pattern_match:
            continue
            
        # Use fuzzy matching for unmatched entries before prompting
        fuzzy_match = False
        best_match = None
        highest_score = 0
        
        # Check entry against each allowed dimension
        for allowed in allowed_dimensions:
            score = fuzz.ratio(entry_lower, allowed.lower())
            if score > highest_score and score > 75:  # 75% similarity threshold
                highest_score = score
                best_match = allowed
                
        if best_match:
            normalized_entries.append(best_match)
            print(f"{Fore.GREEN}Auto-corrected '{entry}' to '{best_match}' (similarity: {highest_score}%)")
            fuzzy_match = True
            continue
        
        # Only prompt for manual input if no automatic match was found
        if not exact_match and not pattern_match and not fuzzy_match:
            print(f"{Fore.YELLOW}Warning: Unrecognized homogenous leukoplakia dimension: '{entry}'")
            print(f"Available options: {', '.join(allowed_dimensions)}")
            choice = input(f"Enter correct dimension from list, 'S' to skip, or 'D' to delete: ").strip()
            
            # First try to match user input directly with the allowed dimensions
            if choice.upper() == 'S':
                normalized_entries.append(entry)  # Keep original
            elif choice.upper() == 'D':
                pass  # Skip this entry (delete)
            elif choice in allowed_dimensions:
                normalized_entries.append(choice)
            else:
                # If not direct match, try to apply regex patterns to the user input
                input_match = False
                for pattern, canonical in dimension_patterns.items():
                    if re.search(r'^' + pattern + r'$', choice, re.IGNORECASE):
                        normalized_entries.append(canonical)
                        input_match = True
                        print(f"{Fore.GREEN}Mapped to: '{canonical}'")
                        break
                
                if not input_match:
                    # Try fuzzy matching to find closest match for user input
                    best_match = None
                    highest_score = 0
                    for allowed in allowed_dimensions:
                        score = fuzz.ratio(choice.lower(), allowed.lower())
                        if score > highest_score and score > 70:  # 70% similarity threshold
                            highest_score = score
                            best_match = allowed
                    
                    if best_match:
                        print(f"{Fore.GREEN}Fuzzy matched to closest option: '{best_match}'")
                        normalized_entries.append(best_match)
                    else:
                        print(f"{Fore.RED}Unrecognized input. Keeping original value.")
                        normalized_entries.append(entry)
    
    # Join normalized entries with semicolons
    return "; ".join(normalized_entries)



def normalize_biopsy_indication(val):
    """
    Normalizes the "Oral punch biopsy indicated" field with these rules:
    - Maps "yes" (alone) to "Yes and willing"
    - Maps anything with "unwilling" to "Yes and unwilling"
    - Maps "no" to "No"
    - Preserves case sensitivity in output
    - Handles various input formats
    """
    if pd.isna(val) or str(val).strip() == "":
        return val
        
    val_lower = str(val).lower().strip()
    
    # Define our target normalized values
    yes_willing = "Yes and willing"
    yes_unwilling = "Yes and unwilling"
    no_value = "No"
    
    # Case 1: Entries with "unwilling" map to "Yes and unwilling"
    if re.search(r'\bunwilling\b', val_lower):
        return yes_unwilling
        
    # Case 2: Entries that are just "yes" map to "Yes and willing"
    if re.match(r'^yes$', val_lower):
        return yes_willing
        
    # Case 3: Entries with "yes" and "willing" map to "Yes and willing"
    if re.search(r'\byes\b', val_lower) and re.search(r'\bwilling\b', val_lower):
        return yes_willing
        
    # Case 4: Entries with just "willing" map to "Yes and willing"
    if re.match(r'^willing$', val_lower):
        return yes_willing
        
    # Case 5: Entries with "no" map to "No"
    if re.match(r'^no$', val_lower):
        return no_value
        
    # If none of the above patterns match, try to infer the value
    if "yes" in val_lower:
        # Default to "Yes and willing" if it has "yes" but not "unwilling"
        return yes_willing
    elif "no" in val_lower:
        return no_value
    else:
        # If we can't determine, return the original value
        print(f"Warning: Could not normalize biopsy indication '{val}'")
        return val
    
def normalize_mammo_indication(val):
    """
    Normalizes the "Advised mammo indicated" field with these rules:
    - Maps "yes" (alone) to "Yes"
    - Maps anything with "unwilling" to "Yes and unwilling"
    - Maps "no" to "No"
    - Preserves case sensitivity in output
    - Handles various input formats
    """
    if pd.isna(val) or str(val).strip() == "":
        return val
        
    val_lower = str(val).lower().strip()
    
    # Define our target normalized values
    yes_willing = "Yes"
    yes_unwilling = "No"
    no_value = "Other"
    
    # Case 1: Entries with "unwilling" map to "Yes and unwilling"
    if re.search(r'\bno\b', val_lower):
        return yes_unwilling
        
    # Case 2: Entries that are just "yes" map to "Yes and willing"
    if re.match(r'^yes$', val_lower):
        return yes_willing
        
    # Case 3: Entries with "yes" and "willing" map to "Yes and willing"
    if re.search(r'\byes\b', val_lower) and re.search(r'\bwilling\b', val_lower):
        return yes_willing
        
    # Case 4: Entries with just "willing" map to "Yes and willing"
    if re.match(r'^willing$', val_lower):
        return yes_willing
        
    # Case 5: Entries with "no" map to "No"
    if re.match(r'^other$', val_lower):
        return no_value
        
    # If none of the above patterns match, try to infer the value
    if "yes" in val_lower:
        # Default to "Yes and willing" if it has "yes" but not "unwilling"
        return yes_willing
    elif "no" in val_lower:
        return no_value
    else:
        # If we can't determine, return the original value
        print(f"Warning: Could not normalize biopsy indication '{val}'")
        return val
    
def normalize_laser_procedure(val):
    """
    Normalizes the "Laser procedure advised" field with these rules:
    - Accepts only "Excision" and "Ablation" as valid values
    - Deletes any other entries (like "NA", "-", etc.)
    - Returns empty string for invalid entries
    """
    if pd.isna(val) or str(val).strip() == "":
        return val
        
    val_clean = str(val).strip()
    
    # Define our allowed values
    allowed_values = ["Excision", "Ablation"]
    
    # Case-insensitive matching
    for allowed in allowed_values:
        if val_clean.lower() == allowed.lower():
            return allowed
    
    # If not a valid entry, return empty string
    return ""

# Update validation_rules dictionary to add the new field
validation_rules["Laser procedure advised"] = {
    "type": "SingleSelect",
    "mandatory": False,
    "valid_values": ["Excision", "Ablation"],
    "special_rule": "normalize_laser_procedure"
}

def normalize_breast_examination(val, side="Right"):
    """
    Normalizes breast examination entries for right or left breast with these rules:
    - Accepts only valid values from allowed list
    - Converts commas to semicolons for multiple selections
    - Maps special cases like "Thickening/Nodularity" to "Thickening"
    - If "Normal" is present with other findings, removes "Normal"
    - Returns normalized string with semicolon-separated valid values
    
    Args:
        val: The input value to normalize
        side: "Right" or "Left" to specify which breast
        
    Returns:
        Normalized string with semicolon-separated valid values
    """
    if pd.isna(val) or str(val).strip() == "":
        return val
    
    # Define allowed values
    allowed_values = [
        "Axillary Nodes palpable",
        "Fixed Suspicious Lump",
        "Freely Mobile Lump",
        "Nipple Discharge",
        "Normal",
        "Thickening"
    ]
    
    # Define mappings for special cases
    special_mappings = {
        r"thickening\s*/\s*nodularity": "Thickening",
        r"nodularity": "Thickening",  # Map any mention of nodularity to Thickening
    }
    
    # Split by commas and process each entry
    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r',|;', val_clean)]
    normalized_entries = []
    
    for entry in raw_entries:
        if not entry:
            continue
            
        # Check for special mappings first
        mapped = False
        for pattern, replacement in special_mappings.items():
            if re.search(pattern, entry, re.IGNORECASE):
                if replacement not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(replacement)
                mapped = True
                break
        
        if not mapped:
            # Try to match with allowed values
            for allowed in allowed_values:
                if entry.lower() == allowed.lower():
                    if allowed not in normalized_entries:  # Avoid duplicates
                        normalized_entries.append(allowed)
                    mapped = True
                    break
        
        # If no match found, log or handle as needed
        if not mapped and entry.lower() not in [e.lower() for e in normalized_entries]:
            print(f"Warning: Unrecognized breast examination entry: '{entry}'")
    
    # If both "Normal" and other findings are present, remove "Normal"
    if "Normal" in normalized_entries and len(normalized_entries) > 1:
        normalized_entries.remove("Normal")
    
    # Join normalized entries with semicolons
    return "; ".join(normalized_entries)


def normalize_breast_examination(val, side="Left"):
    """
    Normalizes breast examination entries for right or left breast with these rules:
    - Accepts only valid values from allowed list
    - Converts commas to semicolons for multiple selections
    - Maps special cases like "Thickening/Nodularity" to "Thickening"
    - If "Normal" is present with other findings, removes "Normal"
    - Returns normalized string with semicolon-separated valid values
    
    Args:
        val: The input value to normalize
        side: "Right" or "Left" to specify which breast
        
    Returns:
        Normalized string with semicolon-separated valid values
    """
    if pd.isna(val) or str(val).strip() == "":
        return val
    
    # Define allowed values
    allowed_values = [
        "Axillary Nodes palpable",
        "Fixed Suspicious Lump",
        "Freely Mobile Lump",
        "Nipple Discharge",
        "Normal",
        "Thickening"
    ]
    
    # Define mappings for special cases
    special_mappings = {
        r"thickening\s*/\s*nodularity": "Thickening",
        r"nodularity": "Thickening",  # Map any mention of nodularity to Thickening
    }
    
    # Split by commas and process each entry
    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r',|;', val_clean)]
    normalized_entries = []
    
    for entry in raw_entries:
        if not entry:
            continue
            
        # Check for special mappings first
        mapped = False
        for pattern, replacement in special_mappings.items():
            if re.search(pattern, entry, re.IGNORECASE):
                if replacement not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(replacement)
                mapped = True
                break
        
        if not mapped:
            # Try to match with allowed values
            for allowed in allowed_values:
                if entry.lower() == allowed.lower():
                    if allowed not in normalized_entries:  # Avoid duplicates
                        normalized_entries.append(allowed)
                    mapped = True
                    break
        
        # If no match found, log or handle as needed
        if not mapped and entry.lower() not in [e.lower() for e in normalized_entries]:
            print(f"Warning: Unrecognized breast examination entry: '{entry}'")
    
    # If both "Normal" and other findings are present, remove "Normal"
    if "Normal" in normalized_entries and len(normalized_entries) > 1:
        normalized_entries.remove("Normal")
    
    # Join normalized entries with semicolons
    return "; ".join(normalized_entries)



def normalize_breast_abnormality_location(val, side="Right"):
    """
    Normalizes breast abnormality location entries with these rules:
    - Enforces only valid quadrant locations
    - Converts commas to semicolons for multiple selections
    - Properly capitalizes each quadrant location
    - Uses regex matching for flexibility in input formats
    
    Args:
        val: The input value to normalize
        side: "Right" or "Left" to specify which breast (for future expansion)
        
    Returns:
        Normalized string with semicolon-separated valid locations
    """
    if pd.isna(val) or str(val).strip() == "":
        return val
    
    # Define allowed quadrant locations with proper capitalization
    allowed_locations = [
        "Inner lower quadrant",
        "Inner upper quadrant",
        "Outer lower quadrant",
        "Outer upper quadrant"
    ]
    
    # Define regex patterns for matching different formats of quadrant descriptions
    location_patterns = {
        r"(?:inner|medial)\s+(?:lower|inferior)(?:\s+quadrant)?": "Inner lower quadrant",
        r"(?:inner|medial)\s+(?:upper|superior)(?:\s+quadrant)?": "Inner upper quadrant",
        r"(?:outer|lateral)\s+(?:lower|inferior)(?:\s+quadrant)?": "Outer lower quadrant",
        r"(?:outer|lateral)\s+(?:upper|superior)(?:\s+quadrant)?": "Outer upper quadrant"
    }
    
    # Additional simplified patterns for shorthand notations
    shorthand_patterns = {
        r"\bILQ\b": "Inner lower quadrant",
        r"\bIUQ\b": "Inner upper quadrant",
        r"\bOLQ\b": "Outer lower quadrant",
        r"\bOUQ\b": "Outer upper quadrant",
        r"\bLIQ\b": "Inner lower quadrant",  # Alternative ordering
        r"\bUIQ\b": "Inner upper quadrant",  # Alternative ordering
        r"\bLOQ\b": "Outer lower quadrant",  # Alternative ordering
        r"\bUOQ\b": "Outer upper quadrant"   # Alternative ordering
    }
    
    # Combine all pattern dictionaries
    all_patterns = {**location_patterns, **shorthand_patterns}
    
    # Split by commas or semicolons and process each entry
    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r',|;', val_clean)]
    normalized_entries = []
    
    for entry in raw_entries:
        if not entry:
            continue
            
        # First try exact match with allowed locations
        entry_lower = entry.lower()
        exact_match = False
        for allowed in allowed_locations:
            if entry_lower == allowed.lower():
                if allowed not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(allowed)
                exact_match = True
                break
        
        if exact_match:
            continue
            
        # Try pattern matching
        pattern_match = False
        for pattern, canonical in all_patterns.items():
            if re.search(pattern, entry, re.IGNORECASE):
                if canonical not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(canonical)
                pattern_match = True
                break
        
        # If no match found, log warning
        if not pattern_match and not exact_match:
            print(f"Warning: Unrecognized breast abnormality location: '{entry}'")
    
    # Join normalized entries with semicolons
    return "; ".join(normalized_entries)

def normalize_breast_abnormality_location(val, side="Left"):
    """
    Normalizes breast abnormality location entries with these rules:
    - Enforces only valid quadrant locations
    - Converts commas to semicolons for multiple selections
    - Properly capitalizes each quadrant location
    - Uses regex matching for flexibility in input formats
    
    Args:
        val: The input value to normalize
        side: "Right" or "Left" to specify which breast (for future expansion)
        
    Returns:
        Normalized string with semicolon-separated valid locations
    """
    if pd.isna(val) or str(val).strip() == "":
        return val
    
    # Define allowed quadrant locations with proper capitalization
    allowed_locations = [
        "Inner lower quadrant",
        "Inner upper quadrant",
        "Outer lower quadrant",
        "Outer upper quadrant"
    ]
    
    # Define regex patterns for matching different formats of quadrant descriptions
    location_patterns = {
        r"(?:inner|medial)\s+(?:lower|inferior)(?:\s+quadrant)?": "Inner lower quadrant",
        r"(?:inner|medial)\s+(?:upper|superior)(?:\s+quadrant)?": "Inner upper quadrant",
        r"(?:outer|lateral)\s+(?:lower|inferior)(?:\s+quadrant)?": "Outer lower quadrant",
        r"(?:outer|lateral)\s+(?:upper|superior)(?:\s+quadrant)?": "Outer upper quadrant"
    }
    
    # Additional simplified patterns for shorthand notations
    shorthand_patterns = {
        r"\bILQ\b": "Inner lower quadrant",
        r"\bIUQ\b": "Inner upper quadrant",
        r"\bOLQ\b": "Outer lower quadrant",
        r"\bOUQ\b": "Outer upper quadrant",
        r"\bLIQ\b": "Inner lower quadrant",  # Alternative ordering
        r"\bUIQ\b": "Inner upper quadrant",  # Alternative ordering
        r"\bLOQ\b": "Outer lower quadrant",  # Alternative ordering
        r"\bUOQ\b": "Outer upper quadrant"   # Alternative ordering
    }
    
    # Combine all pattern dictionaries
    all_patterns = {**location_patterns, **shorthand_patterns}
    
    # Split by commas or semicolons and process each entry
    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r',|;', val_clean)]
    normalized_entries = []
    
    for entry in raw_entries:
        if not entry:
            continue
            
        # First try exact match with allowed locations
        entry_lower = entry.lower()
        exact_match = False
        for allowed in allowed_locations:
            if entry_lower == allowed.lower():
                if allowed not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(allowed)
                exact_match = True
                break
        
        if exact_match:
            continue
            
        # Try pattern matching
        pattern_match = False
        for pattern, canonical in all_patterns.items():
            if re.search(pattern, entry, re.IGNORECASE):
                if canonical not in normalized_entries:  # Avoid duplicates
                    normalized_entries.append(canonical)
                pattern_match = True
                break
        
        # If no match found, log warning
        if not pattern_match and not exact_match:
            print(f"Warning: Unrecognized breast abnormality location: '{entry}'")
    
    # Join normalized entries with semicolons
    return "; ".join(normalized_entries)



def normalize_nipple_discharge(val):
    if pd.isna(val) or str(val).strip() == "":
        return val

    allowed_values = {
        "blood stained": "Blood stained",
        "grumous": "Grumous",
        "multiple duct": "Multiple Duct",
        "serous": "Serous",
        "single duct": "Single Duct"
    }

    val_clean = val.replace(",", ";")
    items = [item.strip() for item in val_clean.split(";")]
    normalized = []

    for item in items:
        key = item.lower()
        if key in allowed_values:
            normalized.append(allowed_values[key])
        else:
            normalized.append(item)  # Keep unknowns, or you can filter them out
    return "; ".join(normalized)

def normalize_information(val):
    if pd.isna(val) or str(val).strip() == "":
        return val

    canonical_forms = {
        "irregular menstruation": "Irregular menstruation",
        "under menstruation": "Under menstruation",
        "post hysterectomy status": "Post hysterectomy status",
        "unwilling for cervical examination": "Unwilling for cervical examination",
        "unwilling":"Unwilling for cervical examination",
        "wdpv": "WDPV"
    }

    patterns = {
        r"ir+e?g+u?l+a?r\s+mens(?:t(?:ru)?(?:ation)?)?": "Irregular menstruation",
        r"under\s+menst?ru?a?t?i?o?n?": "Under menstruation",
        r"post\s+hysterectomy\s+status": "Post hysterectomy status",
        r"\bunwilling\b": "Unwilling for cervical examination",
        r"unwilling\s+for\s+cervical\s+exam(in)?ation": "Unwilling for cervical examination",
        r"\bwdpv\b": "WDPV",
        r"c/o[:\-]?\s*wdpv": "WDPV",
    }

    val_clean = val.replace(",", ";")
    items = [item.strip() for item in val_clean.split(";")]
    normalized = []

    for item in items:
        item_lower = item.lower()
        matched = False

        for pattern, canonical in patterns.items():
            if re.search(pattern, item_lower):
                if canonical not in normalized:
                    normalized.append(canonical)
                matched = True
                break

        if not matched:
            print(f"Warning: Could not normalize information entry: '{item}'")
            normalized.append(item)  # Keep unrecognized value

    return "; ".join(normalized)

def normalize_per_speculum(val):
    if pd.isna(val) or str(val).strip() == "":
        return val

    canonical_forms = {
        "bloody discharge present": "Bloody discharge present",
        "endocervical polyp present": "Endocervical polyp present",
        "erosion present": "Erosion present",
        "growth present": "Growth present",
        "lesion present": "Lesion Present",
        "nabothian cyst present": "Nabothian cyst present",
        "requires further test": "Requires further test",
        "scj fully visible": "SCJ fully visible",
        "scj partially visible": "SCJ partially visible",
        "strawberry cervix": "Strawberry cervix",
        "white discharge present": "White discharge present",
        "via done last year": "VIA done last year"
    }

    patterns = {
        r"\bbloody\s+discharge\b": "Bloody discharge present",
        r"\bendocervical\s+polyp\b": "Endocervical polyp present",
        r"\berosion\b": "Erosion present",
        r"\bgrowth\b": "Growth present",
        r"\blesion\b": "Lesion Present",
        r"\bnabothian\s+cyst\b": "Nabothian cyst present",
        r"\brequires\s+(?:further\s+)?test": "Requires further test",
        r"scj\s+(fully\s+visible|seen)": "SCJ fully visible",
        r"scj\s+(partially\s+visible|partially\s+seen)": "SCJ partially visible",
        r"\bstrawberry\b": "Strawberry cervix",
        r"\bwhite\s+discharge\b": "White discharge present",
        r"via\s+(done\s+)?last\s+year": "VIA done last year"
    }

    val_clean = val.replace(",", ";")
    items = [item.strip() for item in val_clean.split(";")]
    normalized = []

    for item in items:
        item_lower = item.lower()
        matched = False

        for pattern, canonical in patterns.items():
            if re.search(pattern, item_lower):
                if canonical not in normalized:
                    normalized.append(canonical)
                matched = True
                break

        if not matched:
            print(f"Warning: Could not normalize Per Speculum entry: '{item}'")
            normalized.append(item)  # Optional: you could exclude unknowns

    return "; ".join(normalized)

def normalize_recommendation(val):
    if pd.isna(val) or str(val).strip() == "":
        return val

    allowed_values = {
        "no intervention": "No intervention",
        "recommendation to hospital": "Recommendation to hospital",
        "local procedure-laser": "Local Procedure-Laser",
        "local procedure-ultrasound": "Local Procedure-Ultrasound",
        "local procedure-mammography": "Local Procedure-Mammography",
        "local procedure-colposcopy": "Local Procedure-Colposcopy",
        "next screening date": "Next screening date"
    }

    val_clean = str(val).strip()

    # Split if there are commas or semicolons (indicative of multiple selections)
    if "," in val_clean or ";" in val_clean:
        print(f"{Fore.RED}Multiple values found in Recommendation: '{val_clean}'")
        print(f"{Fore.YELLOW}Only one value is allowed for Recommendation.")
        choice = input("Enter 'D' to delete, 'S' to skip, or manually type a valid single entry: ").strip()

        if choice.upper() == "D":
            return ""
        elif choice.upper() == "S":
            return val_clean
        elif choice in allowed_values.values():
            return choice
        else:
            print(f"{Fore.RED}Invalid manual entry. Keeping original: '{val_clean}'")
            return val_clean

    # Normalize case
    val_lower = val_clean.lower()
    if val_lower in allowed_values:
        return allowed_values[val_lower]

    print(f"{Fore.YELLOW}Unrecognized recommendation entry: '{val}'")
    choice = input("Enter corrected value, 'D' to delete, or 'S' to skip: ").strip()
    if choice.upper() == "D":
        return ""
    elif choice.upper() == "S":
        return val
    elif choice in allowed_values.values():
        return choice
    else:
        return val  # fallback if input is unrecognized


def normalize_pap_smear_taken(val):
    if pd.isna(val) or str(val).strip() == "":
        return val

    allowed_values = {
        "yes": "Yes",
        "unwilling": "Unwilling"
    }

    val_clean = str(val).strip()

    # Automatically delete "Not indicated"
    if val_clean.lower() == "not indicated":
        return ""
    
    if val_clean.lower() == "no":
        return ""

    # Handle multiple values (invalid for SingleSelect)
    if "," in val_clean or ";" in val_clean:
        print(f"{Fore.RED}Multiple values found in 'Pap smear taken ': '{val_clean}'")
        choice = input("Enter 'D' to delete, 'S' to skip, or manually type a valid single entry: ").strip()

        if choice.upper() == "D":
            return ""
        elif choice.upper() == "S":
            return val_clean
        elif choice in allowed_values.values():
            return choice
        else:
            print(f"{Fore.RED}Invalid manual entry. Keeping original: '{val_clean}'")
            return val_clean

    val_lower = val_clean.lower()
    if val_lower in allowed_values:
        return allowed_values[val_lower]

    print(f"{Fore.YELLOW}Unrecognized 'Pap smear taken ' entry: '{val_clean}'")
    choice = input("Enter corrected value, 'D' to delete, or 'S' to skip: ").strip()
    if choice.upper() == "D":
        return ""
    elif choice.upper() == "S":
        return val_clean
    elif choice in allowed_values.values():
        return choice
    else:
        return val_clean

def normalize_next_screening_date(val):
    if pd.isna(val) or str(val).strip() == "":
        return val

    try:
        parsed = pd.to_datetime(val, errors='coerce')
        if pd.isna(parsed):
            print(f"{Fore.RED}Invalid date format in 'Next screening date': '{val}'")
            choice = input("Enter corrected date (YYYY-MM-DD), or 'S' to skip: ").strip()
            if choice.upper() == "S":
                return val
            else:
                try:
                    corrected = pd.to_datetime(choice)
                    return corrected.date()
                except:
                    print(f"{Fore.RED}Invalid date format. Keeping original value.")
                    return val
        else:
            return parsed.date()
    except Exception as e:
        print(f"{Fore.RED}Error parsing date '{val}': {e}")
        return val
    

def normalize_osmf(val):
    """
    Normalizes OSMF values using:
    - Case-insensitive exact matching
    - Substring & pattern matching
    - Fuzzy matching (via fuzzywuzzy)
    - Prompt fallback for unresolved items
    Outputs semicolon-separated valid values.
    """
    import re
    import pandas as pd
    from fuzzywuzzy import fuzz, process
    from colorama import Fore

    if pd.isna(val) or str(val).strip() == "":
        return val

    allowed_values = [
        "Atrophic glossitis",
        "blanching",
        "Burning mouth",
        "Palpable fibrous bands",
        "Restricted mouth opening",
        "Restricted tongue movement",
        "Shrunken uvula"
    ]

    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r"[;,]", val_clean) if entry.strip()]
    normalized_entries = []

    for entry in raw_entries:
        entry_lower = entry.lower()
        matched = False

        # 1. Case-insensitive exact match
        for allowed in allowed_values:
            if entry_lower == allowed.lower():
                normalized_entries.append(allowed)
                matched = True
                break
        if matched:
            continue

        # 2. Fuzzy match
        best_match, score = process.extractOne(entry, allowed_values, scorer=fuzz.token_sort_ratio)
        if score >= 70:
            normalized_entries.append(best_match)
            matched = True
            continue

        # 3. Manual fallback
        print(f"{Fore.YELLOW}Unrecognized OSMF entry: '{entry}'")
        print(f"Closest match: '{best_match}' (score: {score})")
        print("Choose an option:")
        for i, v in enumerate(allowed_values, 1):
            print(f"{i}. {v}")
        choice = input("Enter number (1–7), 'A' to accept suggestion, 'S' to skip, 'D' to delete: ").strip()

        if choice.upper() == 'A':
            normalized_entries.append(best_match)
        elif choice.upper() == 'S':
            normalized_entries.append(entry)
        elif choice.upper() == 'D':
            continue
        elif choice.isdigit() and 1 <= int(choice) <= len(allowed_values):
            normalized_entries.append(allowed_values[int(choice) - 1])
        else:
            print(f"{Fore.RED}Invalid input. Keeping original.")
            normalized_entries.append(entry)

    # Remove duplicates, preserve order
    seen = set()
    final = []
    for item in normalized_entries:
        if item not in seen:
            seen.add(item)
            final.append(item)

    return "; ".join(final)

def normalize_lichen_planus(val):
    """
    Normalizes 'Lichen planus present' entries with:
    - Case-insensitive exact/fuzzy matching
    - Regex fallback for common patterns
    - Manual prompt fallback
    Output: semicolon-separated valid values.
    """
    import re
    import pandas as pd
    from fuzzywuzzy import fuzz, process
    from colorama import Fore

    if pd.isna(val) or str(val).strip() == "":
        return val

    allowed_values = [
        "Atrophic LP",
        "Bullous LP",
        "Erosive LP",
        "Papular LP",
        "Plaque LP",
        "Reticular LP"
    ]

    val_clean = str(val).strip()
    raw_entries = [entry.strip() for entry in re.split(r"[;,]", val_clean) if entry.strip()]
    normalized_entries = []

    for entry in raw_entries:
        entry_lower = entry.lower()
        matched = False

        # 1. Exact match
        for allowed in allowed_values:
            if entry_lower == allowed.lower():
                normalized_entries.append(allowed)
                matched = True
                break
        if matched:
            continue

        # 2. Fuzzy match
        best_match, score = process.extractOne(entry, allowed_values, scorer=fuzz.token_sort_ratio)
        if score >= 80:
            normalized_entries.append(best_match)
            continue

        # 3. Manual fallback
        print(f"{Fore.YELLOW}Unrecognized Lichen Planus entry: '{entry}'")
        print(f"Closest match: '{best_match}' (score: {score})")
        print("Choose an option:")
        for i, val in enumerate(allowed_values, 1):
            print(f"{i}. {val}")
        choice = input("Enter number (1–6), 'A' to accept suggestion, 'S' to skip, 'D' to delete: ").strip()

        if choice.upper() == 'A':
            normalized_entries.append(best_match)
        elif choice.upper() == 'S':
            normalized_entries.append(entry)
        elif choice.upper() == 'D':
            continue
        elif choice.isdigit() and 1 <= int(choice) <= len(allowed_values):
            normalized_entries.append(allowed_values[int(choice) - 1])
        else:
            print(f"{Fore.RED}Invalid input. Keeping original.")
            normalized_entries.append(entry)

    # Remove duplicates, preserve order
    seen = set()
    final = []
    for item in normalized_entries:
        if item not in seen:
            seen.add(item)
            final.append(item)

    return "; ".join(final)

# def normalize_via(val):
#     """
#     Normalizes VIA values with:
#     - Fuzzy matching for typos like 'nega' → 'Negative'
#     - Case-sensitive final values
#     - Prompts only when fuzzy match confidence < 85
#     - Rejects multiple values (SingleSelect)
#     """
#     import pandas as pd
#     from fuzzywuzzy import fuzz, process
#     from colorama import Fore

#     if pd.isna(val) or str(val).strip() == "":
#         return val

#     allowed_values = ["Positive", "Negative"]

#     val_clean = str(val).strip()

#     # Reject multiple entries
#     if "," in val_clean or ";" in val_clean:
#         print(f"{Fore.RED}Multiple values found in 'VIA': '{val_clean}'")
#         choice = input("Enter 'D' to delete, 'S' to skip, or type a correct single entry (Positive/Negative): ").strip()
#         if choice.upper() == "D":
#             return ""
#         elif choice.upper() == "S":
#             return val_clean
#         elif choice in allowed_values:
#             return choice
#         else:
#             print(f"{Fore.RED}Invalid input. Keeping original.")
#             return val_clean

#     # Try fuzzy match
#     best_match, score = process.extractOne(val_clean, allowed_values, scorer=fuzz.token_sort_ratio)

#     if score >= 85:
#         return best_match
#     else:
#         print(f"{Fore.YELLOW}Unrecognized VIA entry: '{val_clean}' (Closest match: '{best_match}', Confidence: {score}%)")
#         print("Choose:")
#         print("1. Positive")
#         print("2. Negative")
#         print("D. Delete")
#         print("S. Skip")

#         choice = input("Enter choice: ").strip().upper()
#         if choice == "1":
#             return "Positive"
#         elif choice == "2":
#             return "Negative"
#         elif choice == "D":
#             return ""
#         elif choice == "S":
#             return val_clean
#         else:
#             print(f"{Fore.RED}Invalid input. Keeping original.")
#             return val_clean

def normalize_via(val):
    """
    Normalizes VIA values with:
    - Auto-maps 'yes' → 'Positive', 'no' → 'Negative'
    - Fuzzy matching for typos like 'nega' → 'Negative'
    - Case-sensitive final values
    - Prompts only when fuzzy match confidence < 85
    - Rejects multiple values (SingleSelect)
    """
    import pandas as pd
    from fuzzywuzzy import fuzz, process
    from colorama import Fore, Style

    if pd.isna(val) or str(val).strip() == "":
        return val

    allowed_values = ["Positive", "Negative"]
    val_clean = str(val).strip().lower()

    # Auto-map common synonyms
    if val_clean == "yes":
        print(f"{Fore.GREEN}Changed 'yes' to 'Positive'{Style.RESET_ALL}")
        return "Positive"
    elif val_clean == "no":
        print(f"{Fore.GREEN}Changed 'no' to 'Negative'{Style.RESET_ALL}")
        return "Negative"

    # Reject multiple entries
    if "," in val_clean or ";" in val_clean:
        print(f"{Fore.RED}Multiple values found in 'VIA': '{val}'{Style.RESET_ALL}")
        choice = input("Enter 'D' to delete, 'S' to skip, or type a correct single entry (Positive/Negative): ").strip()
        if choice.upper() == "D":
            return ""
        elif choice.upper() == "S":
            return val
        elif choice in allowed_values:
            return choice
        else:
            print(f"{Fore.RED}Invalid input. Keeping original.{Style.RESET_ALL}")
            return val

    # Try fuzzy match
    best_match, score = process.extractOne(val_clean, allowed_values, scorer=fuzz.token_sort_ratio)

    if score >= 85:
        return best_match
    else:
        print(f"{Fore.YELLOW}Unrecognized VIA entry: '{val}' (Closest match: '{best_match}', Confidence: {score}%)")
        print("Choose:")
        print("1. Positive")
        print("2. Negative")
        print("D. Delete")
        print("S. Skip")

        choice = input("Enter choice: ").strip().upper()
        if choice == "1":
            return "Positive"
        elif choice == "2":
            return "Negative"
        elif choice == "D":
            return ""
        elif choice == "S":
            return val
        else:
            print(f"{Fore.RED}Invalid input. Keeping original.{Style.RESET_ALL}")
            return val
    

def apply_special_rule(val, rule_name):
    if rule_name == "dc_to_99":
        if pd.isna(val) or val == "":
            return val
        val_str = str(val).strip().lower().replace("-", "")  # remove hyphens like in 'dc-06'
        
        if val_str.startswith("dc"):
            numeric_part = val_str[2:]
            try:
                num = int(numeric_part)
                return f"99{num:02d}"
            except:
                return val
        elif val_str.isdigit():
            if len(val_str) == 3:
                return f"0{val_str}"
            elif len(val_str) == 4:
                return val_str
            else:
                return f"{int(val_str):04d}"
        return val
    
    elif rule_name == "normalize_screening":
        if pd.isna(val) or str(val).strip() == "":
            return val

        # Mapping of lower-case to proper-case
        allowed = {
            "oral cancer": "Oral Cancer",
            "breast cancer": "Breast Cancer",
            "cervical cancer": "Cervical Cancer",
            "general check only": "General check only"
        }

        raw_val = str(val).strip()
        # Split on comma or semicolon
        items = [item.strip().lower() for item in re.split(r"[;,]", raw_val)]

        # Normalize and filter invalid items
        cleaned_items = [allowed[item] for item in items if item in allowed]

        return "; ".join(cleaned_items)
    
    # elif rule_name == "normalize_findings":
    #     if pd.isna(val) or str(val).strip() == "":
    #         return val

    #     # Canonical values
    #     allowed_values = [
    #         "Non Homogenous leukoplakia",
    #         "Erythroleukoplakia",
    #         "Erythroplakia",
    #         "growth",
    #         "homogenous_Leukoplakia",
    #         "Lichen Planus",
    #         "NAD",
    #         "Neck Nodes",
    #         "Non homogenous leukoplakia",
    #         "smokers_Palate",
    #         "submucous_Fibrosis",
    #         "suspicious_ulcer"
    #     ]
    

    #     # Preprocess allowed values into regex-friendly forms
    #     def normalize(text):
    #         return re.sub(r"[^a-z0-9]+", "", text.lower())

    #     norm_lookup = {normalize(v): v for v in allowed_values}

    #     raw_val = str(val).strip()
    #     items = [item.strip() for item in raw_val.split(",")]

    #     cleaned_items = []
    #     for item in items:
    #         norm_item = normalize(item)
    #         for norm_key, true_value in norm_lookup.items():
    #             if re.fullmatch(norm_key, norm_item) or norm_item == norm_key:
    #                 cleaned_items.append(true_value)
    #                 break  # Stop after first match

    elif rule_name == "normalize_findings":
        if pd.isna(val) or str(val).strip() == "":
            return val

        # Canonical values
        allowed_values = [
            "Non Homogenous leukoplakia",
            "Erythroleukoplakia",
            "Erythroplakia",
            "growth",
            "homogenous_Leukoplakia",
            "Lichen Planus",
            "NAD",
            "Neck Nodes",
            "Non homogenous leukoplakia",
            "smokers_Palate",
            "submucous_Fibrosis",
            "suspicious_ulcer"
        ]

        # Normalization function to compare entries
        def normalize(text):
            return re.sub(r"[^a-z0-9]+", "", str(text).lower())

        # Lookup table to convert normalized → canonical form
        norm_lookup = {normalize(v): v for v in allowed_values}

        # Preprocess the input
        raw_val = str(val).strip()
        items = re.split(r"[;,]", raw_val)  # Split on comma or semicolon

        cleaned_items = []
        seen = set()

        for item in items:
            item = item.strip()
            if not item:
                continue

            norm_item = normalize(item)
            if norm_item in norm_lookup:
                canonical = norm_lookup[norm_item]
                if canonical != "NAD" and canonical not in seen:
                    cleaned_items.append(canonical)
                    seen.add(canonical)

        return "; ".join(cleaned_items) if cleaned_items else ""

    
    elif rule_name == "normalize_homogenous_location":
        return normalize_homogenous_location(val)
    
    elif rule_name == "normalize_homogenous_dimension":
        return normalize_homogenous_dimension(val)
   
    elif rule_name == "normalize_biopsy_indication":
        return normalize_biopsy_indication(val)
    
    elif rule_name == "normalize_mammo_indication":
        return normalize_mammo_indication(val)
    
    elif rule_name == "normalize_laser_procedure":
        return normalize_laser_procedure(val)
    
    elif rule_name == "normalize_breast_examination_right":
        return normalize_breast_examination(val, side="Right")
    
    elif rule_name == "normalize_breast_examination_left":
        return normalize_breast_examination(val, side="Left")
    
    elif rule_name == "normalize_breast_abnormality_location_right":
        return normalize_breast_abnormality_location(val, side="Right")
    
    elif rule_name == "normalize_breast_abnormality_location_left":
        return normalize_breast_abnormality_location(val, side="Left")
    
    elif rule_name == "normalize_nipple_discharge":
        return normalize_nipple_discharge(val)
    
    elif rule_name == "normalize_information":
        return normalize_information(val)
    
    elif rule_name == "normalize_per_speculum":
        return normalize_per_speculum(val)
    
    elif rule_name == "normalize_recommendation":
        return normalize_recommendation(val)
    
    elif rule_name == "normalize_pap_smear_taken":
        return normalize_pap_smear_taken(val)
    
    elif rule_name == "normalize_next_screening_date":
        return normalize_next_screening_date(val)
    
    elif rule_name == "normalize_osmf":
        return normalize_osmf(val)
    
    elif rule_name == "normalize_lichen_planus":
        return normalize_lichen_planus(val)
    
    elif rule_name == "normalize_lichen_location":
        return normalize_lichen_location(val)
    
    elif rule_name == "normalize_smoker_location":
        return normalize_smoker_location(val)
    
    elif rule_name == "normalize_via":
        return normalize_via(val)
    
    


def validate_value(val, rule):
    if pd.isna(val) or str(val).strip() == "":
        return not rule.get("mandatory", False)

    rule_type = rule["type"].lower()
    if rule_type == "number":
        try:
            num = float(val)
            r = rule.get("range", {})
            if "min" in r and num < r["min"]: return False
            if "max" in r and num > r["max"]: return False
            return True
        except:
            return False
    elif rule_type in ["text", "date", "date & time"]:
        return isinstance(val, str) or pd.api.types.is_string_dtype(type(val))
    elif rule_type == "singleselect":
        return str(val).strip().lower() in [v.lower() for v in rule["valid_values"]]
    return True

def map_columns(actual_columns, expected_columns):
    mapping = {}
    actual_clean = {clean_column_name(c): c for c in actual_columns}

    manual_aliases = {
    "heart rate": ["pulse (beats/min)", "pulse", "pulse rate"],
    "grbs": ["grbs (mg/dl)", "grbs (mg/dl) "],  # includes trailing space
}


    for expected in expected_columns:
        expected_clean = clean_column_name(expected)

        # Try manual alias first
        alias_matches = manual_aliases.get(expected_clean, [])
        for alias in alias_matches:
            if clean_column_name(alias) in actual_clean:
                actual_col = actual_clean[clean_column_name(alias)]
                mapping[actual_col] = expected
                print(f"{Fore.GREEN}Manually mapped '{actual_col}' to '{expected}'")
                break
        else:
            # Fallback to fuzzy match
            match = difflib.get_close_matches(expected_clean, actual_clean.keys(), n=1, cutoff=0.6)
            if match:
                actual_col = actual_clean[match[0]]
                mapping[actual_col] = expected
                print(f"{Fore.GREEN}Fuzzy matched '{actual_col}' to '{expected}'")
            else:
                print(f"{Fore.RED}No match found for '{expected}'")
    return mapping

def select_excel_file():
    # Step 1: Check for any open cleaned clinical file
    for f in os.listdir():
        if re.match(r"^\~\$.*_CLINICAL_CLEANED\.xlsx$", f):
            print(f"{Fore.RED}Detected that a clinical cleaned file is open: {f}")
            print(f"{Fore.YELLOW}Please close the cleaned clinical file before continuing.")
            return None  # or raise an exception / exit if needed

    # Step 2: List available Excel files
    files = [f for f in os.listdir() if f.endswith(".xlsx") or f.endswith(".xls")]
    if not files:
        print(f"{Fore.RED}No Excel files found.")
        return None

    print(f"{Fore.GREEN}Excel files available:")
    for i, file in enumerate(files, 1):
        print(f"{i}. {file}")

    try:
        idx = int(input("Choose file number: ")) - 1
        if 0 <= idx < len(files):
            return files[idx]
        else:
            print(f"{Fore.RED}Invalid selection.")
            return None
    except ValueError:
        print(f"{Fore.RED}Invalid input. Please enter a number.")
        return None

def main():
    file = select_excel_file()
    if not file:
        return
    df = pd.read_excel(file)
    print(f"{Fore.CYAN}Loaded {len(df)} rows.")

    column_map = map_columns(df.columns, list(validation_rules.keys()))
    reverse_map = {v: k for k, v in column_map.items()}
    report = []

    for idx, row in df.iterrows():
          
        findings_val = row.get(reverse_map.get("Findings", ""), "")
        has_homogenous = "homogenous_Leukoplakia" in str(apply_special_rule(findings_val, "normalize_findings"))
        

        for expected_col, rule in validation_rules.items():
            # Skip homogenous-specific fields if not relevant
            if expected_col.startswith("Homogenous leukoplakia") and not has_homogenous:
                continue

            actual_col = reverse_map.get(expected_col)
            if not actual_col:
                continue
            val = row[actual_col]


            if "special_rule" in rule:
                corrected = apply_special_rule(val, rule["special_rule"])
                if corrected != val:
                    df.at[idx, actual_col] = corrected
                    report.append(f"Row {idx+2}: {actual_col} corrected '{val}' → '{corrected}'")
                    val = corrected
            
            if expected_col == "GRBS":
                if pd.notna(val):
                    raw_val = str(val).strip()
                    if raw_val in ["-", "--", "—"]:
                        df.at[idx, actual_col] = ""
                        report.append(f"Row {idx+2}: GRBS value '{val}' cleared as missing")
                        continue

                    cleaned_val = re.sub(r"[^\d.]", "", raw_val)  # remove non-numeric chars

                    try:
                        num_val = float(cleaned_val) if '.' in cleaned_val else int(cleaned_val)
                        if raw_val != str(num_val):
                            report.append(f"Row {idx+2}: Cleaned GRBS from '{val}' to '{num_val}'")
                        df.at[idx, actual_col] = num_val
                        val = num_val
                    except ValueError:
                        df.at[idx, actual_col] = ""
                        report.append(f"Row {idx+2}: Invalid GRBS '{val}' removed")
                        continue
            
            if expected_col == "Homogenous leukoplakia - Location":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_homogenous_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Homogenous leukoplakia - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "Homogenous leukoplakia - Lesion dimension":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_homogenous_dimension(raw_val)
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Homogenous leukoplakia - Lesion dimension' from '{raw_val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Non Homogenous leukoplakia - Location":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_homogenous_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Non Homogenous leukoplakia - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "Non Homogenous leukoplakia - Lesion dimension":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_homogenous_dimension(raw_val)
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Non Homogenous leukoplakia - Lesion dimension' from '{raw_val}' to '{final_val}'")
                    val = final_val     

            if expected_col == "Non Homogenous leukoplakia - Location":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_homogenous_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Non Homogenous leukoplakia - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "Non Homogenous leukoplakia - Lesion dimension":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_homogenous_dimension(raw_val)
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Non Homogenous leukoplakia - Lesion dimension' from '{raw_val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Erythroleukoplakia - Location":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_homogenous_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Erythroleukoplakia - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "Erythroleukoplakia - Lesion dimension":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_homogenous_dimension(raw_val)
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Erythroleukoplakia - Lesion dimension' from '{raw_val}' to '{final_val}'")
                    val = final_val                          
            
            if expected_col == "Erythroplakia - Location":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_homogenous_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Erythroplakia - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "Erythroplakia - Lesion dimension":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_homogenous_dimension(raw_val)
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Erythroplakia - Lesion dimension' from '{raw_val}' to '{final_val}'")
                    val = final_val   

            if expected_col == "Suspicious ulcer present - Location":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_homogenous_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Suspicious ulcer - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "Suspicious ulcer present - Lesion dimension":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_homogenous_dimension(raw_val)
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Suspicious ulcer - Lesion dimension' from '{raw_val}' to '{final_val}'")
                    val = final_val   

            if expected_col == "Suspicious growth - Location":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_homogenous_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Suspicious growth - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "Suspicious growth - Lesion dimension":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_homogenous_dimension(raw_val)
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Suspicious growth - Lesion dimension' from '{raw_val}' to '{final_val}'")
                    val = final_val  

            if expected_col == "Oral punch biopsy indicated":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip().lower()

                    if raw_val == "yes":
                        final_val = "Yes and willing"
                    elif raw_val == "unwilling":
                        final_val = "Yes and unwilling"
                    elif re.fullmatch(r'yes\s+and\s+willing', raw_val, re.IGNORECASE):
                        final_val = "Yes and willing"
                    elif re.fullmatch(r'yes\s+and\s+unwilling', raw_val, re.IGNORECASE):
                        final_val = "Yes and unwilling"
                    elif raw_val == "no":
                        final_val = "No"
                    else:
                        report.append(f"Row {idx+2}: Unrecognized value in 'Oral punch biopsy indicated': '{val}'")
                        final_val = val  # Keep original unless you prefer to blank it or prompt

                    if final_val != val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Oral punch biopsy indicated' from '{val}' to '{final_val}'")
                    val = final_val
            
            if expected_col == "Cervical Punch biopsy indicated":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip().lower()

                    if raw_val == "yes":
                        final_val = "Yes and willing"
                    elif raw_val == "unwilling":
                        final_val = "Yes and unwilling"
                    elif re.fullmatch(r'yes\s+and\s+willing', raw_val, re.IGNORECASE):
                        final_val = "Yes and willing"
                    elif re.fullmatch(r'yes\s+and\s+unwilling', raw_val, re.IGNORECASE):
                        final_val = "Yes and unwilling"
                    elif raw_val == "no":
                        final_val = "No"
                    else:
                        report.append(f"Row {idx+2}: Unrecognized value in 'Cervical Punch biopsy indicated': '{val}'")
                        final_val = val  # Keep original unless you prefer to blank it or prompt

                    if final_val != val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Cervical Punch biopsy indicated' from '{val}' to '{final_val}'")
                    val = final_val
            
            if expected_col == "Advised bilateral screening mammography":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip().lower()

                    if raw_val == "yes":
                        final_val = "Yes"
                    elif raw_val == "no":
                        final_val = "No"
                    elif raw_val == "other":
                        final_val = "Other"
                    # elif re.fullmatch(r'yes\s+and\s+willing', raw_val, re.IGNORECASE):
                    #     final_val = "Yes and willing"
                    # elif re.fullmatch(r'yes\s+and\s+unwilling', raw_val, re.IGNORECASE):
                    #     final_val = "Yes and unwilling"
                    elif raw_val == "no":
                        final_val = "No"
                    else:
                        report.append(f"Row {idx+2}: Unrecognized value in 'Advised bilateral screening mammography': '{val}'")
                        final_val = val  # Keep original unless you prefer to blank it or prompt

                    if final_val != val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Advised bilateral screening mammography' from '{val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Advised bilateral screening ultrasound":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip().lower()

                    if raw_val == "yes":
                        final_val = "Yes"
                    elif raw_val == "no":
                        final_val = "No"
                    elif raw_val == "other":
                        final_val = "Other"
                    # elif re.fullmatch(r'yes\s+and\s+willing', raw_val, re.IGNORECASE):
                    #     final_val = "Yes and willing"
                    # elif re.fullmatch(r'yes\s+and\s+unwilling', raw_val, re.IGNORECASE):
                    #     final_val = "Yes and unwilling"
                    elif raw_val == "no":
                        final_val = "No"
                    else:
                        report.append(f"Row {idx+2}: Unrecognized value in 'Advised bilateral screening ultrasound': '{val}'")
                        final_val = val  # Keep original unless you prefer to blank it or prompt

                    if final_val != val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Advised bilateral screening ultrasound' from '{val}' to '{final_val}'")
                    val = final_val

            if expected_col == "FNAC done when indicated":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip().lower()

                    if raw_val == "yes":
                        final_val = "Yes"
                    elif raw_val == "no":
                        final_val = "No"
                    elif raw_val == "other":
                        final_val = "Other"
                    # elif re.fullmatch(r'yes\s+and\s+willing', raw_val, re.IGNORECASE):
                    #     final_val = "Yes and willing"
                    # elif re.fullmatch(r'yes\s+and\s+unwilling', raw_val, re.IGNORECASE):
                    #     final_val = "Yes and unwilling"
                    elif raw_val == "no":
                        final_val = "No"
                    else:
                        report.append(f"Row {idx+2}: Unrecognized value in 'FNAC done when indicated': '{val}'")
                        final_val = val  # Keep original unless you prefer to blank it or prompt

                    if final_val != val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'FNAC done when indicated' from '{val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Nipple discharge smear taken when indicated":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip().lower()

                    if raw_val == "yes":
                        final_val = "Yes"
                    elif raw_val == "no":
                        final_val = "No"
                    elif raw_val == "other":
                        final_val = "Other"
                    # elif re.fullmatch(r'yes\s+and\s+willing', raw_val, re.IGNORECASE):
                    #     final_val = "Yes and willing"
                    # elif re.fullmatch(r'yes\s+and\s+unwilling', raw_val, re.IGNORECASE):
                    #     final_val = "Yes and unwilling"
                    elif raw_val == "no":
                        final_val = "No"
                    else:
                        report.append(f"Row {idx+2}: Unrecognized value in 'Nipple discharge smear taken when indicated': '{val}'")
                        final_val = val  # Keep original unless you prefer to blank it or prompt

                    if final_val != val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Nipple discharge smear taken when indicated' from '{val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Laser procedure advised ":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    if raw_val.lower() == "excision":
                        final_val = "Excision"
                    elif raw_val.lower() == "ablation":
                        final_val = "Ablation"
                    else:
                        # Delete any other entries
                        final_val = ""
                        report.append(f"Row {idx+2}: Removed invalid 'Laser procedure advised' value: '{val}'")
                    
                    if final_val != val:
                        df.at[idx, actual_col] = final_val
                        if final_val:  # Only report if we changed to a valid value
                            report.append(f"Row {idx+2}: Normalized 'Laser procedure advised' from '{val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Breast Examination Right breast":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_breast_examination(raw_val, side="Right")
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Breast Examination Right breast' from '{raw_val}' to '{final_val}'")
                    val = final_val
            
            if expected_col == "Breast Examination Left breast":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_breast_examination(raw_val, side="Left")
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Breast Examination Left breast' from '{raw_val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Abnormality location Right breast":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_breast_abnormality_location(raw_val, side="Right")
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Abnormality location Right breast' from '{raw_val}' to '{final_val}'")
                    val = final_val
            
            if expected_col == "Abnormality location Left breast":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    
                    # Apply normalization
                    final_val = normalize_breast_abnormality_location(raw_val, side="Left")
                    
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Abnormality location Left breast' from '{raw_val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Recommendation":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()

                    # Apply normalization
                    final_val = normalize_recommendation(raw_val)

                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Recommendation' from '{raw_val}' to '{final_val}'")
                    val = final_val

            if expected_col == "OSMF":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    final_val = normalize_osmf(raw_val)
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'OSMF' from '{raw_val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Lichen planus present":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    final_val = normalize_lichen_planus(raw_val)
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'Lichen planus present' from '{raw_val}' to '{final_val}'")
                    val = final_val

            if expected_col == "Lichen planus present - Lesion location":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_lichen_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Lichen planus - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "Smokers Palate":
                    if pd.notna(val) and str(val).strip() != "":
                        raw_val = str(val).strip()
                        
                        # Apply normalization
                        final_val = normalize_smoker_location(raw_val)
                        
                        if final_val != raw_val:
                            df.at[idx, actual_col] = final_val
                            report.append(f"Row {idx+2}: Normalized 'Lichen planus - Location' from '{raw_val}' to '{final_val}'")
                        val = final_val

            if expected_col == "VIA":
                if pd.notna(val) and str(val).strip() != "":
                    raw_val = str(val).strip()
                    final_val = normalize_via(raw_val)
                    if final_val != raw_val:
                        df.at[idx, actual_col] = final_val
                        report.append(f"Row {idx+2}: Normalized 'VIA' from '{raw_val}' to '{final_val}'")
                    val = final_val

    #     screening_col = reverse_map.get("Screening done for")
    # findings_col = reverse_map.get("Findings")

    # skip_validation_rows = set()

    # # === FIRST LOOP: Handle "Findings" logic ===
    # for idx, row in df.iterrows():
    #     screening_val = row.get(screening_col, "")
    #     findings_val = row.get(findings_col, "")

    #     if pd.notna(findings_val) and str(findings_val).strip() != "":
    #         findings_str = str(findings_val).strip()
    #         findings_items = [f.strip().upper() for f in re.split(r'[;,]', findings_str) if f.strip()]
    #         screening_items = [s.strip() for s in re.split(r'[;,]', str(screening_val)) if s.strip()]
            
    #         if "Oral Cancer" not in screening_items:
    #             if findings_items == ["NAD"]:
    #                 df.at[idx, findings_col] = ""
    #                 report.append(f"Row {idx+2}: 'Findings' was 'NAD' but no 'Oral Cancer' in screening — cleared.")
    #                 skip_validation_rows.add(idx)
    #             else:
    #                 print(f"{Fore.YELLOW}Row {idx+2}: 'Findings' is '{findings_str}' but 'Oral Cancer' not in 'Screening done for'")
    #                 print(f"Screening: {screening_val}")
    #                 choice = input("Enter (A) to add 'Oral Cancer', (D) to delete 'Findings', or (S) to skip: ").strip().upper()
    #                 if choice == "A":
    #                     updated = (str(screening_val).strip() + "; Oral Cancer") if pd.notna(screening_val) and str(screening_val).strip() else "Oral Cancer"
    #                     df.at[idx, screening_col] = updated
    #                     report.append(f"Row {idx+2}: Added 'Oral Cancer' to 'Screening done for'")
    #                     skip_validation_rows.add(idx)
    #                 elif choice == "D":
    #                     df.at[idx, findings_col] = ""
    #                     report.append(f"Row {idx+2}: Cleared 'Findings' due to missing 'Oral Cancer' in screening")
    #                     skip_validation_rows.add(idx)
    #                 elif choice == "S":
    #                     report.append(f"Row {idx+2}: Skipped correction for 'Screening done for' and 'Findings'")
    #                     skip_validation_rows.add(idx)
    #                 else:
    #                     print(f"{Fore.RED}Invalid input. Skipping.")
    #                     report.append(f"Row {idx+2}: Invalid input — no change made")
    #                     skip_validation_rows.add(idx)

    # # === SECOND LOOP: General validation ===
    # for idx, row in df.iterrows():
    #     if idx in skip_validation_rows:
    #         continue  # skip rows already handled above

    #     for actual_col, rule in validation_rules.items():
    #         val = row.get(actual_col)
    #         if not validate_value(val, rule):
    #             print(f"{Fore.YELLOW}Row {idx+2}: Invalid value in '{actual_col}': '{val}'")
    #             corrected = input(f"Enter corrected value or leave blank to skip: ")
    #             if corrected != "":
    #                 df.at[idx, actual_col] = corrected
    #                 report.append(f"Row {idx+2}: {actual_col} manually corrected to '{corrected}'")

    #         # if not validate_value(val, rule):
    #         #     print(f"{Fore.YELLOW}Row {idx+2}: Invalid value in '{actual_col}': '{val}'")
    #         #     corrected = input(f"Enter corrected value or leave blank to skip: ")
    #         #     if corrected != "":
    #         #         df.at[idx, actual_col] = corrected
    #         #         report.append(f"Row {idx+2}: {actual_col} manually corrected to '{corrected}'")

    screening_col = reverse_map.get("Screening done for")
    findings_col = reverse_map.get("Findings")

    # In the main validation loop, modify it like this:
    for idx, row in df.iterrows():
        # 1. CLEANING step (apply special rules first!)
        for actual_col, expected_col in column_map.items():
            val = row.get(actual_col)
            rule = validation_rules.get(expected_col, {})
            special_rule = rule.get("special_rule")

            if expected_col == "SPO2" and pd.notna(val) and str(val).strip() in ["-", "--", "—","_"]:
                df.at[idx, actual_col] = ""
                report.append(f"Row {idx+2}: SPO2 value '{val}' automatically cleared")
                continue

            # Special handling for GRBS column
            if expected_col == "GRBS" and pd.notna(val) and str(val).strip() in ["-", "--", "—","_"]:
                df.at[idx, actual_col] = ""
                report.append(f"Row {idx+2}: GRBS value '{val}' automatically cleared")
                continue

            if special_rule:
                cleaned = apply_special_rule(val, special_rule)
                df.at[idx, actual_col] = cleaned  # Update cleaned value
            else:
                cleaned = val  # No cleaning rule; keep original


            # Skip validation for NaN values in "Screening done for"
            if expected_col == "Name" and pd.isna(cleaned):
                continue

            # Skip validation for NaN values in "Screening done for"
            if expected_col == "Individual Unique ID" and pd.isna(cleaned):
                continue

            

            # Skip validation for NaN values in "Screening done for"
            if expected_col == "Screening done for" and pd.isna(cleaned):
                continue

            
                
            # 3. VALIDATION step (after cleaning)
            if not validate_value(cleaned, rule):
                # Show the name if this is gender column
                if actual_col.lower() == "gender":
                    person_name = row.get(reverse_map.get("Name"), "<Unknown>")
                    print(f"{Fore.YELLOW}Row {idx+2}: Invalid Gender value '{val}' for person '{person_name}'")

                else:
                    print(f"{Fore.YELLOW}Row {idx+2}: Invalid value in '{actual_col}': '{val}'")

                corrected = input("Enter corrected value or leave blank to skip: ").strip()

                if corrected != "":
                    df.at[idx, actual_col] = corrected  # <- This line updates the DataFrame
                    report.append(f"Row {idx+2}: {actual_col} manually corrected to '{corrected}'")

        # 2. LOGIC CHECK between 'Screening done for' and 'Findings'
        screening_val = df.at[idx, screening_col]
        findings_val = df.at[idx, findings_col]

        if pd.notna(findings_val) and str(findings_val).strip() != "":
            findings_str = str(findings_val).strip()
            findings_items = [f.strip().upper() for f in re.split(r'[;,]', findings_str) if f.strip()]
            
            # Fix: Use case-preserving split for screening
            screening_str = str(screening_val).strip() if pd.notna(screening_val) else ""
            screening_items = [s.strip() for s in re.split(r'[;,]', screening_str) if s.strip()]
            screening_items_upper = [s.upper() for s in screening_items]

            if "ORAL CANCER" not in screening_items_upper:
                if findings_items == ["NAD"]:
                    df.at[idx, findings_col] = ""
                    report.append(f"Row {idx+2}: 'Findings' was 'NAD' but no 'Oral Cancer' in screening — cleared.")
                else:
                    print(f"{Fore.YELLOW}Row {idx+2}: 'Findings' is '{findings_str}' but 'Oral Cancer' not in 'Screening done for'")
                    print(f"Screening: {screening_val}")
                    choice = input("Enter (A) to add 'Oral Cancer', (D) to delete 'Findings', or (S) to skip: ").strip().upper()
                    if choice == "A":
                        updated_items = screening_items + ["Oral Cancer"]
                        updated = "; ".join(sorted(set(updated_items), key=str.casefold))
                        df.at[idx, screening_col] = updated
                        report.append(f"Row {idx+2}: Added 'Oral Cancer' to 'Screening done for'")
                    elif choice == "D":
                        df.at[idx, findings_col] = ""
                        report.append(f"Row {idx+2}: Cleared 'Findings' due to missing 'Oral Cancer' in screening")
                    elif choice == "S":
                        report.append(f"Row {idx+2}: Skipped correction for 'Screening done for' and 'Findings'")
                    else:
                        print(f"{Fore.RED}Invalid input. Skipping.")
                        report.append(f"Row {idx+2}: Invalid input — no change made")

    # Cross-column validation for Homogenous Leukoplakia and Findings
    # Cross-column validation for Homogenous Leukoplakia and Findings
    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("Homogenous leukoplakia")
    homo_dimension_col = reverse_map.get("Homogenous leukoplakia - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "homogenous_Leukoplakia" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location or has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: Homogenous Leukoplakia fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val} | Dimension: {dimension_val}")
            choice = input("Enter (A) to add 'homogenous_Leukoplakia' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if pd.notna(findings_val):
                    findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                else:
                    findings_items = []

                # Remove NAD if present
                findings_items = [f for f in findings_items if f.lower() != "nad"]

                # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                findings_items.append("homogenous_Leukoplakia")

                # Join and update
                updated_findings = "; ".join(findings_items)
                df.at[idx, findings_col] = updated_findings

                report.append(f"Row {idx+2}: Added 'Homogenous leukoplakia' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                if has_dimension:
                    df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted Homogenous Leukoplakia fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped Homogenous Leukoplakia vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location and not has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: 'homogenous_Leukoplakia' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'homogenous_Leukoplakia' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "homogenous_Leukoplakia"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'homogenous_Leukoplakia' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty Homogenous Leukoplakia fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("Non Homogenous leukoplakia")
    homo_dimension_col = reverse_map.get("Non Homogenous leukoplakia - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "Non homogenous leukoplakia" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location or has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: Non Homogenous Leukoplakia fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val} | Dimension: {dimension_val}")
            choice = input("Enter (A) to add 'Non homogenous leukoplakia' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if choice == "A":
                    if pd.notna(findings_val):
                        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                    else:
                        findings_items = []

                    # Remove NAD if present
                    findings_items = [f for f in findings_items if f.lower() != "nad"]

                    # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                    findings_items.append("Non Homogenous leukoplakia")

                    # Join and update
                    updated_findings = "; ".join(findings_items)
                    df.at[idx, findings_col] = updated_findings

                    report.append(f"Row {idx+2}: Added 'Non Homogenous leukoplakia' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                if has_dimension:
                    df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted Non Homogenous Leukoplakia fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped Non Homogenous Leukoplakia vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location and not has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: 'Non homogenous leukoplakia' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'Non homogenous leukoplakia' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "Non homogenous leukoplakia"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'Non homogenous leukoplakia' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty Homogenous Leukoplakia fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")


    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("Erythroleukoplakia")
    homo_dimension_col = reverse_map.get("Erythroleukoplakia - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "Erythroleukoplakia" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location or has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: Erythroleukoplakia fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val} | Dimension: {dimension_val}")
            choice = input("Enter (A) to add 'Erythroleukoplakia' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if choice == "A":
                    if pd.notna(findings_val):
                        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                    else:
                        findings_items = []

                    # Remove NAD if present
                    findings_items = [f for f in findings_items if f.lower() != "nad"]

                    # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                    findings_items.append("Erythroleukoplakia")

                    # Join and update
                    updated_findings = "; ".join(findings_items)
                    df.at[idx, findings_col] = updated_findings

                    report.append(f"Row {idx+2}: Added 'Erythroleukoplakia' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                if has_dimension:
                    df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted Erythroleukoplakia fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped Erythroleukoplakia vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location and not has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: 'Erythroleukoplakia' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'Erythroleukoplakia' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "Erythroleukoplakia"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'Erythroleukoplakia' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty Erythroleukoplakia fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")


    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("Erythroplakia")
    homo_dimension_col = reverse_map.get("Erythroplakia - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "Erythroplakia" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location or has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: Erythroplakia fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val} | Dimension: {dimension_val}")
            choice = input("Enter (A) to add 'Erythroplakia' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if choice == "A":
                    if pd.notna(findings_val):
                        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                    else:
                        findings_items = []

                    # Remove NAD if present
                    findings_items = [f for f in findings_items if f.lower() != "nad"]

                    # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                    findings_items.append("Erythroplakia")

                    # Join and update
                    updated_findings = "; ".join(findings_items)
                    df.at[idx, findings_col] = updated_findings

                    report.append(f"Row {idx+2}: Added 'Erythroplakia' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                if has_dimension:
                    df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted Erythroplakia fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped Erythroplakia vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location and not has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: 'Erythroplakia' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'Erythroplakia' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "Erythroplakia"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'Erythroplakia' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty Erythroplakia fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")


    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("Lichen planus present")
    homo_dimension_col = reverse_map.get("Lichen planus present - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "Lichen Planus" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location or has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: Lichen planus present fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val} | Dimension: {dimension_val}")
            choice = input("Enter (A) to add 'Lichen planus present' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if choice == "A":
                    if pd.notna(findings_val):
                        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                    else:
                        findings_items = []

                    # Remove NAD if present
                    findings_items = [f for f in findings_items if f.lower() != "nad"]

                    # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                    findings_items.append("Lichen planus present")

                    # Join and update
                    updated_findings = "; ".join(findings_items)
                    df.at[idx, findings_col] = updated_findings

                    report.append(f"Row {idx+2}: Added 'Lichen planus present' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                if has_dimension:
                    df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted Lichen planus present fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped Lichen planus present vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location and not has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: 'Lichen planus present' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'Lichen planus present' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "Lichen Planus"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'Lichen planus present' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty Lichen planus present fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")


    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("OSMF")
    # homo_dimension_col = reverse_map.get("OSMF - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        # dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "submucous_Fibrosis" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        # has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location):
            print(f"{Fore.YELLOW}Row {idx+2}: submucous_Fibrosis fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val}")
            choice = input("Enter (A) to add 'submucous_Fibrosis' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if choice == "A":
                    if pd.notna(findings_val):
                        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                    else:
                        findings_items = []

                    # Remove NAD if present
                    findings_items = [f for f in findings_items if f.lower() != "nad"]

                    # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                    findings_items.append("submucous_Fibrosis")

                    # Join and update
                    updated_findings = "; ".join(findings_items)
                    df.at[idx, findings_col] = updated_findings

                    report.append(f"Row {idx+2}: Added 'submucous_Fibrosis' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                # if has_dimension:
                #     df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted submucous_Fibrosis fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped submucous_Fibrosis vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location):
            print(f"{Fore.YELLOW}Row {idx+2}: 'submucous_Fibrosis' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'submucous_Fibrosis' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "submucous_Fibrosis"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'submucous_Fibrosis' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty submucous_Fibrosis fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("Suspicious ulcer present ")
    homo_dimension_col = reverse_map.get("Suspicious ulcer present - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "suspicious_ulcer" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location or has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: suspicious_ulcer fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val} | Dimension: {dimension_val}")
            choice = input("Enter (A) to add 'suspicious_ulcer' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if choice == "A":
                    if pd.notna(findings_val):
                        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                    else:
                        findings_items = []

                    # Remove NAD if present
                    findings_items = [f for f in findings_items if f.lower() != "nad"]

                    # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                    findings_items.append("suspicious_ulcer")

                    # Join and update
                    updated_findings = "; ".join(findings_items)
                    df.at[idx, findings_col] = updated_findings

                    report.append(f"Row {idx+2}: Added 'suspicious_ulcer' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                if has_dimension:
                    df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted suspicious_ulcer fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped suspicious_ulcer vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location and not has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: 'suspicious_ulcer' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'suspicious_ulcer' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "suspicious_ulcer"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'suspicious_ulcer' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty suspicious_ulcer fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")


    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("Suspicious growth ")
    homo_dimension_col = reverse_map.get("Suspicious growth - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "growth" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location or has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: growth fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val} | Dimension: {dimension_val}")
            choice = input("Enter (A) to add 'growth' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if choice == "A":
                    if pd.notna(findings_val):
                        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                    else:
                        findings_items = []

                    # Remove NAD if present
                    findings_items = [f for f in findings_items if f.lower() != "nad"]

                    # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                    findings_items.append("growth")

                    # Join and update
                    updated_findings = "; ".join(findings_items)
                    df.at[idx, findings_col] = updated_findings

                    report.append(f"Row {idx+2}: Added 'growth' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                if has_dimension:
                    df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted growth fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped growth vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location and not has_dimension):
            print(f"{Fore.YELLOW}Row {idx+2}: 'growth' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'growth' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "growth"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'growth' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty growth fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")


    findings_col = reverse_map.get("Findings")
    homo_location_col = reverse_map.get("Smokers Palate")
    # homo_dimension_col = reverse_map.get("OSMF - Lesion dimension")

    for idx, row in df.iterrows():
        findings_val = row.get(findings_col, "")
        location_val = row.get(homo_location_col, "")
        # dimension_val = row.get(homo_dimension_col, "")

        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]

        has_finding = "smokers_Palate" in findings_items
        has_location = pd.notna(location_val) and str(location_val).strip() != ""
        # has_dimension = pd.notna(dimension_val) and str(dimension_val).strip() != ""

        if not has_finding and (has_location):
            print(f"{Fore.YELLOW}Row {idx+2}: smokers_Palate fields are filled but not in 'Findings'")
            print(f"Findings: {findings_val}")
            print(f"Location: {location_val}")
            choice = input("Enter (A) to add 'smokers_Palate' to 'Findings', (D) to delete fields, or (S) to skip: ").strip().upper()
            if choice == "A":
                if choice == "A":
                    if pd.notna(findings_val):
                        findings_items = [f.strip() for f in re.split(r'[;,]', str(findings_val)) if f.strip()]
                    else:
                        findings_items = []

                    # Remove NAD if present
                    findings_items = [f for f in findings_items if f.lower() != "nad"]

                    # Add the current condition (e.g., 'Non Homogenous leukoplakia')
                    findings_items.append("smokers_Palate")

                    # Join and update
                    updated_findings = "; ".join(findings_items)
                    df.at[idx, findings_col] = updated_findings

                    report.append(f"Row {idx+2}: Added 'smokers_Palate' to 'Findings' and removed 'NAD' if present")
            elif choice == "D":
                if has_location:
                    df.at[idx, homo_location_col] = ""
                # if has_dimension:
                #     df.at[idx, homo_dimension_col] = ""
                report.append(f"Row {idx+2}: Deleted smokers_Palate fields since not in Findings")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped smokers_Palate vs Findings mismatch")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        elif has_finding and (not has_location):
            print(f"{Fore.YELLOW}Row {idx+2}: 'smokers_Palate' found in Findings but no fields filled")
            print(f"Findings: {findings_val}")
            choice = input("Enter (D) to delete 'smokers_Palate' from Findings, or (S) to skip: ").strip().upper()
            if choice == "D":
                updated = [f for f in findings_items if f != "smokers_Palate"]
                df.at[idx, findings_col] = "; ".join(updated)
                report.append(f"Row {idx+2}: Removed 'smokers_Palate' from 'Findings'")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped empty smokers_Palate fields despite finding in Findings")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")



    #     for side in ["Right", "Left"]:
    #         exam_col = reverse_map.get(f"Breast Examination {side} breast")
    #         abn_col = reverse_map.get(f"Abnormality location {side} breast")

    #         exam_val = row.get(exam_col, "")
    #         abn_val = row.get(abn_col, "")

    #         exam_items = [e.strip() for e in re.split(r"[;,]", str(exam_val)) if e.strip()]
    #         has_exam = pd.notna(exam_val) and len(exam_items) > 0
    #         is_exam_normal_only = exam_items == ["Normal"]
    #         has_abn = pd.notna(abn_val) and str(abn_val).strip() != ""
    #         has_abnormal_exam = has_exam and any(e for e in exam_items if e.lower() not in ["normal", "nipple discharge"])

    #         # LAYER 1: Screening mismatch
    #         if not has_breast_screening and (has_exam or has_abn):
    #             if pd.isna(screening_val) or str(screening_val).strip().lower() == "nan":
    #                 updated_items = ["Breast Cancer"]
    #             else:
    #                 updated_items = screening_items + ["Breast Cancer"]
    #             updated_screening = "; ".join(sorted(set(updated_items)))
    #             df.at[idx, screening_col] = updated_screening
    #             report.append(f"Row {idx+2}: Automatically added 'Breast Cancer' to 'Screening done for' due to {side} breast exam or abnormality.")
    #             # Update local state so further checks don't trigger again for same row
    #             has_breast_screening = True
    #             screening_items = updated_screening.split("; ")

    #         # CASE 1: Location exists, but exam is empty or only "Normal"
    #         if has_abn and (not has_exam or is_exam_normal_only):
    #             print(f"{Fore.YELLOW}Row {idx+2}: '{abn_col}' present, but '{exam_col}' is empty or 'Normal'")
    #             print(f"{exam_col}: {exam_val}")
    #             print(f"{abn_col}: {abn_val}")
    #             choice = input("Enter (D) to delete Abnormality Location, (S) to skip: ").strip().upper()
    #             if choice == "D":
    #                 df.at[idx, abn_col] = ""
    #                 report.append(f"Row {idx+2}: Deleted '{abn_col}' as exam was missing or only 'Normal'")
    #             elif choice == "S":
    #                 report.append(f"Row {idx+2}: Skipped Abnormality Location validation for {side} breast")
    #             else:
    #                 print(f"{Fore.RED}Invalid input. Skipping.")
    #                 report.append(f"Row {idx+2}: Invalid input — no change made for {abn_col}")

    #         # CASE 2: Abnormal exam, but location is missing
    #         elif has_exam and has_abnormal_exam and not has_abn:
    #             print(f"{Fore.YELLOW}Row {idx+2}: '{exam_col}' has abnormal finding but no '{abn_col}' specified")
    #             print(f"{exam_col}: {exam_val}")
    #             print(f"{abn_col}: {abn_val}")
    #             choice = input("Enter (D) to delete abnormal exam entry, (A) to mark exam as 'Normal', (S) to skip: ").strip().upper()
    #             if choice == "D":
    #                 df.at[idx, exam_col] = ""
    #                 report.append(f"Row {idx+2}: Deleted abnormal exam in '{exam_col}' due to missing location")
    #             elif choice == "A":
    #                 df.at[idx, exam_col] = "Normal"
    #                 report.append(f"Row {idx+2}: Changed abnormal exam in '{exam_col}' to 'Normal'")
    #             elif choice == "S":
    #                 report.append(f"Row {idx+2}: Skipped missing location warning for {side} breast exam")
    #             else:
    #                 print(f"{Fore.RED}Invalid input. Skipping.")
    #                 report.append(f"Row {idx+2}: Invalid input — no change made for {exam_col}")

    #     # LAYER 2: One side is normal, other side is abnormal with no location → suggest converting to normal
    #     if has_breast_screening:
    #         right_exam_col = reverse_map.get("Breast Examination Right breast")
    #         left_exam_col = reverse_map.get("Breast Examination Left breast")
    #         right_abn_col = reverse_map.get("Abnormality location Right breast")
    #         left_abn_col = reverse_map.get("Abnormality location Left breast")

    #         right_exam_val = row.get(right_exam_col, "")
    #         left_exam_val = row.get(left_exam_col, "")
    #         right_abn_val = row.get(right_abn_col, "")
    #         left_abn_val = row.get(left_abn_col, "")

    #         right_exam_items = [e.strip() for e in re.split(r"[;,]", str(right_exam_val)) if e.strip()]
    #         left_exam_items = [e.strip() for e in re.split(r"[;,]", str(left_exam_val)) if e.strip()]

    #         right_normal = right_exam_items == ["Normal"] and (pd.isna(right_abn_val) or str(right_abn_val).strip() == "")
    #         left_abnormal = len(left_exam_items) > 0 and any(e.lower() != "normal" for e in left_exam_items)
    #         left_abn_missing = pd.isna(left_abn_val) or str(left_abn_val).strip() == ""

    #         if right_normal and left_abnormal and left_abn_missing:
    #             print(f"{Fore.YELLOW}Row {idx+2}: Right breast is Normal with no abnormality, Left breast has abnormal exam but missing location")
    #             print(f"Right exam: {right_exam_val} | Left exam: {left_exam_val}")
    #             choice = input("Enter (M) to make Left exam 'Normal', (S) to skip: ").strip().upper()
    #             if choice == "M":
    #                 df.at[idx, left_exam_col] = "Normal"
    #                 report.append(f"Row {idx+2}: Set 'Breast Examination Left breast' to 'Normal'")
    #             elif choice == "S":
    #                 report.append(f"Row {idx+2}: Skipped abnormality correction for Left breast")
    #             else:
    #                 print(f"{Fore.RED}Invalid input. Skipping.")
    #                 report.append(f"Row {idx+2}: Invalid input — no change made to Left breast exam")

        # Cross-column validation for Breast Examination vs Abnormality Location with screening logic
    screening_col = reverse_map.get("Screening done for")

    for idx, row in df.iterrows():
        screening_val = row.get(screening_col, "")
        if pd.isna(screening_val) or str(screening_val).strip() == "":
            screening_items = []
        else:
            screening_items = [s.strip().title() for s in re.split(r"[;,]", str(screening_val)) if s.strip()]
        has_breast_screening = "Breast Cancer" in screening_items

        # 🔁 Now loop through Right and Left breasts for this row
        for side in ["Right", "Left"]:
            exam_col = reverse_map.get(f"Breast Examination {side} breast")
            abn_col = reverse_map.get(f"Abnormality location {side} breast")

            exam_val = row.get(exam_col, "")
            abn_val = row.get(abn_col, "")

            # Clean known combinations
            if isinstance(exam_val, str) and "axillary nodes palpable" in exam_val.lower() and "normal" in exam_val.lower():
                df.at[idx, exam_col] = "Axillary Nodes palpable"
                exam_val = "Axillary Nodes palpable"
                report.append(f"Row {idx+2}: Cleaned 'Normal, Axillary Nodes palpable' to 'Axillary Nodes palpable' in '{exam_col}'")

            exam_items = [e.strip() for e in re.split(r"[;,]", str(exam_val)) if e.strip()]
            has_exam = pd.notna(exam_val) and len(exam_items) > 0
            is_exam_normal_only = exam_items == ["Normal"]
            has_abn = pd.notna(abn_val) and str(abn_val).strip() != ""
            has_abnormal_exam = has_exam and any(
                e.lower() not in ["normal", "nipple discharge"] and "axillary nodes palpable" not in e.lower()
                for e in exam_items
            )
            has_axillary_only = (
                has_exam and
                all("axillary nodes palpable" in e.lower() for e in exam_items)
            )

            # LAYER 1: Screening mismatch
            if not has_breast_screening and (has_exam or has_abn):
                updated_items = screening_items + ["Breast Cancer"]
                updated_screening = "; ".join(sorted(set(updated_items)))
                df.at[idx, screening_col] = updated_screening
                report.append(f"Row {idx+2}: Automatically added 'Breast Cancer' to 'Screening done for' due to {side} breast exam or abnormality.")
                has_breast_screening = True
                screening_items = updated_screening.split("; ")

            # CASE 1: Location exists, but exam is empty or only "Normal"
            if has_abn and (not has_exam or is_exam_normal_only):
                print(f"{Fore.YELLOW}Row {idx+2}: '{abn_col}' present, but '{exam_col}' is empty or 'Normal'")
                print(f"{exam_col}: {exam_val}")
                print(f"{abn_col}: {abn_val}")
                choice = input("Enter (D) to delete Abnormality Location, (B) to delete both exam & location, (S) to skip: ").strip().upper()
                
                if choice == "D":
                    df.at[idx, abn_col] = ""
                    report.append(f"Row {idx+2}: Deleted '{abn_col}' as exam was missing or only 'Normal'")
                    
                elif choice == "B":
                    df.at[idx, abn_col] = ""
                    df.at[idx, exam_col] = ""
                    report.append(f"Row {idx+2}: Deleted both '{exam_col}' and '{abn_col}' as they conflicted")

                elif choice == "S":
                    report.append(f"Row {idx+2}: Skipped Abnormality Location validation for {side} breast")

                else:
                    print(f"{Fore.RED}Invalid input. Skipping.")
                    report.append(f"Row {idx+2}: Invalid input — no change made for {abn_col}")

            # CASE 2: Abnormal exam, but location is missing — with Thickening or Axillary exception
            elif has_exam and has_abnormal_exam and not has_abn:
                thickening_present = any("thickening" in e.lower() for e in exam_items)
                if has_axillary_only:
                    report.append(f"Row {idx+2}: 'Axillary Nodes palpable' present — skipping location requirement for {side} breast")
                elif thickening_present:
                    print(f"{Fore.YELLOW}Row {idx+2}: 'Thickening' present in {exam_col} but no abnormality location in {abn_col}")
                    choice = input("Enter (A) to add all quadrants, (S) to skip: ").strip().upper()
                    if choice == "A":
                        df.at[idx, abn_col] = "; ".join([
                            "Inner lower quadrant",
                            "Inner upper quadrant",
                            "Outer lower quadrant",
                            "Outer upper quadrant"
                        ])
                        report.append(f"Row {idx+2}: Added all quadrants to '{abn_col}' due to Thickening")
                    elif choice == "S":
                        report.append(f"Row {idx+2}: Skipped Thickening location suggestion for {side} breast")
                    else:
                        print(f"{Fore.RED}Invalid input. Skipping.")
                        report.append(f"Row {idx+2}: Invalid input — no change made to {abn_col}")
                else:
                    print(f"{Fore.YELLOW}Row {idx+2}: '{exam_col}' has abnormal finding but no '{abn_col}' specified")
                    print(f"{exam_col}: {exam_val}")
                    print(f"{abn_col}: {abn_val}")
                    choice = input("Enter (D) to delete abnormal exam entry, (A) to mark exam as 'Normal', (S) to skip: ").strip().upper()
                    if choice == "D":
                        df.at[idx, exam_col] = ""
                        report.append(f"Row {idx+2}: Deleted abnormal exam in '{exam_col}' due to missing location")
                    elif choice == "A":
                        df.at[idx, exam_col] = "Normal"
                        report.append(f"Row {idx+2}: Changed abnormal exam in '{exam_col}' to 'Normal'")
                    elif choice == "S":
                        report.append(f"Row {idx+2}: Skipped missing location warning for {side} breast exam")
                    else:
                        print(f"{Fore.RED}Invalid input. Skipping.")
                        report.append(f"Row {idx+2}: Invalid input — no change made for {exam_col}")


    nipple_discharge_col = reverse_map.get("Nipple discharge")
    right_exam_col = reverse_map.get("Breast Examination Right breast")
    left_exam_col = reverse_map.get("Breast Examination Left breast")

    for idx, row in df.iterrows():
        # Use pandas.isna() to correctly detect blank cells
        nipple_discharge_val = row.get(nipple_discharge_col, "")
        right_exam_val = row.get(right_exam_col, "")
        left_exam_val = row.get(left_exam_col, "")

        # Correctly check for real value in the nipple discharge column
        has_discharge_col = pd.notna(nipple_discharge_val) and str(nipple_discharge_val).strip().lower() not in ["", "nan"]

        # Process breast exam columns safely
        right_exam_items = []
        if pd.notna(right_exam_val):
            right_exam_items = [e.strip().title() for e in re.split(r"[;,]", str(right_exam_val)) if e.strip()]

        left_exam_items = []
        if pd.notna(left_exam_val):
            left_exam_items = [e.strip().title() for e in re.split(r"[;,]", str(left_exam_val)) if e.strip()]

        # Check if either breast exam contains "Nipple Discharge"
        right_has_discharge = "Nipple Discharge" in right_exam_items
        left_has_discharge = "Nipple Discharge" in left_exam_items

        # Rule 1: Nipple discharge present in column, but not in breast exams
        if has_discharge_col and not (right_has_discharge or left_has_discharge):
            print(f"{Fore.YELLOW}Row {idx+2}: 'Nipple discharge' is filled, but 'Nipple Discharge' not found in either breast exam.")
            print(f"Nipple discharge: {nipple_discharge_val}")
            print(f"{right_exam_col}: {right_exam_val}")
            print(f"{left_exam_col}: {left_exam_val}")
            choice = input("Enter (D) to delete Nipple Discharge, (A) to add to breast exam, (S) to skip: ").strip().upper()
            if choice == "D":
                df.at[idx, nipple_discharge_col] = ""
                report.append(f"Row {idx+2}: Deleted 'Nipple discharge' due to missing exam reference.")
            elif choice == "A":
                # Ask where to add
                side_choice = input("Add 'Nipple Discharge' to (R)ight, (L)eft, or (B)oth breasts? ").strip().upper()
                if side_choice in ("R", "B"):
                    updated = [e for e in right_exam_items if e != "Normal"]  # Remove 'Normal'
                    if "Nipple Discharge" not in updated:
                        updated.append("Nipple Discharge")
                    df.at[idx, right_exam_col] = "; ".join(updated)
                    report.append(f"Row {idx+2}: Added 'Nipple Discharge' to Right breast exam.")
                if side_choice in ("L", "B"):
                    updated = [e for e in left_exam_items if e != "Normal"]  # Remove 'Normal'
                    if "Nipple Discharge" not in updated:
                        updated.append("Nipple Discharge")
                    df.at[idx, left_exam_col] = "; ".join(updated)
                    report.append(f"Row {idx+2}: Added 'Nipple Discharge' to Left breast exam.")

        # Rule 2: Breast exam(s) mention Nipple Discharge but column is empty
        elif (right_has_discharge or left_has_discharge) and not has_discharge_col:
            print(f"{Fore.YELLOW}Row {idx+2}: Breast exam shows 'Nipple Discharge', but 'Nipple discharge' column is empty.")
            print(f"{right_exam_col}: {right_exam_val}")
            print(f"{left_exam_col}: {left_exam_val}")
            print(f"Nipple discharge: {nipple_discharge_val}")
            choice = input("Enter (D) to remove 'Nipple Discharge' from exams, (S) to skip: ").strip().upper()
            if choice == "D":
                if right_has_discharge:
                    updated = [e for e in right_exam_items if e != "Nipple Discharge"]
                    df.at[idx, right_exam_col] = "; ".join(updated)
                    report.append(f"Row {idx+2}: Removed 'Nipple Discharge' from Right breast exam.")
                if left_has_discharge:
                    updated = [e for e in left_exam_items if e != "Nipple Discharge"]
                    df.at[idx, left_exam_col] = "; ".join(updated)
                    report.append(f"Row {idx+2}: Removed 'Nipple Discharge' from Left breast exam.")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped missing 'Nipple discharge' column check.")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made to breast exams.")
            
        cleaned_file = file.replace(".xlsx", "_CLINICAL_CLEANED.xlsx")
        report_file = file.replace(".xlsx", "_CLINICAL_REPORT.txt")




    smear_col = reverse_map.get("Nipple discharge smear taken when indicated")
    right_exam_col = reverse_map.get("Breast Examination Right breast")
    left_exam_col = reverse_map.get("Breast Examination Left breast")

    for idx, row in df.iterrows():
        smear_val = str(row.get(smear_col, "")).strip().title()
        right_val_raw = row.get(right_exam_col)
        left_val_raw = row.get(left_exam_col)

        # Clean and handle missing values
        right_val = str(right_val_raw).strip().title() if pd.notna(right_val_raw) else ""
        left_val = str(left_val_raw).strip().title() if pd.notna(left_val_raw) else ""

        right_items = [e.strip().title() for e in re.split(r"[;,]", right_val) if e.strip()]
        left_items = [e.strip().title() for e in re.split(r"[;,]", left_val) if e.strip()]

        both_normal = right_items == ["Normal"] and left_items == ["Normal"]
        nipple_discharge_present = "Nipple Discharge" in right_items or "Nipple Discharge" in left_items

        # Case 1: Smear = Yes, but no nipple discharge in either breast OR both are normal
        if smear_val == "Yes":
            if not nipple_discharge_present or both_normal:
                print(f"{Fore.YELLOW}Row {idx+2}: 'Yes' in smear column but no 'Nipple Discharge' in breast exams.")
                print(f"{smear_col}: {smear_val}")
                print(f"{right_exam_col}: {right_val}")
                print(f"{left_exam_col}: {left_val}")
                choice = input("Enter (D) to delete smear entry, (S) to skip: ").strip().upper()
                if choice == "D":
                    df.at[idx, smear_col] = ""
                    report.append(f"Row {idx+2}: Deleted smear entry — no nipple discharge or both breasts normal")
                elif choice == "S":
                    report.append(f"Row {idx+2}: Skipped smear entry — user chose to skip")
                else:
                    print(f"{Fore.RED}Invalid input. Skipping.")
                    report.append(f"Row {idx+2}: Invalid input — no change made")

        # Case 2: Smear = No and both breasts are normal — auto skip
        elif smear_val == "No" and both_normal:
            report.append(f"Row {idx+2}: Smear is 'No' and breasts are normal — skipped")

        # Case 3: Smear is empty but discharge is present — prompt to add Yes/No
        elif smear_val == "" and nipple_discharge_present:
            print(f"{Fore.YELLOW}Row {idx+2}: 'Nipple Discharge' present but smear value is empty.")
            print(f"{right_exam_col}: {right_val}")
            print(f"{left_exam_col}: {left_val}")
            choice = input("Enter (Y) to add 'Yes', (N) to add 'No', (S) to skip: ").strip().upper()
            if choice == "Y":
                df.at[idx, smear_col] = "Yes"
                report.append(f"Row {idx+2}: Added 'Yes' to smear column")
            elif choice == "N":
                df.at[idx, smear_col] = "No"
                report.append(f"Row {idx+2}: Added 'No' to smear column")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped smear entry — user chose to skip")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        else:
            # Everything else — skip
            report.append(f"Row {idx+2}: Passed smear validation — no action needed")

    mammo_col = reverse_map.get("Advised bilateral screening mammography")
    usg_col = reverse_map.get("Advised bilateral screening ultrasound")

    for idx, row in df.iterrows():
        mammo_val = row.get(mammo_col, "")

        # ✅ Check for USG or Ultrasound patterns
        if isinstance(mammo_val, str) and re.search(r'\b(?:usg|ultrasound)\b', mammo_val, re.IGNORECASE):
            df.at[idx, usg_col] = "Yes"
            df.at[idx, mammo_col] = ""
            print(f"{Fore.CYAN}Row {idx+2}: Added 'Yes' to ultrasound from mammo entry and cleared mammo column")
            report.append(f"Row {idx+2}: Moved 'USG' indicator from mammo to ultrasound")

        # ✅ Normalize remaining valid mammo entries
        else:
            df.at[idx, mammo_col] = normalize_mammo_indication(mammo_val)     



    info_col = reverse_map.get("Information")
    screening_col = reverse_map.get("Screening done for")

    for idx, row in df.iterrows():
        info_val_raw = row.get(info_col, "")
        screening_val_raw = row.get(screening_col, "")

        # Normalize and clean entries
        info_val = str(info_val_raw).strip().title() if pd.notna(info_val_raw) else ""
        screening_val_clean = str(screening_val_raw).strip() if pd.notna(screening_val_raw) else ""

        # Handle valid entries only
        if screening_val_clean == "" or screening_val_clean.lower() == "nan":
            screening_items = []
        else:
            screening_items = [s.strip().title() for s in re.split(r"[;,]", screening_val_clean.replace(",", ";")) if s.strip()]

        cervical_present = "Cervical Cancer" in screening_items
        info_present = bool(info_val)

        # Case 1: Information is filled, but 'Cervical Cancer' is not in Screening done for — AUTO ADD
        if info_present and not cervical_present:
            updated_items = screening_items + ["Cervical Cancer"]
            updated_screening = "; ".join(sorted(set(updated_items)))  # Avoid duplicates
            df.at[idx, screening_col] = updated_screening
            report.append(f"Row {idx+2}: Automatically added 'Cervical Cancer' to screening column")

        # Case 2: Information is empty and 'Cervical Cancer' is also not in screening — skip
        elif not info_present and not cervical_present:
            report.append(f"Row {idx+2}: No 'Information', and 'Cervical Cancer' not in screening — passed")

        # All valid
        else:
            report.append(f"Row {idx+2}: Passed 'Information' validation — no action needed")

    info_col = reverse_map.get("Per Speculum ")
    screening_col = reverse_map.get("Screening done for")

    for idx, row in df.iterrows():
        info_val_raw = row.get(info_col, "")
        screening_val_raw = row.get(screening_col, "")

        # Normalize and clean entries
        info_val = str(info_val_raw).strip().title() if pd.notna(info_val_raw) else ""
        screening_val = str(screening_val_raw).strip()

        # Replace commas with semicolons before splitting
        screening_items = [s.strip().title() for s in re.split(r"[;,]", screening_val.replace(",", ";")) if s.strip()]
        cervical_present = "Cervical Cancer" in screening_items
        info_present = bool(info_val)

        # Case 1: Per Speculum  is filled, but 'Cervical Cancer' is not in Screening done for — AUTO ADD
        if info_present and not cervical_present:
            updated_items = screening_items + ["Cervical Cancer"]
            updated_screening = "; ".join(sorted(set(updated_items)))  # Avoid duplicates
            df.at[idx, screening_col] = updated_screening
            report.append(f"Row {idx+2}: Automatically added 'Cervical Cancer' to screening column")

        # Case 2: Per Speculum  is empty and 'Cervical Cancer' is also not in screening — skip
        elif not info_present and not cervical_present:
            report.append(f"Row {idx+2}: No 'Per Speculum ', and 'Cervical Cancer' not in screening — passed")

        # All valid
        else:
            report.append(f"Row {idx+2}: Passed 'Per Speculum ' validation — no action needed")



    

    reverse_map = {key.strip(): val for key, val in reverse_map.items()}
    htn_col = reverse_map.get("Hypertension present")
    kco_col = reverse_map.get("K/C/O [HTN]")

    # Defensive check
    if htn_col is None or kco_col is None:
        raise ValueError("Column mapping for 'Hypertension present' or 'K/C/O [HTN]' is missing.")

    for idx, row in df.iterrows():
        htn_val_raw = row.get(htn_col, "")
        kco_val_raw = row.get(kco_col, "")

        htn_val = str(htn_val_raw).strip().title() if pd.notna(htn_val_raw) else ""
        kco_val = str(kco_val_raw).strip() if pd.notna(kco_val_raw) else ""

        htn_is_yes = htn_val == "Yes"
        htn_is_no = htn_val == "No"
        kco_present = bool(kco_val)

        # Case 1: Hypertension = Yes but K/C/O is empty
        if htn_is_yes and not kco_present:
            print(f"{Fore.YELLOW}Row {idx+2}: 'Hypertension present' is 'Yes' but 'K/C/O [HTN]' is empty.")
            print(f"{htn_col}: {htn_val}")
            print(f"{kco_col}: {kco_val}")
            choice = input("Enter (C) to change to 'No', (S) to skip: ").strip().upper()
            if choice == "C":
                df.at[idx, htn_col] = "No"
                report.append(f"Row {idx+2}: Changed 'Hypertension present' to 'No' — KCO was empty")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped — user chose to skip")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        # Case 2: Hypertension = No but K/C/O has value
        elif htn_is_no and kco_present:
            print(f"{Fore.YELLOW}Row {idx+2}: 'Hypertension present' is 'No' but 'K/C/O [HTN]' has a value.")
            print(f"{htn_col}: {htn_val}")
            print(f"{kco_col}: {kco_val}")
            choice = input("Enter (C) to change to 'Yes', (S) to skip: ").strip().upper()
            if choice == "C":
                df.at[idx, htn_col] = "Yes"
                report.append(f"Row {idx+2}: Changed 'Hypertension present' to 'Yes' — KCO was present")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped — user chose to skip")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        else:
            report.append(f"Row {idx+2}: Passed 'Hypertension vs KCO' validation — no action needed")


    reverse_map = {key.strip(): val for key, val in reverse_map.items()}
    htn_col = reverse_map.get("Diabetes present")
    kco_col = reverse_map.get("K/C/O DM")

    # Defensive check
    if htn_col is None or kco_col is None:
        raise ValueError("Column mapping for 'Diabetes present' or 'K/C/O DM' is missing.")

    for idx, row in df.iterrows():
        htn_val_raw = row.get(htn_col, "")
        kco_val_raw = row.get(kco_col, "")

        htn_val = str(htn_val_raw).strip().title() if pd.notna(htn_val_raw) else ""
        kco_val = str(kco_val_raw).strip() if pd.notna(kco_val_raw) else ""

        htn_is_yes = htn_val == "Yes"
        htn_is_no = htn_val == "No"
        kco_present = bool(kco_val)

        # Case 1: Hypertension = Yes but K/C/O is empty
        if htn_is_yes and not kco_present:
            print(f"{Fore.YELLOW}Row {idx+2}: 'Diabetes present' is 'Yes' but 'K/C/O DM' is empty.")
            print(f"{htn_col}: {htn_val}")
            print(f"{kco_col}: {kco_val}")
            choice = input("Enter (C) to change to 'No', (S) to skip: ").strip().upper()
            if choice == "C":
                df.at[idx, htn_col] = "No"
                report.append(f"Row {idx+2}: Changed 'Diabetes present' to 'No' — KCO was empty")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped — user chose to skip")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        # Case 2: Hypertension = No but K/C/O has value
        elif htn_is_no and kco_present:
            print(f"{Fore.YELLOW}Row {idx+2}: 'Diabetes present' is 'No' but 'K/C/O DM' has a value.")
            print(f"{htn_col}: {htn_val}")
            print(f"{kco_col}: {kco_val}")
            choice = input("Enter (C) to change to 'Yes', (S) to skip: ").strip().upper()
            if choice == "C":
                df.at[idx, htn_col] = "Yes"
                report.append(f"Row {idx+2}: Changed 'Diabetes present' to 'Yes' — KCO was present")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped — user chose to skip")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        else:
            report.append(f"Row {idx+2}: Passed 'Hypertension vs KCO' validation — no action needed")


    reverse_map = {key.strip(): val for key, val in reverse_map.items()}
    htn_col = reverse_map.get("Cancer present")
    kco_col = reverse_map.get("K/C/O Cancer")

    # Defensive check
    if htn_col is None or kco_col is None:
        raise ValueError("Column mapping for 'Cancer present' or 'K/C/O Cancer' is missing.")

    for idx, row in df.iterrows():
        htn_val_raw = row.get(htn_col, "")
        kco_val_raw = row.get(kco_col, "")

        htn_val = str(htn_val_raw).strip().title() if pd.notna(htn_val_raw) else ""
        kco_val = str(kco_val_raw).strip() if pd.notna(kco_val_raw) else ""

        htn_is_yes = htn_val == "Yes"
        htn_is_no = htn_val == "No"
        kco_present = bool(kco_val)

        # Case 1: Hypertension = Yes but K/C/O is empty
        if htn_is_yes and not kco_present:
            print(f"{Fore.YELLOW}Row {idx+2}: 'Cancer present' is 'Yes' but 'K/C/O Cancer' is empty.")
            print(f"{htn_col}: {htn_val}")
            print(f"{kco_col}: {kco_val}")
            choice = input("Enter (C) to change to 'No', (S) to skip: ").strip().upper()
            if choice == "C":
                df.at[idx, htn_col] = "No"
                report.append(f"Row {idx+2}: Changed 'Cancer present' to 'No' — KCO was empty")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped — user chose to skip")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        # Case 2: Hypertension = No but K/C/O has value
        elif htn_is_no and kco_present:
            print(f"{Fore.YELLOW}Row {idx+2}: 'Cancer present' is 'No' but 'K/C/O Cancer' has a value.")
            print(f"{htn_col}: {htn_val}")
            print(f"{kco_col}: {kco_val}")
            choice = input("Enter (C) to change to 'Yes', (S) to skip: ").strip().upper()
            if choice == "C":
                df.at[idx, htn_col] = "Yes"
                report.append(f"Row {idx+2}: Changed 'Cancer present' to 'Yes' — KCO was present")
            elif choice == "S":
                report.append(f"Row {idx+2}: Skipped — user chose to skip")
            else:
                print(f"{Fore.RED}Invalid input. Skipping.")
                report.append(f"Row {idx+2}: Invalid input — no change made")

        else:
            report.append(f"Row {idx+2}: Passed 'Hypertension vs KCO' validation — no action needed")


    screening_col = reverse_map.get("Screening done for")
    findings_col = reverse_map.get("Findings")

    # Apply NAD only if 'Screening done for' contains 'Oral Cancer'
    def apply_nad_conditionally(row):
        findings = row.get(findings_col)
        screening = row.get(screening_col)

        # If findings is empty
        if pd.isna(findings) or str(findings).strip() == "":
            if pd.notna(screening):
                screening_items = [s.strip().upper() for s in re.split(r'[;,]', str(screening))]
                if "ORAL CANCER" in screening_items:
                    return "NAD"
        return findings

    screening_col = reverse_map.get("Screening done for")
    findings_col = reverse_map.get("Findings")

    def add_oral_cancer_if_finding(row):
        findings = row.get(findings_col)
        screening = row.get(screening_col)

        # Only act if there's a meaningful value in findings
        if pd.notna(findings) and str(findings).strip() != "":
            screening_items = []
            if pd.notna(screening):
                screening_items = [s.strip() for s in re.split(r'[;,]', str(screening)) if s.strip()]
            # Add Oral Cancer if not already present
            if "Oral Cancer" not in [s.title() for s in screening_items]:
                print(f"{Fore.LIGHTBLUE_EX}Row {row.name}: \"{findings}\" in findings, adding \"Oral Cancer\" to screening.{Style.RESET_ALL}")
                screening_items.append("Oral Cancer")
                return "; ".join(sorted(set(screening_items), key=str.casefold))
            else:
                return "; ".join(screening_items)
        return screening
    
    screening_col = reverse_map.get("Screening done for")
    findings_col = reverse_map.get("Findings")

    def add_general_check_only(row):
        findings = row.get(findings_col)
        screening = row.get(screening_col)

        findings_empty = pd.isna(findings) or str(findings).strip() == ""
        screening_empty = pd.isna(screening) or str(screening).strip() == ""

        if findings_empty and screening_empty:
            print(f"{Fore.LIGHTYELLOW_EX}Row {row.name}: Both findings and screening empty, adding \"General check only\" to screening.{Style.RESET_ALL}")
            return "General check only"
        
        return screening

    df[screening_col] = df.apply(add_general_check_only, axis=1)
    df[screening_col] = df.apply(add_oral_cancer_if_finding, axis=1)
    df[findings_col] = df.apply(apply_nad_conditionally, axis=1)
    # df[findings_col] = df[findings_col].apply(lambda x: "NAD" if pd.isna(x) or str(x).strip() == "" else x)
    df.rename(columns=column_map, inplace=True)
    df.to_excel(cleaned_file, index=False)
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("\n".join(report))


    print(f"{Fore.GREEN}Cleaned data saved to {cleaned_file}")
    print(f"{Fore.GREEN}Report saved to {report_file}")
    # validate_breast_fields(row, idx, df, reverse_map, report) 
if __name__ == "__main__":
    main()
