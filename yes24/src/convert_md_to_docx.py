"""
YES24 베스트셀러 1,000대 도서 탐색적 데이터 분석(EDA) 보고서 마크다운 파일(EDA_Report.md)을
Word 문서(.docx)로 정밀하게 변환하기 위한 파이썬 스크립트입니다.
BeautifulSoup를 사용해 마크다운에서 변환된 HTML 구조를 탐색하고,
python-docx API를 사용하여 정렬된 스타일, 테두리, 배경색 및 이미지를 포함하는
전문적이고 미려한 레이아웃의 DOCX 문서를 생성합니다.
"""

import os
import re
from bs4 import BeautifulSoup, NavigableString, Tag

import markdown
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, hex_color):
    """셀의 배경색을 설정합니다."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """셀의 내부 여백(padding)을 DXA 단위로 설정합니다. (1 pt = 20 dxa)"""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for margin_name, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{margin_name}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="CCCCCC", sz="4", val="single"):
    """테이블의 모든 셀 테두리를 얇은 회색으로 설정합니다."""
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    
    # 상하좌우 및 내부 격자선 설정
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), val)
        border.set(qn('w:sz'), sz)
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), color)
        tblBorders.append(border)
    tblPr.append(tblBorders)

def add_hyperlink(paragraph, url, text, color="0000EE", underline=True):
    """단락 내에 하이퍼링크를 추가합니다."""
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)
    
    new_run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    
    if color:
        c = OxmlElement('w:color')
        c.set(qn('w:val'), color)
        rPr.append(c)
    if underline:
        u = OxmlElement('w:u')
        u.set(qn('w:val'), 'single')
        rPr.append(u)
        
    new_run.append(rPr)
    text_node = OxmlElement('w:t')
    text_node.text = text
    new_run.append(text_node)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return hyperlink

def process_inline_tags(paragraph, element, font_name="맑은 고딕", size_pt=10.5, color_rgb=(51,51,51)):
    """단락 내부의 인라인 태그(strong, em, a, text 등)를 처리하여 서식을 적용합니다."""
    for child in element.children:
        if isinstance(child, NavigableString):
            if child.strip() == "" and len(element.contents) > 1:
                # 불필요한 빈 텍스트 무시
                continue
            run = paragraph.add_run(str(child))
            run.font.name = font_name
            run.font.size = Pt(size_pt)
            run.font.color.rgb = RGBColor(*color_rgb)
        elif isinstance(child, Tag):
            if child.name in ['strong', 'b']:
                run = paragraph.add_run()
                run.bold = True
                run.font.name = font_name
                run.font.size = Pt(size_pt)
                run.font.color.rgb = RGBColor(*color_rgb)
                # 재귀적으로 굵은 글씨 내부의 텍스트 추가
                run.text = child.get_text()
            elif child.name in ['em', 'i']:
                run = paragraph.add_run()
                run.italic = True
                run.font.name = font_name
                run.font.size = Pt(size_pt)
                run.font.color.rgb = RGBColor(*color_rgb)
                run.text = child.get_text()
            elif child.name == 'a':
                url = child.get('href', '')
                text = child.get_text()
                add_hyperlink(paragraph, url, text)
            elif child.name == 'code':
                run = paragraph.add_run(child.get_text())
                run.font.name = "Consolas"
                run.font.size = Pt(size_pt - 0.5)
                run.font.color.rgb = RGBColor(199, 37, 78) # 소스 코드 인라인 강조 색상 (자주색)
            else:
                # 기타 다른 인라인 태그는 텍스트만 추출
                run = paragraph.add_run(child.get_text())
                run.font.name = font_name
                run.font.size = Pt(size_pt)
                run.font.color.rgb = RGBColor(*color_rgb)

def convert_md_to_docx(md_path, docx_path):
    # 1. 마크다운 파일 읽기
    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()

    # 2. Markdown -> HTML 변환 (테이블 및 다양한 확장 지원)
    html = markdown.markdown(md_text, extensions=['tables', 'fenced_code', 'nl2br'])
    
    # 3. HTML 파싱
    soup = BeautifulSoup(html, 'html.parser')
    
    # 4. DOCX Document 초기화
    doc = Document()
    
    # 여백 설정 (1인치 = 1440 dxa = 72 pt)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # 맑은 고딕 기본 폰트 적용 설정
    style = doc.styles['Normal']
    font = style.font
    font.name = '맑은 고딕'
    font.size = Pt(10.5)
    font.color.rgb = RGBColor(51, 51, 51) # 약간 짙은 회색
    
    base_dir = os.path.dirname(md_path)

    # 블록 태그 처리 루프
    for element in soup.children:
        if not isinstance(element, Tag):
            continue
            
        if element.name == 'h1':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(element.get_text())
            run.bold = True
            run.font.size = Pt(20)
            run.font.color.rgb = RGBColor(15, 76, 129) # 클래식 블루
            
            # 주석선 느낌의 하단 테두리를 문단 아래 추가하기 위해 구분선 추가
            p_line = doc.add_paragraph()
            p_line.paragraph_format.space_after = Pt(12)
            run_line = p_line.add_run("━" * 40)
            run_line.font.size = Pt(8)
            run_line.font.color.rgb = RGBColor(200, 200, 200)

        elif element.name == 'h2':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(element.get_text())
            run.bold = True
            run.font.size = Pt(14)
            run.font.color.rgb = RGBColor(27, 54, 93) # 다크 블루

        elif element.name == 'h3':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(element.get_text())
            run.bold = True
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(60, 60, 60)

        elif element.name == 'p':
            # 문단 안에 이미지(img)가 들어있는지 확인
            img_tag = element.find('img')
            if img_tag:
                img_src = img_tag.get('src')
                # 상대 경로 결합
                img_full_path = os.path.join(base_dir, img_src)
                if os.path.exists(img_full_path):
                    # 이미지 추가
                    # 가로 폭을 문서 폭에 맞추어 적절한 크기(예: 5.5인치)로 추가
                    doc.add_picture(img_full_path, width=Inches(5.5))
                    
                    # 이미지 캡션 추가
                    caption_text = img_tag.get('alt', '이미지')
                    p_cap = doc.add_paragraph()
                    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_cap.paragraph_format.space_before = Pt(4)
                    p_cap.paragraph_format.space_after = Pt(12)
                    run_cap = p_cap.add_run(f"[그림] {caption_text}")
                    run_cap.font.size = Pt(9)
                    run_cap.italic = True
                    run_cap.font.color.rgb = RGBColor(120, 120, 120)
                else:
                    print(f"이미지를 찾을 수 없습니다: {img_full_path}")
            else:
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.line_spacing = 1.2
                process_inline_tags(p, element)

        elif element.name == 'blockquote':
            # 블록인용구 처리. [!NOTE] 등의 경고 표시가 포함될 수 있음.
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4)
            p.paragraph_format.right_indent = Inches(0.4)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.1
            
            # 인용문 배경 스타일링 (파이썬-docx 문단 배경 지정은 XML 조작 필요)
            pPr = p._p.get_or_add_pPr()
            shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F6F9"/>') # 아주 연한 회색 배경
            pPr.append(shd)
            
            # 왼쪽 테두리 선 추가
            pBdr = OxmlElement('w:pBdr')
            leftBdr = OxmlElement('w:left')
            leftBdr.set(qn('w:val'), 'single')
            leftBdr.set(qn('w:sz'), '24') # 3pt 두께
            leftBdr.set(qn('w:space'), '12')
            leftBdr.set(qn('w:color'), '0F4C81') # 클래식 블루 칼라 테두리
            pBdr.append(leftBdr)
            pPr.append(pBdr)
            
            # 본문 채우기 (inline 태그 파싱 포함)
            process_inline_tags(p, element, size_pt=9.5, color_rgb=(70, 80, 95))

        elif element.name in ['ul', 'ol']:
            # 리스트 처리
            is_ordered = (element.name == 'ol')
            for index, li in enumerate(element.find_all('li', recursive=False)):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.left_indent = Inches(0.25)
                
                # 리스트 글머리 기호 수동 지정 (docx-js 가이드라인 준수: 유니코드 글머리 기호 사용 지양)
                # Word의 기본 스타일 'List Bullet' / 'List Number'를 사용하면 알아서 들여쓰기와 글머리가 지정됩니다.
                if is_ordered:
                    run_num = p.add_run(f"{index + 1}.  ")
                    run_num.bold = True
                else:
                    run_bullet = p.add_run("•  ")
                    run_bullet.bold = True
                    
                process_inline_tags(p, li)

        elif element.name == 'table':
            # 테이블 처리
            rows_tags = element.find_all('tr')
            if not rows_tags:
                continue
            
            # 행과 열의 최대 수 계산
            num_rows = len(rows_tags)
            num_cols = max(len(row.find_all(['td', 'th'])) for row in rows_tags)
            
            table = doc.add_table(rows=num_rows, cols=num_cols)
            table.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_table_borders(table, color="CCCCCC")
            
            # 테이블 폭 자동 맞춤 해제하여 명시적으로 폭 부여
            table.autofit = False
            
            # 사용 가능한 본문 너비: 8.5" - 2" = 6.5"
            total_width_inches = 6.5
            col_width = Inches(total_width_inches / num_cols)
            
            for row_idx, row_tag in enumerate(rows_tags):
                cells_tags = row_tag.find_all(['td', 'th'])
                row = table.rows[row_idx]
                
                # 각 셀 설정
                for col_idx, cell_tag in enumerate(cells_tags):
                    # 만약 열 인덱스가 테이블 열 크기를 초과하면 무시
                    if col_idx >= num_cols:
                        break
                        
                    cell = row.cells[col_idx]
                    cell.width = col_width
                    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                    
                    # 셀의 내부 여백(padding) 설정: top/bottom=100 dxa (5pt), left/right=150 dxa (7.5pt)
                    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
                    
                    # 헤더 셀 처리 (th인 경우 배경색 및 굵은 글씨 지정)
                    is_header = (cell_tag.name == 'th' or row_idx == 0)
                    if is_header:
                        set_cell_background(cell, "EAEFF5") # 아주 연한 회색블루
                        
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.1
                    
                    # 헤더는 가운데 정렬, 본문은 내용에 따라 왼쪽 또는 오른쪽 정렬
                    if is_header:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        process_inline_tags(p, cell_tag, size_pt=9.5, color_rgb=(15, 76, 129))
                        # 헤더 글자 굵게 처리
                        for run in p.runs:
                            run.bold = True
                    else:
                        # 숫자가 들어있는 셀은 우측 정렬
                        txt = cell_tag.get_text().strip()
                        # 예: 27,000 또는 941 또는 7.72664 등의 숫자 포맷 패턴 체크
                        if re.match(r'^[-+]?[0-9,.]+%?$', txt):
                            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                        else:
                            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                        process_inline_tags(p, cell_tag, size_pt=9.0)

            # 테이블 뒤 여백 확보를 위한 빈 문단 추가
            p_after = doc.add_paragraph()
            p_after.paragraph_format.space_before = Pt(6)
            p_after.paragraph_format.space_after = Pt(6)

        elif element.name == 'hr':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(12)
            run = p.add_run("━" * 50)
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(210, 210, 210)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 5. 파일 저장
    doc.save(docx_path)
    print(f"성공적으로 변환 완료: {docx_path}")

if __name__ == '__main__':
    # 테스트 변환 경로 설정
    import sys
    # 현재 작업 디렉토리 기준 상대 경로로 yes24 디렉토리를 찾아 수행
    md_file = "yes24/EDA_Report.md"
    docx_file = "yes24/EDA_Report.docx"
    
    if os.path.exists(md_file):
        convert_md_to_docx(md_file, docx_file)
    else:
        print(f"에러: {md_file} 파일이 존재하지 않습니다.")
