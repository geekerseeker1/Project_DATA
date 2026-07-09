import sys
import os
import re
import json
import pandas as pd
import numpy as np

def parse_arguments():
    if len(sys.argv) != 4:
        print("Usage: python prepare_dailymed_csv.py <input_csv> <output_csv> <validation_json>")
        sys.exit(1)
    return sys.argv[1], sys.argv[2], sys.argv[3]

def extract_id_from_url(url):
    if pd.isna(url) or not isinstance(url, str):
        return np.nan
    url_str = url.strip()
    if not url_str:
        return np.nan

    match = re.search(r'([^/]+)/?$', url_str)
    if match:
        return match.group(1)
    return np.nan

def clean_text_field(text):
    if pd.isna(text) or not isinstance(text, str):
        return ""

    text_cleaned = re.sub(r'[\s\t\n\r]+', ' ', text)
    return text_cleaned.strip()

def clean_multi_value_field(val):
    if pd.isna(val) or not isinstance(val, str):
        return ""

    parts = val.split('|')
    seen = set()
    cleaned_parts = []
    for p in parts:
        trimmed = p.strip()
        if trimmed and trimmed not in seen:
            seen.add(trimmed)
            cleaned_parts.append(trimmed)
    return "|".join(cleaned_parts)

def main():
    input_path, output_path, json_path = parse_arguments()

    if not os.path.exists(input_path):
        print(f"Error: Input file '{input_path}' does not exist.")
        sys.exit(1)
    try:
        
        df_raw = pd.read_csv(input_path, skip_blank_lines=False)
        input_row_count = len(df_raw)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        sys.exit(1)

    completely_empty_mask = df_raw.isnull().all(axis=1)
    empty_rows_removed = int(completely_empty_mask.sum())
    df = df_raw[~completely_empty_mask].copy()

    duplicate_mask = df.duplicated(keep='first')
    duplicate_rows_removed = int(duplicate_mask.sum())
    df = df[~duplicate_mask].copy()

   
    expected_inputs = [
        'umis', 'label', 'labels', 'section', 'text', 
        'setID', 'header_id', 'subheader', 'classLabels', 'basisofStrengths'
    ]
    for col in expected_inputs:
        if col not in df.columns:
            df[col] = np.nan

    df['text_clean'] = df['text'].apply(clean_text_field)


    df['umls_cui'] = df['umis'].apply(extract_id_from_url)
    df['section_id'] = df['section'].apply(extract_id_from_url)
    df['set_id'] = df['setID'].apply(extract_id_from_url)
    df['header_code'] = df['header_id'].apply(extract_id_from_url)
    df['basis_of_strength_id'] = df['basisofStrengths'].apply(extract_id_from_url)

    df['labels_clean'] = df['labels'].apply(clean_multi_value_field)
    df['class_labels_clean'] = df['classLabels'].apply(clean_multi_value_field)

    rows_missing_umls = 0
    rows_missing_label = 0
    rows_missing_section = 0
    rows_missing_setid = 0
    rows_missing_header_id = 0
    rows_missing_text = 0
    valid_row_count = 0
    invalid_row_count = 0

    is_valid_list = []
    quality_issues_list = []

    for idx, row in df.iterrows():
        issues = []
        
        
        if pd.isna(row['umls_cui']) or str(row['umls_cui']).strip() == "":
            issues.append("missing_umls")
            rows_missing_umls += 1
            
       
        if pd.isna(row['label']) or str(row['label']).strip() == "":
            issues.append("missing_label")
            rows_missing_label += 1
            
        
        if pd.isna(row['section_id']) or str(row['section_id']).strip() == "":
            issues.append("missing_section")
            rows_missing_section += 1
            
       
        if pd.isna(row['set_id']) or str(row['set_id']).strip() == "":
            issues.append("missing_setID")
            rows_missing_setid += 1
            
        
        if pd.isna(row['header_code']) or str(row['header_code']).strip() == "":
            issues.append("missing_header_id")
            rows_missing_header_id += 1
            
        
        if not row['text_clean'] or len(row['text_clean']) < 10:
            issues.append("short_text")
            rows_missing_text += 1

        if issues:
            is_valid_list.append(False)
            quality_issues_list.append("; ".join(issues))
            invalid_row_count += 1
        else:
            is_valid_list.append(True)
            quality_issues_list.append("valid")
            valid_row_count += 1

    df['is_valid'] = is_valid_list
    df['quality_issues'] = quality_issues_list


    if 'basisofStrengths' in df.columns:
        df = df.rename(columns={'basisofStrengths': 'basisOfStrengths'})

    output_columns = [
        'umis', 'umls_cui', 'label', 'labels', 'labels_clean', 
        'section', 'section_id', 'setID', 'set_id', 'header_id', 
        'header_code', 'subheader', 'classLabels', 'class_labels_clean', 
        'basisOfStrengths', 'basis_of_strength_id', 'text', 'text_clean', 
        'is_valid', 'quality_issues'
    ]
    
    # Filter output columns keeping only requested ones that exist
    final_cols = [c for c in output_columns if c in df.columns]
    df.to_csv(output_path, index=False)

    # Task 8: Generate a Validation Report
    unique_umls_cuis = int(df['umls_cui'].dropna().nunique())
    unique_section_ids = int(df['section_id'].dropna().nunique())
    unique_drug_labels = int(df['label'].dropna().nunique())
    output_row_count = len(df)

    report = {
        "input row count": input_row_count,
        "output row count": output_row_count,
        "empty rows removed": empty_rows_removed,
        "duplicate rows removed": duplicate_rows_removed,
        "rows with missing UMLS": rows_missing_umls,
        "rows with missing label": rows_missing_label,
        "rows with missing section": rows_missing_section,
        "rows with missing setID": rows_missing_setid,
        "rows with missing header_id": rows_missing_header_id,
        "rows with empty or short text": rows_missing_text,
        "valid row count": valid_row_count,
        "invalid row count": invalid_row_count,
        "number of unique UMLS CUIs": unique_umls_cuis,
        "number of unique section IDs": unique_section_ids,
        "number of unique drug labels": unique_drug_labels
    }

    with open(json_path, 'w') as f:
        json.dump(report, f, indent=4)

if __name__ == "__main__":
    main()

