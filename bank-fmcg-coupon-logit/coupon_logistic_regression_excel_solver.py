# In-vehicle coupon acceptance: logistic regression fitted in Excel with Solver (MLE).
# Builds the Solver-ready workbook (dummy columns, logit, probability, log-likelihood,
# coefficient row). After Solver is run in Excel, reads the fitted coefficients back and adds
# predicted class, a confusion matrix, metrics and the false negative rate.
# Input: data/In_vehicle_coupon.xlsx, sheet Data+Clean. Output: Coupon_Logistic_Regression.xlsx

# =====================================================================
# =====================================================================
import pandas as pd

df = pd.read_excel('data/In_vehicle_coupon.xlsx', sheet_name='Data+Clean')
print("Before drop:", df.shape)
df_clean = df.dropna(subset=['Bar','CoffeeHouse']).reset_index(drop=True)
print("After drop:", df_clean.shape)
df_clean.to_csv('clean_data.csv', index=False)
print(df_clean.head())

# =====================================================================
# =====================================================================
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

df = pd.read_csv('clean_data.csv')

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Logistic Regression"

# Styles
header_font = Font(name='Arial', bold=True, color='FFFFFF')
header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
input_font = Font(name='Arial', color='0000FF')
label_font = Font(name='Arial', bold=True)
normal_font = Font(name='Arial')
coef_fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
thin = Side(style='thin', color='BFBFBF')
border = Border(left=thin, right=thin, top=thin, bottom=thin)

# ---- Raw columns + dummy columns headers ----
raw_cols = ['time','coupon','expiration','Bar','CoffeeHouse','Y']
dummy_cols = [
    'coupon_CoffeeHouse','coupon_CarryOut','coupon_Bar','coupon_Rest20to50',   # baseline: Restaurant(<20)
    'expiration_1d',                                                          # baseline: 2h
    'time_10AM','time_6PM','time_2PM','time_10PM',                            # baseline: 7AM
    'Bar_less1','Bar_1to3','Bar_4to8','Bar_gt8',                              # baseline: never
    'CoffeeHouse_less1','CoffeeHouse_1to3','CoffeeHouse_4to8','CoffeeHouse_gt8' # baseline: never
]
calc_cols = ['Logit_X','Exp_X','Probability_p','LogLikelihood']

all_headers = raw_cols + dummy_cols + calc_cols

for j, h in enumerate(all_headers, start=1):
    c = ws.cell(row=1, column=j, value=h)
    c.font = header_font
    c.fill = header_fill
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    c.border = border

ws.freeze_panes = 'A2'

# Column index map
col_idx = {h: i+1 for i, h in enumerate(all_headers)}
n = len(df)

for i, row in df.iterrows():
    r = i + 2
    ws.cell(row=r, column=col_idx['time'], value=row['time']).font = normal_font
    ws.cell(row=r, column=col_idx['coupon'], value=row['coupon']).font = normal_font
    ws.cell(row=r, column=col_idx['expiration'], value=row['expiration']).font = normal_font
    ws.cell(row=r, column=col_idx['Bar'], value=row['Bar']).font = normal_font
    ws.cell(row=r, column=col_idx['CoffeeHouse'], value=row['CoffeeHouse']).font = normal_font
    ws.cell(row=r, column=col_idx['Y'], value=int(row['Y'])).font = normal_font

    B, C, D, E = col_idx['coupon'], col_idx['expiration'], col_idx['Bar'], col_idx['CoffeeHouse']
    Bl, Cl, Dl, El = get_column_letter(B), get_column_letter(C), get_column_letter(D), get_column_letter(E)

    # coupon dummies (baseline Restaurant(<20))
    ws.cell(row=r, column=col_idx['coupon_CoffeeHouse'], value=f'=IF({Bl}{r}="Coffee House",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['coupon_CarryOut'], value=f'=IF({Bl}{r}="Carry out & Take away",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['coupon_Bar'], value=f'=IF({Bl}{r}="Bar",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['coupon_Rest20to50'], value=f'=IF({Bl}{r}="Restaurant(20-50)",1,0)').font = normal_font

    # expiration dummy (baseline 2h)
    ws.cell(row=r, column=col_idx['expiration_1d'], value=f'=IF({Cl}{r}="1d",1,0)').font = normal_font

    # time dummies (baseline 7AM)
    ws.cell(row=r, column=col_idx['time_10AM'], value=f'=IF(A{r}="10AM",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['time_6PM'], value=f'=IF(A{r}="6PM",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['time_2PM'], value=f'=IF(A{r}="2PM",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['time_10PM'], value=f'=IF(A{r}="10PM",1,0)').font = normal_font

    # Bar dummies (baseline never)
    ws.cell(row=r, column=col_idx['Bar_less1'], value=f'=IF({Dl}{r}="less1",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['Bar_1to3'], value=f'=IF({Dl}{r}="1~3",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['Bar_4to8'], value=f'=IF({Dl}{r}="4~8",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['Bar_gt8'], value=f'=IF({Dl}{r}="gt8",1,0)').font = normal_font

    # CoffeeHouse dummies (baseline never)
    ws.cell(row=r, column=col_idx['CoffeeHouse_less1'], value=f'=IF({El}{r}="less1",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['CoffeeHouse_1to3'], value=f'=IF({El}{r}="1~3",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['CoffeeHouse_4to8'], value=f'=IF({El}{r}="4~8",1,0)').font = normal_font
    ws.cell(row=r, column=col_idx['CoffeeHouse_gt8'], value=f'=IF({El}{r}="gt8",1,0)').font = normal_font

wb.save('coupon_logistic_step1.xlsx')
print("Step 1 saved:", ws.dimensions)
print(col_idx)

# =====================================================================
# Logit / Exp / Probability / LogLikelihood formulas, Solver objective
# and instructions. (An earlier vertical-coefficient version in the same
# turn gave #VALUE! from a SUMPRODUCT shape mismatch and is not kept.)
# =====================================================================
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = openpyxl.load_workbook('coupon_logistic_step1.xlsx')
ws = wb['Logistic Regression']

header_font = Font(name='Arial', bold=True, color='FFFFFF')
header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
input_font = Font(name='Arial', color='0000FF')
label_font = Font(name='Arial', bold=True)
normal_font = Font(name='Arial')
coef_fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
thin = Side(style='thin', color='BFBFBF')
border = Border(left=thin, right=thin, top=thin, bottom=thin)

n_rows = 2934
last_row = n_rows + 1  # row 2935

col_idx = {'coupon_CoffeeHouse': 7, 'coupon_CarryOut': 8, 'coupon_Bar': 9, 'coupon_Rest20to50': 10,
           'expiration_1d': 11, 'time_10AM': 12, 'time_6PM': 13, 'time_2PM': 14, 'time_10PM': 15,
           'Bar_less1': 16, 'Bar_1to3': 17, 'Bar_4to8': 18, 'Bar_gt8': 19,
           'CoffeeHouse_less1': 20, 'CoffeeHouse_1to3': 21, 'CoffeeHouse_4to8': 22, 'CoffeeHouse_gt8': 23,
           'Logit_X': 24, 'Exp_X': 25, 'Probability_p': 26, 'LogLikelihood': 27, 'Y': 6}

dummy_names = ['coupon_CoffeeHouse','coupon_CarryOut','coupon_Bar','coupon_Rest20to50',
     'expiration_1d','time_10AM','time_6PM','time_2PM','time_10PM',
     'Bar_less1','Bar_1to3','Bar_4to8','Bar_gt8',
     'CoffeeHouse_less1','CoffeeHouse_1to3','CoffeeHouse_4to8','CoffeeHouse_gt8']
dummy_col_letters = [get_column_letter(col_idx[c]) for c in dummy_names]
first_dummy, last_dummy = dummy_col_letters[0], dummy_col_letters[-1]

Y_l = get_column_letter(col_idx['Y'])
X_l = get_column_letter(col_idx['Logit_X'])
Exp_l = get_column_letter(col_idx['Exp_X'])
P_l = get_column_letter(col_idx['Probability_p'])
LL_l = get_column_letter(col_idx['LogLikelihood'])

# ---- Coefficient table: HORIZONTAL layout, one row of labels + one row of values ----
# Row: "Coefficients" label row, then Intercept + 17 dummy coefficients across columns,
# positioned directly ABOVE their matching dummy columns (G:W), with Intercept in a separate labeled cell to the left.

coef_row_label = last_row + 4      # row for labels
coef_row_value = last_row + 5      # row for values

ws.cell(row=coef_row_label-1, column=6, value='COEFFICIENT TABLE (Solver "By Changing Variable Cells")').font = Font(name='Arial', bold=True, size=12)

# Intercept placed in column F (just left of dummy block), values row
ws.cell(row=coef_row_label, column=6, value='Intercept (b0)').font = label_font
intercept_cell_ref = f'$F${coef_row_value}'
c = ws.cell(row=coef_row_value, column=6, value=0.01)
c.font = input_font; c.fill = coef_fill; c.border = border

# One coefficient per dummy column, placed directly under/above that same column letter
for name, col_letter in zip(dummy_names, dummy_col_letters):
    col_num = col_idx[name]
    lbl = ws.cell(row=coef_row_label, column=col_num, value=name.replace('_',' '))
    lbl.font = Font(name='Arial', bold=True, size=8)
    lbl.alignment = Alignment(wrap_text=True, horizontal='center')
    val = ws.cell(row=coef_row_value, column=col_num, value=0.01)
    val.font = input_font; val.fill = coef_fill; val.border = border

coef_range = f'{first_dummy}${coef_row_value}:{last_dummy}${coef_row_value}'  # horizontal, matches G2:W2 shape

# ---- Logit / Exp / Probability / LogLikelihood formulas ----
for r in range(2, last_row+1):
    dummy_range = f'{first_dummy}{r}:{last_dummy}{r}'
    ws.cell(row=r, column=col_idx['Logit_X'],
            value=f'={intercept_cell_ref}+SUMPRODUCT({dummy_range},{coef_range})').font = normal_font
    ws.cell(row=r, column=col_idx['Exp_X'], value=f'=EXP({X_l}{r})').font = normal_font
    ws.cell(row=r, column=col_idx['Probability_p'], value=f'={Exp_l}{r}/(1+{Exp_l}{r})').font = normal_font
    ws.cell(row=r, column=col_idx['LogLikelihood'],
            value=f'=({Y_l}{r}*LN({P_l}{r}))+((1-{Y_l}{r})*LN(1-{P_l}{r}))').font = normal_font

# ---- Sum of Log-Likelihood (Solver objective) ----
sum_row = coef_row_value + 2
ws.cell(row=sum_row, column=col_idx['LogLikelihood']-2, value='SUM Log-Likelihood (Solver Objective):').font = label_font
sum_cell = ws.cell(row=sum_row, column=col_idx['LogLikelihood'], value=f'=SUM({LL_l}2:{LL_l}{last_row})')
sum_cell.font = Font(name='Arial', bold=True)
sum_cell.fill = coef_fill
sum_cell.border = border

# ---- Instructions box ----
instr_row = sum_row + 3
instructions = [
    "HOW TO RUN SOLVER:",
    "1. Data tab -> Solver (enable via File > Options > Add-ins > Solver Add-in if not visible)",
    f"2. Set Objective: {LL_l}${sum_row} (the summed Log-Likelihood cell)",
    "3. To: select 'Max'",
    f"4. By Changing Variable Cells: $F${coef_row_value},{first_dummy}${coef_row_value}:{last_dummy}${coef_row_value}",
    "5. UNCHECK 'Make Unconstrained Variables Non-Negative'",
    "6. Solving method: GRG Nonlinear",
    "7. Click Solve, then 'Keep Solver Solution'",
    "",
    "Baselines (dropped categories, coefficient = 0 by definition):",
    "coupon: Restaurant(<20)  |  expiration: 2h  |  time: 7AM  |  Bar: never  |  CoffeeHouse: never",
]
for i, line in enumerate(instructions):
    c = ws.cell(row=instr_row+i, column=6, value=line)
    c.font = Font(name='Arial', bold=(i==0 or i==9), italic=(i==9))

# Column widths
ws.column_dimensions['A'].width = 8
ws.column_dimensions['B'].width = 20
ws.column_dimensions['C'].width = 12
ws.column_dimensions['D'].width = 10
ws.column_dimensions['E'].width = 12
ws.column_dimensions['F'].width = 16
for col_letter in dummy_col_letters:
    ws.column_dimensions[col_letter].width = 11
ws.column_dimensions[X_l].width = 10
ws.column_dimensions[Exp_l].width = 10
ws.column_dimensions[P_l].width = 12
ws.column_dimensions[LL_l].width = 15

wb.save('coupon_logistic_step2.xlsx')
print("Saved. coef_row_value:", coef_row_value, "sum_row:", sum_row, "coef_range:", coef_range)


# =====================================================================
# =====================================================================
import openpyxl
from openpyxl.utils import get_column_letter
import numpy as np

wb = openpyxl.load_workbook('data/Coupon_Logistic_Regression.xlsx', data_only=True)
ws = wb['Logistic Regression']

# Coefficients
names = ['Intercept','coupon_CoffeeHouse','coupon_CarryOut','coupon_Bar','coupon_Rest20to50',
    'expiration_1d','time_10AM','time_6PM','time_2PM','time_10PM',
    'Bar_less1','Bar_1to3','Bar_4to8','Bar_gt8',
    'CoffeeHouse_less1','CoffeeHouse_1to3','CoffeeHouse_4to8','CoffeeHouse_gt8']
cols = list(range(6,24))  # F..W
coefs = {}
for n,c in zip(names, cols):
    l = get_column_letter(c)
    coefs[n] = ws[f'{l}2940'].value

for n,v in coefs.items():
    print(f'{n:22s} {v: .4f}   odds ratio={np.exp(v):.3f}')

print()
# Accuracy check
last_row = 2935
Y_actual = []
P_pred = []
for r in range(2, last_row+1):
    y = ws[f'F{r}'].value
    p = ws[f'Z{r}'].value
    if y is not None and p is not None:
        Y_actual.append(y)
        P_pred.append(p)

Y_actual = np.array(Y_actual)
P_pred = np.array(P_pred)
pred_class = (P_pred >= 0.5).astype(int)
accuracy = (pred_class == Y_actual).mean()
print()
print('N rows:', len(Y_actual))
print('Accuracy at 0.5 cutoff:', round(accuracy,4))

tp = ((pred_class==1)&(Y_actual==1)).sum()
tn = ((pred_class==0)&(Y_actual==0)).sum()
fp = ((pred_class==1)&(Y_actual==0)).sum()
fn = ((pred_class==0)&(Y_actual==1)).sum()
print('TP,TN,FP,FN:', tp,tn,fp,fn)

# =====================================================================
# metrics (Accuracy, Sensitivity, Specificity, Precision).
# =====================================================================
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = openpyxl.load_workbook('working.xlsx')
ws = wb['Logistic Regression']

header_font = Font(name='Arial', bold=True, color='FFFFFF')
header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
label_font = Font(name='Arial', bold=True)
normal_font = Font(name='Arial')
result_fill = PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid')
metric_fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
thin = Side(style='thin', color='BFBFBF')
border = Border(left=thin, right=thin, top=thin, bottom=thin)

last_row = 2935  # last data row (row 1 = header, rows 2..2935 = 2934 data rows)

# ---- Add Predicted_Class column in AB ----
ws.cell(row=1, column=28, value='Predicted_Class').font = header_font
ws.cell(row=1, column=28).fill = header_fill
ws.cell(row=1, column=28).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
ws.cell(row=1, column=28).border = border
ws.column_dimensions['AB'].width = 14

for r in range(2, last_row+1):
    ws.cell(row=r, column=28, value=f'=IF(Z{r}>=0.5,1,0)').font = normal_font

Y_col = 'F'
Pred_col = 'AB'

# ---- Confusion Matrix table ----
# Place it below the coefficient/instructions block, well clear of everything (starting row 2955)
cm_start = 2956

ws.cell(row=cm_start, column=6, value='CONFUSION MATRIX (cutoff p >= 0.5)').font = Font(name='Arial', bold=True, size=12)

# Header row
ws.cell(row=cm_start+2, column=6, value='').font = label_font
ws.cell(row=cm_start+2, column=7, value='Predicted 0').font = header_font
ws.cell(row=cm_start+2, column=7).fill = header_fill
ws.cell(row=cm_start+2, column=7).alignment = Alignment(horizontal='center')
ws.cell(row=cm_start+2, column=8, value='Predicted 1').font = header_font
ws.cell(row=cm_start+2, column=8).fill = header_fill
ws.cell(row=cm_start+2, column=8).alignment = Alignment(horizontal='center')
ws.cell(row=cm_start+2, column=9, value='Total').font = header_font
ws.cell(row=cm_start+2, column=9).fill = header_fill
ws.cell(row=cm_start+2, column=9).alignment = Alignment(horizontal='center')

# Actual 0 row
r1 = cm_start+3
ws.cell(row=r1, column=6, value='Actual 0').font = label_font
tn_cell = ws.cell(row=r1, column=7, value=f'=COUNTIFS({Y_col}2:{Y_col}{last_row},0,{Pred_col}2:{Pred_col}{last_row},0)')
fp_cell = ws.cell(row=r1, column=8, value=f'=COUNTIFS({Y_col}2:{Y_col}{last_row},0,{Pred_col}2:{Pred_col}{last_row},1)')
ws.cell(row=r1, column=9, value=f'=G{r1}+H{r1}')
for c in [7,8,9]:
    ws.cell(row=r1, column=c).fill = result_fill
    ws.cell(row=r1, column=c).border = border
    ws.cell(row=r1, column=c).alignment = Alignment(horizontal='center')

# Actual 1 row
r2 = cm_start+4
ws.cell(row=r2, column=6, value='Actual 1').font = label_font
fn_cell = ws.cell(row=r2, column=7, value=f'=COUNTIFS({Y_col}2:{Y_col}{last_row},1,{Pred_col}2:{Pred_col}{last_row},0)')
tp_cell = ws.cell(row=r2, column=8, value=f'=COUNTIFS({Y_col}2:{Y_col}{last_row},1,{Pred_col}2:{Pred_col}{last_row},1)')
ws.cell(row=r2, column=9, value=f'=G{r2}+H{r2}')
for c in [7,8,9]:
    ws.cell(row=r2, column=c).fill = result_fill
    ws.cell(row=r2, column=c).border = border
    ws.cell(row=r2, column=c).alignment = Alignment(horizontal='center')

# Total row
r3 = cm_start+5
ws.cell(row=r3, column=6, value='Total').font = label_font
ws.cell(row=r3, column=7, value=f'=G{r1}+G{r2}')
ws.cell(row=r3, column=8, value=f'=H{r1}+H{r2}')
ws.cell(row=r3, column=9, value=f'=I{r1}+I{r2}')
for c in [7,8,9]:
    ws.cell(row=r3, column=c).font = label_font
    ws.cell(row=r3, column=c).border = border
    ws.cell(row=r3, column=c).alignment = Alignment(horizontal='center')

# TP/TN/FP/FN reference labels next to matrix
ws.cell(row=r1, column=11, value=f'TN = G{r1}').font = normal_font
ws.cell(row=r1, column=12, value=f'FP = H{r1}').font = normal_font
ws.cell(row=r2, column=11, value=f'FN = G{r2}').font = normal_font
ws.cell(row=r2, column=12, value=f'TP = H{r2}').font = normal_font

# ---- Metrics ----
metrics_start = r3 + 3
ws.cell(row=metrics_start-1, column=6, value='METRICS').font = Font(name='Arial', bold=True, size=12)

metric_defs = [
    ('Accuracy', f'=(H{r2}+G{r1})/I{r3}', '(TP + TN) / Total'),
    ('Sensitivity (Recall / TPR)', f'=H{r2}/(H{r2}+G{r2})', 'TP / (TP + FN) -- of actual acceptors, % correctly caught'),
    ('Specificity (TNR)', f'=G{r1}/(G{r1}+H{r1})', 'TN / (TN + FP) -- of actual decliners, % correctly caught'),
    ('Precision', f'=H{r2}/(H{r2}+H{r1})', 'TP / (TP + FP) -- of predicted acceptors, % actually correct'),
]

for i, (name, formula, note) in enumerate(metric_defs):
    r = metrics_start + i
    ws.cell(row=r, column=6, value=name).font = label_font
    c = ws.cell(row=r, column=7, value=formula)
    c.font = Font(name='Arial', bold=True)
    c.fill = metric_fill
    c.border = border
    c.number_format = '0.0%'
    ws.cell(row=r, column=8, value=note).font = Font(name='Arial', italic=True, size=9)

wb.save('working2.xlsx')
print('Saved. cm_start:', cm_start, 'metrics_start:', metrics_start)

# =====================================================================
# =====================================================================
import openpyxl
from openpyxl.styles import Font, PatternFill, Border, Side

wb = openpyxl.load_workbook('working2.xlsx')
ws = wb['Logistic Regression']

label_font = Font(name='Arial', bold=True)
metric_fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
thin = Side(style='thin', color='BFBFBF')
border = Border(left=thin, right=thin, top=thin, bottom=thin)

# Confusion matrix cell refs (from prior build): r1=2959 (Actual 0), r2=2960 (Actual 1)
r1, r2 = 2959, 2960
new_row = 2968  # right after Precision (2967)

ws.cell(row=new_row, column=6, value='False Negative Rate (FNR)').font = label_font
c = ws.cell(row=new_row, column=7, value=f'=G{r2}/(H{r2}+G{r2})')
c.font = Font(name='Arial', bold=True)
c.fill = metric_fill
c.border = border
c.number_format = '0.0%'
ws.cell(row=new_row, column=8, value='FN / (TP + FN) -- of actual acceptors, % the model missed = 1 - Sensitivity').font = Font(name='Arial', italic=True, size=9)

wb.save('working3.xlsx')
print("Added FNR at row", new_row)

# =====================================================================
# "Model Evaluation" sheet. working4.xlsx was shipped as the final
# Coupon_Logistic_Regression.xlsx.
# =====================================================================
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.load_workbook('working3.xlsx')
ws = wb['Logistic Regression']

header_font = Font(name='Arial', bold=True, color='FFFFFF')
header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
label_font = Font(name='Arial', bold=True)
normal_font = Font(name='Arial')
result_fill = PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid')
metric_fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
thin = Side(style='thin', color='BFBFBF')
border = Border(left=thin, right=thin, top=thin, bottom=thin)

# ---- Remove the confusion matrix + metrics block from the main sheet (rows 2956-2968) ----
for r in range(2956, 2969):
    for c in range(6, 13):
        cell = ws.cell(row=r, column=c)
        cell.value = None
        cell.font = Font(name='Arial')
        cell.fill = PatternFill(fill_type=None)
        cell.border = Border()
        cell.number_format = 'General'

# ---- Create new sheet ----
if 'Model Evaluation' in wb.sheetnames:
    del wb['Model Evaluation']
ev = wb.create_sheet('Model Evaluation')

SRC = "'Logistic Regression'"
Y_range = f"{SRC}!$F$2:$F$2935"
Pred_range = f"{SRC}!$AB$2:$AB$2935"
last_row = 2935

ev.cell(row=1, column=1, value='MODEL EVALUATION').font = Font(name='Arial', bold=True, size=14)
ev.cell(row=2, column=1, value='Cutoff: p >= 0.5  |  N = 2,934 rows').font = Font(name='Arial', italic=True, size=10)

# ---- Confusion Matrix ----
cm_title = 4
ev.cell(row=cm_title, column=1, value='CONFUSION MATRIX').font = Font(name='Arial', bold=True, size=12)

hdr_row = cm_title + 2
ev.cell(row=hdr_row, column=2, value='Predicted 0').font = header_font
ev.cell(row=hdr_row, column=2).fill = header_fill
ev.cell(row=hdr_row, column=2).alignment = Alignment(horizontal='center')
ev.cell(row=hdr_row, column=3, value='Predicted 1').font = header_font
ev.cell(row=hdr_row, column=3).fill = header_fill
ev.cell(row=hdr_row, column=3).alignment = Alignment(horizontal='center')
ev.cell(row=hdr_row, column=4, value='Total').font = header_font
ev.cell(row=hdr_row, column=4).fill = header_fill
ev.cell(row=hdr_row, column=4).alignment = Alignment(horizontal='center')

r1 = hdr_row + 1  # Actual 0
ev.cell(row=r1, column=1, value='Actual 0').font = label_font
ev.cell(row=r1, column=2, value=f'=COUNTIFS({Y_range},0,{Pred_range},0)')
ev.cell(row=r1, column=3, value=f'=COUNTIFS({Y_range},0,{Pred_range},1)')
ev.cell(row=r1, column=4, value=f'=B{r1}+C{r1}')

r2 = hdr_row + 2  # Actual 1
ev.cell(row=r2, column=1, value='Actual 1').font = label_font
ev.cell(row=r2, column=2, value=f'=COUNTIFS({Y_range},1,{Pred_range},0)')
ev.cell(row=r2, column=3, value=f'=COUNTIFS({Y_range},1,{Pred_range},1)')
ev.cell(row=r2, column=4, value=f'=B{r2}+C{r2}')

r3 = hdr_row + 3  # Total
ev.cell(row=r3, column=1, value='Total').font = label_font
ev.cell(row=r3, column=2, value=f'=B{r1}+B{r2}')
ev.cell(row=r3, column=3, value=f'=C{r1}+C{r2}')
ev.cell(row=r3, column=4, value=f'=D{r1}+D{r2}')

for rr in [r1, r2, r3]:
    for c in [2,3,4]:
        cell = ev.cell(row=rr, column=c)
        cell.border = border
        cell.alignment = Alignment(horizontal='center')
        if rr != r3:
            cell.fill = result_fill
        else:
            cell.font = label_font

ev.cell(row=r1, column=6, value=f'TN = B{r1}').font = normal_font
ev.cell(row=r1, column=7, value=f'FP = C{r1}').font = normal_font
ev.cell(row=r2, column=6, value=f'FN = B{r2}').font = normal_font
ev.cell(row=r2, column=7, value=f'TP = C{r2}').font = normal_font

# ---- Metrics ----
metrics_title = r3 + 3
ev.cell(row=metrics_title, column=1, value='METRICS').font = Font(name='Arial', bold=True, size=12)

metric_defs = [
    ('Accuracy', f'=(C{r2}+B{r1})/D{r3}', '(TP + TN) / Total'),
    ('Sensitivity (Recall / TPR)', f'=C{r2}/(C{r2}+B{r2})', 'TP / (TP + FN) -- of actual acceptors, % correctly caught'),
    ('Specificity (TNR)', f'=B{r1}/(B{r1}+C{r1})', 'TN / (TN + FP) -- of actual decliners, % correctly caught'),
    ('Precision', f'=C{r2}/(C{r2}+C{r1})', 'TP / (TP + FP) -- of predicted acceptors, % actually correct'),
    ('False Negative Rate (FNR)', f'=B{r2}/(C{r2}+B{r2})', 'FN / (TP + FN) -- of actual acceptors, % the model missed = 1 - Sensitivity'),
]

for i, (name, formula, note) in enumerate(metric_defs):
    r = metrics_title + 2 + i
    ev.cell(row=r, column=1, value=name).font = label_font
    c = ev.cell(row=r, column=2, value=formula)
    c.font = Font(name='Arial', bold=True)
    c.fill = metric_fill
    c.border = border
    c.number_format = '0.0%'
    ev.cell(row=r, column=3, value=note).font = Font(name='Arial', italic=True, size=9)

# Column widths
ev.column_dimensions['A'].width = 28
ev.column_dimensions['B'].width = 14
ev.column_dimensions['C'].width = 14
ev.column_dimensions['D'].width = 12
ev.column_dimensions['E'].width = 3
ev.column_dimensions['F'].width = 12
ev.column_dimensions['G'].width = 12

wb.save('working4.xlsx')
print("Saved. r1,r2,r3:", r1, r2, r3, "metrics start:", metrics_title+2)
