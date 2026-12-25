# Happiness survey: Builds a workbook of median values by gender and generation with live formulas.
# Data: The survey workbooks (Data-Cleaned.xlsx and the ANOVA and gender sheets) in a data/ folder.

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.utils import get_column_letter as CL
r=pd.read_excel('data/ABABABA.xlsx',header=None)
df=r.iloc[3:].reset_index(drop=True)
cols=list(range(8))+[13,14,15]
N=df[cols].apply(pd.to_numeric)
gen=df[16].str.extract(r'^(Baby Boomer|Gen X|Gen Z|Millennial)')[0]; gender=df[17]
heads=['Self-awareness (Q1,Q2)','Equanimity (Q3,Q4)','Non-attached action (Q5,Q6)','Dharma, Values and Purpose (Q7,Q8)','Mastery of Mind (Q9,Q10)',
 'Connection, Compassion, Service (Q11,Q12)','Nature and Quality of Happiness (Q13,Q14)','Response, treatment towards others (Q15,Q16)','Q22','Q23','Q24']
F=lambda **k: Font(**{'name':'Arial','size':10,**k})
thin=Side(style='thin',color='999999'); bd=Border(left=thin,right=thin,top=thin,bottom=thin)
wb=Workbook(); ws=wb.active; ws.title='Median Tables'
dt=wb.create_sheet('Data')
# Data sheet
dh=['Respondent']+heads+['Generation','Gender']
for j,h in enumerate(dh,1):
    c=dt.cell(row=1,column=j,value=h); c.font=F(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F3864'); c.alignment=Alignment(wrap_text=True,horizontal='center',vertical='center')
for i in range(len(df)):
    dt.cell(row=i+2,column=1,value=i+1).font=F()
    for j,v in enumerate(N.iloc[i].tolist()): dt.cell(row=i+2,column=2+j,value=float(v)).font=F(color='0000FF')
    dt.cell(row=i+2,column=13,value=gen.iloc[i]).font=F(color='0000FF'); dt.cell(row=i+2,column=14,value=gender.iloc[i]).font=F(color='0000FF')
E=len(df)+1
for j,w in enumerate([11]+[14]*11+[14,10],1): dt.column_dimensions[CL(j)].width=w
dt.row_dimensions[1].height=58; dt.freeze_panes='B2'
# Median tables
def table(r0,title,groups,col):
    ws.cell(row=r0,column=1,value=title).font=F(bold=True,size=12)
    hr=r0+1
    for j,h in enumerate(['Group','n']+heads,1):
        c=ws.cell(row=hr,column=j,value=h); c.font=F(bold=True); c.alignment=Alignment(wrap_text=True,horizontal='center',vertical='center'); c.border=bd
        c.fill=PatternFill('solid',fgColor='FFFF00' if 3<=j<=10 else ('1F3864' if j>=11 else 'D9D9D9'))
        if j>=11: c.font=F(bold=True,color='FFFFFF')
    ws.row_dimensions[hr].height=58
    rr=hr+1
    for label,key in groups+[('Overall',None)]:
        ws.cell(row=rr,column=1,value=label).font=F(bold=(key is None))
        crit=f'Data!${col}$2:${col}${E}'
        ws.cell(row=rr,column=2,value=f'=COUNTIF({crit},"{key}")' if key else f'=COUNT(Data!$B$2:$B${E})')
        for j in range(11):
            dc=CL(2+j); ref=f'{CL(3+j)}{rr}'
            if key:
                ws[ref]=ArrayFormula(ref,f'=MEDIAN(IF({crit}="{key}",Data!${dc}$2:${dc}${E}))')
            else:
                ws[ref]=f'=MEDIAN(Data!${dc}$2:${dc}${E})'
        for j in range(1,14):
            c=ws.cell(row=rr,column=j); c.border=bd
            if j>1: c.alignment=Alignment(horizontal='center'); c.font=F(bold=(key is None)); c.number_format='General'
        rr+=1
    return rr
nr=table(1,'Table 1: Median values by gender',[('Male','Male'),('Female','Female')],'N')
nr=table(nr+2,'Table 2: Median values by generation',[('Baby Boomer (1946–1964)','Baby Boomer'),('Gen X (1965–1980)','Gen X'),('Millennial (1981–1996)','Millennial'),('Gen Z (1997–2012)','Gen Z')],'M')
ws.cell(row=nr+1,column=1,value='Notes: medians calculated live from the Data sheet (97 respondents, source ABABABA.xlsx). Gender and generation medians use MEDIAN(IF()) array formulas. Millennial n = 26 is even, so a median can fall between two values (e.g. 4.25).').font=F(italic=True,size=9)
ws.column_dimensions['A'].width=24; ws.column_dimensions['B'].width=6
for j in range(3,14): ws.column_dimensions[CL(j)].width=13
ws.freeze_panes='B1'
wb.save('outputs/Median_Values_by_Gender_and_Generation.xlsx'); print('saved')
