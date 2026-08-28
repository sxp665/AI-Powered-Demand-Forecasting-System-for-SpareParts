$csvPath = "Dataset\spare_parts_planning_data_Master_Sparing_Data.csv"

Write-Host "======================================================================="
Write-Host "ADDING DATE AND VALUE COLUMNS TO CSV"
Write-Host "======================================================================="

if (-not (Test-Path $csvPath)) {
    Write-Host "Error: File not found: $csvPath"
    exit 1
}

Write-Host "`n1. Loading CSV file..."
$data = Import-Csv $csvPath
$count = @($data).Count
Write-Host "   ✓ Loaded $count records"

$backupPath = $csvPath -replace '\.csv$', '_backup.csv'
if (-not (Test-Path $backupPath)) {
    $data | Export-Csv $backupPath -NoTypeInformation
    Write-Host "   ✓ Created backup: $backupPath"
}

Write-Host "`n2. Adding date and value columns..."
$startDate = [datetime]"2024-06-01"
$newData = @()

for ($i = 0; $i -lt $count; $i++) {
    $row = $data[$i]
    $newRow = New-Object PSObject

    $newRow | Add-Member -NotePropertyName "date" -NotePropertyValue ($startDate.AddHours($i).ToString("yyyy-MM-dd HH:mm:ss"))
    $newRow | Add-Member -NotePropertyName "value" -NotePropertyValue $row."Historical_Demand_Past_30D"

    foreach ($prop in $row.PSObject.Properties) {
        $newRow | Add-Member -NotePropertyName $prop.Name -NotePropertyValue $prop.Value
    }

    $newData += $newRow
}

Write-Host "   ✓ Added 'date' column (hourly from 2024-06-01)"
Write-Host "   ✓ Added 'value' column (from Historical_Demand_Past_30D)"

Write-Host "`n3. Saving updated CSV..."
$newData | Select-Object date, value, * | Export-Csv $csvPath -NoTypeInformation -Force
Write-Host "   ✓ Saved: $csvPath"

Write-Host "`n4. Verification:"
$verify = Import-Csv $csvPath
$vcount = @($verify).Count
Write-Host "   ✓ Records: $vcount"
Write-Host "   ✓ Columns: $($verify[0].PSObject.Properties.Count)"
Write-Host "   ✓ First date: $($verify[0].date)"
Write-Host "   ✓ First value: $($verify[0].value)"

Write-Host "`n======================================================================="
Write-Host "CSV FILE SUCCESSFULLY UPDATED"
Write-Host "======================================================================="
