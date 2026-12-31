Option Explicit

Sub RefreshDashboard()
    On Error GoTo RefreshError
    Application.ScreenUpdating = False
    Application.DisplayAlerts = False
    ThisWorkbook.RefreshAll
    Application.CalculateUntilAsyncQueriesDone
    Application.CalculateFull

    If Len(ThisWorkbook.Path) > 0 Then
        ThisWorkbook.Worksheets("Dashboard").ExportAsFixedFormat _
            Type:=xlTypePDF, _
            Filename:=ThisWorkbook.Path & Application.PathSeparator & "sales_dashboard.pdf", _
            Quality:=xlQualityStandard
    End If

    Application.DisplayAlerts = True
    Application.ScreenUpdating = True
    MsgBox "Refresh completed. Dashboard PDF exported.", vbInformation
    Exit Sub

RefreshError:
    Application.DisplayAlerts = True
    Application.ScreenUpdating = True
    MsgBox "Refresh failed: " & Err.Description, vbExclamation
End Sub
