import pypdfium2 as pdf
a=pdf.PdfDocument('/path/to/home/Documents/BINF 4003/DSM 5 TR.pdf')
with open('dsmall','w') as f:
 for i in range(0,1100):
  s=a[i].get_textpage().get_text_range()
  if 'Glossary of Technical' in s or 'alogia' in s.lower() or 'depersonalization' in s.lower(): print(i+1,s[:44])
  print(i+1,' '.join(s.split()),file=f)
