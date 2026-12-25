def fix1_readme_guide_table():
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    wb = openpyxl.load_workbook('stats_workbook_final.xlsx')
    ws = wb['Read Me']

    FONT = "Calibri"
    INDIGO = "241C4E"
    normal = Font(name=FONT, size=11)
    bold = Font(name=FONT, bold=True)
    thin = Side(style="thin", color="D8D2E8")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    correct_rows = [
        ("Data", "Cleaned, recoded respondent-level data (n=25) underlying every test in this workbook. Recodes only; no test results live here."),
        ("Chi-Square", "Two tests of independence: subsidy awareness x price sensitivity, and age x purchase channel. Observed, expected and cell-contribution tables, tested at 95% confidence."),
        ("Two-Sample t-Test", "Independent two-sample t-test comparing mean battery-durability confidence between price-sensitive and price-tolerant respondents."),
        ("One-Sample t-Test", "One-sample t-tests of the three attitudinal statements against the neutral midpoint (mu=3) on the 5-point agreement scale."),
        ("Correlation", "Pearson correlation matrix across five ordinal variables, each pair tested for significance at 95% confidence, with a thematic read of which variables move together."),
        ("ANOVA", "One-way ANOVA testing whether mean willingness-to-pay differs across occupation groups."),
        ("Regression", "Simple linear regression of willingness-to-pay on battery-durability confidence, in the standard Regression Statistics / ANOVA / Coefficients layout."),
    ]

    # Clear old rows 7-12 first
    for r in range(7, 13):
        for c in range(1, 3):
            ws.cell(row=r, column=c, value=None)

    r = 7
    for name, desc in correct_rows:
        c1 = ws.cell(row=r, column=1, value=name)
        c1.font = bold
        c1.border = border
        c2 = ws.cell(row=r, column=2, value=desc)
        c2.font = normal
        c2.border = border
        c2.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 32
        r += 1

    # Move the caveat note down since we added one more row
    ws.cell(row=r+1, column=1, value="Caveat that applies throughout: n=25 is a non-probability convenience sample. Several expected cell counts in the chi-square tests fall below the conventional threshold of 5; results are directionally reported and flagged where this applies, consistent with the Limitations section of the main report.")
    ws.cell(row=r+1, column=1).font = Font(name=FONT, italic=True, color="5A5468", size=10)
    ws.merge_cells(f"A{r+1}:H{r+1}")
    ws.row_dimensions[r+1].height = 40
    # clear the old caveat row (row 14) if now orphaned
    if r+1 != 14:
        ws.cell(row=14, column=1, value=None)

    wb.save('stats_workbook_final.xlsx')
    print("Fixed. New sheet guide:")
    for row in range(7, 15):
        print(row, ws.cell(row=row, column=1).value)


def fix2_page_setup():
    import openpyxl
    wb = openpyxl.load_workbook('stats_workbook_final.xlsx')
    for ws in wb.worksheets:
        ws.page_setup.orientation = 'landscape'
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_options.horizontalCentered = False
    wb.save('stats_workbook_final.xlsx')
    print("Page setup applied to", len(wb.worksheets), "sheets")


def fix3_remove_duplicate_caveat():
    import openpyxl
    wb = openpyxl.load_workbook('stats_workbook_final.xlsx')
    ws = wb['Read Me']

    # Unmerge the old duplicate range and clear its content
    ws.unmerge_cells("A14:H14")
    for c in range(1, 9):
        ws.cell(row=14, column=c, value=None)

    wb.save('stats_workbook_final.xlsx')
    print("Row 14 cleared. Remaining:")
    for row in range(13, 17):
        print(row, repr(ws.cell(row=row, column=1).value))


def fix4_clean_rewrite_caveat():
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    wb = openpyxl.load_workbook('stats_workbook_final.xlsx')
    ws = wb['Read Me']

    FONT = "Calibri"
    normal = Font(name=FONT, size=11)
    bold = Font(name=FONT, bold=True)
    note_font = Font(name=FONT, italic=True, color="5A5468", size=10)
    thin = Side(style="thin", color="D8D2E8")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Unmerge everything in rows 5-20 to start clean
    for rng in list(ws.merged_cells.ranges):
        if rng.min_row >= 5:
            ws.unmerge_cells(str(rng))

    # Wipe rows 13 to 20 completely (columns A-H)
    for r in range(13, 21):
        for c in range(1, 9):
            cell = ws.cell(row=r, column=c)
            cell.value = None
            cell.border = Border()

    # Write the single caveat note at row 15 (one blank row after Regression at row 13)
    ws.cell(row=15, column=1, value="Caveat that applies throughout: n=25 is a non-probability convenience sample. Several expected cell counts in the chi-square tests fall below the conventional threshold of 5; results are directionally reported and flagged where this applies, consistent with the Limitations section of the main report.")
    ws.cell(row=15, column=1).font = note_font
    ws.merge_cells("A15:H15")
    ws.row_dimensions[15].height = 40

    wb.save('stats_workbook_final.xlsx')

    # Verify
    wb2 = openpyxl.load_workbook('stats_workbook_final.xlsx')
    ws2 = wb2['Read Me']
    print("merged:", ws2.merged_cells.ranges)
    for row in range(12, 17):
        print(row, repr(ws2.cell(row=row, column=1).value))


def fix5_restore_regression_row():
    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side

    wb = openpyxl.load_workbook('stats_workbook_final.xlsx')
    ws = wb['Read Me']

    FONT = "Calibri"
    normal = Font(name=FONT, size=11)
    bold = Font(name=FONT, bold=True)
    thin = Side(style="thin", color="D8D2E8")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    c1 = ws.cell(row=13, column=1, value="Regression")
    c1.font = bold
    c1.border = border
    c2 = ws.cell(row=13, column=2, value="Simple linear regression of willingness-to-pay on battery-durability confidence, in the standard Regression Statistics / ANOVA / Coefficients layout.")
    c2.font = normal
    c2.border = border
    c2.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[13].height = 32

    wb.save('stats_workbook_final.xlsx')

    # Final verification
    wb2 = openpyxl.load_workbook('stats_workbook_final.xlsx')
    ws2 = wb2['Read Me']
    print("Final guide table:")
    for row in range(6, 16):
        print(row, repr(ws2.cell(row=row, column=1).value))


if __name__ == '__main__':
    fix1_readme_guide_table()
    fix2_page_setup()
    fix3_remove_duplicate_caveat()
    fix4_clean_rewrite_caveat()
    fix5_restore_regression_row()
