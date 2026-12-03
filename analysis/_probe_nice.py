
import sys, itertools
sys.path.insert(0, ".")
from evidence_release import workbook_rows
gen = workbook_rows("../data_imports/NICE/acute_oral.xlsx", "Data")
for i, row in enumerate(itertools.islice(gen, 8)):
    print(i, len(row), row[:50])
