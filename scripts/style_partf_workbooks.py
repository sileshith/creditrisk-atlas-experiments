"""Style and annotate newly authored embedded worksheets without changing data."""
import io
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

X='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
ET.register_namespace('',X)


def style(path,family):
    result=io.BytesIO()
    with zipfile.ZipFile(path) as package,zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED) as output:
        for item in package.infolist():
            data=package.read(item)
            if item.filename.endswith('.xlsx'):
                buf=io.BytesIO()
                with zipfile.ZipFile(io.BytesIO(data)) as book,zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as target:
                    for entry in book.infolist():
                        cell=book.read(entry)
                        if entry.filename=='xl/styles.xml':
                            root=ET.fromstring(cell)
                            for font in root.findall(f'.//{{{X}}}font'):
                                name=font.find(f'{{{X}}}name')
                                if name is None:name=ET.SubElement(font,f'{{{X}}}name')
                                name.set('val',family)
                            cell=ET.tostring(root,encoding='utf-8',xml_declaration=True)
                        if entry.filename.startswith('xl/worksheets/sheet') and entry.filename.endswith('.xml'):
                            root=ET.fromstring(cell);sheet=root.find(f'{{{X}}}sheetData')
                            last=max(int(r.get('r')) for r in sheet)
                            row=ET.SubElement(sheet,f'{{{X}}}row',{'r':str(last+2)})
                            c=ET.SubElement(row,f'{{{X}}}c',{'r':'A'+str(last+2),'t':'inlineStr'})
                            t=ET.SubElement(ET.SubElement(c,f'{{{X}}}is'),f'{{{X}}}t')
                            t.text='Source: Frozen cohort bridge distributions.csv and Part C model_summary.csv. See slide speaker notes for exact population and calculations. Percentages use valid-value or registered evaluation denominators.'
                            cell=ET.tostring(root,encoding='utf-8',xml_declaration=True)
                        target.writestr(entry,cell)
                data=buf.getvalue()
            output.writestr(item,data)
    Path(path).write_bytes(result.getvalue())


if __name__=='__main__':style(sys.argv[1],sys.argv[2])
