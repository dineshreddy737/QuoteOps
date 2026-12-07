import io
import os
import unittest
from unittest.mock import patch
from reportlab.pdfgen import canvas
from quote_extraction import extract_pdf


def pdf_with_lines(lines):
    out=io.BytesIO(); c=canvas.Canvas(out); y=800
    for line in lines:
        c.drawString(40,y,line); y-=20
    c.save(); return out.getvalue()

class ExtractionTests(unittest.TestCase):
    def test_rule_parser_provides_evidence_and_missing_bag_weight(self):
        result=extract_pdf(pdf_with_lines(['Supplier: C', 'Product: rice', 'Quantity: 10 bags', 'Price: INR 1000 per bag','Shipping: INR 500','Delivery: 6 days','Currency: INR','Tax: inclusive']))
        self.assertEqual(result['fields']['unit']['value'], 'bag')
        self.assertEqual(result['fields']['price']['page'],1)
        self.assertNotIn('bag_weight_kg',result['fields'])
        self.assertTrue(any('bag_weight_kg' in x for x in result['warnings']))
    def test_ai_evidence_must_be_real_and_contain_value(self):
        fake={'shipping':{'value':'0','page':1,'snippet':'Shipping: 0'},'product':{'value':'rice','page':1,'snippet':'Product: rice'}}
        with patch.dict(os.environ, {'OPENAI_API_KEY':'test'}), patch('quote_extraction.ai_extract',return_value=fake):
            result=extract_pdf(pdf_with_lines(['Product: rice']), True)
        self.assertNotIn('shipping',result['fields'])
    def test_scanned_or_empty_pdf_stays_for_review(self):
        result=extract_pdf(pdf_with_lines([]))
        self.assertEqual(result['fields'],{})
        self.assertIn('No readable text',result['warnings'][0])
    def test_invalid_document(self):
        with self.assertRaises(ValueError): extract_pdf(b'not a pdf')

if __name__=='__main__': unittest.main()
