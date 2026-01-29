import matplotlib
import pandas as pd # for export to excel
import reportlab 

from reportlab.lib.pagesizes import A4 
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image 
from reportlab.lib import colors
from reportlab.lib import getSampleStyleSheet 
import matplotlib.pyplot as plt

def generate_pdf_dashboard (df, output_path="NBIT_Test_Export_Report")