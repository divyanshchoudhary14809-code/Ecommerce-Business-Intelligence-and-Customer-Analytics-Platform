Sub RefreshDashboard()
    ThisWorkbook.RefreshAll
    Application.CalculateFull
    Worksheets("Dashboard").ExportAsFixedFormat xlTypePDF, ThisWorkbook.Path & "\sales_dashboard.pdf"
    MsgBox "Dashboard refreshed and saved as PDF."
End Sub
