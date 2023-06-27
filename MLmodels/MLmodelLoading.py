import pickle
import os
from pdfFeatureExtracter.pdfTofeatures import feature_extraction

# Define the path to the saved model
model_pdfPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rf_classifierPDF.pkl')

# Load the saved model
with open(model_pdfPath, 'rb') as file:
    model_pdf = pickle.load(file)

def scanpdf(file):
    """
    Scans a PDF file for malware using a trained model.
    
    Parameters:
        file (str): The path to the PDF file to be scanned.
    
    Returns:
        str: The prediction result indicating whether the file is clean or contains malware.
    """
    # Extract features from the PDF file
    features = feature_extraction(file)
    
    # Make the prediction using the loaded model
    prediction = model_pdf.predict(features)
    
    # Convert the prediction to a string representation
    result = str(prediction)
    
    return result
