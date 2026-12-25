# Verve Wellness Loyalty Ledger: builds the formula-driven Excel model: README,
# Mapping_Tables (assumptions), Raw and Clean tabs with audit flags, Cleaning_Log, Features
# (RFM, discount dependence, engagement, CLV proxy), the K-means engine (z-scores, SUMXMY2
# distances, MATCH(MIN) assignment), consistency check, offer matrix, logistic regression
# layout for Solver, regression data and the allocation sheet.
# Input: the case data workbook (Transactions, Customer_Events, Campaign_Benchmark_2025,
# Campaign_Planning_2026). This is the first build; later versions refined it in Excel.

# ======== Step 1: extract raw data ========
import openpyxl
# Load raw data as values
src = openpyxl.load_workbook('data/Verve_Wellness_Case_Data.xlsx', read_only=True, data_only=True)
data = {}
for ws in src.worksheets:
    data[ws.title] = [list(r) for r in ws.iter_rows(values_only=True)]
import pickle
pickle.dump(data, open('raw.pkl','wb'))
for k,v in data.items(): print(k, len(v), 'rows x', len(v[0]), 'cols')


def step2_part1():
    import pickle, openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter as gcl

    data = pickle.load(open('raw.pkl','rb'))
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    ARIAL = Font(name='Arial', size=10)
    HDR = Font(name='Arial', size=10, bold=True)
    BLUE = Font(name='Arial', size=10, color='0000FF')       # hardcoded inputs
    GREEN = Font(name='Arial', size=10, color='008000')      # cross-sheet links (headers note only)
    TITLE = Font(name='Arial', size=12, bold=True)
    YEL = PatternFill('solid', fgColor='FFFF00')
    GREY = PatternFill('solid', fgColor='D9D9D9')

    def put(ws, cell, val, font=ARIAL, fill=None):
        ws[cell] = val; ws[cell].font = font
        if fill: ws[cell].fill = fill

    # ============ README ============
    ws = wb.create_sheet('README')
    rows = [
     ("VERVE WELLNESS — THE LOYALTY LEDGER | Analysis Workbook Scaffold", TITLE, None),
     ("", None, None),
     ("COLOR LEGEND", HDR, GREY),
     ("Blue text = hardcoded input / assumption you can change (Solver also changes blue cells)", BLUE, None),
     ("Black text = live formula, do not overwrite", ARIAL, None),
     ("Yellow fill = key assumption cells or cells the team must fill/act on", ARIAL, YEL),
     ("", None, None),
     ("TAB GUIDE (in workflow order)", HDR, GREY),
     ("Mapping_Tables — city mapping rulebook + all model assumptions (single source of truth)", ARIAL, None),
     ("Raw_* (4 tabs) — untouched copies of the case data. NEVER edit these.", ARIAL, None),
     ("Clean_* (4 tabs) — formula-cleaned versions with audit flag columns", ARIAL, None),
     ("Cleaning_Log — live audit trail: every change, live affected-row counts", ARIAL, None),
     ("Features — one row per planning customer; RFM + engagement + CLV proxy (Q1 input)", ARIAL, None),
     ("KMeans_K5 — k-means engine (z-scores, seeds, distances, assignment, WCSS). Duplicate tab for other k.", ARIAL, None),
     ("ChiSq_Validation — cluster vs 2025 segment crosstab + chi-square (Q1 validation / Exhibit 6)", ARIAL, None),
     ("Q2_Matrix — segment x offer effectiveness matrix: redemption, margin, CLV uplift (Exhibit 2)", ARIAL, None),
     ("Q2_Logistic — Solver logistic regression on redemption (coupon-project pattern)", ARIAL, None),
     ("Q2_Regression_Data — dummy-coded table ready for ToolPak linear regression (uplift & margin)", ARIAL, None),
     ("Q3_Allocation — Rs 80 lakh Solver allocation grid + contingency multipliers", ARIAL, None),
     ("", None, None),
     ("ONE-TIME EXCEL SETTINGS (do these first)", HDR, GREY),
     ("1. File > Options > Formulas > Enable iterative calculation (Max Iterations 100, Max Change 0.001)", ARIAL, YEL),
     ("2. Confirm Analysis ToolPak and Solver add-ins are enabled", ARIAL, YEL),
     ("", None, None),
     ("K-MEANS ACTIVATION (KMeans_K5 tab)", HDR, GREY),
     ("Centroids ship as static seed formulas (non-circular) so the file opens clean.", ARIAL, None),
     ("After enabling iterative calc, replace each centroid cell with the AVERAGEIF formula shown", ARIAL, None),
     ("in the yellow instruction cell next to the centroid block. The loop then resolves itself,", ARIAL, None),
     ("exactly like K_means_final.xlsx (PawFuels).", ARIAL, None),
     ("", None, None),
     ("SOLVER RUNS (team executes)", HDR, GREY),
     ("Q2_Logistic: maximise total log-likelihood cell by changing the blue coefficient row", ARIAL, None),
     ("Q3_Allocation: maximise expected CLV uplift by changing blue budget cells, s.t. total <= 8,000,000", ARIAL, None),
    ]
    for i,(t,f,fl) in enumerate(rows,1):
        if t: put(ws,f'A{i}',t,f or ARIAL,fl)
    ws.column_dimensions['A'].width = 110

    # ============ Mapping_Tables ============
    ws = wb.create_sheet('Mapping_Tables')
    put(ws,'A1','MAPPING TABLES & ASSUMPTIONS — single source of truth',TITLE)
    put(ws,'A3','CITY MAPPING (correction rulebook — add rows if new variants found)',HDR,GREY)
    put(ws,'A4','raw_value',HDR); put(ws,'B4','clean_value',HDR); put(ws,'C4','issue_type',HDR)
    citymap = [('Mumbai ','Mumbai','Trailing whitespace'),
               ('Bengaluru','Bangalore','Alternate spelling'),
               ('chandigarh','Chandigarh','Lower case')]
    for i,(a,b,c) in enumerate(citymap,5):
        put(ws,f'A{i}',a,BLUE); put(ws,f'B{i}',b,BLUE); put(ws,f'C{i}',c,BLUE)
    put(ws,'A10','ASSUMPTIONS (referenced by formulas across the workbook)',HDR,GREY)
    put(ws,'A11','label',HDR); put(ws,'B11','value',HDR); put(ws,'C11','used_in / rationale',HDR)
    assum = [
     ('as_of_date','=DATE(2026,7,15)','Features recency calc — matches planning-file date (case Appendix E)', False),
     ('discount_dependence_threshold_pct',15,'Features: order counts as "discounted" if discount_pct > this', True),
     ('gross_margin_assumption',0.40,'CLV proxy: assumed gross margin on revenue (D2C supplements benchmark; team to confirm)', True),
     ('clv_horizon_years',2,'CLV proxy: forward horizon in years', True),
     ('ltm_window_days',365,'Trailing 12-month window for F and M', True),
     ('budget_inr',8000000,'Q3: total festive budget (Rs 80 lakh)', True),
    ]
    r=12
    for lbl,val,note,blue in assum:
        put(ws,f'A{r}',lbl,ARIAL)
        put(ws,f'B{r}',val,BLUE if blue else ARIAL, YEL)
        put(ws,f'C{r}',note,ARIAL)
        r+=1
    put(ws,'A19','OFFER COST PER TARGETED CUSTOMER (Rs) — Q3 inputs, team to refine from benchmark discount_value',HDR,GREY)
    put(ws,'A20','offer_lever',HDR); put(ws,'B20','cost_per_customer_inr',HDR)
    offers = [('Flat_Discount',150),('Bundle_Offer',110),('Early_Access',40),('Loyalty_Points',70),('Free_Shipping',60),('Retention_Nudge',30)]
    for i,(o,c) in enumerate(offers,21):
        put(ws,f'A{i}',o,ARIAL); put(ws,f'B{i}',c,BLUE,YEL)
    for col,w in [('A',34),('B',16),('C',80)]: ws.column_dimensions[col].width=w

    # ============ RAW SHEETS (values, untouched) ============
    rawmap = {'Transactions':'Raw_Transactions','Customer_Events':'Raw_Events',
              'Campaign_Benchmark_2025':'Raw_Benchmark','Campaign_Planning_2026':'Raw_Planning'}
    for src_name, tab in rawmap.items():
        ws = wb.create_sheet(tab)
        for ri,row in enumerate(data[src_name],1):
            for ci,v in enumerate(row,1):
                c = ws.cell(row=ri,column=ci,value=v); c.font = HDR if ri==1 else ARIAL

    nT = len(data['Transactions'])       # 1798 incl header
    nE = len(data['Customer_Events'])    # 1977
    nB = len(data['Campaign_Benchmark_2025'])  # 504
    nP = len(data['Campaign_Planning_2026'])   # 551

    # ============ Clean_Transactions ============
    ws = wb.create_sheet('Clean_Transactions')
    hdrs = ['order_id','customer_id','order_date','channel','category','sku_count','order_value_inr',
            'discount_pct','discount_value_inr','payment_method','city','is_subscription_order',
            'flag_id_trimmed','flag_city_remapped']
    for ci,h in enumerate(hdrs,1): put(ws,f'{gcl(ci)}1',h,HDR)
    for r in range(2,nT+1):
        ws[f'A{r}'] = f'=TRIM(Raw_Transactions!A{r})'
        ws[f'B{r}'] = f'=TRIM(Raw_Transactions!B{r})'
        ws[f'C{r}'] = f'=Raw_Transactions!C{r}'
        ws[f'D{r}'] = f'=TRIM(Raw_Transactions!D{r})'
        ws[f'E{r}'] = f'=TRIM(Raw_Transactions!E{r})'
        for col_s, col_d in [('F','F'),('G','G'),('H','H'),('I','I'),('J','J')]:
            ws[f'{col_d}{r}'] = f'=Raw_Transactions!{col_s}{r}'
        ws[f'K{r}'] = f'=IFERROR(VLOOKUP(TRIM(Raw_Transactions!K{r}),Mapping_Tables!$A$5:$B$7,2,0),TRIM(Raw_Transactions!K{r}))'
        ws[f'L{r}'] = f'=Raw_Transactions!L{r}'
        ws[f'M{r}'] = f'=IF(Raw_Transactions!B{r}<>TRIM(Raw_Transactions!B{r}),1,0)'
        ws[f'N{r}'] = f'=IF(TRIM(Raw_Transactions!K{r})<>K{r},1,0)'
        for ci in range(1,15): ws.cell(row=r,column=ci).font = ARIAL
        ws[f'C{r}'].number_format = 'DD-MMM-YYYY'

    # ============ Clean_Events ============
    ws = wb.create_sheet('Clean_Events')
    hdrs = ['event_id','customer_id','event_date','event_type','channel','event_note','flag_id_trimmed']
    for ci,h in enumerate(hdrs,1): put(ws,f'{gcl(ci)}1',h,HDR)
    for r in range(2,nE+1):
        ws[f'A{r}'] = f'=TRIM(Raw_Events!A{r})'
        ws[f'B{r}'] = f'=TRIM(Raw_Events!B{r})'
        ws[f'C{r}'] = f'=Raw_Events!C{r}'
        ws[f'D{r}'] = f'=TRIM(Raw_Events!D{r})'
        ws[f'E{r}'] = f'=Raw_Events!E{r}'
        ws[f'F{r}'] = f'=Raw_Events!F{r}'
        ws[f'G{r}'] = f'=IF(Raw_Events!B{r}<>TRIM(Raw_Events!B{r}),1,0)'
        for ci in range(1,8): ws.cell(row=r,column=ci).font = ARIAL
        ws[f'C{r}'].number_format = 'DD-MMM-YYYY'

    # ============ Clean_Benchmark ============
    ws = wb.create_sheet('Clean_Benchmark')
    hdrs = ['customer_id','segment_at_campaign','offer_type','discount_depth_pct','redeemed','days_to_redeem',
            'order_value_post_offer_inr','margin_pct_post_offer','repeat_purchase_60d',
            'clv_pre_inr','clv_post_inr','clv_uplift_inr','redeemed01','flag_id_trimmed']
    for ci,h in enumerate(hdrs,1): put(ws,f'{gcl(ci)}1',h,HDR)
    for r in range(2,nB+1):
        ws[f'A{r}'] = f'=TRIM(Raw_Benchmark!A{r})'
        ws[f'B{r}'] = f'=TRIM(Raw_Benchmark!B{r})'
        ws[f'C{r}'] = f'=TRIM(Raw_Benchmark!C{r})'
        for cs,cd in [('D','D'),('E','E'),('F','F'),('G','G'),('H','H'),('I','I'),('J','J'),('K','K')]:
            ws[f'{cd}{r}'] = f'=Raw_Benchmark!{cs}{r}'
        ws[f'L{r}'] = f'=K{r}-J{r}'                     # uplift
        ws[f'M{r}'] = f'=IF(E{r}=TRUE,1,0)'             # redeemed01
        ws[f'N{r}'] = f'=IF(Raw_Benchmark!A{r}<>TRIM(Raw_Benchmark!A{r}),1,0)'
        for ci in range(1,15): ws.cell(row=r,column=ci).font = ARIAL

    # ============ Clean_Planning ============
    ws = wb.create_sheet('Clean_Planning')
    hdrs = ['customer_id','city','preferred_channel','acquisition_channel','subscription_status','tenure_months',
            'recency_days','frequency_orders_ltm','monetary_value_ltm_inr','avg_order_value_inr','support_tickets_90d',
            'last_campaign_offer','last_campaign_redeemed','churn_risk_score','eligible_for_promo',
            'flag_id_trimmed','flag_city_remapped','flag_never_ordered']
    for ci,h in enumerate(hdrs,1): put(ws,f'{gcl(ci)}1',h,HDR)
    for r in range(2,nP+1):
        ws[f'A{r}'] = f'=TRIM(Raw_Planning!A{r})'
        ws[f'B{r}'] = f'=IFERROR(VLOOKUP(TRIM(Raw_Planning!B{r}),Mapping_Tables!$A$5:$B$7,2,0),TRIM(Raw_Planning!B{r}))'
        for cs,cd in [('C','C'),('D','D'),('E','E'),('F','F'),('G','G'),('H','H'),('I','I'),('J','J'),('K','K'),('L','L'),('M','M'),('N','N'),('O','O')]:
            ws[f'{cd}{r}'] = f'=Raw_Planning!{cs}{r}'
        ws[f'P{r}'] = f'=IF(Raw_Planning!A{r}<>TRIM(Raw_Planning!A{r}),1,0)'
        ws[f'Q{r}'] = f'=IF(TRIM(Raw_Planning!B{r})<>B{r},1,0)'
        ws[f'R{r}'] = f'=IF(Raw_Planning!G{r}="",1,0)'
        for ci in range(1,19): ws.cell(row=r,column=ci).font = ARIAL

    wb.save('scaffold_part1.xlsx')
    print('part1 saved:', wb.sheetnames)


def step3_part2():
    import pickle, openpyxl
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter as gcl

    data = pickle.load(open('raw.pkl','rb'))
    wb = openpyxl.load_workbook('scaffold_part1.xlsx')
    ARIAL=Font(name='Arial',size=10); HDR=Font(name='Arial',size=10,bold=True)
    BLUE=Font(name='Arial',size=10,color='0000FF'); TITLE=Font(name='Arial',size=12,bold=True)
    YEL=PatternFill('solid',fgColor='FFFF00'); GREY=PatternFill('solid',fgColor='D9D9D9')
    def put(ws,cell,val,font=ARIAL,fill=None):
        ws[cell]=val; ws[cell].font=font
        if fill: ws[cell].fill=fill

    nT,nE,nB,nP = 1798,1977,504,551

    # ============ Cleaning_Log ============
    ws = wb.create_sheet('Cleaning_Log')
    put(ws,'A1','CLEANING & DECISION LOG — every count below is a live formula',TITLE)
    hdrs=['#','sheet','issue_found','action_taken','rows_affected (live)','verify_at']
    for ci,h in enumerate(hdrs,1): put(ws,f'{gcl(ci)}1'.replace('1','3'),h,HDR,GREY)
    log = [
     (1,'Transactions','Whitespace in customer_id','TRIM applied in Clean_Transactions col B',
        f'=SUM(Clean_Transactions!M2:M{nT})','Clean_Transactions col M'),
     (2,'Transactions','City variants (trailing space / Bengaluru / lower case)','Mapped via Mapping_Tables CityMap',
        f'=SUM(Clean_Transactions!N2:N{nT})','Clean_Transactions col N'),
     (3,'Customer_Events','Whitespace in customer_id','TRIM applied in Clean_Events col B',
        f'=SUM(Clean_Events!G2:G{nE})','Clean_Events col G'),
     (4,'Benchmark_2025','Whitespace in customer_id','TRIM applied in Clean_Benchmark col A',
        f'=SUM(Clean_Benchmark!N2:N{nB})','Clean_Benchmark col N'),
     (5,'Planning_2026','Whitespace in customer_id','TRIM applied in Clean_Planning col A',
        f'=SUM(Clean_Planning!P2:P{nP})','Clean_Planning col P'),
     (6,'Planning_2026','City variants','Mapped via Mapping_Tables CityMap',
        f'=SUM(Clean_Planning!Q2:Q{nP})','Clean_Planning col Q'),
     (7,'Planning_2026','Customers with blank recency (never ordered)','NOT dropped - routed to Onboarding segment in Features',
        f'=SUM(Clean_Planning!R2:R{nP})','Clean_Planning col R / Features segment col'),
     (8,'Benchmark_2025','Customers with >1 offer row (2025 internal test)','Kept as separate rows - unit of analysis is customer-offer',
        f'=COUNTA(Clean_Benchmark!A2:A{nB})-SUMPRODUCT(1/COUNTIF(Clean_Benchmark!A2:A{nB},Clean_Benchmark!A2:A{nB}))','Clean_Benchmark col A'),
     (9,'All','No rows deleted anywhere','All corrections via formulas; Raw_* tabs untouched','','Raw_* tabs'),
    ]
    r=4
    for row in log:
        for ci,v in enumerate(row,1):
            put(ws,f'{gcl(ci)}{r}',v,ARIAL)
        r+=1
    r+=1
    put(ws,f'A{r}','ANALYTICAL ASSUMPTIONS (see Mapping_Tables for values; log of WHY)',HDR,GREY); r+=1
    assumlog=[
     ('CLV proxy','= AOV x annual frequency x gross margin x horizon x (100-churn_risk)/100. Own construction from behaviour per case scope note; benchmark CLV columns used ONLY in Q2.'),
     ('As-of date 15-Jul-2026','Matches recency_days definition in planning file (case Appendix E), keeps build & apply windows identical.'),
     ('Discount dependence >15%','Share of orders above this discount marks price sensitivity; threshold changeable in Mapping_Tables.'),
     ('Onboarding segment','98 never-ordered customers cannot be clustered on RFM; rule-based segment, per case requirement to cover every planning customer.'),
    ]
    for a,b in assumlog:
        put(ws,f'A{r}',a,ARIAL,YEL); put(ws,f'B{r}',b,ARIAL); ws.merge_cells(f'B{r}:F{r}'); r+=1
    for col,w in [('A',18),('B',22),('C',48),('D',52),('E',20),('F',30)]: ws.column_dimensions[col].width=w

    # ============ Features ============
    ws = wb.create_sheet('Features')
    put(ws,'A1','FEATURES — one row per Campaign_Planning_2026 customer. Cols B-O from Clean_Planning; P-X derived from Transactions/Events; Y CLV proxy; Z segment.',HDR)
    hdrs=['customer_id','city','pref_channel','subscription_status','tenure_months','recency_days','freq_ltm',
          'monetary_ltm','aov','tickets_90d','last_offer','last_redeemed','churn_risk','eligible',
          'orders_total','disc_orders_gt_thr','disc_dependence','app_opens','cart_abandons','support_tickets_all',
          'advocacy_events','sub_pause_or_cancel','clv_proxy_inr','never_ordered','segment_final']
    for ci,h in enumerate(hdrs,1): put(ws,f'{gcl(ci)}2',h,HDR,GREY)
    # columns: A..N planning, O..V derived, W clv, X never, Y segment
    first,last = 3, nP+1+1  # rows 3..552 (550 customers)
    for i in range(2, nP+1):
        r = i+1
        ws[f'A{r}'] = f'=Clean_Planning!A{i}'
        ws[f'B{r}'] = f'=Clean_Planning!B{i}'
        ws[f'C{r}'] = f'=Clean_Planning!C{i}'
        ws[f'D{r}'] = f'=Clean_Planning!E{i}'
        ws[f'E{r}'] = f'=Clean_Planning!F{i}'
        ws[f'F{r}'] = f'=Clean_Planning!G{i}'
        ws[f'G{r}'] = f'=Clean_Planning!H{i}'
        ws[f'H{r}'] = f'=Clean_Planning!I{i}'
        ws[f'I{r}'] = f'=Clean_Planning!J{i}'
        ws[f'J{r}'] = f'=Clean_Planning!K{i}'
        ws[f'K{r}'] = f'=Clean_Planning!L{i}'
        ws[f'L{r}'] = f'=Clean_Planning!M{i}'
        ws[f'M{r}'] = f'=Clean_Planning!N{i}'
        ws[f'N{r}'] = f'=Clean_Planning!O{i}'
        # derived from transactions
        ws[f'O{r}'] = f'=COUNTIFS(Clean_Transactions!$B$2:$B${nT},$A{r})'
        ws[f'P{r}'] = f'=COUNTIFS(Clean_Transactions!$B$2:$B${nT},$A{r},Clean_Transactions!$H$2:$H${nT},">"&Mapping_Tables!$B$13)'
        ws[f'Q{r}'] = f'=IF(O{r}=0,0,P{r}/O{r})'
        ws[f'R{r}'] = f'=COUNTIFS(Clean_Events!$B$2:$B${nE},$A{r},Clean_Events!$D$2:$D${nE},"App_Open")'
        ws[f'S{r}'] = f'=COUNTIFS(Clean_Events!$B$2:$B${nE},$A{r},Clean_Events!$D$2:$D${nE},"Cart_Abandon")'
        ws[f'T{r}'] = f'=COUNTIFS(Clean_Events!$B$2:$B${nE},$A{r},Clean_Events!$D$2:$D${nE},"Support_Ticket")'
        ws[f'U{r}'] = (f'=COUNTIFS(Clean_Events!$B$2:$B${nE},$A{r},Clean_Events!$D$2:$D${nE},"Referral_Sent")'
                       f'+COUNTIFS(Clean_Events!$B$2:$B${nE},$A{r},Clean_Events!$D$2:$D${nE},"Review_Posted")')
        ws[f'V{r}'] = (f'=IF(COUNTIFS(Clean_Events!$B$2:$B${nE},$A{r},Clean_Events!$D$2:$D${nE},"Subscription_Paused")'
                       f'+COUNTIFS(Clean_Events!$B$2:$B${nE},$A{r},Clean_Events!$D$2:$D${nE},"Subscription_Cancelled")>0,1,0)')
        # CLV proxy = AOV * freq * margin * horizon * (100-churn)/100
        ws[f'W{r}'] = f'=I{r}*G{r}*Mapping_Tables!$B$14*Mapping_Tables!$B$15*(100-M{r})/100'
        ws[f'X{r}'] = f'=IF(F{r}="",1,0)'
        ws[f'Y{r}'] = f'=IF(X{r}=1,"Onboarding",IFERROR(VLOOKUP($A{r},KMeans_K5!$B$7:$C$460,2,0),"CHECK"))'
        for ci in range(1,26): ws.cell(row=r,column=ci).font=ARIAL
    for col in ['A','K','Y']: ws.column_dimensions[col].width=16

    wb.save('scaffold_part2.xlsx')
    print('part2 saved')


def step4_part3():
    import pickle, openpyxl
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter as gcl

    data = pickle.load(open('raw.pkl','rb'))
    wb = openpyxl.load_workbook('scaffold_part2.xlsx')
    ARIAL=Font(name='Arial',size=10); HDR=Font(name='Arial',size=10,bold=True)
    BLUE=Font(name='Arial',size=10,color='0000FF'); TITLE=Font(name='Arial',size=12,bold=True)
    YEL=PatternFill('solid',fgColor='FFFF00'); GREY=PatternFill('solid',fgColor='D9D9D9')
    def put(ws,cell,val,font=ARIAL,fill=None):
        ws[cell]=val; ws[cell].font=font
        if fill: ws[cell].fill=fill

    nT,nE,nB,nP = 1798,1977,504,551
    NCUST = nP-1  # 550

    # pick 5 seed rows: quantiles of monetary among customers WITH order history
    plan = data['Campaign_Planning_2026']
    hist = [(i, row[8]) for i,row in enumerate(plan[1:],0) if row[6] not in (None,'')]  # (0-based cust index, monetary)
    hist.sort(key=lambda x:x[1])
    qidx = [0, len(hist)//4, len(hist)//2, 3*len(hist)//4, len(hist)-1]
    seed_cust_idx = [hist[q][0] for q in qidx]         # index into 550 list
    DATA_START = 8                                      # kmeans data rows 8..557
    seed_rows = [DATA_START + i for i in seed_cust_idx]
    print('seed kmeans rows:', seed_rows)

    # ============ KMeans_K5 ============
    ws = wb.create_sheet('KMeans_K5')
    put(ws,'A1','K-MEANS (k=5) — features: recency, freq_ltm, monetary_ltm, disc_dependence, app_opens, churn_risk. Onboarding (never-ordered) rows excluded via flag.',TITLE)
    put(ws,'A2','ACTIVATE: after enabling iterative calculation, replace each centroid cell (K3:P7) with this pattern (adjust column + self-ref):',ARIAL,YEL)
    put(ws,'A3','   =IFERROR(AVERAGEIF($C$8:$C$557, $J3, K$8:K$557), K3)      <- PawFuels circular pattern; $J3 is the cluster number on that centroid row',ARIAL,YEL)
    put(ws,'J2','cluster',HDR,GREY)
    zh = ['z_recency','z_freq','z_monetary','z_disc_dep','z_app_opens','z_churn']
    for ci,h in enumerate(zh): put(ws,f'{gcl(11+ci)}2',h,HDR,GREY)
    for c in range(5):
        r=3+c
        put(ws,f'J{r}',c+1,ARIAL)
        for ci in range(6):
            col=gcl(11+ci)
            ws[f'{col}{r}'] = f'={col}{seed_rows[c]}'   # seed = z-values of chosen spread customers (replace w/ circular AVERAGEIF)
            ws[f'{col}{r}'].font=ARIAL
    # data headers row 7
    dh = ['idx','customer_id','cluster_assign','excluded','recency','freq','monetary','disc_dep','app_opens','churn',
          'z_recency','z_freq','z_monetary','z_disc_dep','z_app_opens','z_churn','d_c1','d_c2','d_c3','d_c4','d_c5','min_dist','min_dist_sq']
    for ci,h in enumerate(dh,1): put(ws,f'{gcl(ci)}7',h,HDR,GREY)
    STATS = DATA_START + NCUST + 2   # 560 avg row, 561 sd row
    for i in range(NCUST):
        r = DATA_START+i; fr = 3+i    # Features row
        ws[f'A{r}'] = i+1
        ws[f'B{r}'] = f'=Features!A{fr}'
        ws[f'C{r}'] = f'=IF(D{r}=1,"",MATCH(MIN(Q{r}:U{r}),Q{r}:U{r},0))'
        ws[f'D{r}'] = f'=Features!X{fr}'
        ws[f'E{r}'] = f'=IF(D{r}=1,0,Features!F{fr})'
        ws[f'F{r}'] = f'=IF(D{r}=1,0,Features!G{fr})'
        ws[f'G{r}'] = f'=IF(D{r}=1,0,Features!H{fr})'
        ws[f'H{r}'] = f'=IF(D{r}=1,0,Features!Q{fr})'
        ws[f'I{r}'] = f'=IF(D{r}=1,0,Features!R{fr})'
        ws[f'J{r}'] = f'=IF(D{r}=1,0,Features!M{fr})'
        for zi,src in enumerate(['E','F','G','H','I','J']):
            zc = gcl(11+zi)
            ws[f'{zc}{r}'] = f'=IF($D{r}=1,"",({src}{r}-{zc}${STATS})/{zc}${STATS+1})'
        for c in range(5):
            dc = gcl(17+c)
            ws[f'{dc}{r}'] = f'=IF($D{r}=1,"",SQRT(SUMXMY2($K{r}:$P{r},$K${3+c}:$P${3+c})))'
        ws[f'V{r}'] = f'=IF(D{r}=1,"",MIN(Q{r}:U{r}))'
        ws[f'W{r}'] = f'=IF(D{r}=1,0,V{r}^2)'
        for ci in range(1,24): ws.cell(row=r,column=ci).font=ARIAL
    # stats rows (mean/sd of included rows) under z columns, sources E..J
    put(ws,f'J{STATS}','mean(incl)',HDR); put(ws,f'J{STATS+1}','sd(incl)',HDR)
    for zi,src in enumerate(['E','F','G','H','I','J']):
        zc = gcl(11+zi)
        ws[f'{zc}{STATS}'] = f'=AVERAGEIF($D${DATA_START}:$D${DATA_START+NCUST-1},0,{src}${DATA_START}:{src}${DATA_START+NCUST-1})'
        ws[f'{zc}{STATS+1}'] = (f'=SQRT(SUMPRODUCT(($D${DATA_START}:$D${DATA_START+NCUST-1}=0)*'
            f'({src}${DATA_START}:{src}${DATA_START+NCUST-1}-{zc}${STATS})^2)/'
            f'(COUNTIF($D${DATA_START}:$D${DATA_START+NCUST-1},0)-1))')
        ws[f'{zc}{STATS}'].font=ARIAL; ws[f'{zc}{STATS+1}'].font=ARIAL
    put(ws,f'A{STATS+3}','WCSS (elbow input):',HDR)
    ws[f'C{STATS+3}'] = f'=SUM(W{DATA_START}:W{DATA_START+NCUST-1})'; ws[f'C{STATS+3}'].font=ARIAL
    put(ws,f'A{STATS+4}','Cluster sizes:',HDR)
    for c in range(5):
        ws.cell(row=STATS+4,column=3+c,value=f'=COUNTIF($C${DATA_START}:$C${DATA_START+NCUST-1},{c+1})').font=ARIAL
    put(ws,f'A{STATS+6}','To test other k: duplicate this tab, add/remove centroid rows, extend distance columns, re-seed. Compare WCSS across k for the elbow (PawFuels method).',ARIAL,YEL)

    # Fix Features segment lookup to correct KMeans range
    wsF = wb['Features']
    for i in range(2,nP+1):
        r=i+1
        wsF[f'Y{r}'] = f'=IF(X{r}=1,"Onboarding",IFERROR("Cluster "&VLOOKUP($A{r},KMeans_K5!$B${DATA_START}:$C${DATA_START+NCUST-1},2,0),"CHECK"))'
        wsF[f'Y{r}'].font=ARIAL

    # Add my_segment col O to Clean_Benchmark
    wsB = wb['Clean_Benchmark']
    put(wsB,'O1','my_segment_2026',HDR)
    for r in range(2,nB+1):
        wsB[f'O{r}'] = f'=IFERROR(VLOOKUP(A{r},Features!$A$3:$Y${nP+1},25,0),"NA")'
        wsB[f'O{r}'].font=ARIAL

    wb.save('scaffold_part3.xlsx')
    print('part3 saved')


def step5_part4():
    import openpyxl
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter as gcl
    wb = openpyxl.load_workbook('scaffold_part3.xlsx')
    ARIAL=Font(name='Arial',size=10); HDR=Font(name='Arial',size=10,bold=True)
    BLUE=Font(name='Arial',size=10,color='0000FF'); TITLE=Font(name='Arial',size=12,bold=True)
    YEL=PatternFill('solid',fgColor='FFFF00'); GREY=PatternFill('solid',fgColor='D9D9D9')
    def put(ws,cell,val,font=ARIAL,fill=None):
        ws[cell]=val; ws[cell].font=font
        if fill: ws[cell].fill=fill
    nB,nP = 504,551
    SEGS25 = ['Premium Loyalist','Steady Regular','Deal-Seeker','At-Risk','Dormant','New Customer']
    MYSEGS = ['Cluster 1','Cluster 2','Cluster 3','Cluster 4','Cluster 5','Onboarding']
    OFFERS = ['Flat_Discount','Bundle_Offer','Early_Access','Loyalty_Points','Free_Shipping']

    # ============ ChiSq_Validation ============
    ws = wb.create_sheet('ChiSq_Validation')
    put(ws,'A1','Q1 VALIDATION — chi-square: our clusters vs 2025 segment labels (Exhibit 6). H0: no association. Reject H0 if p < 0.05.',TITLE)
    put(ws,'A3','OBSERVED counts',HDR,GREY)
    for ci,m in enumerate(MYSEGS): put(ws,f'{gcl(2+ci)}4',m,HDR)
    put(ws,'H4','row_total',HDR)
    for ri,s in enumerate(SEGS25):
        r=5+ri; put(ws,f'A{r}',s,HDR)
        for ci,m in enumerate(MYSEGS):
            c=gcl(2+ci)
            ws[f'{c}{r}'] = f'=COUNTIFS(Clean_Benchmark!$B$2:$B${nB},$A{r},Clean_Benchmark!$O$2:$O${nB},{c}$4)'
            ws[f'{c}{r}'].font=ARIAL
        ws[f'H{r}'] = f'=SUM(B{r}:G{r})'; ws[f'H{r}'].font=ARIAL
    put(ws,'A11','col_total',HDR)
    for ci in range(6):
        c=gcl(2+ci); ws[f'{c}11']=f'=SUM({c}5:{c}10)'; ws[f'{c}11'].font=ARIAL
    ws['H11']='=SUM(H5:H10)'; ws['H11'].font=ARIAL
    put(ws,'A13','EXPECTED counts (row_total x col_total / grand_total)',HDR,GREY)
    for ri in range(6):
        r=14+ri; put(ws,f'A{r}',f'=A{5+ri}',ARIAL)
        for ci in range(6):
            c=gcl(2+ci)
            ws[f'{c}{r}'] = f'=$H{5+ri}*{c}$11/$H$11'
            ws[f'{c}{r}'].font=ARIAL
    put(ws,'A21','p-value (CHITEST):',HDR)
    ws['C21']='=CHITEST(B5:G10,B14:G19)'; ws['C21'].font=ARIAL; ws['C21'].fill=YEL
    put(ws,'A22','Decision:',HDR)
    ws['C22']='=IF(C21<0.05,"Reject H0 - clusters significantly associated with 2025 segments (validation passed)","Fail to reject H0 - investigate")'; ws['C22'].font=ARIAL
    put(ws,'A24','Note: run only AFTER k-means is activated and stable. Zero-count columns can distort expected counts; merge sparse columns if any expected cell < 5.',ARIAL,YEL)
    for col in ['A']: ws.column_dimensions[col].width=20

    # ============ Q2_Matrix ============
    ws = wb.create_sheet('Q2_Matrix')
    put(ws,'A1','Q2 — SEGMENT x OFFER EFFECTIVENESS (Exhibit 2). Primary: OUR segments. Secondary: 2025 labels. All cells live COUNTIFS/AVERAGEIFS on Clean_Benchmark.',TITLE)
    def matrix(ws, top, seg_col, seg_list, title):
        put(ws,f'A{top}',title,HDR,GREY)
        blocks = [('REDEMPTION RATE','rate'),('AVG MARGIN % (redeemers)','margin'),('AVG CLV UPLIFT Rs (all targeted)','uplift'),('N TARGETED','n')]
        for bi,(bt,kind) in enumerate(blocks):
            brow = top+2+bi*9
            put(ws,f'A{brow}',bt,HDR)
            for ci,o in enumerate(OFFERS): put(ws,f'{gcl(2+ci)}{brow+1}',o,HDR)
            for ri,s in enumerate(seg_list):
                r=brow+2+ri; put(ws,f'A{r}',s,ARIAL)
                for ci,o in enumerate(OFFERS):
                    c=gcl(2+ci)
                    base=(f'Clean_Benchmark!${seg_col}$2:${seg_col}${nB},$A{r},'
                          f'Clean_Benchmark!$C$2:$C${nB},{c}${brow+1}')
                    if kind=='rate':
                        f_=f'=IFERROR(COUNTIFS({base},Clean_Benchmark!$E$2:$E${nB},TRUE)/COUNTIFS({base}),"")'
                    elif kind=='margin':
                        f_=f'=IFERROR(AVERAGEIFS(Clean_Benchmark!$H$2:$H${nB},{base}),"")'
                    elif kind=='uplift':
                        f_=f'=IFERROR(AVERAGEIFS(Clean_Benchmark!$L$2:$L${nB},{base}),"")'
                    else:
                        f_=f'=COUNTIFS({base})'
                    ws[f'{c}{r}']=f_; ws[f'{c}{r}'].font=ARIAL
    matrix(ws, 3,  'O', MYSEGS,  'PRIMARY — OUR 2026 SEGMENTS (col O of Clean_Benchmark)')
    matrix(ws, 42, 'B', SEGS25, 'SECONDARY — 2025 CAMPAIGN LABELS (validation / continuity view)')
    ws.column_dimensions['A'].width=22
    put(ws,'A80','"Where" cut: add city/preferred_channel via customer_id lookup to Features cols B/C, then pivot or COUNTIFS by city x offer as needed.',ARIAL,YEL)

    # ============ Q2_Logistic ============
    ws = wb.create_sheet('Q2_Logistic')
    put(ws,'A1','Q2 — LOGISTIC REGRESSION ON REDEMPTION (coupon-project pattern). Solver: MAX total log-likelihood (yellow) by changing blue coefficients.',TITLE)
    put(ws,'A3','Coefficients (start 0.01; Solver changes these):',HDR)
    coef_lbls=['intercept','b_Bundle','b_EarlyAccess','b_LoyaltyPts','b_FreeShip','b_disc_depth']
    for ci,l in enumerate(coef_lbls):
        put(ws,f'{gcl(2+ci)}3',l,HDR,GREY)
        put(ws,f'{gcl(2+ci)}4',0.01,BLUE,YEL)
    put(ws,'H3','TOTAL LOG-LIKELIHOOD',HDR,GREY)
    ws['H4']=f'=SUM(K7:K{5+nB})'; ws['H4'].font=ARIAL; ws['H4'].fill=YEL
    put(ws,'J3','Base offer: Flat_Discount. Odds ratio = EXP(coefficient).',ARIAL)
    hdrs=['customer_id','D_Bundle','D_Early','D_Loyalty','D_FreeShip','disc_depth','Y_redeemed','logit','p','LL_row']
    for ci,h in enumerate(hdrs,1): put(ws,f'{gcl(ci)}6',h,HDR,GREY)
    for i in range(2,nB+1):
        r=i+5
        ws[f'A{r}']=f'=Clean_Benchmark!A{i}'
        ws[f'B{r}']=f'=IF(Clean_Benchmark!C{i}="Bundle_Offer",1,0)'
        ws[f'C{r}']=f'=IF(Clean_Benchmark!C{i}="Early_Access",1,0)'
        ws[f'D{r}']=f'=IF(Clean_Benchmark!C{i}="Loyalty_Points",1,0)'
        ws[f'E{r}']=f'=IF(Clean_Benchmark!C{i}="Free_Shipping",1,0)'
        ws[f'F{r}']=f'=Clean_Benchmark!D{i}'
        ws[f'G{r}']=f'=Clean_Benchmark!M{i}'
        ws[f'H{r}']=f'=$B$4+SUMPRODUCT($C$4:$G$4,B{r}:F{r})'
        ws[f'I{r}']=f'=EXP(H{r})/(1+EXP(H{r}))'
        ws[f'J{r}']=f'=G{r}*LN(I{r})+(1-G{r})*LN(1-I{r})'
        ws[f'K{r}']=f'=J{r}'
        for ci in range(1,12): ws.cell(row=r,column=ci).font=ARIAL
    put(ws,'M6','ODDS RATIOS',HDR,GREY)
    for ci,l in enumerate(coef_lbls[1:]):
        put(ws,f'M{7+ci}',l,ARIAL)
        ws[f'N{7+ci}']=f'=EXP({gcl(3+ci)}4)'; ws[f'N{7+ci}'].font=ARIAL
    put(ws,'M14','Keep spec lean (offer + depth only) per sparse-cell decision; add segment dummies only if Q2_Matrix N-block shows cells >= ~15.',ARIAL,YEL)

    # ============ Q2_Regression_Data ============
    ws = wb.create_sheet('Q2_Regression_Data')
    put(ws,'A1','Q2 — ToolPak-READY TABLE. Run TWO linear regressions: Y1=clv_uplift, Y2=margin (redeemers only). X = cols D:M. Bases: Flat_Discount, Steady Regular.',TITLE)
    hdrs=['customer_id','Y1_clv_uplift','Y2_margin_pct','redeemed01','disc_depth','D_Bundle','D_Early','D_Loyalty','D_FreeShip',
          'D_Premium','D_DealSeeker','D_AtRisk','D_Dormant','D_New']
    for ci,h in enumerate(hdrs,1): put(ws,f'{gcl(ci)}3',h,HDR,GREY)
    for i in range(2,nB+1):
        r=i+2
        ws[f'A{r}']=f'=Clean_Benchmark!A{i}'
        ws[f'B{r}']=f'=Clean_Benchmark!L{i}'
        ws[f'C{r}']=f'=IF(Clean_Benchmark!H{i}="","",Clean_Benchmark!H{i})'
        ws[f'D{r}']=f'=Clean_Benchmark!M{i}'
        ws[f'E{r}']=f'=Clean_Benchmark!D{i}'
        ws[f'F{r}']=f'=IF(Clean_Benchmark!C{i}="Bundle_Offer",1,0)'
        ws[f'G{r}']=f'=IF(Clean_Benchmark!C{i}="Early_Access",1,0)'
        ws[f'H{r}']=f'=IF(Clean_Benchmark!C{i}="Loyalty_Points",1,0)'
        ws[f'I{r}']=f'=IF(Clean_Benchmark!C{i}="Free_Shipping",1,0)'
        ws[f'J{r}']=f'=IF(Clean_Benchmark!B{i}="Premium Loyalist",1,0)'
        ws[f'K{r}']=f'=IF(Clean_Benchmark!B{i}="Deal-Seeker",1,0)'
        ws[f'L{r}']=f'=IF(Clean_Benchmark!B{i}="At-Risk",1,0)'
        ws[f'M{r}']=f'=IF(Clean_Benchmark!B{i}="Dormant",1,0)'
        ws[f'N{r}']=f'=IF(Clean_Benchmark!B{i}="New Customer",1,0)'
        for ci in range(1,15): ws.cell(row=r,column=ci).font=ARIAL
    put(ws,'P3','After each run: drop p>0.05 variables, write revised equation (traffic-report pattern). For Y2, filter to redeemed01=1 rows first (margin exists only for redeemers).',ARIAL,YEL)

    # ============ Q3_Allocation ============
    ws = wb.create_sheet('Q3_Allocation')
    put(ws,'A1','Q3 — Rs 80 LAKH ALLOCATION. Solver: MAX total expected value (yellow) by changing blue customers_targeted; s.t. total budget <= Mapping_Tables budget, each targeted <= segment size, targeted >= 0.',TITLE)
    put(ws,'A3','CONTINGENCY LEVERS',HDR,GREY)
    put(ws,'A4','price_sensitive_redemption_shock (1 = base case; 0.6 = redemption falls 40%)',ARIAL)
    put(ws,'F4',1,BLUE,YEL)
    put(ws,'A5','Mark price-sensitive segments with 1 in col E below; shock multiplies their expected redemption.',ARIAL)
    put(ws,'A7','SEGMENT SIZES (eligible only)',HDR,GREY)
    MY = ['Cluster 1','Cluster 2','Cluster 3','Cluster 4','Cluster 5','Onboarding']
    put(ws,'A8','segment',HDR); put(ws,'B8','n_eligible',HDR)
    for ri,s in enumerate(MY):
        r=9+ri; put(ws,f'A{r}',s,ARIAL)
        ws[f'B{r}']=f'=COUNTIFS(Features!$Y$3:$Y${nP+1},A{r},Features!$N$3:$N${nP+1},TRUE)'; ws[f'B{r}'].font=ARIAL
    LEVERS=['Flat_Discount','Bundle_Offer','Early_Access','Loyalty_Points','Free_Shipping','Retention_Nudge']
    put(ws,'A17','ALLOCATION GRID (36 segment x lever rows)',HDR,GREY)
    gh=['segment','lever','n_eligible','price_sensitive_flag','cost_per_cust','exp_redemption','exp_uplift_per_redeemer',
        'customers_targeted (Solver)','budget_used','expected_value']
    for ci,h in enumerate(gh,1): put(ws,f'{gcl(ci)}18',h,HDR,GREY)
    r=19
    first_grid=r
    for si,s in enumerate(MY):
        for li,l in enumerate(LEVERS):
            ws[f'A{r}']=s; ws[f'B{r}']=l
            ws[f'C{r}']=f'=VLOOKUP(A{r},$A$9:$B$14,2,0)'
            put(ws,f'D{r}',0,BLUE)
            ws[f'E{r}']=f'=VLOOKUP(B{r},Mapping_Tables!$A$21:$B$26,2,0)'
            # exp redemption: from Q2_Matrix primary rate block (top=3 => brow=5, data starts row 7); fallback blue default 0.10 typed via IFERROR to cell $H$4? use 0.1 inline fallback documented
            ws[f'F{r}']=(f'=IFERROR(INDEX(Q2_Matrix!$B$7:$F$12,MATCH(A{r},Q2_Matrix!$A$7:$A$12,0),MATCH(B{r},Q2_Matrix!$B$6:$F$6,0)),0.10)'
                         f'*IF(D{r}=1,$F$4,1)')
            ws[f'G{r}']=f'=IFERROR(INDEX(Q2_Matrix!$B$25:$F$30,MATCH(A{r},Q2_Matrix!$A$25:$A$30,0),MATCH(B{r},Q2_Matrix!$B$24:$F$24,0)),500)'
            put(ws,f'H{r}',0,BLUE)
            ws[f'I{r}']=f'=H{r}*E{r}'
            ws[f'J{r}']=f'=H{r}*F{r}*G{r}'
            for ci in [1,2,3,5,6,7,9,10]: ws.cell(row=r,column=ci).font=ARIAL
            r+=1
    last_grid=r-1
    put(ws,f'A{r+1}','TOTALS',HDR,GREY)
    put(ws,f'H{r+1}','budget_used:',HDR); ws[f'I{r+1}']=f'=SUM(I{first_grid}:I{last_grid})'; ws[f'I{r+1}'].font=ARIAL
    put(ws,f'H{r+2}','budget_cap:',HDR); ws[f'I{r+2}']='=Mapping_Tables!$B$17'; ws[f'I{r+2}'].font=ARIAL
    put(ws,f'H{r+3}','OBJECTIVE exp_value:',HDR); ws[f'J{r+3}']=f'=SUM(J{first_grid}:J{last_grid})'; ws[f'J{r+3}'].font=ARIAL; ws[f'J{r+3}'].fill=YEL
    put(ws,f'A{r+5}','Fallbacks: exp_redemption 0.10 and exp_uplift Rs 500 apply where no 2025 history exists (Onboarding, Retention_Nudge) - replace with justified blue inputs. Concede rule: set targeted=0 where expected_value per rupee < 1 under shock.',ARIAL,YEL)
    ws.column_dimensions['A'].width=14; ws.column_dimensions['B'].width=16
    for c in ['C','D','E','F','G','H','I','J']: ws.column_dimensions[c].width=15

    wb.save('Verve_Loyalty_Ledger_Scaffold.xlsx')
    print('final saved, sheets:', wb.sheetnames)


def step6_fix_kmeans_layout():
    # Fixing centroid-row collision, log text, and chi-square guards
    import pickle, openpyxl
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter as gcl
    data = pickle.load(open('raw.pkl','rb'))
    wb = openpyxl.load_workbook('Verve_Loyalty_Ledger_Scaffold.xlsx')
    ARIAL=Font(name='Arial',size=10); HDR=Font(name='Arial',size=10,bold=True)
    TITLE=Font(name='Arial',size=12,bold=True)
    YEL=PatternFill('solid',fgColor='FFFF00'); GREY=PatternFill('solid',fgColor='D9D9D9')
    def put(ws,cell,val,font=ARIAL,fill=None):
        ws[cell]=val; ws[cell].font=font
        if fill: ws[cell].fill=fill
    nP=551; NCUST=550

    # Fix Cleaning_Log B15 (text began with '=')
    ws=wb['Cleaning_Log']
    ws['B15']='CLV proxy formula: AOV x annual frequency x gross margin x horizon x (100-churn_risk)/100. Own construction from behaviour per case scope note; benchmark CLV columns used ONLY in Q2.'
    ws['B15'].font=ARIAL

    # Rebuild KMeans_K5 with clean layout: centroids rows 3-7, headers row 9, data rows 10-559
    del wb['KMeans_K5']
    ws = wb.create_sheet('KMeans_K5', index=wb.sheetnames.index('ChiSq_Validation'))
    plan=data['Campaign_Planning_2026']
    hist=[(i,row[8]) for i,row in enumerate(plan[1:],0) if row[6] not in (None,'')]
    hist.sort(key=lambda x:x[1])
    qidx=[0,len(hist)//4,len(hist)//2,3*len(hist)//4,len(hist)-1]
    DATA_START=10
    seed_rows=[DATA_START+hist[q][0] for q in qidx]
    STATS=DATA_START+NCUST+2  # 562 mean, 563 sd

    put(ws,'A1','K-MEANS (k=5) — features: recency, freq_ltm, monetary_ltm, disc_dependence, app_opens, churn_risk. Onboarding rows excluded via flag.',TITLE)
    put(ws,'A2','ACTIVATE: enable iterative calculation, then replace each centroid cell (K3:P7) with the pattern below (adjust column letter; self-reference is intentional):',ARIAL,YEL)
    put(ws,'A3','    =IFERROR(AVERAGEIF($C$10:$C$559, $J3, K$10:K$559), K3)',ARIAL,YEL)
    put(ws,'J2','cluster',HDR,GREY)
    zh=['z_recency','z_freq','z_monetary','z_disc_dep','z_app_opens','z_churn']
    for ci,h in enumerate(zh): put(ws,f'{gcl(11+ci)}2',h,HDR,GREY)
    for c in range(5):
        r=3+c
        put(ws,f'J{r}',c+1,ARIAL)
        for ci in range(6):
            col=gcl(11+ci)
            ws[f'{col}{r}']=f'={col}{seed_rows[c]}'
            ws[f'{col}{r}'].font=ARIAL
    dh=['idx','customer_id','cluster_assign','excluded','recency','freq','monetary','disc_dep','app_opens','churn',
        'z_recency','z_freq','z_monetary','z_disc_dep','z_app_opens','z_churn','d_c1','d_c2','d_c3','d_c4','d_c5','min_dist','min_dist_sq']
    for ci,h in enumerate(dh,1): put(ws,f'{gcl(ci)}9',h,HDR,GREY)
    for i in range(NCUST):
        r=DATA_START+i; fr=3+i
        ws[f'A{r}']=i+1
        ws[f'B{r}']=f'=Features!A{fr}'
        ws[f'C{r}']=f'=IF(D{r}=1,"",MATCH(MIN(Q{r}:U{r}),Q{r}:U{r},0))'
        ws[f'D{r}']=f'=Features!X{fr}'
        ws[f'E{r}']=f'=IF(D{r}=1,0,Features!F{fr})'
        ws[f'F{r}']=f'=IF(D{r}=1,0,Features!G{fr})'
        ws[f'G{r}']=f'=IF(D{r}=1,0,Features!H{fr})'
        ws[f'H{r}']=f'=IF(D{r}=1,0,Features!Q{fr})'
        ws[f'I{r}']=f'=IF(D{r}=1,0,Features!R{fr})'
        ws[f'J{r}']=f'=IF(D{r}=1,0,Features!M{fr})'
        for zi,src in enumerate(['E','F','G','H','I','J']):
            zc=gcl(11+zi)
            ws[f'{zc}{r}']=f'=IF($D{r}=1,"",({src}{r}-{zc}${STATS})/{zc}${STATS+1})'
        for c in range(5):
            dc=gcl(17+c)
            ws[f'{dc}{r}']=f'=IF($D{r}=1,"",SQRT(SUMXMY2($K{r}:$P{r},$K${3+c}:$P${3+c})))'
        ws[f'V{r}']=f'=IF(D{r}=1,"",MIN(Q{r}:U{r}))'
        ws[f'W{r}']=f'=IF(D{r}=1,0,V{r}^2)'
        for ci in range(1,24): ws.cell(row=r,column=ci).font=ARIAL
    put(ws,f'J{STATS}','mean(incl)',HDR); put(ws,f'J{STATS+1}','sd(incl)',HDR)
    for zi,src in enumerate(['E','F','G','H','I','J']):
        zc=gcl(11+zi)
        ws[f'{zc}{STATS}']=f'=AVERAGEIF($D${DATA_START}:$D${DATA_START+NCUST-1},0,{src}${DATA_START}:{src}${DATA_START+NCUST-1})'
        ws[f'{zc}{STATS+1}']=(f'=SQRT(SUMPRODUCT(($D${DATA_START}:$D${DATA_START+NCUST-1}=0)*'
            f'({src}${DATA_START}:{src}${DATA_START+NCUST-1}-{zc}${STATS})^2)/'
            f'(COUNTIF($D${DATA_START}:$D${DATA_START+NCUST-1},0)-1))')
        ws[f'{zc}{STATS}'].font=ARIAL; ws[f'{zc}{STATS+1}'].font=ARIAL
    put(ws,f'A{STATS+3}','WCSS (elbow input):',HDR)
    ws[f'C{STATS+3}']=f'=SUM(W{DATA_START}:W{DATA_START+NCUST-1})'; ws[f'C{STATS+3}'].font=ARIAL; ws[f'C{STATS+3}'].fill=YEL
    put(ws,f'A{STATS+4}','Cluster sizes:',HDR)
    for c in range(5):
        ws.cell(row=STATS+4,column=3+c,value=f'=COUNTIF($C${DATA_START}:$C${DATA_START+NCUST-1},{c+1})').font=ARIAL
    put(ws,f'A{STATS+6}','Other k: duplicate tab, add/remove centroid rows + distance columns, re-seed, compare WCSS (PawFuels elbow method).',ARIAL,YEL)

    # Repoint Features segment lookup to new data range
    wsF=wb['Features']
    for i in range(2,nP+1):
        r=i+1
        wsF[f'Y{r}']=f'=IF(X{r}=1,"Onboarding",IFERROR("Cluster "&VLOOKUP($A{r},KMeans_K5!$B${DATA_START}:$C${DATA_START+NCUST-1},2,0),"CHECK"))'
        wsF[f'Y{r}'].font=ARIAL

    # Guard ChiSq against empty grand total (before k-means activation)
    ws=wb['ChiSq_Validation']
    for ri in range(6):
        r=14+ri
        for ci in range(6):
            c=gcl(2+ci)
            ws[f'{c}{r}']=f'=IF($H$11=0,0,$H{5+ri}*{c}$11/$H$11)'
            ws[f'{c}{r}'].font=ARIAL
    ws['C21']='=IFERROR(CHITEST(B5:G10,B14:G19),"run after k-means activation")'
    ws['C22']='=IFERROR(IF(C21<0.05,"Reject H0 - clusters significantly associated with 2025 segments (validation passed)","Fail to reject H0 - investigate"),"pending")'
    ws['C21'].font=ARIAL; ws['C21'].fill=YEL; ws['C22'].font=ARIAL

    wb.save('Verve_Loyalty_Ledger_Scaffold.xlsx')
    print('fixed and saved')


def step7_patch_allocation_fallbacks():
    import openpyxl
    from openpyxl.styles import Font
    wb = openpyxl.load_workbook('Verve_Loyalty_Ledger_Scaffold.xlsx')
    ARIAL=Font(name='Arial',size=10)
    ws=wb['Q3_Allocation']
    for r in range(19,55):
        idxF=f'INDEX(Q2_Matrix!$B$7:$F$12,MATCH(A{r},Q2_Matrix!$A$7:$A$12,0),MATCH(B{r},Q2_Matrix!$B$6:$F$6,0))'
        idxG=f'INDEX(Q2_Matrix!$B$25:$F$30,MATCH(A{r},Q2_Matrix!$A$25:$A$30,0),MATCH(B{r},Q2_Matrix!$B$24:$F$24,0))'
        ws[f'F{r}']=f'=IFERROR(IF({idxF}="",0.10,{idxF}),0.10)*IF(D{r}=1,$F$4,1)'
        ws[f'G{r}']=f'=IFERROR(IF({idxG}="",500,{idxG}),500)'
        ws[f'F{r}'].font=ARIAL; ws[f'G{r}'].font=ARIAL
    wb.save('Verve_Loyalty_Ledger_Scaffold.xlsx')
    print('patched')


def step8_exact_city_flags():
    # Case-sensitive city flag via EXACT (Excel's <> is case-insensitive)
    import openpyxl, pickle
    from openpyxl.styles import Font
    data=pickle.load(open('raw.pkl','rb'))
    low=sum(1 for row in data['Transactions'][1:] if row[10]=='chandigarh')
    print('py: lowercase chandigarh rows in txn:', low, '-> 196 +', low, '=', 196+low)
    wb = openpyxl.load_workbook('Verve_Loyalty_Ledger_Scaffold.xlsx')
    ARIAL=Font(name='Arial',size=10)
    ws=wb['Clean_Transactions']
    for r in range(2,1799):
        ws[f'N{r}']=f'=IF(EXACT(Raw_Transactions!K{r},K{r}),0,1)'
        ws[f'N{r}'].font=ARIAL
    ws=wb['Clean_Planning']
    for r in range(2,552):
        ws[f'Q{r}']=f'=IF(EXACT(Raw_Planning!B{r},B{r}),0,1)'
        ws[f'Q{r}'].font=ARIAL
    wb.save('Verve_Loyalty_Ledger_Scaffold.xlsx')


if __name__ == '__main__':
    step2_part1()
    step3_part2()
    step4_part3()
    step5_part4()
    step6_fix_kmeans_layout()
    step7_patch_allocation_fallbacks()
    step8_exact_city_flags()
